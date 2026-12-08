# 123 Analytics: 2026 Modern Data Platform

**123 Analytics** is an end-to-end, local-first & cloud-ready Data Engineering platform built around **2026 Data Engineering best practices**: decoupled Parquet Lakehouse storage, declarative **dlt** ingestion, **dbt** Medallion modeling with enforced Data Contracts and native unit tests, an asset-centric **Dagster** control plane with **Write-Audit-Publish (WAP)** gates, a typed **FastAPI** semantic serving layer, **Metabase** BI, **Next.js 16**, and **GitHub Actions Slim CI**.

---

## Architecture Overview

```text
Upstream Sources (Shopify Nested JSON + Stripe Payments + Clickstream Events)
   │
   ▼  dlt (schema contracts, Parquet filesystem writer)
Bronze Lakehouse  (data/lakehouse/bronze/*.parquet)
   │
   ▼  dbt-duckdb (Medallion Silver Views -> SCD2 Snapshots -> Gold Enforced Contracts)
Audit Warehouse   (data/warehouse/analytics.duckdb + dbt tests & unit tests)
   │
   ▼  Dagster WAP Gate (@asset_check blocking=True)
Gold Serving      (data/lakehouse/gold/*.parquet + data/warehouse/serving.duckdb)
   ├──▶ FastAPI Semantic API (:3001, OpenAPI /docs, /api/catalog) ──▶ Next.js 16 (:3000)
   ├──▶ Metabase Self-Serve BI (:3003)
   ├──▶ dbt Docs & Catalog (:8080)
   ├──▶ Reverse ETL Slack Digest (data/slack_notifications.log)
   └──▶ Read-Only DuckDB MCP Server (mcp_config.example.json)
```

---

## Key 2026 Engineering Practices Implemented

* **Decoupled Storage & Zero Lock Contention**: Raw data lands in immutable **Bronze Parquet** files; **dbt** builds and audits in `analytics.duckdb`, and **Write-Audit-Publish (WAP)** atomically promotes validated **Gold Parquet** datasets and `serving.duckdb`.
* **Unified Multi-Source `dlt` Ingestion**: `ingestion/sources/` simulates referentially consistent **Shopify** (customers, products, nested orders/line items), **Stripe** (payments, fees, refunds), and **Clickstream** (session conversion funnels) with `schema_contract` guardrails.
* **Medallion `dbt` + Contracts + SCD Type 2 + Unit Tests**:
  * **Staging (`silver`)**: Deduplication, type normalization, and `dbt source freshness` SLAs (`_sources.yml`).
  * **Snapshots (`silver`)**: `snp_products` SCD Type 2 tracks historical price/cost changes for accurate AS-OF COGS.
  * **Intermediate (`silver`)**: `int_order_financials` & `int_session_funnels`.
  * **Marts & Metrics (`gold`)**: Incremental facts (`fct_orders`, `fct_order_items`), `dim_customers`, `dim_products`, `fct_funnel_sessions`, and governed metrics (`metrics_executive_kpis`, `metrics_revenue_monthly`, `metrics_channel_roi`) with `contract: {enforced: true}` and native `unit_tests`.
* **Asset-Centric Dagster Control Plane**: Native `@dlt_assets`, `@dbt_assets`, blocking `@asset_check` WAP gate, `dagster-webserver` + `dagster-daemon` backed by PostgreSQL.
* **Modern Tooling & Shift-Left DataOps**: Managed by **`uv`** (`pyproject.toml` + `uv.lock`), **Python 3.12**, **Node 22** standalone Next.js builds, **`ruff`**, **`sqlfluff`**, **`pytest`**, and **GitHub Actions Slim CI** (`.github/workflows/ci.yml`).
* **Hybrid Cloud & AI-Ready**: Includes a `prod` **MotherDuck** target in `my_dbt_project/profiles.yml`, `/api/catalog` governed metadata endpoint, and `mcp_config.example.json` for read-only MCP analyst access.

---

## Project Structure

```text
├── ingestion/                  # Unified dlt sources, pipeline builder, & WAP publisher
│   ├── config.py
│   ├── pipeline.py
│   ├── publish.py
│   ├── cli.py
│   └── sources/
│       ├── data_factory.py
│       ├── shopify.py
│       ├── stripe.py
│       └── clickstream.py
├── my_dbt_project/             # Medallion dbt-duckdb project
│   ├── macros/
│   ├── snapshots/              # SCD Type 2 snapshots (snp_products.sql)
│   └── models/
│       ├── staging/            # _sources.yml, staging views, _staging.yml
│       ├── intermediate/       # AS-OF financials & session funnel aggregation
│       ├── marts/              # Star schema with enforced contracts & unit_tests
│       └── metrics/            # Governed executive KPIs, trends & channel ROI
├── dagster_project/            # Asset-centric orchestration, WAP checks & Reverse ETL
├── services/api/               # FastAPI + DuckDB Parquet Semantic API (:3001)
├── dashboard/                  # Next.js 16 standalone executive UI (:3000)
├── metabase_project/           # Metabase + DuckDB driver (:3003)
├── infrastructure/postgres/    # Multi-DB Postgres initialization (Dagster + Metabase)
├── tests/                      # pytest unit & API contract tests
├── .github/workflows/ci.yml    # GitHub Actions Slim CI (Ruff, SQLFluff, dbt, pytest)
├── pyproject.toml              # uv dependencies, Ruff, SQLFluff & pytest config
├── docker-compose.yml          # Full 7-service containerized data platform
└── Makefile                    # Developer workflow commands
```

---

## Quick Start

### 1. Local Workflow (`uv`)
Run the entire ELT, dbt Medallion build, freshness check, docs, and WAP publish locally:
```bash
cp .env.example .env
uv sync
make pipeline
```

Run shift-left DataOps checks (`ruff`, `sqlfluff`, `pytest`):
```bash
make lint
make test
```

### 2. Full Containerized Platform (`docker-compose`)
```bash
make build
make up
```

Service Endpoints:
* **Next.js Executive Dashboard**: [http://localhost:3000](http://localhost:3000)
* **FastAPI Semantic API & OpenAPI Docs**: [http://localhost:3001/docs](http://localhost:3001/docs)
* **Dagster Control Plane**: [http://localhost:4000](http://localhost:4000)
* **Metabase BI**: [http://localhost:3003](http://localhost:3003) (connect DuckDB file at `/data/serving.duckdb`)
* **dbt Lineage & Docs**: [http://localhost:8080](http://localhost:8080)

> In Dagster (`http://localhost:4000`), click **Assets -> Materialize all** to run `dlt` Bronze ingestion -> `dbt build` -> WAP financial integrity gate -> atomic Gold serving publish -> `dbt docs` -> Reverse ETL digest.
