"""Étape 1 : récupérer les offres depuis l'API et les sauver TELLES QUELLES (Bronze)."""
import json
from datetime import datetime

import requests

from src import config
from src.utils.logger import get_logger

logger = get_logger("extract")


def fetch_jobs():
    params = {"category": config.API_CATEGORY, "limit": config.API_LIMIT}
    try:
        logger.info(f"Fetching jobs from {config.API_URL} (category={config.API_CATEGORY}, limit={config.API_LIMIT})")
        response = requests.get(config.API_URL, params=params, timeout=30)
        response.raise_for_status()
        logger.info(f"API request successful - status: {response.status_code}")
        return response.json()
    except requests.exceptions.Timeout:
        logger.error("Request timed out after 30s")
        raise
    except requests.exceptions.RequestException as e:
        logger.error(f"API request failed: {e}")
        raise


def save_raw(data):
    try:
        config.BRONZE_DIR.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = config.BRONZE_DIR / f"jobs_{stamp}.json"
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        logger.info(f"Raw data saved to {path}")
        return path
    except Exception as e:
        logger.error(f"Failed to save raw data: {e}")
        raise


def run():
    try:
        data = fetch_jobs()
        jobs_count = len(data.get("jobs", []))
        path = save_raw(data)
        logger.info(f"[extract] {jobs_count} offres -> {path.name}")
        return path
    except Exception as e:
        logger.error(f"Extract step failed: {e}")
        raise


if __name__ == "__main__":
    run()
