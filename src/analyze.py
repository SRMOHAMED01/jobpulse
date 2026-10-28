"""Étape 4 : calculer des KPI à partir de Silver et les sauver dans Gold."""
import pandas as pd

from src import config
from src.utils.logger import get_logger

logger = get_logger("analyze")


def top_companies(df, n=10):
    try:
        return df["company_name"].value_counts().head(n).rename_axis("company").reset_index(name="nb_offres")
    except Exception as e:
        logger.error(f"Error computing top companies: {e}")
        raise


def top_skills(df, n=15):
    try:
        skills = df["tags"].fillna("").str.split(",").explode().str.strip().str.lower()
        skills = skills[skills != ""]
        return skills.value_counts().head(n).rename_axis("skill").reset_index(name="nb_offres")
    except Exception as e:
        logger.error(f"Error computing top skills: {e}")
        raise


def top_locations(df, n=10):
    try:
        return (df["candidate_required_location"].value_counts().head(n)
                .rename_axis("location").reset_index(name="nb_offres"))
    except Exception as e:
        logger.error(f"Error computing top locations: {e}")
        raise


def run():
    try:
        silver_file = config.SILVER_DIR / "jobs_clean.csv"
        if not silver_file.exists():
            logger.error("jobs_clean.csv not found. Run transform.py first.")
            raise FileNotFoundError("jobs_clean.csv manquant : lance d'abord transform.py")
        
        logger.info(f"Reading {silver_file}")
        df = pd.read_csv(silver_file)
        logger.info(f"Loaded {len(df)} records for analysis")
        
        config.GOLD_DIR.mkdir(parents=True, exist_ok=True)

        top_companies(df).to_csv(config.GOLD_DIR / "top_companies.csv", index=False)
        logger.info("Generated top_companies.csv")
        
        top_skills(df).to_csv(config.GOLD_DIR / "top_skills.csv", index=False)
        logger.info("Generated top_skills.csv")
        
        top_locations(df).to_csv(config.GOLD_DIR / "top_locations.csv", index=False)
        logger.info("Generated top_locations.csv")

        logger.info("[analyze] Top compétences :")
        print(top_skills(df).head(5).to_string(index=False))
        return config.GOLD_DIR
    except Exception as e:
        logger.error(f"Analyze step failed: {e}")
        raise


if __name__ == "__main__":
    run()
