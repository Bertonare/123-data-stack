WITH channel_orders AS (
    SELECT
        marketing_channel,
        COUNT(DISTINCT order_id) AS total_orders,
        SUM(net_revenue_usd) AS net_revenue_usd,
        SUM(net_profit_usd) AS net_profit_usd
    FROM {{ ref('fct_orders') }}
    WHERE order_status != 'cancelled'
    GROUP BY marketing_channel
),

channel_sessions AS (
    SELECT
        marketing_channel,
        COUNT(DISTINCT session_id) AS total_sessions,
        SUM(has_add_to_cart) AS add_to_cart_sessions,
        SUM(has_checkout_started) AS checkout_sessions,
        SUM(has_order_completed) AS converted_sessions
    FROM {{ ref('fct_funnel_sessions') }}
    GROUP BY marketing_channel
)

SELECT
    CAST(COALESCE(cs.marketing_channel, co.marketing_channel) AS VARCHAR) AS marketing_channel,
    CAST(COALESCE(cs.total_sessions, 0) AS BIGINT) AS total_sessions,
    CAST(COALESCE(cs.add_to_cart_sessions, 0) AS BIGINT) AS add_to_cart_sessions,
    CAST(COALESCE(cs.checkout_sessions, 0) AS BIGINT) AS checkout_sessions,
    CAST(COALESCE(cs.converted_sessions, 0) AS BIGINT) AS converted_sessions,
    CAST(
        CASE
            WHEN COALESCE(cs.total_sessions, 0) > 0
                THEN ROUND((cs.converted_sessions * 100.0) / cs.total_sessions, 2)
            ELSE 0.0
        END AS DOUBLE
    ) AS conversion_rate_pct,
    CAST(COALESCE(co.total_orders, 0) AS BIGINT) AS total_orders,
    CAST(COALESCE(co.net_revenue_usd, 0.0) AS DOUBLE) AS net_revenue_usd,
    CAST(COALESCE(co.net_profit_usd, 0.0) AS DOUBLE) AS net_profit_usd
FROM channel_sessions AS cs
FULL OUTER JOIN channel_orders AS co
    ON cs.marketing_channel = co.marketing_channel
ORDER BY net_revenue_usd DESC
