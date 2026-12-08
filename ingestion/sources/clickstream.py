"""Clickstream dlt source definition (session and funnel events)."""

from __future__ import annotations

from collections.abc import Iterator

import dlt

from ingestion.sources.data_factory import generate_ecommerce_dataset


@dlt.source(
    name="clickstream",
    schema_contract={"tables": "evolve", "columns": "evolve", "data_type": "freeze"},
)
def clickstream_source(
    seed: int = 42,
    num_customers: int = 600,
    num_orders: int = 1200,
    simulate_price_update: bool = False,
):
    """Extract web clickstream session funnel events."""

    @dlt.resource(name="events", write_disposition="replace", primary_key="event_id")
    def events() -> Iterator[list[dict]]:
        dataset = generate_ecommerce_dataset(
            seed=seed,
            num_customers=num_customers,
            num_orders=num_orders,
            simulate_price_update=simulate_price_update,
        )
        chunk_size = 1000
        for i in range(0, len(dataset.events), chunk_size):
            yield dataset.events[i : i + chunk_size]

    return events
