WITH customers AS (
    SELECT * FROM {{ ref('stg_shopify__customers') }}
),

orders AS (
    SELECT
        customer_id,
        COUNT(DISTINCT CASE WHEN order_status NOT IN ('cancelled') THEN order_id END) AS total_orders,
        SUM(net_revenue_usd) AS lifetime_value_usd,
        SUM(net_profit_usd) AS lifetime_profit_usd,
        MAX(order_date) AS last_order_at
    FROM {{ ref('fct_orders') }}
    GROUP BY 1
)

SELECT
    CAST(c.customer_id AS VARCHAR) AS customer_id,
    CAST(c.first_name AS VARCHAR) AS first_name,
    CAST(c.last_name AS VARCHAR) AS last_name,
    CAST(c.email AS VARCHAR) AS email,
    CAST(c.country AS VARCHAR) AS country,
    CAST(c.age AS INTEGER) AS age,
    CAST(c.gender AS VARCHAR) AS gender,
    CAST(c.is_loyalty_member AS BOOLEAN) AS is_loyalty_member,
    CAST(c.loyalty_tier AS VARCHAR) AS loyalty_tier,
    CAST(c.created_at AS TIMESTAMPTZ) AS created_at,
    CAST(COALESCE(o.total_orders, 0) AS BIGINT) AS total_orders,
    CAST(COALESCE(o.lifetime_value_usd, 0.0) AS DOUBLE) AS lifetime_value_usd,
    CAST(COALESCE(o.lifetime_profit_usd, 0.0) AS DOUBLE) AS lifetime_profit_usd,
    CAST(o.last_order_at AS TIMESTAMPTZ) AS last_order_at,
    CAST(
        CASE
            WHEN COALESCE(o.lifetime_value_usd, 0.0) >= 1500 THEN 'VIP'
            WHEN COALESCE(o.total_orders, 0) >= 2 THEN 'Repeat'
            WHEN COALESCE(o.total_orders, 0) = 1 THEN 'One-Time'
            ELSE 'Prospect'
        END AS VARCHAR
    ) AS customer_segment
FROM customers AS c
LEFT JOIN orders AS o
    ON c.customer_id = o.customer_id
