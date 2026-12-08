SELECT
    CAST(DATE_TRUNC('month', order_date) AS DATE) AS month_start,
    CAST(COUNT(DISTINCT order_id) AS BIGINT) AS total_orders,
    CAST(SUM(gross_revenue_usd) AS DOUBLE) AS gross_revenue_usd,
    CAST(SUM(net_revenue_usd) AS DOUBLE) AS net_revenue_usd,
    CAST(SUM(net_profit_usd) AS DOUBLE) AS net_profit_usd
FROM {{ ref('fct_orders') }}
WHERE order_status != 'cancelled'
GROUP BY 1
ORDER BY 1
