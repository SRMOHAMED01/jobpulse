import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Tuple

from src import config
from src.utils.logger import get_logger

logger = get_logger("quality")


def compute_hash(job: Dict[str, Any]) -> str:
    """Compute SHA256 hash based on key fields to detect changes."""
    key_parts = [
        str(job.get("title", "")).lower().strip(),
        str(job.get("company_name", "")).lower().strip(),
        str(job.get("url", "")).lower().strip(),
        str(job.get("candidate_required_location", "")).lower().strip(),
    ]
    key = "|".join(key_parts)
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def validate_job(job: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """Validate job record. Return (is_valid, list_of_reasons)."""
    reasons = []
    if not job.get("title"):
        reasons.append("missing_title")
    if not job.get("company_name"):
        reasons.append("missing_company_name")
    if not job.get("id"):
        reasons.append("missing_id")
    if not job.get("url"):
        reasons.append("missing_url")
    return len(reasons) == 0, reasons


def quarantine_record(jobs_invalid: List[Dict[str, Any]], source: str = "transform") -> Path:
    """Write invalid jobs to quarantine folder with rejection reasons."""
    try:
        qdir = config.BASE_DIR / "data" / "quarantine"
        qdir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = qdir / f"quarantine_{stamp}.json"
        with path.open("w", encoding="utf-8") as f:
            json.dump(jobs_invalid, f, ensure_ascii=False, indent=2)
        logger.warning(f"Quarantined {len(jobs_invalid)} records -> {path.name}")
        return path
    except Exception as e:
        logger.error(f"Failed to write quarantine: {e}")
        raise
