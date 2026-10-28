"""Run Kafka ingestion (Scrapy -> Kafka or direct)"""
import argparse
import sys
from pathlib import Path

from src.utils.logger import get_logger

logger = get_logger("run_kafka_ingestion")


def run_producer():
    logger.info("Starting Kafka producer mode - run scrapy spiders")
    try:
        from src import run_scrapy
        run_scrapy.run_all()
    except Exception as e:
        logger.error(f"Producer failed: {e}")
        raise


def run_consumer(max_messages=1000):
    logger.info("Starting Kafka consumer mode")
    try:
        from ingestion.kafka_consumer import JobKafkaConsumer
        consumer = JobKafkaConsumer()
        return consumer.consume_to_bronze(max_messages)
    except Exception as e:
        logger.error(f"Consumer failed: {e}")
        raise


def run_both():
    logger.info("Starting both producer and consumer")
    import threading
    import time
    t = threading.Thread(target=run_consumer, args=(1000,))
    t.start()
    time.sleep(2)
    run_producer()
    t.join(timeout=30)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="JobPulse Kafka Ingestion")
    parser.add_argument("--mode", choices=["producer", "consumer", "both"], default="both")
    parser.add_argument("--max-messages", type=int, default=1000)
    args = parser.parse_args()
    
    if args.mode == "producer":
        run_producer()
    elif args.mode == "consumer":
        run_consumer(args.max_messages)
    else:
        run_both()
