import json
from datetime import datetime
from pathlib import Path

from src import config
from src.utils.logger import get_logger

logger = get_logger("scrapy_pipelines")


class CleanPipeline:
    def process_item(self, item, spider):
        if item.get("title"):
            item["title"] = str(item["title"]).strip()
        if item.get("company_name"):
            item["company_name"] = str(item["company_name"]).strip()
        if item.get("location"):
            item["location"] = str(item["location"]).strip()
        if item.get("salary"):
            item["salary"] = str(item["salary"]).strip()
        item["collected_at"] = datetime.now().isoformat()
        item["source"] = spider.name
        return item


class ValidatePipeline:
    def process_item(self, item, spider):
        required = ["title", "company_name", "url"]
        for r in required:
            if not item.get(r):
                logger.warning(f"Dropping item missing {r} from {spider.name}")
                raise Exception(f"Missing required field: {r}")
        return item


class BronzePipeline:
    def open_spider(self, spider):
        self.items = []
        self.started_at = datetime.now()

    def process_item(self, item, spider):
        self.items.append(dict(item))
        return item

    def close_spider(self, spider):
        try:
            out_dir = config.BASE_DIR / "data" / "bronze" / "scrapy"
            out_dir.mkdir(parents=True, exist_ok=True)
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            path = out_dir / f"jobs_{spider.name}_{stamp}.jsonl"
            with path.open("w", encoding="utf-8") as f:
                for it in self.items:
                    f.write(json.dumps(it, ensure_ascii=False) + "\n")
            logger.info(f"[scrapy:{spider.name}] {len(self.items)} items -> {path.name}")
            
            # Write metadata
            meta = {
                "source": spider.name,
                "items_scraped": len(self.items),
                "started_at": self.started_at.isoformat(),
                "finished_at": datetime.now().isoformat(),
                "duration_seconds": (datetime.now() - self.started_at).total_seconds(),
                "output_file": str(path)
            }
            meta_path = out_dir / f"ingestion_metadata_{spider.name}_{stamp}.json"
            meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
            logger.info(f"Metadata saved: {meta_path.name}")
        except Exception as e:
            logger.error(f"Failed to write bronze: {e}")
            raise
