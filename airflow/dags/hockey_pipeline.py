from datetime import datetime, timedelta
import uuid
import os
import subprocess
from airflow import DAG
from airflow.operators.python import PythonOperator


def execute_pipeline(**context):
    run_id = str(uuid.uuid5(uuid.NAMESPACE_URL, "hockey:" + context["run_id"]))
    env = os.environ.copy()
    env["PATH"] = "/opt/airflow/hockey-venv/bin:" + env["PATH"]
    subprocess.run(
        ["/opt/airflow/hockey-venv/bin/python", "-m", "scraper.main", "--run-id", run_id],
        cwd="/opt/hockey",
        env=env,
        check=True,
    )


with DAG(
    "hockey_pipeline",
    start_date=datetime(2025, 1, 1),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    tags=["portfolio", "hockey"],
    default_args={"retries": 2, "retry_delay": timedelta(minutes=2)},
) as dag:
    PythonOperator(task_id="extract_load_dbt_build", python_callable=execute_pipeline)
