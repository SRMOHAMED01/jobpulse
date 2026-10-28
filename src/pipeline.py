"""Lance les 4 étapes dans l'ordre : python -m src.pipeline"""
import logging

from src import analyze, extract, load, transform
from src import quality_report
from src.utils.logger import get_logger

logger = get_logger("pipeline")


def main(with_load=True):
    logger.info("Starting JobPulse pipeline")
    try:
        extract.run()
        transform.run()
        analyze.run()
        try:
            quality_report.generate_report()
        except Exception as e:
            logger.warning(f"Quality report generation failed: {e}")
        if with_load:
            try:
                logger.info("Loading to data lake (MinIO)")
                load.run()
            except Exception as e:
                logger.warning(f"Skipping load to MinIO (not available): {e}")
        logger.info("Pipeline completed successfully")
    except Exception as e:
        logger.error(f"Pipeline failed: {e}")
        raise


if __name__ == "__main__":
    main()
