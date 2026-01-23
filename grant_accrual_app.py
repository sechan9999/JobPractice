import streamlit as st
import pandas as pd
import numpy as np
import statsmodels.api as sm
from scipy import stats
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error
import matplotlib.pyplot as plt
import seaborn as sns

# Page Config
st.set_page_config(layout="wide", page_title="Grant Accrual Validator", page_icon="📊")

# Style adjustments
st.markdown("""
<style>
    .main { padding-top: 2rem; }
    .stMetric { background-color: #f0f2f6; padding: 10px; border-radius: 10px; }
    h1 { color: #1e3d59; }
    h2 { color: #1e3d59; border-bottom: 2px solid #ff6e40; padding-bottom: 10px; }
    .highlight { font-weight: bold; color: #ff6e40; }
</style>
""", unsafe_allow_html=True)

# Title
st.title("📊 Grant Accrual Statistical Validation Dashboard")
st.markdown("**Methodology:** Stratified Sampling → IPW Adjustment → WLS Modeling → Audit Justification")

# Sidebar - Simulation Parameters
st.sidebar.header("🛠 Simulation Settings")

with st.sidebar.form("sim_params"):
    n_grants = st.number_input("Total Population (Grants)", min_value=100, max_value=5000, value=500, step=100)
    sample_size_stratum = st.number_input("Sample Target per Stratum", min_value=10, max_value=100, value=25)
    
    st.markdown("---")
    st.subheader("Simulated Response Rates")
    resp_small = st.slider("Small Grantee Response %", 0.4, 1.0, 0.65)
    resp_medium = st.slider("Medium Grantee Response %", 0.4, 1.0, 0.75)
    resp_large = st.slider("Large Grantee Response %", 0.4, 1.0, 0.85)
    
    run_sim = st.form_submit_button("🔁 Run Simulation", type="primary")

# ==============================================================================
# LOGIC FUNCTIONS
# ==============================================================================

@st.cache_data
def generate_data(n):
    np.random.seed(42)  # Consistency for demo
    
    program_types = np.random.choice(['NCCC', 'VISTA', 'State', 'Other'], n)
    size_categories = np.random.choice(['Small', 'Medium', 'Large'], n, p=[0.4, 0.4, 0.2])
    
    base_rates = {'NCCC': 0.75, 'VISTA': 0.70, 'State': 0.65, 'Other': 0.60}
    size_adj = {'Small': -0.05, 'Medium': 0.0, 'Large': 0.08}
    
    data = pd.DataFrame({
        'grantee_id': range(1, n+1),
        'program_type': program_types,
        'size_category': size_categories
    })
    
    data['award_amount'] = data['size_category'].map({
        'Small': lambda: np.random.uniform(50000, 150000),
        'Medium': lambda: np.random.uniform(150000, 350000),
        'Large': lambda: np.random.uniform(350000, 500000)
    }).apply(lambda x: x())
    
    # True Expenditure Rate (Unknown in reality, known in sim)
    data['true_exp_rate'] = data.apply(
        lambda r: base_rates[r['program_type']] + size_adj[r['size_category']] + np.random.normal(0, 0.08),
        axis=1
    ).clip(0.3, 0.98)
    
    data['reported_expenditure'] = data['award_amount'] * data['true_exp_rate']
    data['UDO_balance'] = data['award_amount'] - data['reported_expenditure']
    
    return data

def run_analysis(data, sample_target, resp_probs):
    # 1. Stratified Sampling
    sampled_list = []
    for name, group in data.groupby(['program_type', 'size_category']):
        n_sample = min(len(group), sample_target)
        sampled_list.append(group.sample(n=n_sample)) # Random state removed for variety on re-run
    sampled = pd.concat(sampled_list, ignore_index=True)
    
    # 2. Response Simulation
    sampled['response_prob'] = sampled['size_category'].map(resp_probs)
    sampled['response_received'] = np.random.binomial(1, sampled['response_prob'])
    
    sampled_resp = sampled[sampled['response_received'] == 1].copy()
    sampled_resp['weight'] = 1 / sampled_resp['response_prob']
    
    # 3. WLS Model
    X = pd.get_dummies(sampled_resp[['program_type', 'size_category']], drop_first=True).astype(float)
    X = sm.add_constant(X)
    y = (sampled_resp['reported_expenditure'] / sampled_resp['award_amount']).astype(float)
    
    model = sm.WLS(y, X, weights=sampled_resp['weight'].astype(float)).fit()
    
    # 4. Prediction
    full_X = pd.get_dummies(data[['program_type', 'size_category']], drop_first=True).astype(float)
    full_X = sm.add_constant(full_X)
    
    # Align cols
    for col in X.columns:
        if col not in full_X.columns:
            full_X[col] = 0.0
    full_X = full_X[X.columns]
    
    data['predicted_exp_rate'] = model.predict(full_X)
    data['predicted_accrual_rate'] = (1 - data['predicted_exp_rate']).clip(0.02, 0.70)
    
    # 5. CI
    pred_var = model.mse_resid
    n_sample = len(sampled_resp)
    se = np.sqrt(pred_var / n_sample)
    
    data['accrual_lower'] = (data['predicted_accrual_rate'] - 1.96 * se).clip(0)
    data['accrual_upper'] = (data['predicted_accrual_rate'] + 1.96 * se).clip(0, 1)
    
    # 6. Liability
    data['est_liability'] = data['UDO_balance'] * data['predicted_accrual_rate']
    data['liability_lower'] = data['UDO_balance'] * data['accrual_lower']
    data['liability_upper'] = data['UDO_balance'] * data['accrual_upper']
    
    return data, model, sampled_resp, se

# ==============================================================================
# MAIN APP EXECUTION
# ==============================================================================

# Initialize or generate data
if 'data' not in st.session_state or run_sim:
    st.session_state['data'] = generate_data(n_grants)
    
resp_map = {'Small': resp_small, 'Medium': resp_medium, 'Large': resp_large}

# Run Analysis
data_result, model, sample_df, se = run_analysis(st.session_state['data'], sample_size_stratum, resp_map)

# --- DASHBOARD LAYOUT ---

# Top Metrics
total_accrual = data_result['est_liability'].sum()
ci_lower = data_result['liability_lower'].sum()
ci_upper = data_result['liability_upper'].sum()
response_rate = len(sample_df) / (len(sample_df) / sample_df['response_received'].mean()) # approx

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Estimated Accrual", f"${total_accrual:,.0f}")
c2.metric("95% CI Lower", f"${ci_lower:,.0f}")
c3.metric("95% CI Upper", f"${ci_upper:,.0f}")
c4.metric("Model R-Squared", f"{model.rsquared:.3f}")

# Tabs
tab1, tab2, tab3 = st.tabs(["📊 Diagnostic Visualizations", "📋 Model Details & Audit Data", "📑 Methodology Explanation"])

with tab1:
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Expenditure Rate: Actual vs Predicted")
        fig1, ax1 = plt.subplots()
        sns.scatterplot(data=data_result, x='true_exp_rate', y='predicted_exp_rate', hue='program_type', alpha=0.5, ax=ax1)
        ax1.plot([0,1], [0,1], 'r--', label='Perfect Fit')
        ax1.set_xlabel("Actual Expenditure Rate")
        ax1.set_ylabel("Predicted Expenditure Rate")
        st.pyplot(fig1)
        
    with col2:
        st.subheader("Accrual Liability by Program")
        prog_sum = data_result.groupby('program_type')['est_liability'].sum().reset_index()
        fig2, ax2 = plt.subplots()
        sns.barplot(data=prog_sum, x='program_type', y='est_liability', palette='viridis', ax=ax2)
        ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x/1e6:.1f}M'))
        st.pyplot(fig2)
        
    st.subheader("Residual Analysis (Bias Check)")
    residuals = data_result['true_exp_rate'] - data_result['predicted_exp_rate']
    fig3, ax3 = plt.subplots(figsize=(10, 3))
    sns.histplot(residuals, kde=True, ax=ax3)
    ax3.axvline(0, color='red', linestyle='--')
    ax3.set_title(f"Mean Residual: {residuals.mean():.6f}")
    st.pyplot(fig3)

with tab2:
    st.subheader("Statistical Model Summary (WLS)")
    st.text(model.summary().as_text())
    
    st.subheader("Sampled Data Preview")
    st.dataframe(sample_df.head())
    
    st.subheader("Full Population Estimates Download")
    csv = data_result.to_csv(index=False).encode('utf-8')
    st.download_button("📥 Download Accrual Results (CSV)", csv, "accrual_results.csv", "text/csv")

with tab3:
    st.markdown("""
    ### Statistical Validation Methodology
    
    1.  **Stratified Sampling**:
        We divide the population into strata based on **Program Type** and **Grantee Size**. This ensures that smaller groups or groups with high variance (like Large grantees) are sufficiently represented.
        
    2.  **Inverse Probability Weighting (IPW)**:
        Survey response rates vary by grantee size. To prevent bias (e.g., if only large compliant grantees respond), we weight the respondents.
        *   Weight = 1 / (Probability of Response)
        
    3.  **Weighted Least Squares (WLS)**:
        We fit a regression model: `Expenditure Rate ~ Program Characteristics`.
        Since the variance of expenditure rates might differ by group (heteroscedasticity), WLS is more efficient than OLS.
        
    4.  **Accrual Calculation**:
        *   `Estimated Expenditure = Award Amount * Predicted Rate`
        *   `Accrual Liability = UDO Balance * (1 - Predicted Exp Rate)`
        *   The **95% Confidence Interval** is calculated using the Standard Error of the prediction.
    """)

st.success("Analysis Complete. Ready for Audit Review.")
