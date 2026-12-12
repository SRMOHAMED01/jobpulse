import os
from pathlib import Path

from dotenv import load_dotenv

from src.utils.logger import get_logger

load_dotenv()

logger = get_logger("config")

BASE_DIR = Path(__file__).resolve().parent.parent
BRONZE_DIR = BASE_DIR / "data" / "bronze"
SILVER_DIR = BASE_DIR / "data" / "silver"
GOLD_DIR = BASE_DIR / "data" / "gold"

API_URL = os.getenv("JOBS_API_URL", "https://remotive.com/api/remote-jobs")
API_CATEGORY = os.getenv("JOBS_CATEGORY", "data")
API_LIMIT = int(os.getenv("JOBS_LIMIT", "200"))

S3_ENDPOINT = os.getenv("S3_ENDPOINT", "http://localhost:9000")
S3_ACCESS_KEY = os.getenv("S3_ACCESS_KEY", "minioadmin")
S3_SECRET_KEY = os.getenv("S3_SECRET_KEY", "minioadmin")
S3_BUCKET = os.getenv("S3_BUCKET", "jobpulse")

PG_HOST = os.getenv("PG_HOST", "localhost")
PG_PORT = int(os.getenv("PG_PORT", "5432"))
PG_DB = os.getenv("PG_DB", "jobpulse")
PG_USER = os.getenv("PG_USER", "postgres")
PG_PASSWORD = os.getenv("PG_PASSWORD", "postgres")

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")


def validate_config():
    """Validate configuration and create necessary directories."""
    required_dirs = [BRONZE_DIR, SILVER_DIR, GOLD_DIR]
    for d in required_dirs:
        d.mkdir(parents=True, exist_ok=True)
        logger.debug(f"Ensured directory exists: {d}")

    logger.info("Configuration validated successfully")
    return True


# Auto-validate on import
try:
    validate_config()
except Exception as e:
    logger.warning(f"Config validation warning: {e}")
