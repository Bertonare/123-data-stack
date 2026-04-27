FROM metabase/metabase:latest

# Download the community-supported DuckDB driver so we can connect to ecommerce.duckdb
ADD https://github.com/motherduckdb/metabase_duckdb_driver/releases/latest/download/duckdb.metabase-driver.jar /plugins/
RUN chmod 777 /plugins/duckdb.metabase-driver.jar
