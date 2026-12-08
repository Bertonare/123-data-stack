.PHONY: up down build logs restart ingest dbt-build dbt-freshness dbt-docs publish pipeline lint test ci-local

UV ?= $(shell command -v uv 2>/dev/null || echo $(HOME)/.local/bin/uv)
PYTHON ?= $(UV) run python
DBT ?= $(UV) run dbt

# Container lifecycle
up:
	docker-compose up -d

down:
	docker-compose down

build:
	docker-compose build

logs:
	docker-compose logs -f

restart:
	docker-compose down
	docker-compose up -d

# Local Data Engineering workflow (uv-managed)
ingest:
	$(PYTHON) -m ingestion.cli

dbt-build:
	cd my_dbt_project && $(DBT) build

dbt-freshness:
	cd my_dbt_project && $(DBT) source freshness

dbt-docs:
	cd my_dbt_project && $(DBT) docs generate

publish:
	$(PYTHON) -m ingestion.publish

pipeline: ingest dbt-build dbt-freshness dbt-docs publish

# Shift-Left DataOps & CI checks
lint:
	$(UV) run ruff check .
	$(UV) run sqlfluff lint --disable-progress-bar my_dbt_project/models

test:
	$(UV) run pytest -v

ci-local: lint test pipeline
