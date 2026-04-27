WITH order_items AS (
    SELECT * FROM {{ ref('stg_order_items') }}
),
orders AS (
    SELECT * FROM {{ ref('stg_orders') }}
),
products AS (
    SELECT * FROM {{ ref('stg_products') }}
)

SELECT
    o.order_id,
    o.user_id,
    o.order_status,
    o.order_date,
    oi.product_id,
    oi.quantity,
    oi.unit_price,
    p.cost AS unit_cost,
    (oi.quantity * oi.unit_price) AS revenue,
    (oi.quantity * (oi.unit_price - p.cost)) AS profit
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
JOIN products p ON oi.product_id = p.product_id
WHERE o.order_status = 'completed'
