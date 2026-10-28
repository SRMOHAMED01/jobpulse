from processing.spark.utils.spark_session import get_spark_session
from pathlib import Path
from datetime import datetime
from delta.tables import DeltaTable


def run():
    spark = get_spark_session("JobPulse-SCD2")
    base = Path(__file__).resolve().parents[3]
    
    silver_delta = base / "data" / "silver" / "delta" / "jobs_clean_delta"
    history_delta = base / "data" / "silver" / "delta" / "jobs_history"
    history_delta.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        current = spark.read.format("delta").load(str(silver_delta))
    except Exception as e:
        print(f"Error reading silver: {e}")
        return
    
    current = current.withColumn("valid_from", current_timestamp()) \
        .withColumn("valid_to", lit(None).cast("timestamp")) \
        .withColumn("is_current", lit(True)) \
        .withColumn("change_type", lit("insert"))
    
    from pyspark.sql.functions import current_timestamp, lit
    current = current.withColumn("valid_from", current_timestamp()) \
        .withColumn("valid_to", lit(None).cast("timestamp")) \
        .withColumn("is_current", lit(True)) \
        .withColumn("change_type", lit("insert"))
    
    try:
        hist = spark.read.format("delta").load(str(history_delta))
        print(f"Existing history: {hist.count()} rows")
    except:
        current.write.format("delta").mode("overwrite").option("mergeSchema", "true").save(str(history_delta))
        print(f"[scd2] Initialized history with {current.count()} rows")
        return
    
    current.write.format("delta").mode("append").option("mergeSchema", "true").save(str(history_delta))
    print(f"[scd2] Appended {current.count()} rows to history")


if __name__ == "__main__":
    from pyspark.sql.functions import current_timestamp, lit
    run()
