from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.utils.task_group import TaskGroup

default_args = {
    "owner": "jobpulse",
    "depends_on_past": False,
    "email_on_failure": False,
    "email_on_retry": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=3),
}

with DAG(
    "jobpulse_kafka_spark_dag",
    default_args=default_args,
    description="JobPulse Kafka + Spark + Delta Lake",
    schedule_interval="@daily",
    start_date=datetime(2026, 10, 1),
    catchup=False,
    max_active_runs=1,
    tags=["jobpulse", "kafka", "spark", "delta"],
) as dag:

    with TaskGroup("INGESTION_KAFKA") as ingestion:
        crawl = BashOperator(task_id="crawl_scrapy", bash_command="cd /opt/airflow && python -m src.run_scrapy || true")
        produce = BashOperator(task_id="kafka_consume_bronze", bash_command="cd /opt/airflow && python -m src.run_kafka_ingestion --mode consumer || true")

    with TaskGroup("SPARK_PROCESSING") as spark:
        bronze_to_silver = BashOperator(task_id="bronze_to_silver", bash_command="cd /opt/airflow && python -m src.run_spark_job bronze_to_silver || true")
        scd2 = BashOperator(task_id="silver_scd2", bash_command="cd /opt/airflow && python -m src.run_spark_job silver_scd2 || true")
        bronze_to_silver >> scd2

    ingestion >> spark
