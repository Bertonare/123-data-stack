{% snapshot snp_products %}

{{
    config(
      unique_key='product_id',
      strategy='check',
      check_cols=['price', 'cost'],
      invalidate_hard_deletes=True
    )
}}

SELECT
    product_id,
    sku,
    product_name,
    category,
    price,
    cost,
    updated_at
FROM {{ ref('stg_shopify__products') }}

{% endsnapshot %}
