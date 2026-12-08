"""Write-Audit-Publish (WAP) validation and atomic Gold serving publisher."""

from __future__ import annotations

import os
import shutil
from pathlib import Path
from typing import Any

import duckdb

from ingestion.config import (
    ensure_directories,
    get_analytics_db_path,
    get_gold_dir,
    get_serving_db_path,
)

GOLD_TABLES = (
    "dim_customers",
    "dim_products",
    "fct_orders",
    "fct_order_items",
    "fct_funnel_sessions",
    "metrics_executive_kpis",
    "metrics_revenue_monthly",
    "metrics_channel_roi",
)


def audit_analytics_warehouse(analytics_db: Path | None = None) -> dict[str, Any]:
    """Validate Gold marts and metrics before publishing to serving layer."""
    db_path = analytics_db or get_analytics_db_path()
    if not db_path.exists():
        raise FileNotFoundError(f"Analytics database not found at {db_path}")

    con = duckdb.connect(str(db_path), read_only=True)
    try:
        row_counts: dict[str, int] = {}
        for table in GOLD_TABLES:
            count = con.execute(f"SELECT COUNT(*) FROM gold.{table}").fetchone()[0]
            row_counts[table] = int(count)
            if count <= 0:
                raise ValueError(f"Audit failed: gold.{table} is empty")

        if row_counts["metrics_executive_kpis"] != 1:
            raise ValueError(
                f"Audit failed: gold.metrics_executive_kpis expected 1 row, got {row_counts['metrics_executive_kpis']}"
            )

        anomalies = con.execute(
            """
            SELECT
                COUNT(*) FILTER (WHERE net_revenue_usd < 0) AS negative_revenue_orders,
                COUNT(*) FILTER (WHERE cogs_usd < 0) AS negative_cogs_orders,
                COUNT(*) FILTER (WHERE order_id IS NULL OR customer_id IS NULL) AS null_key_orders
            FROM gold.fct_orders
            """
        ).fetchone()
        neg_rev, neg_cogs, null_keys = (int(x) for x in anomalies)
        if neg_rev > 0 or neg_cogs > 0 or null_keys > 0:
            raise ValueError(
                f"Audit failed: negative_revenue={neg_rev}, negative_cogs={neg_cogs}, null_keys={null_keys}"
            )

        kpi_row = con.execute(
            "SELECT total_net_revenue_usd, total_orders FROM gold.metrics_executive_kpis"
        ).fetchone()
        return {
            "row_counts": row_counts,
            "total_net_revenue_usd": float(kpi_row[0]),
            "total_orders": int(kpi_row[1]),
            "negative_revenue_orders": neg_rev,
            "negative_cogs_orders": neg_cogs,
            "null_key_orders": null_keys,
        }
    finally:
        con.close()


def publish_serving_layer(
    analytics_db: Path | None = None,
    gold_dir: Path | None = None,
    serving_db: Path | None = None,
) -> dict[str, Any]:
    """Atomically publish validated Gold Parquet datasets and serving DuckDB snapshot."""
    ensure_directories()
    src_db = analytics_db or get_analytics_db_path()
    target_gold_dir = gold_dir or get_gold_dir()
    target_serving_db = serving_db or get_serving_db_path()

    target_gold_dir.mkdir(parents=True, exist_ok=True)
    target_serving_db.parent.mkdir(parents=True, exist_ok=True)

    audit_summary = audit_analytics_warehouse(src_db)

    con = duckdb.connect(str(src_db), read_only=True)
    exported_files: list[str] = []
    try:
        for table in GOLD_TABLES:
            tmp_parquet = target_gold_dir / f".{table}.parquet.tmp"
            final_parquet = target_gold_dir / f"{table}.parquet"
            escaped_tmp = str(tmp_parquet).replace("'", "''")
            con.execute(
                f"COPY (SELECT * FROM gold.{table}) TO '{escaped_tmp}' (FORMAT PARQUET)"
            )
            os.replace(tmp_parquet, final_parquet)
            exported_files.append(str(final_parquet))
    finally:
        con.close()

    tmp_serving = target_serving_db.with_suffix(".duckdb.tmp")
    shutil.copy2(src_db, tmp_serving)
    os.replace(tmp_serving, target_serving_db)

    return {
        "audit": audit_summary,
        "gold_parquet_files": exported_files,
        "serving_db": str(target_serving_db),
    }


def main() -> None:
    result = publish_serving_layer()
    print(f"Published {len(result['gold_parquet_files'])} Gold Parquet datasets -> {result['serving_db']}")
    print(f"Total Net Revenue: ${result['audit']['total_net_revenue_usd']:,.2f} across {result['audit']['total_orders']} orders")


if __name__ == "__main__":
    main()
