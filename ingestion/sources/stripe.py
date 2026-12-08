"""Stripe dlt source definition (payment intents, fees, and refunds)."""

from __future__ import annotations

from collections.abc import Iterator

import dlt

from ingestion.sources.data_factory import generate_ecommerce_dataset


@dlt.source(
    name="stripe",
    schema_contract={"tables": "evolve", "columns": "evolve", "data_type": "freeze"},
)
def stripe_source(
    seed: int = 42,
    num_customers: int = 600,
    num_orders: int = 1200,
    simulate_price_update: bool = False,
):
    """Extract Stripe payment records linked to Shopify orders."""

    @dlt.resource(name="payments", write_disposition="replace", primary_key="payment_id")
    def payments() -> Iterator[list[dict]]:
        dataset = generate_ecommerce_dataset(
            seed=seed,
            num_customers=num_customers,
            num_orders=num_orders,
            simulate_price_update=simulate_price_update,
        )
        chunk_size = 400
        for i in range(0, len(dataset.payments), chunk_size):
            yield dataset.payments[i : i + chunk_size]

    return payments
