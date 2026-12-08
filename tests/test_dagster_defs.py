"""Tests for Dagster definitions, asset lineage, and blocking WAP checks."""

from __future__ import annotations

from dagster_project.repo import defs


def test_dagster_asset_graph_structure() -> None:
    graph = defs.resolve_asset_graph()
    keys = {key.to_user_string() for key in graph.materializable_asset_keys}

    expected_keys = {
        "shopify/customers",
        "shopify/products",
        "shopify/orders",
        "stripe/payments",
        "clickstream/events",
        "silver/stg_shopify__customers",
        "silver/stg_shopify__orders",
        "silver/int_order_financials",
        "snp_products",
        "gold/fct_orders",
        "gold/dim_customers",
        "gold/metrics_executive_kpis",
        "gold/metrics_channel_roi",
        "publish_serving_warehouse",
        "generate_dbt_docs",
        "reverse_etl_slack_notification",
    }
    assert expected_keys.issubset(keys)
    assert len(graph.asset_check_keys) >= 45
