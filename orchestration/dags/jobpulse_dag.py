"""DAG Airflow : exécute le pipeline chaque jour, avec retries."""
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator

from src import analyze, extract, load, transform

default_args = {
    "retries": 2,                          # si une tâche plante, on réessaie 2 fois
    "retry_delay": timedelta(minutes=5),   # en attendant 5 min entre chaque essai
}

with DAG(
    dag_id="jobpulse_pipeline",
    start_date=datetime(2026, 11, 1),
    schedule="@daily",
    catchup=False,
    default_args=default_args,
) as dag:
    t_extract = PythonOperator(task_id="extract", python_callable=extract.run)
    t_transform = PythonOperator(task_id="transform", python_callable=transform.run)
    t_analyze = PythonOperator(task_id="analyze", python_callable=analyze.run)
    t_load = PythonOperator(task_id="load", python_callable=load.run)

    t_extract >> t_transform >> t_analyze >> t_load
