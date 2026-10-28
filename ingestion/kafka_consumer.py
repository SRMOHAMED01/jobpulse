import json
import os
import uuid
from datetime import datetime
from pathlib import Path

from kafka import KafkaConsumer
from dotenv import load_dotenv

from src import config
from src.utils.logger import get_logger

load_dotenv()

logger = get_logger("kafka_consumer")


class JobKafkaConsumer:
    def __init__(self):
        self.bootstrap_servers = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
        self.topic = os.getenv("KAFKA_TOPIC_RAW", "raw_jobs")
        self.group_id = os.getenv("KAFKA_GROUP_ID", "jobpulse-consumer")
        try:
            self.consumer = KafkaConsumer(
                self.topic,
                bootstrap_servers=self.bootstrap_servers,
                group_id=self.group_id,
                auto_offset_reset="earliest",
                enable_auto_commit=True,
                value_deserializer=lambda m: json.loads(m.decode("utf-8")),
                consumer_timeout_ms=5000,
            )
            logger.info(f"Kafka consumer connected to {self.bootstrap_servers}, topic={self.topic}")
        except Exception as e:
            logger.error(f"Failed to create Kafka consumer: {e}")
            raise

    def consume_to_bronze(self, max_messages=1000):
        out_dir = config.BASE_DIR / "data" / "bronze" / "kafka"
        out_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = out_dir / f"jobs_kafka_{stamp}.jsonl"
        
        count = 0
        with path.open("w", encoding="utf-8") as f:
            for message in self.consumer:
                try:
                    job = message.value
                    job["event_id"] = str(uuid.uuid4())
                    job["consumed_at"] = datetime.now().isoformat()
                    f.write(json.dumps(job, ensure_ascii=False) + "\n")
                    count += 1
                    if count >= max_messages:
                        break
                except Exception as e:
                    logger.warning(f"Error processing message: {e}")
        
        logger.info(f"[kafka] Consumed {count} messages -> {path.name}")
        
        meta = {
            "source": "kafka",
            "topic": self.topic,
            "items_consumed": count,
            "consumed_at": datetime.now().isoformat(),
            "output_file": str(path)
        }
        meta_path = out_dir / f"kafka_metadata_{stamp}.json"
        meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        return path, count


if __name__ == "__main__":
    consumer = JobKafkaConsumer()
    consumer.consume_to_bronze()
