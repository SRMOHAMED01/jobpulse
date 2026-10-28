from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.utils.task_group import TaskGroup

from src import extract, transform, load, analyze

default_args = {
    "owner": "jobpulse",
    "depends_on_past": False,
    "email_on_failure": False,
    "email_on_retry": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    "jobpulse_master_dag",
    default_args=default_args,
    description="JobPulse ETL improved with TaskGroups",
    schedule_interval="@daily",
    start_date=datetime(2026, 10, 1),
    catchup=False,
    max_active_runs=1,
    tags=["jobpulse", "etl"],
) as dag:

    with TaskGroup("INGESTION") as ingestion_group:
        t_extract = PythonOperator(task_id="extract", python_callable=extract.run)

    with TaskGroup("TRANSFORM") as transform_group:
        t_transform = PythonOperator(task_id="transform", python_callable=transform.run)

    with TaskGroup("LOAD_ANALYZE") as load_analyze_group:
        t_analyze = PythonOperator(task_id="analyze", python_callable=analyze.run)
        t_load = PythonOperator(task_id="load", python_callable=load.run)
        t_analyze >> t_load

    t_extract >> t_transform >> t_analyze
