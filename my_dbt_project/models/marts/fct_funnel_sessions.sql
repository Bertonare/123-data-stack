SELECT
    CAST(session_id AS VARCHAR) AS session_id,
    CAST(customer_id AS VARCHAR) AS customer_id,
    CAST(order_id AS VARCHAR) AS order_id,
    CAST(marketing_channel AS VARCHAR) AS marketing_channel,
    CAST(device_type AS VARCHAR) AS device_type,
    CAST(session_start_at AS TIMESTAMPTZ) AS session_start_at,
    CAST(session_end_at AS TIMESTAMPTZ) AS session_end_at,
    CAST(total_events AS BIGINT) AS total_events,
    CAST(has_page_view AS INTEGER) AS has_page_view,
    CAST(has_product_view AS INTEGER) AS has_product_view,
    CAST(has_add_to_cart AS INTEGER) AS has_add_to_cart,
    CAST(has_checkout_started AS INTEGER) AS has_checkout_started,
    CAST(has_order_completed AS INTEGER) AS has_order_completed
FROM {{ ref('int_session_funnels') }}
