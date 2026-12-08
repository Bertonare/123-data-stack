WITH products AS (
    SELECT * FROM {{ ref('stg_shopify__products') }}
),

item_stats AS (
    SELECT
        product_id,
        SUM(CASE WHEN order_status NOT IN ('cancelled', 'refunded') THEN quantity ELSE 0 END) AS total_units_sold,
        SUM(net_revenue_usd) AS total_net_revenue_usd
    FROM {{ ref('fct_order_items') }}
    GROUP BY 1
)

SELECT
    CAST(p.product_id AS VARCHAR) AS product_id,
    CAST(p.sku AS VARCHAR) AS sku,
    CAST(p.product_name AS VARCHAR) AS product_name,
    CAST(p.category AS VARCHAR) AS category,
    CAST(p.price AS DOUBLE) AS current_price_usd,
    CAST(p.cost AS DOUBLE) AS current_cost_usd,
    CAST(
        CASE
            WHEN p.price > 0 THEN ROUND(((p.price - p.cost) / p.price) * 100.0, 2)
            ELSE 0.0
        END AS DOUBLE
    ) AS gross_margin_pct,
    CAST(COALESCE(i.total_units_sold, 0) AS BIGINT) AS total_units_sold,
    CAST(COALESCE(i.total_net_revenue_usd, 0.0) AS DOUBLE) AS total_net_revenue_usd
FROM products AS p
LEFT JOIN item_stats AS i
    ON p.product_id = i.product_id
