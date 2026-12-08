"""Shared path and runtime configuration for lakehouse and warehouse storage."""

from __future__ import annotations

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def get_lakehouse_dir() -> Path:
    """Return the root directory for Bronze and Gold Parquet datasets."""
    return Path(os.getenv("LAKEHOUSE_DIR", str(PROJECT_ROOT / "data" / "lakehouse"))).resolve()


def get_bronze_dir() -> Path:
    """Return the Bronze Parquet directory."""
    return get_lakehouse_dir() / "bronze"


def get_gold_dir() -> Path:
    """Return the Gold Parquet serving directory."""
    return get_lakehouse_dir() / "gold"


def get_dlt_pipelines_dir() -> Path:
    """Return the local working directory for dlt pipeline state."""
    return get_lakehouse_dir() / ".dlt_pipelines"


def get_warehouse_dir() -> Path:
    """Return the directory holding DuckDB build and serving catalogs."""
    return Path(os.getenv("WAREHOUSE_DIR", str(PROJECT_ROOT / "data" / "warehouse"))).resolve()


def get_analytics_db_path() -> Path:
    """Return the path to the DuckDB build/audit database."""
    return get_warehouse_dir() / "analytics.duckdb"


def get_serving_db_path() -> Path:
    """Return the path to the published read-only serving DuckDB database."""
    return get_warehouse_dir() / "serving.duckdb"


def ensure_directories() -> None:
    """Create lakehouse and warehouse directories if they do not exist."""
    for directory in (
        get_lakehouse_dir(),
        get_bronze_dir(),
        get_gold_dir(),
        get_dlt_pipelines_dir(),
        get_warehouse_dir(),
    ):
        directory.mkdir(parents=True, exist_ok=True)
