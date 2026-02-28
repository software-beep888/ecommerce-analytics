# Customer Churn Analysis – Executive Summary

**Date:** March 2025  
**Analyst:** Your Name  

## Business Context
Customer churn directly impacts revenue. This analysis identifies key drivers of churn and provides actionable recommendations to reduce it.

## Key Findings
- Overall churn rate: **26%**
- Customers with tenure < 30 days churn at **60%**; after 6 months, churn drops to **15%**.
- Customers with fewer than 3 orders are **5x more likely** to churn.
- Top churn predictors (from logistic regression):
  1. Tenure (negative correlation)
  2. Order frequency (negative correlation)
  3. Country: Germany has 40% higher churn than UK

## Recommendations
1. **Onboarding campaign:** Send a discount code within the first week to encourage a second purchase.
2. **Targeted retention for Germany:** Investigate local logistics or offer free shipping.
3. **Re‑engage low‑frequency customers:** Email personalized product recommendations.

## Model Performance
- Logistic Regression: ROC AUC = 0.85, Precision = 0.72, Recall = 0.68
- Random Forest: ROC AUC = 0.89 (used for feature importance)

## Model Limitations
- The model assumes that customers without a churn date are still active, which may mislabel some.
- It does not include external factors (competitor activity, macroeconomic changes).
- Performance may degrade over time; retraining is recommended quarterly.

## Next Steps
- Implement A/B test for the onboarding offer.
- Build a real‑time churn score dashboard.
- Incorporate customer service interaction data if available.

## Appendix
- Confusion matrix and feature importance chart (see notebook).