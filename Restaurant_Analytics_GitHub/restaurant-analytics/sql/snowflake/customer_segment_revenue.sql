SELECT
    c.customer_segment,
    SUM(o.total_amount) AS total_revenue
FROM RESTAURANT_ANALYTICS.PUBLIC.ORDERS AS o
JOIN RESTAURANT_ANALYTICS.PUBLIC.CUSTOMERS AS c
    ON o.customer_id = c.customer_id
WHERE o.order_status = 'Delivered'
GROUP BY c.customer_segment
ORDER BY total_revenue DESC;