"""123 Analytics Semantic API powered by FastAPI and DuckDB over Gold Parquet."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import duckdb
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


def get_gold_dir() -> Path:
    """Resolve Gold Parquet directory from LAKEHOUSE_DIR or repo default."""
    if os.getenv("GOLD_DIR"):
        return Path(os.environ["GOLD_DIR"]).resolve()
    lakehouse_dir = Path(os.getenv("LAKEHOUSE_DIR", str(PROJECT_ROOT / "data" / "lakehouse")))
    return (lakehouse_dir / "gold").resolve()


def get_manifest_path() -> Path:
    """Resolve dbt manifest path for governed metadata catalog."""
    return Path(
        os.getenv("DBT_MANIFEST_PATH", str(PROJECT_ROOT / "my_dbt_project" / "target" / "manifest.json"))
    ).resolve()


class HealthResponse(BaseModel):
    status: str
    service: str
    gold_datasets: list[str]


class KpiResponse(BaseModel):
    total_gross_revenue: float
    total_revenue: float
    total_profit: float
    total_orders: int
    active_customers: int
    avg_order_value: float
    refund_rate_pct: float
    revenue_mom_pct: float
    profit_mom_pct: float
    orders_mom_pct: float


class TrendPoint(BaseModel):
    month: str
    total_orders: int
    gross_revenue: float
    revenue: float
    profit: float


class ProductMetric(BaseModel):
    product_id: str
    product_name: str
    category: str
    revenue: float
    units_sold: int
    margin_pct: float


class ChannelMetric(BaseModel):
    marketing_channel: str
    total_sessions: int
    add_to_cart_sessions: int
    checkout_sessions: int
    converted_sessions: int
    conversion_rate_pct: float
    total_orders: int
    net_revenue_usd: float
    net_profit_usd: float


class CatalogModelEntry(BaseModel):
    name: str
    schema_name: str
    description: str
    columns: dict[str, str]


app = FastAPI(
    title="123 Analytics Semantic API",
    version="2.0.0",
    description="Governed analytical metrics API querying Gold Parquet datasets via in-memory DuckDB.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _parquet_path(dataset_name: str) -> Path:
    path = get_gold_dir() / f"{dataset_name}.parquet"
    if not path.exists():
        raise HTTPException(
            status_code=503,
            detail=f"Gold dataset '{dataset_name}' not published yet. Run Dagster pipeline or 'make pipeline'.",
        )
    return path


def _query_parquet(sql: str, params: list[Any] | None = None) -> list[dict[str, Any]]:
    con = duckdb.connect(":memory:")
    try:
        cursor = con.execute(sql, params or [])
        columns = [desc[0] for desc in cursor.description]
        return [dict(zip(columns, row, strict=True)) for row in cursor.fetchall()]
    finally:
        con.close()


@app.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    gold_dir = get_gold_dir()
    datasets = sorted(p.stem for p in gold_dir.glob("*.parquet")) if gold_dir.exists() else []
    return HealthResponse(
        status="healthy" if datasets else "waiting_for_data",
        service="123-analytics-api",
        gold_datasets=datasets,
    )


@app.get("/api/kpis", response_model=KpiResponse)
def get_kpis() -> KpiResponse:
    path = _parquet_path("metrics_executive_kpis")
    rows = _query_parquet(
        """
        SELECT
            total_gross_revenue_usd AS total_gross_revenue,
            total_net_revenue_usd AS total_revenue,
            total_net_profit_usd AS total_profit,
            total_orders,
            active_customers,
            avg_order_value_usd AS avg_order_value,
            refund_rate_pct,
            revenue_mom_pct,
            profit_mom_pct,
            orders_mom_pct
        FROM read_parquet(?)
        LIMIT 1
        """,
        [str(path)],
    )
    if not rows:
        raise HTTPException(status_code=404, detail="No KPI metrics found")
    return KpiResponse(**rows[0])


@app.get("/api/trend", response_model=list[TrendPoint])
def get_trend() -> list[TrendPoint]:
    path = _parquet_path("metrics_revenue_monthly")
    rows = _query_parquet(
        """
        SELECT
            CAST(month_start AS VARCHAR) AS month,
            total_orders,
            gross_revenue_usd AS gross_revenue,
            net_revenue_usd AS revenue,
            net_profit_usd AS profit
        FROM read_parquet(?)
        ORDER BY month_start ASC
        """,
        [str(path)],
    )
    return [TrendPoint(**row) for row in rows]


@app.get("/api/products", response_model=list[ProductMetric])
def get_products(limit: int = Query(default=5, ge=1, le=50)) -> list[ProductMetric]:
    path = _parquet_path("dim_products")
    rows = _query_parquet(
        """
        SELECT
            product_id,
            product_name,
            category,
            total_net_revenue_usd AS revenue,
            total_units_sold AS units_sold,
            gross_margin_pct AS margin_pct
        FROM read_parquet(?)
        ORDER BY total_net_revenue_usd DESC
        LIMIT ?
        """,
        [str(path), limit],
    )
    return [ProductMetric(**row) for row in rows]


@app.get("/api/channels", response_model=list[ChannelMetric])
def get_channels() -> list[ChannelMetric]:
    path = _parquet_path("metrics_channel_roi")
    rows = _query_parquet(
        """
        SELECT
            marketing_channel,
            total_sessions,
            add_to_cart_sessions,
            checkout_sessions,
            converted_sessions,
            conversion_rate_pct,
            total_orders,
            net_revenue_usd,
            net_profit_usd
        FROM read_parquet(?)
        ORDER BY net_revenue_usd DESC
        """,
        [str(path)],
    )
    return [ChannelMetric(**row) for row in rows]


@app.get("/api/catalog", response_model=list[CatalogModelEntry])
def get_semantic_catalog() -> list[CatalogModelEntry]:
    """Expose governed Gold model & column definitions for BI & AI/MCP consumers."""
    manifest_path = get_manifest_path()
    if not manifest_path.exists():
        raise HTTPException(status_code=503, detail="dbt manifest.json not generated yet")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    entries: list[CatalogModelEntry] = []
    for node in manifest.get("nodes", {}).values():
        if node.get("resource_type") != "model":
            continue
        if node.get("schema") != "gold":
            continue
        columns = {
            col_name: col_meta.get("description", "")
            for col_name, col_meta in node.get("columns", {}).items()
        }
        entries.append(
            CatalogModelEntry(
                name=node.get("name", ""),
                schema_name=node.get("schema", ""),
                description=node.get("description", ""),
                columns=columns,
            )
        )
    return sorted(entries, key=lambda item: item.name)
