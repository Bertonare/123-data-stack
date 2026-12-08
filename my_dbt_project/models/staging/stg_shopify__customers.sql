WITH source_customers AS (
    SELECT * FROM {{ source('shopify', 'customers') }}
),

deduplicated AS (
    SELECT
        CAST(customer_id AS VARCHAR) AS customer_id,
        CAST(first_name AS VARCHAR) AS first_name,
        CAST(last_name AS VARCHAR) AS last_name,
        LOWER(TRIM(CAST(email AS VARCHAR))) AS email,
        CAST(country AS VARCHAR) AS country,
        CAST(age AS INTEGER) AS age,
        CAST(gender AS VARCHAR) AS gender,
        CAST(is_loyalty_member AS BOOLEAN) AS is_loyalty_member,
        CAST(loyalty_tier AS VARCHAR) AS loyalty_tier,
        CAST(created_at AS TIMESTAMPTZ) AS created_at,
        CAST(updated_at AS TIMESTAMPTZ) AS updated_at,
        ROW_NUMBER() OVER (
            PARTITION BY customer_id
            ORDER BY updated_at DESC, _dlt_load_id DESC
        ) AS rn
    FROM source_customers
)

SELECT
    customer_id,
    first_name,
    last_name,
    email,
    country,
    age,
    gender,
    is_loyalty_member,
    loyalty_tier,
    created_at,
    updated_at
FROM deduplicated
WHERE rn = 1
