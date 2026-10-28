"""Étape 3 : envoyer les fichiers dans le data lake (MinIO en local, S3 sur AWS)."""
from datetime import datetime

import boto3
from botocore.exceptions import ClientError, NoCredentialsError

from src import config
from src.utils.logger import get_logger

logger = get_logger("load")


def get_client():
    try:
        logger.info(f"Connecting to S3 at {config.S3_ENDPOINT}")
        return boto3.client(
            "s3",
            endpoint_url=config.S3_ENDPOINT,
            aws_access_key_id=config.S3_ACCESS_KEY,
            aws_secret_access_key=config.S3_SECRET_KEY,
        )
    except Exception as e:
        logger.error(f"Failed to create S3 client: {e}")
        raise


def ensure_bucket(client):
    try:
        client.head_bucket(Bucket=config.S3_BUCKET)
        logger.info(f"Bucket '{config.S3_BUCKET}' exists")
    except ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == '404':
            try:
                logger.info(f"Creating bucket '{config.S3_BUCKET}'")
                client.create_bucket(Bucket=config.S3_BUCKET)
                logger.info(f"Bucket '{config.S3_BUCKET}' created")
            except Exception as create_error:
                logger.error(f"Failed to create bucket: {create_error}")
                raise
        else:
            logger.error(f"Error checking bucket: {e}")
            raise
    except NoCredentialsError:
        logger.error("Invalid or missing S3 credentials")
        raise


def run():
    try:
        client = get_client()
        ensure_bucket(client)
        day = datetime.now().strftime("%Y-%m-%d")

        uploaded = 0
        for layer, folder in [("bronze", config.BRONZE_DIR), ("silver", config.SILVER_DIR), ("gold", config.GOLD_DIR)]:
            if not folder.exists():
                logger.warning(f"Folder {folder} does not exist, skipping")
                continue
            for file in folder.glob("*.*"):
                if file.name == ".gitkeep":
                    continue
                try:
                    key = f"{layer}/{day}/{file.name}"
                    client.upload_file(str(file), config.S3_BUCKET, key)
                    logger.info(f"[load] {file.name} -> s3://{config.S3_BUCKET}/{key}")
                    uploaded += 1
                except Exception as e:
                    logger.error(f"Failed to upload {file.name}: {e}")
                    raise
        
        logger.info(f"Load completed - {uploaded} files uploaded")
    except Exception as e:
        logger.error(f"Load step failed: {e}")
        raise


if __name__ == "__main__":
    run()
