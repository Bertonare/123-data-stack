WITH line_items AS (
    SELECT * FROM {{ source('shopify', 'orders__line_items') }}
),

orders AS (
    SELECT
        order_id,
        _dlt_id
    FROM {{ ref('stg_shopify__orders') }}
)

SELECT
    CAST(li.line_item_id AS VARCHAR) AS line_item_id,
    o.order_id,
    CAST(li.product_id AS VARCHAR) AS product_id,
    CAST(li.product_name AS VARCHAR) AS product_name,
    CAST(li.category AS VARCHAR) AS category,
    CAST(li.unit_price AS DOUBLE) AS unit_price,
    CAST(li.quantity AS INTEGER) AS quantity,
    CAST(li.unit_price * li.quantity AS DOUBLE) AS line_gross_amount
FROM line_items AS li
INNER JOIN orders AS o
    ON li._dlt_parent_id = o._dlt_id
