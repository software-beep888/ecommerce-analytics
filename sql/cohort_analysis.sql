-- Cohort analysis: customer retention by signup month
WITH cohorts AS (
    SELECT 
        customer_id,
        DATE_TRUNC('month', signup_date) AS cohort_month
    FROM customers
),
cohort_data AS (
    SELECT 
        c.customer_id,
        c.cohort_month,
        EXTRACT(MONTH FROM AGE(o.order_date, c.cohort_month)) AS cohort_age_months
    FROM cohorts c
    JOIN orders o ON c.customer_id = o.customer_id
    WHERE o.order_date >= c.cohort_month
)
SELECT 
    cohort_month,
    cohort_age_months,
    COUNT(DISTINCT customer_id) AS customers
FROM cohort_data
GROUP BY 1, 2
ORDER BY 1, 2;