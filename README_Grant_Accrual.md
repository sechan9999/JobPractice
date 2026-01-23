# Grant Accrual Statistical Validation System

## 📌 Project Overview
This project implements a statistical validation framework for estimating **Grant Accrual Liability** (Reported vs. Unliquidated Obligations). It utilizes a rigorous methodology combining **Stratified Random Sampling**, **Inverse Probability Weighting (IPW)** for non-response bias, and **Weighted Least Squares (WLS) Regression** to estimate accrual rates within a 95% Confidence Interval.

The system is designed to provide audit-ready evidence for financial reporting.

## 🛠 Methodology "survey design → modeling → calculation → justification"

1.  **Stratified Random Sampling**:
    *   Population is stratified by **Program Type** (NCCC, VISTA, State, Other) and **Grantee Size** (Small, Medium, Large) to ensure representative coverage.
    *   Ensures high-variance groups (e.g., Large grantees) are adequately sampled.

2.  **Non-Response Bias Adjustment (IPW)**:
    *   Simulates survey response behavior where larger grantees are more likely to respond.
    *   Applies **Inverse Probability Weighting (IPW)** to upweight under-represented responses, ensuring the sample reflects the true population.

3.  **Statistical Modeling (WLS)**:
    *   Uses **Weighted Least Squares Regression** to predict Expenditure Rate based on program characteristics.
    *   Model: `Expenditure_Rate ~ Program_Type + Grantee_Size`

4.  **Accrual Estimation & Audit Validation**:
    *   **Point Estimate**: Calculates total liability based on predicted rates applied to UDO balances.
    *   **95% Confidence Interval**: Provides the upper/lower bounds of liability for audit assurance.
    *   **Back-testing**: Splits data into Train/Test sets to validate model accuracy (Target: >90%).

## 📂 File Structure
*   `grant_accrual_app.py`: **Interactive Web Dashboard** (Streamlit) for running simulations and visualizing results.
*   `grant_accrual_improved.py`: Core Python logic for generating synthetic data and running statistical validation.
*   `grant_accrual_visualization.py`: Generates static charts (Scatter plots, Residual analysis) for reporting.
*   `grant_accrual_results.csv`: Detailed usage data and predictions for each grant.
*   `grant_accrual_summary.csv`: High-level audit summary metrics.

## 🚀 How to Run the Dashboard
This project uses **Streamlit** for the local server interface.

1.  **Install Dependencies**:
    ```bash
    pip install streamlit pandas numpy statsmodels scipy scikit-learn matplotlib seaborn
    ```

2.  **Run the App**:
    ```bash
    streamlit run grant_accrual_app.py
    ```

3.  **Features**:
    *   Adjust simulation parameters (Sample Size, Response Rate).
    *   View real-time regression analysis and r-squared values.
    *   Interactive charts for Actual vs. Predicted values.
    *   Downloadable Audit Justification Report.

## 📊 Sample Visualizations
The dashboard provides:
*   **Regression Diagnostics**: Residual histograms to check for bias.
*   **Liability Breakdown**: Total estimated accrual by program type.
*   **Confidence Intervals**: Visual representation of uncertainty ranges.

---
*Created for Job Practice & Interview Preparation*
