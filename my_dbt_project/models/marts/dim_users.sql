WITH users AS (
    SELECT * FROM {{ ref('stg_users') }}
),
fct_sales AS (
    SELECT * FROM {{ ref('fct_sales') }}
)

SELECT
    u.user_id,
    u.first_name,
    u.last_name,
    u.email,
    u.country,
    u.user_created_at,
    COUNT(DISTINCT s.order_id) AS total_orders,
    SUM(s.revenue) AS lifetime_value
FROM users u
LEFT JOIN fct_sales s ON u.user_id = s.user_id
GROUP BY 1, 2, 3, 4, 5, 6
