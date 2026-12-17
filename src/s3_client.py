import boto3
import pandas as pd
import logging

from io import StringIO


BUCKET_NAME = "ecommerce-sales-data-pipeline-aleksandra-2026"
REGION = "eu-north-1"

logger = logging.getLogger("ecommerce_pipeline")


def get_s3_client():
    return boto3.client(
        "s3",
        region_name=REGION
    )


def list_files(prefix):
    s3 = get_s3_client()

    response = s3.list_objects_v2(
        Bucket=BUCKET_NAME,
        Prefix=prefix
    )

    files = response.get("Contents", [])

    for file in files:
        print(file["Key"])


def read_csv_from_s3(key):
    s3 = get_s3_client()

    logger.info(f"Reading file from S3: {key}")

    response = s3.get_object(
        Bucket=BUCKET_NAME,
        Key=key
    )

    csv_content = response["Body"].read().decode("utf-8")

    df = pd.read_csv(StringIO(csv_content))

    logger.info(f"Successfully loaded {key}: {len(df)} rows")

    return df


def write_csv_to_s3(df, key):
    s3 = get_s3_client()

    logger.info(f"Uploading file to S3: {key}")

    csv_buffer = StringIO()

    df.to_csv(
        csv_buffer,
        index=False
    )

    s3.put_object(
        Bucket=BUCKET_NAME,
        Key=key,
        Body=csv_buffer.getvalue()
    )

    logger.info(f"Successfully uploaded {key}: {len(df)} rows")