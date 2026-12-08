WITH orders AS (
    SELECT * FROM {{ ref('fct_orders') }}
    WHERE order_status != 'cancelled'
),

customers AS (
    SELECT COUNT(DISTINCT customer_id) AS total_customers
    FROM {{ ref('dim_customers') }}
    WHERE total_orders > 0
),

month_bounds AS (
    SELECT MAX(DATE_TRUNC('month', order_date)) AS latest_month
    FROM orders
),

period_metrics AS (
    SELECT
        SUM(o.gross_revenue_usd) AS total_gross_revenue_usd,
        SUM(o.net_revenue_usd) AS total_net_revenue_usd,
        SUM(o.net_profit_usd) AS total_net_profit_usd,
        COUNT(DISTINCT o.order_id) AS total_orders,
        SUM(CASE WHEN o.order_status = 'refunded' THEN 1 ELSE 0 END) AS refunded_orders,
        SUM(CASE WHEN DATE_TRUNC('month', o.order_date) = mb.latest_month THEN o.net_revenue_usd ELSE 0.0 END) AS current_month_revenue,
        SUM(CASE WHEN DATE_TRUNC('month', o.order_date) = mb.latest_month - INTERVAL '1 month' THEN o.net_revenue_usd ELSE 0.0 END) AS prev_month_revenue,
        SUM(CASE WHEN DATE_TRUNC('month', o.order_date) = mb.latest_month THEN o.net_profit_usd ELSE 0.0 END) AS current_month_profit,
        SUM(CASE WHEN DATE_TRUNC('month', o.order_date) = mb.latest_month - INTERVAL '1 month' THEN o.net_profit_usd ELSE 0.0 END) AS prev_month_profit,
        COUNT(DISTINCT CASE WHEN DATE_TRUNC('month', o.order_date) = mb.latest_month THEN o.order_id END) AS current_month_orders,
        COUNT(DISTINCT CASE WHEN DATE_TRUNC('month', o.order_date) = mb.latest_month - INTERVAL '1 month' THEN o.order_id END) AS prev_month_orders
    FROM orders AS o
    CROSS JOIN month_bounds AS mb
)

SELECT
    CAST(COALESCE(pm.total_gross_revenue_usd, 0.0) AS DOUBLE) AS total_gross_revenue_usd,
    CAST(COALESCE(pm.total_net_revenue_usd, 0.0) AS DOUBLE) AS total_net_revenue_usd,
    CAST(COALESCE(pm.total_net_profit_usd, 0.0) AS DOUBLE) AS total_net_profit_usd,
    CAST(COALESCE(pm.total_orders, 0) AS BIGINT) AS total_orders,
    CAST(COALESCE(c.total_customers, 0) AS BIGINT) AS active_customers,
    CAST(
        CASE
            WHEN COALESCE(pm.total_orders, 0) > 0 THEN pm.total_net_revenue_usd / pm.total_orders
            ELSE 0.0
        END AS DOUBLE
    ) AS avg_order_value_usd,
    CAST(
        CASE
            WHEN COALESCE(pm.total_orders, 0) > 0 THEN ROUND((pm.refunded_orders * 100.0) / pm.total_orders, 2)
            ELSE 0.0
        END AS DOUBLE
    ) AS refund_rate_pct,
    CAST(
        CASE
            WHEN COALESCE(pm.prev_month_revenue, 0.0) > 0
                THEN ROUND(((pm.current_month_revenue - pm.prev_month_revenue) / pm.prev_month_revenue) * 100.0, 1)
            ELSE 0.0
        END AS DOUBLE
    ) AS revenue_mom_pct,
    CAST(
        CASE
            WHEN COALESCE(pm.prev_month_profit, 0.0) > 0
                THEN ROUND(((pm.current_month_profit - pm.prev_month_profit) / pm.prev_month_profit) * 100.0, 1)
            ELSE 0.0
        END AS DOUBLE
    ) AS profit_mom_pct,
    CAST(
        CASE
            WHEN COALESCE(pm.prev_month_orders, 0) > 0
                THEN ROUND(((pm.current_month_orders - pm.prev_month_orders) * 100.0) / pm.prev_month_orders, 1)
            ELSE 0.0
        END AS DOUBLE
    ) AS orders_mom_pct
FROM period_metrics AS pm
CROSS JOIN customers AS c
