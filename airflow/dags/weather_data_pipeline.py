"""
DAG: weather_data_pipeline
---------------------------
Orchestrates the yearly data loading and processing pipeline:

    Task 1: fetch_historical     — DatabricksRunNowOperator
    Task 2: bronze_to_silver     — DatabricksRunNowOperator
    Task 3: silver_to_gold       — DatabricksRunNowOperator

Schedule:
    None  -- manual trigger for development
    Production: '0 2 1 1 *'  (2 AM IST on January 1st each year)
"""

from datetime import datetime, timedelta

from airflow.decorators import dag
from airflow.providers.databricks.operators.databricks import DatabricksRunNowOperator

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
DATABRICKS_CONN_ID       = "databricks_default"
FETCH_HISTORICAL_JOB_ID  = 806122340743183
BRONZE_TO_SILVER_JOB_ID  = 119687344824034
SILVER_TO_GOLD_JOB_ID    = 872857853002645

# ---------------------------------------------------------------------------
# DAG
# ---------------------------------------------------------------------------
default_args = {
    "retries"                  : 2,
    "retry_delay"              : timedelta(minutes=5),
    "retry_exponential_backoff": True,
}


@dag(
    dag_id="weather_data_pipeline",
    description="Yearly pipeline: Fetch Historical → Bronze → Silver → Gold",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    default_args=default_args,
    tags=["yearly", "data", "bronze", "silver", "gold"],
)
def weather_data_pipeline():

    fetch_historical = DatabricksRunNowOperator(
        task_id="fetch_historical",
        databricks_conn_id=DATABRICKS_CONN_ID,
        job_id=FETCH_HISTORICAL_JOB_ID,
        wait_for_termination=True,
        polling_period_seconds=30,
    )

    bronze_to_silver = DatabricksRunNowOperator(
        task_id="bronze_to_silver",
        databricks_conn_id=DATABRICKS_CONN_ID,
        job_id=BRONZE_TO_SILVER_JOB_ID,
        wait_for_termination=True,
        polling_period_seconds=30,
    )

    silver_to_gold = DatabricksRunNowOperator(
        task_id="silver_to_gold",
        databricks_conn_id=DATABRICKS_CONN_ID,
        job_id=SILVER_TO_GOLD_JOB_ID,
        wait_for_termination=True,
        polling_period_seconds=30,
    )

    fetch_historical >> bronze_to_silver >> silver_to_gold


weather_data_pipeline()
