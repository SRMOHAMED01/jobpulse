import json
import os
from datetime import datetime
from typing import Dict, Any

from kafka import KafkaProducer
from dotenv import load_dotenv

from src.utils.logger import get_logger
from src import quality

load_dotenv()

logger = get_logger("kafka_producer")


class JobKafkaProducer:
    def __init__(self):
        self.bootstrap_servers = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
        self.topic = os.getenv("KAFKA_TOPIC_RAW", "raw_jobs")
        try:
            self.producer = KafkaProducer(
                bootstrap_servers=self.bootstrap_servers,
                value_serializer=lambda v: json.dumps(v, ensure_ascii=False).encode("utf-8"),
                key_serializer=lambda k: k.encode("utf-8") if k else None,
                acks="all",
                retries=3,
            )
            logger.info(f"Kafka producer connected to {self.bootstrap_servers}, topic={self.topic}")
        except Exception as e:
            logger.error(f"Failed to create Kafka producer: {e}")
            raise

    def publish_job(self, job: Dict[str, Any]):
        try:
            job_hash = quality.compute_hash(job)
            job["job_hash"] = job_hash
            job["published_at"] = datetime.now().isoformat()
            key = job_hash
            future = self.producer.send(self.topic, key=key, value=job)
            future.get(timeout=10)
            logger.debug(f"Published job {job_hash[:8]} to {self.topic}")
            return True
        except Exception as e:
            logger.error(f"Failed to publish job: {e}")
            raise

    def publish_jobs(self, jobs):
        count = 0
        for job in jobs:
            try:
                self.publish_job(job)
                count += 1
            except Exception as e:
                logger.warning(f"Skipped job due to error: {e}")
        self.flush()
        logger.info(f"Published {count}/{len(jobs)} jobs to Kafka")
        return count

    def flush(self):
        self.producer.flush()


producer = JobKafkaProducer()
