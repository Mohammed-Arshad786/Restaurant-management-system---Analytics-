CREATE DATABASE restaurant_analytics;
USE restaurant_analytics;

SELECT
    (SELECT COUNT(*) FROM customers) AS customers,
    (SELECT COUNT(*) FROM orders) AS orders,
    (SELECT COUNT(*) FROM order_items) AS order_items,
    (SELECT COUNT(*) FROM payments) AS payments,
    (SELECT COUNT(*) FROM deliveries) AS deliveries,
    (SELECT COUNT(*) FROM menu) AS menu,
    (SELECT COUNT(*) FROM inventory) AS inventory,
    (SELECT COUNT(*) FROM promotions) AS promotions;
    
    SELECT
    o.order_id,
    o.order_date,
    o.order_status,
    o.total_amount,
    c.customer_segment,
    c.city
FROM orders AS o
JOIN customers AS c
    ON o.customer_id = c.customer_id
    WHERE o.order_status = 'Delivered'
LIMIT 10;

SELECT
    o.order_id,
    m.item_name,
    oi.quantity,
    oi.line_total
FROM orders AS o
JOIN order_items AS oi
    ON o.order_id = oi.order_id
JOIN menu AS m
    ON oi.menu_item_id = m.menu_item_id
WHERE o.order_status = 'Delivered'
LIMIT 10;

SELECT
    LEFT(CAST(order_date AS CHAR), 7) AS sales_month,
    order_channel,
    COUNT(CASE WHEN order_status = 'Delivered' THEN 1 END) AS delivered_orders,
    SUM(CASE WHEN order_status = 'Delivered' THEN total_amount ELSE 0 END) AS revenue,
    SUM(CASE WHEN order_status = 'Cancelled' THEN 1 ELSE 0 END) AS cancelled_orders
FROM orders
GROUP BY sales_month, order_channel
ORDER BY sales_month, order_channel;