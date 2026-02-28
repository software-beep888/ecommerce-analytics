# E‑Commerce Analytics Portfolio

An end‑to‑end analytics project on a realistic e‑commerce dataset. It demonstrates the full workflow of a Senior Data Analyst: data exploration, SQL querying, predictive modeling, forecasting, dashboarding, and business communication.

**Note:** This project uses synthetic data designed to simulate realistic e‑commerce behavior. While patterns resemble real‑world trends, results are illustrative and meant to demonstrate analytical workflow rather than actual business performance.

## 🎯 Skills Demonstrated

- **Python:** pandas, matplotlib, seaborn, scikit‑learn, Prophet, Streamlit
- **SQL:** window functions, CTEs, cohort analysis, LTV calculations
- **Machine Learning:** logistic regression, random forest, K‑Means clustering, time series forecasting
- **Data Visualization:** interactive dashboards (Plotly, Streamlit)
- **Business Communication:** executive reports, actionable recommendations

## 📊 Project Components

| Component | Description |
|-----------|-------------|
| `notebooks/01_eda.ipynb` | Exploratory analysis: data quality, distributions, trends, churn overview |
| `notebooks/02_customer_segmentation.ipynb` | RFM analysis + K‑Means clustering to identify customer segments |
| `notebooks/03_churn_analysis.ipynb` | Logistic regression and random forest to predict churn and identify drivers |
| `notebooks/04_sales_forecast.ipynb` | Time series forecasting with Prophet (30‑day horizon) |
| `dashboard/app.py` | Interactive Streamlit dashboard with key metrics and filters |
| `sql/` | Analytical queries: cohorts, LTV, revenue by category |
| `reports/churn_analysis_report.md` | Executive summary of churn findings and recommendations |

## 🚀 Quick Start

1. Clone this repository.
2. Install dependencies: `pip install -r requirements.txt`
3. Generate synthetic data: `python data/generate_data.py`
4. Launch Jupyter: `jupyter notebook notebooks/`
5. Run the dashboard: `streamlit run dashboard/app.py`

## 📈 Key Insights

- Customers with high RFM scores generate 62% of revenue.
- Top churn predictors: short tenure (<30 days), low order frequency (<3 orders), and certain countries (Germany).
- Sales forecast predicts 8% growth next quarter, with strong holiday seasonality.

## 📄 License

MIT