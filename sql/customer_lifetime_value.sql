-- Customer Lifetime Value (LTV)
SELECT 
    c.customer_id,
    c.country,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(o.total_amount) AS total_spent,
    AVG(o.total_amount) AS avg_order_value,
    EXTRACT(DAY FROM AGE(MAX(o.order_date), MIN(o.order_date))) AS customer_lifetime_days,
    SUM(o.total_amount) / NULLIF(EXTRACT(DAY FROM AGE(MAX(o.order_date), MIN(o.order_date))), 0) * 365 AS annualized_ltv
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
GROUP BY c.customer_id, c.country;