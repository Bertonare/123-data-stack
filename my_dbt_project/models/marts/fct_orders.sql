{{
    config(
        materialized='incremental',
        unique_key='order_id',
        incremental_strategy='merge',
        on_schema_change='fail'
    )
}}

SELECT
    CAST(order_id AS VARCHAR) AS order_id,
    CAST(customer_id AS VARCHAR) AS customer_id,
    CAST(order_status AS VARCHAR) AS order_status,
    CAST(discount_code AS VARCHAR) AS discount_code,
    CAST(marketing_channel AS VARCHAR) AS marketing_channel,
    CAST(payment_method AS VARCHAR) AS payment_method,
    CAST(order_date AS TIMESTAMPTZ) AS order_date,
    CAST(updated_at AS TIMESTAMPTZ) AS updated_at,
    CAST(total_units AS INTEGER) AS total_units,
    CAST(gross_revenue_usd AS DOUBLE) AS gross_revenue_usd,
    CAST(discount_amount_usd AS DOUBLE) AS discount_amount_usd,
    CAST(refunded_amount_usd AS DOUBLE) AS refunded_amount_usd,
    CAST(stripe_fee_usd AS DOUBLE) AS stripe_fee_usd,
    CAST(cogs_usd AS DOUBLE) AS cogs_usd,
    CAST(net_revenue_usd AS DOUBLE) AS net_revenue_usd,
    CAST(net_profit_usd AS DOUBLE) AS net_profit_usd
FROM {{ ref('int_order_financials') }}
{% if is_incremental() %}
WHERE updated_at >= (SELECT COALESCE(MAX(updated_at), CAST('1900-01-01' AS TIMESTAMPTZ)) FROM {{ this }})
{% endif %}
