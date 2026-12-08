"""dlt pipeline builders and local runner for Bronze Parquet lakehouse."""

from __future__ import annotations

import dlt

from ingestion.config import ensure_directories, get_bronze_dir, get_dlt_pipelines_dir
from ingestion.sources.clickstream import clickstream_source
from ingestion.sources.shopify import shopify_source
from ingestion.sources.stripe import stripe_source


def build_bronze_pipeline(dataset_name: str) -> dlt.Pipeline:
    """Create a dlt Pipeline targeting the local Bronze Parquet filesystem."""
    ensure_directories()
    return dlt.pipeline(
        pipeline_name=f"{dataset_name}_bronze",
        destination=dlt.destinations.filesystem(bucket_url=str(get_bronze_dir())),
        dataset_name=dataset_name,
        pipelines_dir=str(get_dlt_pipelines_dir()),
    )


def run_all_ingestion(
    seed: int = 42,
    num_customers: int = 600,
    num_orders: int = 1200,
    simulate_price_update: bool = False,
) -> dict[str, str]:
    """Run Shopify, Stripe, and Clickstream ingestion into Bronze Parquet."""
    sources = [
        (
            "shopify",
            shopify_source(
                seed=seed,
                num_customers=num_customers,
                num_orders=num_orders,
                simulate_price_update=simulate_price_update,
            ),
        ),
        (
            "stripe",
            stripe_source(
                seed=seed,
                num_customers=num_customers,
                num_orders=num_orders,
                simulate_price_update=simulate_price_update,
            ),
        ),
        (
            "clickstream",
            clickstream_source(
                seed=seed,
                num_customers=num_customers,
                num_orders=num_orders,
                simulate_price_update=simulate_price_update,
            ),
        ),
    ]

    results: dict[str, str] = {}
    for dataset_name, source in sources:
        pipeline = build_bronze_pipeline(dataset_name)
        load_info = pipeline.run(source, loader_file_format="parquet")
        results[dataset_name] = str(load_info.loads_ids)
    return results
