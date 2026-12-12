# JobPulse — Job Market Data Pipeline

JobPulse is an end-to-end data engineering project that collects remote job offers, cleans and standardizes the records, publishes data products, and exposes market KPIs.

## Project status

The core pipeline is implemented and unit-tested. Advanced components such as Kafka, Spark/Delta Lake, dbt, PostgreSQL, Airflow, and the FastAPI service are included as progressively integrated modules.

## Data flow

```text
Data sources
  ├── Remotive API
  └── Scrapy/Jobicy ingestion
          │
          ▼
Bronze data (JSON/JSONL)
          │
          ▼
Data cleaning and validation
          │
          ▼
Silver data (CSV or Delta Lake)
          │
          ├── Data quality report
          ├── Gold KPI CSV files
          └── PostgreSQL/dbt data models
                    │
                    ▼
             FastAPI / BI consumers
```

## Repository structure

```text
api/                      FastAPI KPI endpoints
src/                      Core ETL pipeline modules
ingestion/                Scrapy spiders and Kafka ingestion
processing/spark/         Spark and Delta Lake jobs
orchestration/dags/       Airflow DAGs
transformations/dbt_project/ dbt staging and mart models
infrastructure/           Docker Compose infrastructure
monitoring/               Runtime metrics collection
tests/                    Unit and integration tests
data/                     Local Bronze, Silver, Gold, and quarantine data
docs/                     Architecture documentation
```

## Core pipeline

1. `src.extract` retrieves jobs from the configured API and writes immutable Bronze JSON.
2. `src.transform` validates records, removes duplicates, cleans fields, and writes Silver CSV.
3. `src.analyze` creates top-company, top-skill, and top-location KPI files.
4. `src.load` uploads Bronze, Silver, and Gold files to MinIO or S3.
5. `src.quality_report` produces a JSON data-quality report.

## Requirements

- Python 3.11
- Docker Desktop with Compose
- Optional: PostgreSQL, Kafka, Spark, dbt, and Airflow components

## Local setup

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools wheel
pip install -e ".[dev]"
Copy-Item .env.example .env
```

Run the unit tests:

```powershell
pytest tests -v
```

Run the core pipeline:

```powershell
python -m src.pipeline
```

Start local infrastructure:

```powershell
docker compose -f infrastructure/docker-compose.yml up -d
```

Available services:

| Service | Address |
|---|---|
| MinIO API | http://localhost:9000 |
| MinIO console | http://localhost:9001 |
| PostgreSQL | localhost:5432 |
| Kafka | localhost:9092 |
| Kafdrop | http://localhost:19000 |
| Airflow | http://localhost:8080 |

Default development credentials are defined in `.env.example` and the Compose file. Change them before any shared or production deployment.

## Optional dependencies

```powershell
pip install -e ".[api]"
pip install -e ".[postgres]"
pip install -e ".[dbt]"
pip install -e ".[kafka]"
pip install -e ".[scrapy]"
pip install -e ".[spark]"
```

## Data layers

- **Bronze:** raw source data preserved for replay and auditability.
- **Silver:** validated and deduplicated analytical records.
- **Gold:** aggregated KPI datasets ready for reporting.
- **Quarantine:** invalid records with rejection reasons.

## Roadmap

### Completed foundations

- [x] Core API extraction
- [x] Bronze-to-Silver transformation
- [x] Duplicate and required-field validation
- [x] Gold KPI generation
- [x] MinIO/S3 upload support
- [x] Data-quality reporting
- [x] Docker services for MinIO, Kafka, PostgreSQL, and Airflow
- [x] Unit tests and GitHub Actions CI

### Next priorities

- [ ] Stabilize and integrate the core ETL DAG
- [ ] Add pipeline metrics to every run
- [ ] Add PostgreSQL schemas and dbt models
- [ ] Add dbt data tests and source freshness checks
- [ ] Fully connect Scrapy and Kafka ingestion
- [ ] Implement real Spark SCD2 change detection
- [ ] Serve Gold data from PostgreSQL through FastAPI
- [ ] Add integration and infrastructure tests
- [ ] Publish a complete architecture and operations guide

## Contributing

Before committing:

```powershell
pytest tests -v
docker compose -f infrastructure/docker-compose.yml config --quiet
```

## License

License not yet specified.
