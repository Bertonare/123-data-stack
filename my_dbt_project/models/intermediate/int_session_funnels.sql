WITH events AS (
    SELECT * FROM {{ ref('stg_clickstream__events') }}
)

SELECT
    session_id,
    MAX(customer_id) AS customer_id,
    MAX(order_id) AS order_id,
    MAX(marketing_channel) AS marketing_channel,
    MAX(device_type) AS device_type,
    MIN(event_timestamp) AS session_start_at,
    MAX(event_timestamp) AS session_end_at,
    COUNT(*) AS total_events,
    MAX(CASE WHEN event_name = 'page_view' THEN 1 ELSE 0 END) AS has_page_view,
    MAX(CASE WHEN event_name = 'product_view' THEN 1 ELSE 0 END) AS has_product_view,
    MAX(CASE WHEN event_name = 'add_to_cart' THEN 1 ELSE 0 END) AS has_add_to_cart,
    MAX(CASE WHEN event_name = 'checkout_started' THEN 1 ELSE 0 END) AS has_checkout_started,
    MAX(CASE WHEN event_name = 'order_completed' THEN 1 ELSE 0 END) AS has_order_completed
FROM events
GROUP BY 1
