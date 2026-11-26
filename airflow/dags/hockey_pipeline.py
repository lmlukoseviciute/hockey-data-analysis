from datetime import datetime, timedelta
import uuid
from airflow import DAG
from airflow.operators.python import PythonOperator


def execute_pipeline(**context):
    from scraper.main import run

    run_id = str(uuid.uuid5(uuid.NAMESPACE_URL, "hockey:" + context["run_id"]))
    run(run_id)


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
