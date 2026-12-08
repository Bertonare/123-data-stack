"""Asset-centric Dagster control plane for 123 Analytics."""

import datetime
import json
import os
import shutil
import sys
import urllib.request
from pathlib import Path

from dagster import (
    AssetCheckResult,
    AssetExecutionContext,
    AssetKey,
    Definitions,
    MaterializeResult,
    MetadataValue,
    ScheduleDefinition,
    asset,
    asset_check,
    define_asset_job,
)
from dagster_dbt import DagsterDbtTranslator, DbtCliResource, DbtProject, dbt_assets
from dagster_dlt import DagsterDltResource, DagsterDltTranslator, dlt_assets
from dagster_dlt.translator import DltResourceTranslatorData

from ingestion.config import PROJECT_ROOT, get_analytics_db_path, get_gold_dir
from ingestion.pipeline import build_bronze_pipeline
from ingestion.publish import audit_analytics_warehouse, publish_serving_layer
from ingestion.sources.clickstream import clickstream_source
from ingestion.sources.shopify import shopify_source
from ingestion.sources.stripe import stripe_source

DBT_PROJECT_DIR = PROJECT_ROOT / "my_dbt_project"


class LakehouseDltTranslator(DagsterDltTranslator):
    """Map dlt resources to Bronze AssetKeys aligned with dbt sources."""

    def get_asset_spec(self, data: DltResourceTranslatorData):
        default_spec = super().get_asset_spec(data)
        source_name = data.resource.source_name or "bronze"
        return default_spec.replace_attributes(
            key=AssetKey([source_name, data.resource.name]),
            group_name="bronze_ingestion",
        )


class LakehouseDbtTranslator(DagsterDbtTranslator):
    """Align dbt source AssetKeys with dlt assets and group by Medallion tier."""

    def get_asset_key(self, dbt_resource_props: dict) -> AssetKey:
        if dbt_resource_props.get("resource_type") == "source":
            source_name = dbt_resource_props.get("source_name", "")
            table_name = dbt_resource_props.get("name", "")
            return AssetKey([source_name, table_name])
        return super().get_asset_key(dbt_resource_props)

    def get_group_name(self, dbt_resource_props: dict) -> str | None:
        resource_type = dbt_resource_props.get("resource_type")
        if resource_type == "snapshot":
            return "silver_snapshots"
        fqn = dbt_resource_props.get("fqn", [])
        if len(fqn) >= 2:
            layer = fqn[1]
            mapping = {
                "staging": "silver_staging",
                "intermediate": "silver_intermediate",
                "marts": "gold_marts",
                "metrics": "gold_metrics",
            }
            if layer in mapping:
                return mapping[layer]
        return super().get_group_name(dbt_resource_props)


dbt_project = DbtProject(project_dir=DBT_PROJECT_DIR)
if not dbt_project.manifest_path.exists():
    dbt_project.preparer.prepare(dbt_project)


@dlt_assets(
    dlt_source=shopify_source(),
    dlt_pipeline=build_bronze_pipeline("shopify"),
    name="dlt_shopify_bronze",
    dagster_dlt_translator=LakehouseDltTranslator(),
)
def shopify_bronze_assets(context: AssetExecutionContext, dlt: DagsterDltResource):
    """Ingest Shopify customers, products, and nested orders into Bronze Parquet."""
    yield from dlt.run(context=context, loader_file_format="parquet")


@dlt_assets(
    dlt_source=stripe_source(),
    dlt_pipeline=build_bronze_pipeline("stripe"),
    name="dlt_stripe_bronze",
    dagster_dlt_translator=LakehouseDltTranslator(),
)
def stripe_bronze_assets(context: AssetExecutionContext, dlt: DagsterDltResource):
    """Ingest Stripe payment transactions, fees, and refunds into Bronze Parquet."""
    yield from dlt.run(context=context, loader_file_format="parquet")


@dlt_assets(
    dlt_source=clickstream_source(),
    dlt_pipeline=build_bronze_pipeline("clickstream"),
    name="dlt_clickstream_bronze",
    dagster_dlt_translator=LakehouseDltTranslator(),
)
def clickstream_bronze_assets(context: AssetExecutionContext, dlt: DagsterDltResource):
    """Ingest storefront clickstream session events into Bronze Parquet."""
    yield from dlt.run(context=context, loader_file_format="parquet")


@dbt_assets(
    manifest=dbt_project.manifest_path,
    dagster_dbt_translator=LakehouseDbtTranslator(),
)
def ecommerce_dbt_assets(context: AssetExecutionContext, dbt: DbtCliResource):
    """Run dbt build (Silver views, SCD2 snapshot, Gold contracts, tests & unit tests)."""
    yield from dbt.cli(["build"], context=context).stream()


@asset_check(
    asset=AssetKey(["gold", "fct_orders"]),
    name="wap_financial_integrity_gate",
    description="Blocking Write-Audit-Publish check verifying non-empty marts and non-negative financials.",
    blocking=True,
)
def wap_financial_integrity_check() -> AssetCheckResult:
    """Block Gold publishing if audit checks detect empty tables, null keys, or negative revenue."""
    try:
        summary = audit_analytics_warehouse(get_analytics_db_path())
        return AssetCheckResult(
            passed=True,
            metadata={
                "total_orders": MetadataValue.int(summary["total_orders"]),
                "total_net_revenue_usd": MetadataValue.float(summary["total_net_revenue_usd"]),
                "row_counts": MetadataValue.json(summary["row_counts"]),
            },
        )
    except Exception as exc:
        return AssetCheckResult(
            passed=False,
            description=str(exc),
        )


GOLD_UPSTREAM_DEPS = [
    AssetKey(["gold", "dim_customers"]),
    AssetKey(["gold", "dim_products"]),
    AssetKey(["gold", "fct_orders"]),
    AssetKey(["gold", "fct_order_items"]),
    AssetKey(["gold", "fct_funnel_sessions"]),
    AssetKey(["gold", "metrics_executive_kpis"]),
    AssetKey(["gold", "metrics_revenue_monthly"]),
    AssetKey(["gold", "metrics_channel_roi"]),
]


@asset(
    deps=GOLD_UPSTREAM_DEPS,
    group_name="gold_serving",
    compute_kind="duckdb",
)
def publish_serving_warehouse() -> MaterializeResult:
    """Atomically publish audited Gold Parquet files and serving.duckdb snapshot."""
    result = publish_serving_layer()
    audit = result["audit"]
    return MaterializeResult(
        metadata={
            "total_orders": MetadataValue.int(audit["total_orders"]),
            "total_net_revenue_usd": MetadataValue.float(audit["total_net_revenue_usd"]),
            "gold_parquet_count": MetadataValue.int(len(result["gold_parquet_files"])),
            "serving_db": MetadataValue.path(result["serving_db"]),
        }
    )


@asset(
    deps=[publish_serving_warehouse],
    group_name="governance",
    compute_kind="dbt",
)
def generate_dbt_docs(dbt: DbtCliResource) -> MaterializeResult:
    """Generate dbt catalog.json and lineage docs after Gold publishing."""
    invocation = dbt.cli(["docs", "generate"]).wait()
    root_target = DBT_PROJECT_DIR / "target"
    root_target.mkdir(parents=True, exist_ok=True)
    if invocation.target_path != root_target:
        for artifact in ("index.html", "manifest.json", "catalog.json", "run_results.json"):
            src = invocation.target_path / artifact
            if src.exists():
                shutil.copy2(src, root_target / artifact)
    catalog_path = root_target / "catalog.json"
    return MaterializeResult(
        metadata={
            "catalog_exists": MetadataValue.bool(catalog_path.exists()),
            "catalog_path": MetadataValue.path(str(catalog_path)),
        }
    )


@asset(
    deps=[publish_serving_warehouse],
    group_name="activation",
    compute_kind="python",
)
def reverse_etl_slack_notification() -> MaterializeResult:
    """Push governed top-channel and top-product digest to Slack webhook or audit log."""
    import duckdb

    gold_dir = get_gold_dir()
    con = duckdb.connect(":memory:")
    try:
        top_products = con.execute(
            """
            SELECT product_name, total_net_revenue_usd
            FROM read_parquet(?)
            ORDER BY total_net_revenue_usd DESC
            LIMIT 3
            """,
            [str(gold_dir / "dim_products.parquet")],
        ).fetchall()
        top_channel = con.execute(
            """
            SELECT marketing_channel, net_revenue_usd, conversion_rate_pct
            FROM read_parquet(?)
            ORDER BY net_revenue_usd DESC
            LIMIT 1
            """,
            [str(gold_dir / "metrics_channel_roi.parquet")],
        ).fetchone()
    finally:
        con.close()

    lines = [
        f"--- 123 Analytics Reverse ETL Digest ({datetime.datetime.now(datetime.UTC).isoformat()}) ---",
        "Top Products by Net Revenue:",
        *[f"  - {name}: ${rev:,.2f}" for name, rev in top_products],
    ]
    if top_channel:
        lines.append(
            f"Top Channel: {top_channel[0]} (${top_channel[1]:,.2f}, {top_channel[2]:.2f}% conv.)"
        )
    message = "\n".join(lines)

    log_path = Path(PROJECT_ROOT) / "data" / "slack_notifications.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as handle:
        handle.write(message + "\n\n")

    webhook_url = os.getenv("SLACK_WEBHOOK_URL", "").strip()
    webhook_sent = False
    if webhook_url:
        req = urllib.request.Request(
            webhook_url,
            data=json.dumps({"text": message}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=5):
            webhook_sent = True

    return MaterializeResult(
        metadata={
            "log_path": MetadataValue.path(str(log_path)),
            "webhook_sent": MetadataValue.bool(webhook_sent),
            "digest_preview": MetadataValue.md(f"```\n{message}\n```"),
        }
    )


update_pipeline_job = define_asset_job(name="update_pipeline_job", selection="*")
daily_schedule = ScheduleDefinition(job=update_pipeline_job, cron_schedule="0 0 * * *")

def _resolve_dbt_executable() -> str:
    which_dbt = shutil.which("dbt")
    if which_dbt:
        return which_dbt
    sibling = Path(sys.executable).parent / "dbt"
    if sibling.exists():
        return str(sibling)
    return "dbt"


defs = Definitions(
    assets=[
        shopify_bronze_assets,
        stripe_bronze_assets,
        clickstream_bronze_assets,
        ecommerce_dbt_assets,
        publish_serving_warehouse,
        generate_dbt_docs,
        reverse_etl_slack_notification,
    ],
    asset_checks=[wap_financial_integrity_check],
    schedules=[daily_schedule],
    resources={
        "dlt": DagsterDltResource(),
        "dbt": DbtCliResource(
            project_dir=dbt_project,
            dbt_executable=_resolve_dbt_executable(),
        ),
    },
)
