WITH orders AS (
    SELECT * FROM {{ ref('stg_shopify__orders') }}
),

order_items AS (
    SELECT * FROM {{ ref('stg_shopify__order_items') }}
),

product_versions AS (
    SELECT
        product_id,
        cost,
        dbt_valid_from,
        dbt_valid_to,
        CASE
            WHEN ROW_NUMBER() OVER (PARTITION BY product_id ORDER BY dbt_valid_from ASC) = 1
                THEN CAST('1900-01-01' AS TIMESTAMPTZ)
            ELSE CAST(dbt_valid_from AS TIMESTAMPTZ)
        END AS effective_from,
        COALESCE(CAST(dbt_valid_to AS TIMESTAMPTZ), CAST('9999-12-31' AS TIMESTAMPTZ)) AS effective_to
    FROM {{ ref('snp_products') }}
),

payments AS (
    SELECT
        order_id,
        MAX(payment_method) AS payment_method,
        SUM(gross_amount_usd) AS payment_gross_usd,
        SUM(stripe_fee_usd) AS stripe_fee_usd,
        SUM(refunded_amount_usd) AS refunded_amount_usd
    FROM {{ ref('stg_stripe__payments') }}
    GROUP BY 1
),

-- AS-OF join line items to historical SCD2 product cost valid at order_date
item_costs AS (
    SELECT
        oi.order_id,
        SUM(oi.quantity) AS total_units,
        SUM(oi.quantity * COALESCE(pv.cost, 0.0)) AS total_cogs_usd
    FROM order_items AS oi
    INNER JOIN orders AS o
        ON oi.order_id = o.order_id
    LEFT JOIN product_versions AS pv
        ON
            oi.product_id = pv.product_id
            AND o.order_date >= pv.effective_from
            AND o.order_date < pv.effective_to
    GROUP BY 1
)

SELECT
    o.order_id,
    o.customer_id,
    o.order_status,
    o.discount_code,
    o.marketing_channel,
    o.order_date,
    o.updated_at,
    COALESCE(p.payment_method, 'unknown') AS payment_method,
    CAST(COALESCE(ic.total_units, 0) AS INTEGER) AS total_units,
    CAST(o.subtotal_amount AS DOUBLE) AS gross_revenue_usd,
    CAST(o.discount_amount AS DOUBLE) AS discount_amount_usd,
    CAST(COALESCE(p.refunded_amount_usd, 0.0) AS DOUBLE) AS refunded_amount_usd,
    CAST(COALESCE(p.stripe_fee_usd, 0.0) AS DOUBLE) AS stripe_fee_usd,
    CAST(
        CASE
            WHEN o.order_status = 'cancelled' THEN 0.0
            ELSE COALESCE(ic.total_cogs_usd, 0.0)
        END AS DOUBLE
    ) AS cogs_usd,
    CAST(
        CASE
            WHEN o.order_status = 'cancelled' THEN 0.0
            ELSE GREATEST(0.0, o.total_amount - COALESCE(p.refunded_amount_usd, 0.0))
        END AS DOUBLE
    ) AS net_revenue_usd,
    CAST(
        CASE
            WHEN o.order_status = 'cancelled' THEN 0.0
            WHEN o.order_status = 'refunded' THEN -COALESCE(p.stripe_fee_usd, 0.0)
            ELSE (
                GREATEST(0.0, o.total_amount - COALESCE(p.refunded_amount_usd, 0.0))
                - COALESCE(ic.total_cogs_usd, 0.0)
                - COALESCE(p.stripe_fee_usd, 0.0)
            )
        END AS DOUBLE
    ) AS net_profit_usd
FROM orders AS o
LEFT JOIN item_costs AS ic
    ON o.order_id = ic.order_id
LEFT JOIN payments AS p
    ON o.order_id = p.order_id
