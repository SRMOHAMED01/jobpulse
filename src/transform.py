"""Étape 2 : nettoyer le dernier fichier Bronze et produire un CSV propre (Silver)."""
import json
from datetime import datetime

import pandas as pd

from src import config
from src import quality
from src.utils.logger import get_logger

logger = get_logger("transform")

COLUMNS = ["id", "title", "company_name", "category", "candidate_required_location",
           "salary", "publication_date", "url", "tags", "job_hash", "processed_at", "source"]


def latest_bronze_file():
    files = sorted(config.BRONZE_DIR.glob("jobs_*.json"))
    if not files:
        logger.error("No Bronze files found. Run extract.py first.")
        raise FileNotFoundError("Aucun fichier Bronze : lance d'abord extract.py")
    latest = files[-1]
    logger.info(f"Using latest bronze file: {latest.name}")
    return latest


def clean(jobs):
    """jobs : liste de dicts (les offres brutes). Retourne un DataFrame propre."""
    if not jobs:
        logger.warning("Empty jobs list received")
        return pd.DataFrame(columns=COLUMNS)
    
    try:
        df = pd.DataFrame(jobs)
        initial_count = len(df)
        logger.debug(f"Initial records: {initial_count}")
        
        df = df[[c for c in COLUMNS if c in df.columns]].copy()
        
        # Check for duplicates before cleaning
        duplicates_count = df.duplicated(subset="id").sum()
        if duplicates_count > 0:
            logger.info(f"Found {duplicates_count} duplicate records by id")
        
        df = df.drop_duplicates(subset="id")                      # 1 offre = 1 id
        
        # Validate and quarantine
        valid_rows = []
        invalid_rows = []
        for idx, row in df.iterrows():
            job_dict = row.to_dict()
            is_valid, reasons = quality.validate_job(job_dict)
            if is_valid and pd.notna(job_dict.get("title")) and pd.notna(job_dict.get("company_name")):
                valid_rows.append(row)
            else:
                job_dict["rejection_reason"] = reasons if reasons else ["missing_required_fields"]
                invalid_rows.append(job_dict)
        
        if invalid_rows:
            quality.quarantine_record(invalid_rows)
            logger.warning(f"Quarantined {len(invalid_rows)} invalid records")
        
        if not valid_rows:
            logger.warning("No valid records after cleaning")
            return pd.DataFrame(columns=COLUMNS)
        
        df = pd.DataFrame(valid_rows).copy()
        df = df.dropna(subset=["title", "company_name"])          # champs obligatoires
        df["title"] = df["title"].astype(str).str.strip()
        df["company_name"] = df["company_name"].astype(str).str.strip()
        df["salary"] = df["salary"].fillna("").replace("", "non précisé")
        df["publication_date"] = pd.to_datetime(df["publication_date"], errors="coerce")
        df["tags"] = df["tags"].apply(lambda t: ",".join(t) if isinstance(t, list) else "")
        
        # Add hash and metadata
        df["job_hash"] = df.apply(lambda row: quality.compute_hash(row.to_dict()), axis=1)
        df["processed_at"] = datetime.now().isoformat()
        df["source"] = "remotive_api"
        
        cleaned_count = len(df)
        logger.info(f"Cleaned: {initial_count} -> {cleaned_count} records ({initial_count - cleaned_count} removed/quarantined)")
        return df.reset_index(drop=True)
    except Exception as e:
        logger.error(f"Error during cleaning: {e}")
        raise


def run():
    try:
        raw_path = latest_bronze_file()
        raw = json.loads(raw_path.read_text(encoding="utf-8"))
        jobs_data = raw.get("jobs", []) if isinstance(raw, dict) else raw
        
        df = clean(jobs_data)

        config.SILVER_DIR.mkdir(parents=True, exist_ok=True)
        out = config.SILVER_DIR / "jobs_clean.csv"
        df.to_csv(out, index=False)
        logger.info(f"[transform] {len(jobs_data)} brutes -> {len(df)} propres -> {out.name}")
        return out
    except Exception as e:
        logger.error(f"Transform step failed: {e}")
        raise


if __name__ == "__main__":
    run()
