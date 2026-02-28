-- Monthly revenue by product category
SELECT 
    DATE_TRUNC('month', o.order_date) AS month,
    p.category,
    SUM(o.total_amount) AS revenue
FROM orders o
JOIN products p ON o.product_id = p.product_id
GROUP BY 1, 2
ORDER BY 1, 2;