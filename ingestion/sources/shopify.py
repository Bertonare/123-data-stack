"""Shopify dlt source definition (customers, products, nested orders)."""

from __future__ import annotations

from collections.abc import Iterator

import dlt

from ingestion.sources.data_factory import generate_ecommerce_dataset


@dlt.source(
    name="shopify",
    schema_contract={"tables": "evolve", "columns": "evolve", "data_type": "freeze"},
)
def shopify_source(
    seed: int = 42,
    num_customers: int = 600,
    num_orders: int = 1200,
    simulate_price_update: bool = False,
):
    """Extract Shopify customers, products, and nested orders into Bronze Parquet."""

    @dlt.resource(name="customers", write_disposition="replace", primary_key="customer_id")
    def customers() -> Iterator[list[dict]]:
        dataset = generate_ecommerce_dataset(
            seed=seed,
            num_customers=num_customers,
            num_orders=num_orders,
            simulate_price_update=simulate_price_update,
        )
        yield dataset.customers

    @dlt.resource(name="products", write_disposition="replace", primary_key="product_id")
    def products() -> Iterator[list[dict]]:
        dataset = generate_ecommerce_dataset(
            seed=seed,
            num_customers=num_customers,
            num_orders=num_orders,
            simulate_price_update=simulate_price_update,
        )
        yield dataset.products

    @dlt.resource(name="orders", write_disposition="replace", primary_key="order_id")
    def orders() -> Iterator[list[dict]]:
        dataset = generate_ecommerce_dataset(
            seed=seed,
            num_customers=num_customers,
            num_orders=num_orders,
            simulate_price_update=simulate_price_update,
        )
        chunk_size = 400
        for i in range(0, len(dataset.orders), chunk_size):
            yield dataset.orders[i : i + chunk_size]

    return customers, products, orders
