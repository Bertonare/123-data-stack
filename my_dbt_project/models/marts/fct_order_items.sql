{{
    config(
        materialized='incremental',
        unique_key='line_item_id',
        incremental_strategy='merge',
        on_schema_change='fail'
    )
}}

WITH order_items AS (
    SELECT * FROM {{ ref('stg_shopify__order_items') }}
),

orders AS (
    SELECT
        order_id,
        customer_id,
        order_status,
        marketing_channel,
        order_date,
        updated_at,
        subtotal_amount,
        discount_amount
    FROM {{ ref('stg_shopify__orders') }}
    {% if is_incremental() %}
    WHERE updated_at >= (SELECT COALESCE(MAX(updated_at), CAST('1900-01-01' AS TIMESTAMPTZ)) FROM {{ this }})
    {% endif %}
),

products AS (
    SELECT
        product_id,
        cost AS current_unit_cost
    FROM {{ ref('stg_shopify__products') }}
)

SELECT
    CAST(oi.line_item_id AS VARCHAR) AS line_item_id,
    CAST(oi.order_id AS VARCHAR) AS order_id,
    CAST(o.customer_id AS VARCHAR) AS customer_id,
    CAST(oi.product_id AS VARCHAR) AS product_id,
    CAST(oi.product_name AS VARCHAR) AS product_name,
    CAST(oi.category AS VARCHAR) AS category,
    CAST(o.order_status AS VARCHAR) AS order_status,
    CAST(o.marketing_channel AS VARCHAR) AS marketing_channel,
    CAST(o.order_date AS TIMESTAMPTZ) AS order_date,
    CAST(o.updated_at AS TIMESTAMPTZ) AS updated_at,
    CAST(oi.quantity AS INTEGER) AS quantity,
    CAST(oi.unit_price AS DOUBLE) AS unit_price_usd,
    CAST(p.current_unit_cost AS DOUBLE) AS unit_cost_usd,
    CAST(oi.line_gross_amount AS DOUBLE) AS gross_revenue_usd,
    CAST(
        CASE
            WHEN o.order_status IN ('cancelled', 'refunded') THEN 0.0
            WHEN o.subtotal_amount > 0 THEN oi.line_gross_amount * (1.0 - (o.discount_amount / o.subtotal_amount))
            ELSE oi.line_gross_amount
        END AS DOUBLE
    ) AS net_revenue_usd
FROM order_items AS oi
INNER JOIN orders AS o
    ON oi.order_id = o.order_id
INNER JOIN products AS p
    ON oi.product_id = p.product_id
