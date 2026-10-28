import json
from datetime import datetime
from pathlib import Path

import pandas as pd

from src import config
from src.utils.logger import get_logger

logger = get_logger("quality_report")


def generate_report():
    """Generate data quality report in JSON format."""
    try:
        report = {
            "run_at": datetime.now().isoformat(),
            "rows_bronze": 0,
            "rows_silver": 0,
            "duplicates_removed": 0,
            "quarantined": 0,
            "completeness_%": 0.0,
            "files": {}
        }
        
        # Count bronze files
        bronze_files = list(config.BRONZE_DIR.glob("jobs_*.json"))
        if bronze_files:
            latest = sorted(bronze_files)[-1]
            try:
                raw = json.loads(latest.read_text(encoding="utf-8"))
                if isinstance(raw, dict):
                    report["rows_bronze"] = len(raw.get("jobs", []))
                elif isinstance(raw, list):
                    report["rows_bronze"] = len(raw)
                report["files"]["bronze_latest"] = latest.name
            except Exception as e:
                logger.warning(f"Could not read bronze file: {e}")
        
        # Count silver
        silver_file = config.SILVER_DIR / "jobs_clean.csv"
        if silver_file.exists():
            df = pd.read_csv(silver_file)
            report["rows_silver"] = len(df)
            report["files"]["silver"] = silver_file.name
            # Calculate completeness
            if len(df) > 0:
                total_cells = df.size
                null_cells = df.isna().sum().sum()
                report["completeness_%"] = round((1 - null_cells / total_cells) * 100, 2)
        
        # Count quarantined
        qdir = config.BASE_DIR / "data" / "quarantine"
        if qdir.exists():
            qfiles = list(qdir.glob("quarantine_*.json"))
            total_q = 0
            for qf in qfiles:
                try:
                    qdata = json.loads(qf.read_text(encoding="utf-8"))
                    total_q += len(qdata) if isinstance(qdata, list) else 0
                except:
                    pass
            report["quarantined"] = total_q
            if qfiles:
                report["files"]["quarantine_latest"] = sorted(qfiles)[-1].name
        
        if report["rows_bronze"] > 0 and report["rows_silver"] >= 0:
            report["duplicates_removed"] = max(0, report["rows_bronze"] - report["rows_silver"] - report["quarantined"])
        
        # Save report
        config.GOLD_DIR.mkdir(parents=True, exist_ok=True)
        report_path = config.GOLD_DIR / "data_quality_report.json"
        with report_path.open("w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Quality report generated: {report_path.name}")
        logger.info(f"Bronze: {report['rows_bronze']} | Silver: {report['rows_silver']} | Quarantined: {report['quarantined']} | Completeness: {report['completeness_%']}%")
        return report_path, report
    except Exception as e:
        logger.error(f"Failed to generate quality report: {e}")
        raise
