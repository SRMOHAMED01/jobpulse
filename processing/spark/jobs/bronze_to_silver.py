from processing.spark.utils.spark_session import get_spark_session
from processing.spark.utils import transform_utils
from pathlib import Path

def run():
    spark = get_spark_session("JobPulse-BronzeToSilver")
    base = Path(__file__).resolve().parents[3]
    
    bronze_paths = [
        str(base / "data" / "bronze" / "*.json"),
        str(base / "data" / "bronze" / "scrapy" / "*.jsonl"),
        str(base / "data" / "bronze" / "kafka" / "*.jsonl"),
    ]
    
    df = None
    for p in bronze_paths:
        try:
            if p.endswith(".jsonl"):
                tmp = spark.read.json(p)
            else:
                tmp = spark.read.json(p)
            df = tmp if df is None else df.unionByName(tmp, allowMissingColumns=True)
        except Exception as e:
            print(f"Skip {p}: {e}")
    
    if df is None:
        print("No bronze data found")
        return
    
    df = transform_utils.clean_text(df, ["title", "company_name", "location"])
    df = transform_utils.compute_job_hash(df)
    df = transform_utils.add_metadata(df, "spark")
    
    df = df.dropDuplicates(["job_hash"])
    
    silver_delta = base / "data" / "silver" / "delta" / "jobs_clean_delta"
    silver_delta.parent.mkdir(parents=True, exist_ok=True)
    df.write.format("delta").mode("overwrite").option("mergeSchema", "true").save(str(silver_delta))
    print(f"[spark] Wrote {df.count()} records to {silver_delta}")


if __name__ == "__main__":
    run()
