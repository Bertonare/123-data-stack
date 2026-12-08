WITH source_products AS (
    SELECT * FROM {{ source('shopify', 'products') }}
),

deduplicated AS (
    SELECT
        CAST(product_id AS VARCHAR) AS product_id,
        CAST(sku AS VARCHAR) AS sku,
        CAST(product_name AS VARCHAR) AS product_name,
        CAST(category AS VARCHAR) AS category,
        CAST(price AS DOUBLE) AS price,
        CAST(cost AS DOUBLE) AS cost,
        CAST(updated_at AS TIMESTAMPTZ) AS updated_at,
        ROW_NUMBER() OVER (
            PARTITION BY product_id
            ORDER BY updated_at DESC, _dlt_load_id DESC
        ) AS rn
    FROM source_products
)

SELECT
    product_id,
    sku,
    product_name,
    category,
    price,
    cost,
    updated_at
FROM deduplicated
WHERE rn = 1
