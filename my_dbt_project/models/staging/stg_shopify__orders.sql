WITH source_orders AS (
    SELECT * FROM {{ source('shopify', 'orders') }}
),

deduplicated AS (
    SELECT
        CAST(order_id AS VARCHAR) AS order_id,
        CAST(customer_id AS VARCHAR) AS customer_id,
        CAST(status AS VARCHAR) AS order_status,
        COALESCE(CAST(discount_code AS VARCHAR), 'NONE') AS discount_code,
        CAST(discount_amount AS DOUBLE) AS discount_amount,
        CAST(subtotal_amount AS DOUBLE) AS subtotal_amount,
        CAST(total_amount AS DOUBLE) AS total_amount,
        CAST(marketing_channel AS VARCHAR) AS marketing_channel,
        CAST(created_at AS TIMESTAMPTZ) AS order_date,
        CAST(updated_at AS TIMESTAMPTZ) AS updated_at,
        _dlt_id,
        ROW_NUMBER() OVER (
            PARTITION BY order_id
            ORDER BY updated_at DESC, _dlt_load_id DESC
        ) AS rn
    FROM source_orders
)

SELECT
    order_id,
    customer_id,
    order_status,
    discount_code,
    discount_amount,
    subtotal_amount,
    total_amount,
    marketing_channel,
    order_date,
    updated_at,
    _dlt_id
FROM deduplicated
WHERE rn = 1
