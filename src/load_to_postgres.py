from sqlalchemy import create_engine
import pandas as pd

from src import config
from src.utils.logger import get_logger

logger = get_logger("load_to_postgres")


def get_engine():
    user = config.__dict__.get('PG_USER', 'postgres')
    password = config.__dict__.get('PG_PASSWORD', 'postgres')
    host = config.__dict__.get('PG_HOST', 'localhost')
    port = config.__dict__.get('PG_PORT', '5432')
    db = config.__dict__.get('PG_DB', 'jobpulse')
    url = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db}"
    return create_engine(url)


def load_gold_to_postgres():
    try:
        engine = get_engine()
        gold_files = {
            "gold_top_companies": config.GOLD_DIR / "top_companies.csv",
            "gold_top_skills": config.GOLD_DIR / "top_skills.csv",
            "gold_top_locations": config.GOLD_DIR / "top_locations.csv",
        }
        for table, path in gold_files.items():
            if path.exists():
                df = pd.read_csv(path)
                df.to_sql(table, engine, schema="gold", if_exists="replace", index=False)
                logger.info(f"Loaded {len(df)} rows into gold.{table}")
        return True
    except Exception as e:
        logger.error(f"Failed to load to postgres: {e}")
        raise


if __name__ == "__main__":
    load_gold_to_postgres()
