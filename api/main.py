from fastapi import FastAPI
import pandas as pd
from pathlib import Path

from src import config

app = FastAPI(title="JobPulse API", version="1.0.0", description="Job Market KPI API")


@app.get("/health")
def health():
    return {"status": "ok", "service": "jobpulse-api"}


@app.get("/kpi/top-companies")
def top_companies():
    path = config.GOLD_DIR / "top_companies.csv"
    if not path.exists():
        return {"error": "No data available"}
    df = pd.read_csv(path)
    return {"data": df.to_dict(orient="records")}


@app.get("/kpi/top-skills")
def top_skills():
    path = config.GOLD_DIR / "top_skills.csv"
    if not path.exists():
        return {"error": "No data available"}
    df = pd.read_csv(path)
    return {"data": df.to_dict(orient="records")}


@app.get("/kpi/top-locations")
def top_locations():
    path = config.GOLD_DIR / "top_locations.csv"
    if not path.exists():
        return {"error": "No data available"}
    df = pd.read_csv(path)
    return {"data": df.to_dict(orient="records")}
