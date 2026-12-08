FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /opt/app

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PATH="/opt/app/.venv/bin:$PATH" \
    DAGSTER_HOME=/opt/dagster/dagster_home

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

RUN mkdir -p $DAGSTER_HOME
COPY dagster_project/workspace.yaml $DAGSTER_HOME/workspace.yaml
COPY dagster_project/dagster.yaml $DAGSTER_HOME/dagster.yaml

EXPOSE 3000

CMD ["sh", "-c", "python dagster_project/ensure_db.py && dagster-webserver -w $DAGSTER_HOME/workspace.yaml -h 0.0.0.0 -p 3000"]
