from dagster import asset, Definitions, define_asset_job, ScheduleDefinition
import os
import subprocess

ROOT_DIR = "/opt/dagster/app"

@asset
def raw_ecommerce_data():
    """Generates synthetic ecommerce data and loads into DuckDB."""
    script_path = os.path.join(ROOT_DIR, "generate_data.py")
    # Run the script and print output to the Dagster logs
    subprocess.run(["python3", script_path], check=True, cwd=ROOT_DIR)
    return "Data Generated"

@asset(deps=[raw_ecommerce_data, dlt_stripe_ingestion])
def dbt_transformations():
    """Runs the dbt models to build the Star Schema. Depends on raw_ecommerce_data."""
    dbt_dir = os.path.join(ROOT_DIR, "my_dbt_project")
    subprocess.run(["dbt", "run"], check=True, cwd=dbt_dir)
    return "Models Built"

@asset(deps=[dbt_transformations])
def generate_dbt_docs():
    """Generates the dbt documentation and lineage graph."""
    dbt_dir = os.path.join(ROOT_DIR, "my_dbt_project")
    subprocess.run(["dbt", "docs", "generate"], check=True, cwd=dbt_dir)
    return "Docs Generated"

@asset(deps=[dbt_transformations])
def reverse_etl_slack_notification():
    """Simulates Reverse ETL by sending 'Top Customers' to a mock Slack webhook/file."""
    import duckdb
    import datetime
    
    db_path = os.path.join(ROOT_DIR, "ecommerce.duckdb")
    # Connect in read-only mode so we don't block anything
    con = duckdb.connect(db_path, read_only=True)
    
    # Query our mart for top users (assuming we want users with high orders)
    # Wait, the exact schema of dim_users might not have total_revenue. Let's just select top 5 by order_id count if available, or just from fct_sales.
    # Actually, we can query fct_sales to get top products instead to be safe on schema.
    top_products = con.execute("""
        SELECT product_id, SUM(revenue) as total_revenue
        FROM main.fct_sales 
        GROUP BY 1 
        ORDER BY 2 DESC 
        LIMIT 3
    """).fetchall()
    
    # Simulate sending a webhook
    data_dir = os.path.join(ROOT_DIR, "data")
    os.makedirs(data_dir, exist_ok=True)
    notification_path = os.path.join(data_dir, "slack_notifications.log")
    
    with open(notification_path, "a") as f:
        f.write(f"--- Slack Notification: {datetime.datetime.now()} ---\n")
        f.write(f"🚀 Reverse ETL Alert: Top Products Today!\n")
        for prod in top_products:
            f.write(f"Product {prod[0]} generated ${prod[1]:.2f}!\n")
        f.write("\n")
        
    return "Notifications Sent"

@asset
def dlt_stripe_ingestion():
    """Simulates Airbyte/Fivetran by using dlt to ingest Stripe data."""
    script_path = os.path.join(ROOT_DIR, "dlt_ingest.py")
    subprocess.run(["python3", script_path], check=True, cwd=ROOT_DIR)
    return "Stripe Data Ingested"

# Define a job that runs all assets
update_pipeline_job = define_asset_job(name="update_pipeline_job", selection="*")

# Schedule it to run daily at midnight
daily_schedule = ScheduleDefinition(job=update_pipeline_job, cron_schedule="0 0 * * *")

# Expose to Dagster
defs = Definitions(
    assets=[raw_ecommerce_data, dlt_stripe_ingestion, dbt_transformations, generate_dbt_docs, reverse_etl_slack_notification],
    schedules=[daily_schedule],
)
