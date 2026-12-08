"""CLI entrypoint for Bronze Parquet ingestion."""

from __future__ import annotations

import argparse

from ingestion.pipeline import run_all_ingestion


def main() -> None:
    parser = argparse.ArgumentParser(description="Run 123 Analytics dlt Bronze ingestion")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--customers", type=int, default=600)
    parser.add_argument("--orders", type=int, default=1200)
    parser.add_argument("--simulate-price-update", action="store_true")
    args = parser.parse_args()

    results = run_all_ingestion(
        seed=args.seed,
        num_customers=args.customers,
        num_orders=args.orders,
        simulate_price_update=args.simulate_price_update,
    )
    for source_name, load_ids in results.items():
        print(f"Loaded {source_name} -> loads={load_ids}")


if __name__ == "__main__":
    main()
