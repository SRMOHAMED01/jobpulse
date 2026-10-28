"""Lance les 4 étapes dans l'ordre : python -m src.pipeline"""
import logging

from src import analyze, extract, load, transform
from src.utils.logger import get_logger

logger = get_logger("pipeline")


def main(with_load=True):
    logger.info("Starting JobPulse pipeline")
    try:
        extract.run()
        transform.run()
        analyze.run()
        if with_load:
            logger.info("Loading to data lake (MinIO)")
            load.run()
        logger.info("Pipeline completed successfully")
    except Exception as e:
        logger.error(f"Pipeline failed: {e}")
        raise


if __name__ == "__main__":
    main()
