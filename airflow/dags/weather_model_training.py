"""
DAG: weather_model_training
-----------------------------
Orchestrates the yearly model training and registration pipeline:

    Task 1: trigger_kaggle_training  — PythonOperator
            Pushes GRU training notebook to Kaggle, polls until complete.
            Training saves model.pth + metrics.json directly to ADLS.
    Task 2: model_registry           — DatabricksRunNowOperator
            Registers the trained model in the Databricks Model Registry.

Schedule:
    None  -- manual trigger for development
"""

import os
import subprocess
import time
from datetime import datetime, timedelta

from airflow.decorators import dag, task
from airflow.providers.databricks.operators.databricks import DatabricksRunNowOperator

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
DATABRICKS_CONN_ID       = "databricks_default"
MODEL_REGISTRY_JOB_ID    = 918987096740314

KAGGLE_KERNEL_ID  = "himanshukumar99/weather-gru-training"
KAGGLE_KERNEL_DIR = "/opt/airflow/kaggle"
KAGGLE_TIMEOUT_H  = 4

# ---------------------------------------------------------------------------
# DAG
# ---------------------------------------------------------------------------
default_args = {
    "retries"                  : 2,
    "retry_delay"              : timedelta(minutes=5),
    "retry_exponential_backoff": True,
}


@dag(
    dag_id="weather_model_training",
    description="Yearly pipeline: Kaggle GRU training → Databricks Model Registry",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    default_args=default_args,
    tags=["yearly", "training", "kaggle", "model-registry"],
)
def weather_model_training():

    @task
    def trigger_kaggle_training():
        """
        Pushes GRU training notebook to Kaggle and polls until complete.
        Training notebook saves model.pth and metrics.json to ADLS directly.
        After this completes, run model_registry.py and
        05_export_model_metrics.py manually in Databricks.
        """
        env = {
            **os.environ,
            "KAGGLE_USERNAME": os.environ["KAGGLE_USERNAME"],
            "KAGGLE_KEY"     : os.environ["KAGGLE_KEY"],
        }

        # Push kernel
        print(f"Pushing kernel: {KAGGLE_KERNEL_DIR}")
        push = subprocess.run(
            ["kaggle", "kernels", "push", "-p", KAGGLE_KERNEL_DIR],
            capture_output=True, text=True, env=env
        )
        print(push.stdout.strip())
        if push.returncode != 0:
            raise Exception(f"Kaggle push failed: {push.stderr}")
        print("Kernel pushed")

        # Poll until complete
        print(f"Polling {KAGGLE_KERNEL_ID} (timeout: {KAGGLE_TIMEOUT_H}h)...")
        deadline = time.time() + KAGGLE_TIMEOUT_H * 3600

        while time.time() < deadline:
            status = subprocess.run(
                ["kaggle", "kernels", "status", KAGGLE_KERNEL_ID],
                capture_output=True, text=True, env=env
            )
            output = status.stdout.strip()
            print(f"  {output}")

            if "COMPLETE" in output.upper():
                print("Kaggle training complete")
                return output
            if "ERROR" in output.upper():
                subprocess.run(
                    ["kaggle", "kernels", "output", KAGGLE_KERNEL_ID, "-p", "/tmp"],
                    env=env
                )
                raise Exception(f"Kaggle kernel failed: {output}")

            time.sleep(120)

        raise TimeoutError(
            f"Kaggle training did not complete within {KAGGLE_TIMEOUT_H} hours."
        )

    model_registry = DatabricksRunNowOperator(
        task_id="model_registry",
        databricks_conn_id=DATABRICKS_CONN_ID,
        job_id=MODEL_REGISTRY_JOB_ID,
        wait_for_termination=True,
        polling_period_seconds=30,
    )

    trigger_kaggle_training() >> model_registry


weather_model_training()
