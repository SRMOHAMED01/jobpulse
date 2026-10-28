"""Run Spark jobs"""
import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))


def run_bronze_to_silver():
    from processing.spark.jobs import bronze_to_silver
    bronze_to_silver.run()


def run_scd2():
    from processing.spark.jobs import silver_scd2
    silver_scd2.run()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python -m src.run_spark_job [bronze_to_silver|silver_scd2]")
        sys.exit(1)
    cmd = sys.argv[1]
    if cmd == "bronze_to_silver":
        run_bronze_to_silver()
    elif cmd == "silver_scd2":
        run_scd2()
    else:
        print("Unknown job")
        sys.exit(1)
