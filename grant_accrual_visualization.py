# Grant Accrual Validation - Visualizations
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Set style
plt.style.use('ggplot')
sns.set_theme(style="whitegrid")

# Load data - attempting to find the results file from the previous step
current_dir = os.path.dirname(os.path.abspath(__file__))
results_path = os.path.join(current_dir, 'grant_accrual_results.csv')

print(f"Loading results from: {results_path}")

try:
    df = pd.read_csv(results_path)
except FileNotFoundError:
    print("Error: Results file not found. Please run the improved validation script first.")
    exit(1)

# Create a figure with subplots
fig = plt.figure(figsize=(15, 12))
fig.suptitle('Grant Accrual Statistical Validation Dashboard', fontsize=20, y=0.95)

# 1. Actual (Simulated) vs Predicted Accrual Rates (Scatter Plot)
# Note: We can only compare "True" rates for the whole population since we simulated it
ax1 = fig.add_subplot(2, 2, 1)
sns.scatterplot(data=df, x='true_exp_rate', y=1-df['predicted_accrual_rate'], 
                hue='program_type', alpha=0.6, ax=ax1)
# Perfect prediction line
min_val = min(df['true_exp_rate'].min(), (1-df['predicted_accrual_rate']).min())
max_val = max(df['true_exp_rate'].max(), (1-df['predicted_accrual_rate']).max())
ax1.plot([min_val, max_val], [min_val, max_val], 'r--', label='Perfect Fit')
ax1.set_title('Expenditure Rate: Actual vs Predicted', fontsize=14)
ax1.set_xlabel('Actual Expenditure Rate (Simulated)')
ax1.set_ylabel('Predicted Expenditure Rate')
ax1.legend(title='Program Type')

# 2. Residual Distribution (Histogram)
# Residual = Actual Exp Rate - Predicted Exp Rate
residuals = df['true_exp_rate'] - (1 - df['predicted_accrual_rate'])
ax2 = fig.add_subplot(2, 2, 2)
sns.histplot(residuals, kde=True, bins=30, ax=ax2, color='steelblue')
ax2.axvline(0, color='red', linestyle='--')
ax2.set_title('Residual Distribution (Bias Check)', fontsize=14)
ax2.set_xlabel('Residual (Actual - Predicted)')
ax2.text(0.05, 0.9, f"Mean Residual: {residuals.mean():.4f}", transform=ax2.transAxes)

# 3. Accrual Liability by Program Type (Bar Chart with CI)
ax3 = fig.add_subplot(2, 2, 3)
program_stats = df.groupby('program_type')['estimated_accrual_liability'].sum().reset_index()
sns.barplot(data=program_stats, x='program_type', y='estimated_accrual_liability', 
            palette='viridis', ax=ax3)
ax3.set_title('Total Accrual Liability by Program', fontsize=14)
ax3.set_ylabel('Estimated Liability ($)')
ax3.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x/1e6:.1f}M'))

# 4. 95% Confidence Intervals for a Random Sample of Grants
ax4 = fig.add_subplot(2, 2, 4)
sample_subset = df.sample(20, random_state=42).sort_values('predicted_accrual_rate')
y_pos = np.arange(len(sample_subset))

ax4.errorbar(sample_subset['predicted_accrual_rate'], y_pos, 
             xerr=[sample_subset['predicted_accrual_rate'] - sample_subset['accrual_lower'], 
                   sample_subset['accrual_upper'] - sample_subset['predicted_accrual_rate']],
             fmt='o', color='darkblue', ecolor='gray', capsize=3)
ax4.set_yticks(y_pos)
ax4.set_yticklabels(sample_subset['grantee_id'])
ax4.set_title('95% CI for Random Sample of 20 Grants', fontsize=14)
ax4.set_xlabel('Predicted Accrual Rate')
ax4.set_ylabel('Grantee ID')

plt.tight_layout(rect=[0, 0.03, 1, 0.95])

# Save the plot
output_img = os.path.join(current_dir, 'accrual_validation_dashboard.png')
plt.savefig(output_img, dpi=300, bbox_inches='tight')
print(f"Visualization saved to: {output_img}")
