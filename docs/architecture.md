# JobPulse Architecture

## Overview

JobPulse uses a medallion architecture: raw source records are preserved in Bronze, validated records are standardized in Silver, and analytical outputs are produced in Gold.

```mermaid
flowchart LR
    A[Remotive API] --> B[Bronze JSON]
    C[Scrapy Sources] --> D[Kafka]
    D --> E[Bronze JSONL]
    B --> F[Python ETL]
    E --> G[Spark ETL]
    F --> H[Silver CSV]
    G --> I[Delta Silver]
    H --> J[Quality and Gold KPIs]
    I --> J
    J --> K[MinIO / S3]
    J --> L[PostgreSQL]
    L --> M[dbt Models]
    M --> N[FastAPI]
```

## Bronze layer

The Bronze layer stores source output with minimal transformation.

- API extraction: `data/bronze/jobs_*.json`
- Scrapy/Kafka ingestion: `data/bronze/kafka/*.jsonl`
- Raw records must remain available for replay.

## Silver layer

The Silver layer removes duplicate IDs, validates required fields, normalizes text and dates, and adds lineage metadata.

- Python output: `data/silver/jobs_clean.csv`
- Spark output: `data/silver/delta/jobs_clean_delta`
- `job_hash` identifies a logical job record.
- Invalid records are written to `data/quarantine/`.

## Gold layer

Gold data contains analysis-ready aggregates.

- Top companies
- Top skills
- Top locations
- Data-quality report

## Orchestration

The canonical Airflow DAG directory is `orchestration/dags/`.

Planned execution flow:

```text
extract >> transform >> analyze >> load
```

Advanced Kafka and Spark execution can be orchestrated separately until it is unified with the core pipeline.

## Infrastructure

Docker Compose provides local infrastructure:

- MinIO for object storage
- PostgreSQL for relational analytics
- Kafka and Kafdrop for streaming ingestion
- ZooKeeper for Kafka coordination
- Airflow for scheduling

## Quality and monitoring

Quality rules validate required fields and quarantine invalid records. The quality report records Bronze and Silver counts, quarantined records, and completeness. Pipeline metrics should be attached to each DAG run.

## Remaining integration work

1. Connect dbt to PostgreSQL.
2. Load Silver and Gold records into relational schemas.
3. Implement true SCD2 history changes.
4. Use PostgreSQL as the FastAPI data source.
5. Replace `|| true` behavior in scheduled jobs with explicit failures.
6. Add end-to-end tests for every ingestion path.
