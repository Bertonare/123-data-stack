WITH source_events AS (
    SELECT * FROM {{ source('clickstream', 'events') }}
),

deduplicated AS (
    SELECT
        CAST(event_id AS VARCHAR) AS event_id,
        CAST(session_id AS VARCHAR) AS session_id,
        CAST(customer_id AS VARCHAR) AS customer_id,
        CAST(order_id AS VARCHAR) AS order_id,
        CAST(event_name AS VARCHAR) AS event_name,
        CAST(marketing_channel AS VARCHAR) AS marketing_channel,
        CAST(device_type AS VARCHAR) AS device_type,
        CAST(event_timestamp AS TIMESTAMPTZ) AS event_timestamp,
        ROW_NUMBER() OVER (
            PARTITION BY event_id
            ORDER BY event_timestamp DESC, _dlt_load_id DESC
        ) AS rn
    FROM source_events
)

SELECT
    event_id,
    session_id,
    customer_id,
    order_id,
    event_name,
    marketing_channel,
    device_type,
    event_timestamp
FROM deduplicated
WHERE rn = 1
