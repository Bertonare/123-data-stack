"""Tests for FastAPI semantic serving endpoints and WAP publisher."""

from __future__ import annotations

import json
from pathlib import Path

import duckdb
from fastapi.testclient import TestClient

from ingestion.publish import GOLD_TABLES, publish_serving_layer
from services.api.main import app


def _seed_test_analytics_db(db_path: Path) -> None:
    con = duckdb.connect(str(db_path))
    try:
        con.execute("CREATE SCHEMA gold")
        con.execute(
            """
            CREATE TABLE gold.dim_customers AS
            SELECT 'cust_1'::VARCHAR AS customer_id
            """
        )
        con.execute(
            """
            CREATE TABLE gold.dim_products AS
            SELECT
                'prod_101'::VARCHAR AS product_id,
                'Pro Headphones'::VARCHAR AS product_name,
                'Electronics'::VARCHAR AS category,
                299.0::DOUBLE AS current_price_usd,
                135.0::DOUBLE AS current_cost_usd,
                54.85::DOUBLE AS gross_margin_pct,
                12::BIGINT AS total_units_sold,
                3588.0::DOUBLE AS total_net_revenue_usd
            """
        )
        con.execute(
            """
            CREATE TABLE gold.fct_orders AS
            SELECT
                'ord_1'::VARCHAR AS order_id,
                'cust_1'::VARCHAR AS customer_id,
                120.0::DOUBLE AS net_revenue_usd,
                40.0::DOUBLE AS cogs_usd
            """
        )
        con.execute("CREATE TABLE gold.fct_order_items AS SELECT 'li_1'::VARCHAR AS line_item_id")
        con.execute("CREATE TABLE gold.fct_funnel_sessions AS SELECT 's_1'::VARCHAR AS session_id")
        con.execute(
            """
            CREATE TABLE gold.metrics_executive_kpis AS
            SELECT
                5000.0::DOUBLE AS total_gross_revenue_usd,
                4500.0::DOUBLE AS total_net_revenue_usd,
                2100.0::DOUBLE AS total_net_profit_usd,
                30::BIGINT AS total_orders,
                22::BIGINT AS active_customers,
                150.0::DOUBLE AS avg_order_value_usd,
                3.33::DOUBLE AS refund_rate_pct,
                12.4::DOUBLE AS revenue_mom_pct,
                15.1::DOUBLE AS profit_mom_pct,
                8.0::DOUBLE AS orders_mom_pct
            """
        )
        con.execute(
            """
            CREATE TABLE gold.metrics_revenue_monthly AS
            SELECT
                DATE '2026-11-01' AS month_start,
                15::BIGINT AS total_orders,
                2500.0::DOUBLE AS gross_revenue_usd,
                2200.0::DOUBLE AS net_revenue_usd,
                1000.0::DOUBLE AS net_profit_usd
            """
        )
        con.execute(
            """
            CREATE TABLE gold.metrics_channel_roi AS
            SELECT
                'Organic Search'::VARCHAR AS marketing_channel,
                100::BIGINT AS total_sessions,
                35::BIGINT AS add_to_cart_sessions,
                20::BIGINT AS checkout_sessions,
                15::BIGINT AS converted_sessions,
                15.0::DOUBLE AS conversion_rate_pct,
                15::BIGINT AS total_orders,
                2200.0::DOUBLE AS net_revenue_usd,
                1050.0::DOUBLE AS net_profit_usd
            """
        )
    finally:
        con.close()


def test_publish_and_fastapi_endpoints(tmp_path: Path, monkeypatch) -> None:
    analytics_db = tmp_path / "analytics.duckdb"
    serving_db = tmp_path / "serving.duckdb"
    gold_dir = tmp_path / "gold"
    manifest_path = tmp_path / "manifest.json"

    _seed_test_analytics_db(analytics_db)
    manifest_path.write_text(
        json.dumps(
            {
                "nodes": {
                    "model.ecommerce.metrics_executive_kpis": {
                        "resource_type": "model",
                        "schema": "gold",
                        "name": "metrics_executive_kpis",
                        "description": "Executive KPI summary",
                        "columns": {"total_net_revenue_usd": {"description": "Net USD revenue"}},
                    }
                }
            }
        ),
        encoding="utf-8",
    )

    result = publish_serving_layer(
        analytics_db=analytics_db,
        gold_dir=gold_dir,
        serving_db=serving_db,
    )
    assert serving_db.exists()
    assert len(result["gold_parquet_files"]) == len(GOLD_TABLES)

    monkeypatch.setenv("GOLD_DIR", str(gold_dir))
    monkeypatch.setenv("DBT_MANIFEST_PATH", str(manifest_path))

    client = TestClient(app)

    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "healthy"

    kpis = client.get("/api/kpis")
    assert kpis.status_code == 200
    assert kpis.json()["total_revenue"] == 4500.0
    assert kpis.json()["revenue_mom_pct"] == 12.4

    trend = client.get("/api/trend")
    assert trend.status_code == 200
    assert trend.json()[0]["month"] == "2026-11-01"

    products = client.get("/api/products")
    assert products.status_code == 200
    assert products.json()[0]["product_name"] == "Pro Headphones"

    channels = client.get("/api/channels")
    assert channels.status_code == 200
    assert channels.json()[0]["marketing_channel"] == "Organic Search"

    catalog = client.get("/api/catalog")
    assert catalog.status_code == 200
    assert catalog.json()[0]["name"] == "metrics_executive_kpis"
