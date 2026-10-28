from pyspark.sql import DataFrame
from pyspark.sql.functions import col, trim, lower, current_timestamp, lit


def clean_text(df: DataFrame, columns):
    for c in columns:
        if c in df.columns:
            df = df.withColumn(c, trim(col(c)))
    return df


def compute_job_hash(df: DataFrame):
    from pyspark.sql.functions import sha2, concat_ws
    if all(x in df.columns for x in ["title", "company_name", "url"]):
        df = df.withColumn("job_hash", sha2(concat_ws("|", lower(trim(col("title"))), lower(trim(col("company_name"))), lower(trim(col("url")))), 256))
    return df


def add_metadata(df: DataFrame, source="spark"):
    return df.withColumn("ingested_at", current_timestamp()).withColumn("source_job", lit(source))
