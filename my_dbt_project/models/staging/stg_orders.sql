SELECT
    order_id,
    user_id,
    status AS order_status,
    CAST(order_date AS TIMESTAMP) AS order_date
FROM orders
