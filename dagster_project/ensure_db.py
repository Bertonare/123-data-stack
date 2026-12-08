"""Ensure the Dagster metadata database exists in Postgres before daemon/webserver startup."""

from __future__ import annotations

import os
import time

import psycopg2


def ensure_dagster_database() -> None:
    host = os.getenv("POSTGRES_HOST", "postgres")
    port = int(os.getenv("POSTGRES_PORT", "5432"))
    user = os.getenv("POSTGRES_USER", "admin")
    password = os.getenv("POSTGRES_PASSWORD", "password")
    target_db = os.getenv("DAGSTER_DB", "dagster")
    bootstrap_db = os.getenv("METABASE_DB", "metabaseappdb")

    for attempt in range(1, 21):
        try:
            conn = psycopg2.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                dbname=bootstrap_db,
            )
            conn.autocommit = True
            with conn.cursor() as cur:
                cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (target_db,))
                if cur.fetchone() is None:
                    cur.execute(f'CREATE DATABASE "{target_db}"')
                    print(f"Created Dagster metadata database '{target_db}'")
            conn.close()
            return
        except psycopg2.OperationalError as exc:
            print(f"Waiting for Postgres ({attempt}/20): {exc}")
            time.sleep(2)

    raise RuntimeError("Could not connect to Postgres to initialize Dagster database")


if __name__ == "__main__":
    ensure_dagster_database()
