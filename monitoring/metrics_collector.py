import json
from datetime import datetime
from pathlib import Path

from src import config
from src.utils.logger import get_logger

logger = get_logger("metrics")


class MetricsCollector:
    def __init__(self):
        self.metrics_dir = config.BASE_DIR / "monitoring"
        self.metrics_dir.mkdir(parents=True, exist_ok=True)
        self.history_file = self.metrics_dir / "run_history.json"
        self.start_time = None
        self.metrics = {}

    def start(self, source="api"):
        self.start_time = datetime.now()
        self.metrics = {
            "pipeline_id": self.start_time.strftime("%Y%m%d_%H%M%S"),
            "start_time": self.start_time.isoformat(),
            "source_used": source,
            "status": "running"
        }
        logger.info(f"Metrics collection started: {self.metrics['pipeline_id']}")

    def record_counts(self, bronze=0, silver=0, gold=0):
        self.metrics["rows_bronze"] = bronze
        self.metrics["rows_silver"] = silver
        self.metrics["rows_gold"] = gold

    def end(self, status="success"):
        if self.start_time:
            end_time = datetime.now()
            self.metrics["end_time"] = end_time.isoformat()
            self.metrics["duration_sec"] = round((end_time - self.start_time).total_seconds(), 2)
            self.metrics["status"] = status
            self._save()
            logger.info(f"Pipeline metrics saved: duration {self.metrics['duration_sec']}s, status {status}")

    def _save(self):
        history = []
        if self.history_file.exists():
            try:
                history = json.loads(self.history_file.read_text(encoding="utf-8"))
            except:
                history = []
        history.append(self.metrics)
        self.history_file.write_text(json.dumps(history, ensure_ascii=False, indent=2), encoding="utf-8")
        logger.info(f"Run history updated: {self.history_file}")


collector = MetricsCollector()
