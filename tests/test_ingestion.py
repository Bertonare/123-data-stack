"""Tests for unified dlt ingestion and synthetic dataset integrity."""

from __future__ import annotations

from pathlib import Path

from ingestion.pipeline import run_all_ingestion
from ingestion.sources.data_factory import generate_ecommerce_dataset


def test_dataset_referential_integrity() -> None:
    ds = generate_ecommerce_dataset(seed=101, num_customers=50, num_orders=100)

    customer_ids = {c["customer_id"] for c in ds.customers}
    product_ids = {p["product_id"] for p in ds.products}
    order_ids = {o["order_id"] for o in ds.orders}

    assert len(ds.customers) == 50
    assert len(ds.orders) == 100
    assert len(ds.payments) == 100
    assert all(o["customer_id"] in customer_ids for o in ds.orders)
    assert all(
        item["product_id"] in product_ids
        for o in ds.orders
        for item in o["line_items"]
    )
    assert all(p["order_id"] in order_ids for p in ds.payments)
    assert all(
        e["order_id"] in order_ids
        for e in ds.events
        if e["event_name"] == "order_completed"
    )


def test_price_update_simulation_changes_catalog() -> None:
    baseline = generate_ecommerce_dataset(seed=7, num_customers=10, num_orders=10, simulate_price_update=False)
    updated = generate_ecommerce_dataset(seed=7, num_customers=10, num_orders=10, simulate_price_update=True)

    base_prices = {p["product_id"]: p["price"] for p in baseline.products}
    updated_prices = {p["product_id"]: p["price"] for p in updated.products}
    assert base_prices != updated_prices


def test_dlt_bronze_parquet_ingestion(tmp_path: Path, monkeypatch) -> None:
    lakehouse_dir = tmp_path / "lakehouse"
    monkeypatch.setenv("LAKEHOUSE_DIR", str(lakehouse_dir))

    results = run_all_ingestion(seed=11, num_customers=25, num_orders=40)
    assert set(results.keys()) == {"shopify", "stripe", "clickstream"}

    expected_tables = [
        lakehouse_dir / "bronze" / "shopify" / "customers",
        lakehouse_dir / "bronze" / "shopify" / "products",
        lakehouse_dir / "bronze" / "shopify" / "orders",
        lakehouse_dir / "bronze" / "shopify" / "orders__line_items",
        lakehouse_dir / "bronze" / "stripe" / "payments",
        lakehouse_dir / "bronze" / "clickstream" / "events",
    ]
    for table_dir in expected_tables:
        parquet_files = list(table_dir.glob("*.parquet"))
        assert len(parquet_files) == 1, f"Expected 1 parquet file in {table_dir}"
