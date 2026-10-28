from datetime import datetime
import json
from pathlib import Path

from src import config


def on_failure_callback(context):
    print(f"[AIRFLOW][FAILURE] Task {context.get('task_instance').task_id} failed")


def on_success_callback(context):
    print(f"[AIRFLOW][SUCCESS] Task {context.get('task_instance').task_id} succeeded")
