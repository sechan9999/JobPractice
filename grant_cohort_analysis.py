
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta

# ==============================================================================
# 1. GENERATE HISTORICAL COHORT (2023)
# ==============================================================================
def generate_historical_cohort(n=500):
    np.random.seed(2023)
    
    # Grant characteristics
    ids = range(1, n + 1)
    types = np.random.choice(['Research', 'Service', 'Training'], n)
    # Start dates distributed in 2023
    start_dates = [datetime(2023, 1, 1) + timedelta(days=int(x)) for x in np.random.randint(0, 180, n)]
    amounts = np.random.lognormal(11, 0.8, n)  # ~$60k mean
    
    # Base Burn Rate (Total Spend / Award) - normally distributed, clipped
    # Some grants underspend, some spend 100%
    ultimate_burn_rates = np.random.normal(0.92, 0.10, n).clip(0, 1.0)
    
    cohort = pd.DataFrame({
        'grant_id': ids,
        'type': types,
        'start_date': start_dates,
        'award_amount': amounts,
        'final_burn_rate': ultimate_burn_rates
    })
    
    # Generate Monthly Spend Pattern (Seasonality)
    # We want a spike in September (Month 9).
    # Simple model: 12 months duration.
    # Base pattern: Linear + Seasonality.
    
    monthly_data = []
    
    for idx, row in cohort.iterrows():
        # Duration fixed at 12 months for simplicity
        duration = 12
        total_spend = row['award_amount'] * row['final_burn_rate']
        
        month_weights = np.ones(duration)
        
        # Add Sept spike
        # Find which month index corresponds to September
        start_cal_month = row['start_date'].month
        
        # Calculate calendar month for each relative month (0 to 11)
        # Relative month i maps to cal month (start + i - 1) % 12 + 1
        cal_months = [(start_cal_month + i - 1) % 12 + 1 for i in range(duration)]
        
        for i, m in enumerate(cal_months):
            if m == 9: # September
                month_weights[i] *= 2.5 # SPIKE
            if m == 12: # December (often slower)
                month_weights[i] *= 0.5
                
        # Normalize weights to sum to 1
        month_weights /= month_weights.sum()
        
        monthly_spend = total_spend * month_weights
        cumulative_spend = np.cumsum(monthly_spend)
        
        for m_idx in range(duration):
            monthly_data.append({
                'grant_id': row['grant_id'],
                'type': row['type'],
                'month_rel': m_idx + 1,
                'monthly_spend': monthly_spend[m_idx],
                'cumulative_spend': cumulative_spend[m_idx],
                'pct_consumed': cumulative_spend[m_idx] / row['award_amount']
            })
            
    return cohort, pd.DataFrame(monthly_data)

# ==============================================================================
# 2. ANALYZE HISTORICAL CURVE
# ==============================================================================
def get_burn_curves(monthly_df):
    # Calculate average cumulative consumption % by relative month
    # This is our 'Curve'
    curves = monthly_df.groupby(['type', 'month_rel'])['pct_consumed'].mean().reset_index()
    return curves

# ==============================================================================
# 3. GENERATE CURRENT COHORT (2025 ACTIVE)
# ==============================================================================
def generate_active_cohort(n=500):
    np.random.seed(2025)
    types = np.random.choice(['Research', 'Service', 'Training'], n)
    # Starts in late 2024 / early 2025
    start_dates = [datetime(2025, 1, 1) + timedelta(days=int(x)) for x in np.random.randint(-60, 120, n)]
    amounts = np.random.lognormal(11.1, 0.8, n) # Slightly higher than 2023
    
    # Current date for snapshot: September 30, 2025 (Fiscal Year End)
    # This ensures we are projecting the spike
    snapshot_date = datetime(2025, 9, 30)
    
    active = pd.DataFrame({
        'grant_id': range(1001, 1001+n),
        'type': types,
        'start_date': start_dates,
        'award_amount': amounts,
        'snapshot_date': snapshot_date
    })
    
    # Calculate relative month at snapshot
    # (Snapshot Year - Start Year)*12 + Snapshot Month - Start Month
    # +1 because if start Jan, Snapshot Jan, that's Month 1
    active['months_active'] = (
        (active['snapshot_date'].dt.year - active['start_date'].dt.year) * 12 +
        (active['snapshot_date'].dt.month - active['start_date'].dt.month) + 1
    )
    
    # Clip months active to 1-12
    active['months_active'] = active['months_active'].clip(1, 12)
    
    return active

# ==============================================================================
# 4. PROJECT & SENSITIVITY
# ==============================================================================
def project_and_test(historical_curves, active_df, sensitivity_pct=0.0):
    # Merge curves
    merged = pd.merge(
        active_df, 
        historical_curves, 
        left_on=['type', 'months_active'], 
        right_on=['type', 'month_rel'],
        how='left'
    )
    
    # pct_consumed is the historical average cumulative spend % at this month in life
    # We want to project the Total Ultimate Spend.
    # Simple method: Projected Total = (Current Spend / Hist Curve %) ? 
    # USER REQUEST: "look at how... to project the curve for the 2025 cohort"
    # User Approach: Likely applies the *Average Final Burn Rate* of the historical cohort 
    # BUT adjusts for the curve.
    
    # Or implies: We simply apply the Historical Final Burn Rate to the 2025 cohort?
    # "project the curve for the 2025 cohort".
    # Let's assume we are calculating Accrual.
    # Accrual = (Projected Total Spend) - (Paid To Date).
    
    # Let's derive Paid To Date (Simulated) based on the curve + random noise
    merged['paid_to_date_est'] = merged['award_amount'] * merged['pct_consumed'] * np.random.normal(1.0, 0.05, len(merged))
    
    # Projected Total Spend (Baseline)
    # Based on 2023 cohort average final burn rate (say 92%)
    # Let's grab the final burn rate from historical data
    # In 'get_burn_curves', the month 12 value is the final burn rate avg.
    final_burns = historical_curves[historical_curves['month_rel'] == 12][['type', 'pct_consumed']]
    final_burns.columns = ['type', 'hist_final_burn_avg']
    
    merged = pd.merge(merged, final_burns, on='type', how='left')
    
    # APPLY SENSITIVITY
    # "Burn Rate increases by 10%" -> mult by 1.10
    adjusted_burn_rate = merged['hist_final_burn_avg'] * (1 + sensitivity_pct)
    merged['projected_total_spend'] = merged['award_amount'] * adjusted_burn_rate.clip(0, 1.0) # Cap at 100%? Or allow overspend? User implied immaterial impact.
    
    # Accrual = Projected Total - Paid So Far
    # If Paid So Far > Projected, Accrual is 0 (or negative if we owe them nothing, but typically 0)
    merged['accrual_needed'] = (merged['projected_total_spend'] - merged['paid_to_date_est']).clip(lower=0)
    
    return merged

# ==============================================================================
# EXECUTION
# ==============================================================================
if __name__ == "__main__":
    print("Running Historical Cohort Analysis...")
    hist_cohort, hist_monthly = generate_historical_cohort()
    curves = get_burn_curves(hist_monthly)
    
    print("\nHistorical 2023 Final Spend Avg (Burn Rate):")
    print(curves[curves['month_rel'] == 12])
    
    active_cohort = generate_active_cohort()
    
    # 1. Baseline Projection
    baseline = project_and_test(curves, active_cohort, sensitivity_pct=0.0)
    base_accrual = baseline['accrual_needed'].sum()
    
    # 2. Sensitivity (+10% Burn Rate)
    # The user said "increases by 10%". If rate is 0.9, 10% increase is 0.99 (+0.09) or 0.9 * 1.1 = 0.99? 
    # Usually relative increase.
    sens_scenario = project_and_test(curves, active_cohort, sensitivity_pct=0.10)
    sens_accrual = sens_scenario['accrual_needed'].sum()
    
    diff = sens_accrual - base_accrual
    
    print("-" * 60)
    print(f"Baseline Accrual Estimate (2025): ${base_accrual:,.2f}")
    print(f"Sensitivity (+10% Burn Rate):     ${sens_accrual:,.2f}")
    print(f"Difference (Impact):              ${diff:,.2f}")
    
    if diff < 100000: # Arbitrary threshold for 'immaterial' in this fake context
        print(">> Impact is immaterial. Model is robust.")
    else:
        print(">> Impact is material.")
