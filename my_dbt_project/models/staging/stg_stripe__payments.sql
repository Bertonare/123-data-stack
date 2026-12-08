WITH source_payments AS (
    SELECT * FROM {{ source('stripe', 'payments') }}
),

deduplicated AS (
    SELECT
        CAST(payment_id AS VARCHAR) AS payment_id,
        CAST(order_id AS VARCHAR) AS order_id,
        CAST(payment_method AS VARCHAR) AS payment_method,
        CAST(gross_amount_cents AS BIGINT) / 100.0 AS gross_amount_usd,
        CAST(fee_cents AS BIGINT) / 100.0 AS stripe_fee_usd,
        CAST(refunded_amount_cents AS BIGINT) / 100.0 AS refunded_amount_usd,
        UPPER(CAST(currency AS VARCHAR)) AS currency,
        CAST(status AS VARCHAR) AS payment_status,
        CAST(created_at AS TIMESTAMPTZ) AS created_at,
        CAST(updated_at AS TIMESTAMPTZ) AS updated_at,
        ROW_NUMBER() OVER (
            PARTITION BY payment_id
            ORDER BY updated_at DESC, _dlt_load_id DESC
        ) AS rn
    FROM source_payments
)

SELECT
    payment_id,
    order_id,
    payment_method,
    gross_amount_usd,
    stripe_fee_usd,
    refunded_amount_usd,
    currency,
    payment_status,
    created_at,
    updated_at
FROM deduplicated
WHERE rn = 1
