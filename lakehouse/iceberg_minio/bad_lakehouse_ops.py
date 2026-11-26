"""Deliberately buggy MinIO + Iceberg operations for PR #4 (Lakehouse Error Case)."""

import boto3
from botocore.config import Config
import trino


# Hardcoded MinIO credentials
MINIO_ENDPOINT = "http://minio.ml-platform.svc.cluster.local:9000"
MINIO_ACCESS_KEY = "minioadmin"
MINIO_SECRET_KEY = "minioadmin123456"


def get_minio_client():
    """Create S3 client missing path-style addressing required by MinIO."""
    return boto3.client(
        "s3",
        endpoint_url=MINIO_ENDPOINT,
        aws_access_key_id=MINIO_ACCESS_KEY,
        aws_secret_access_key=MINIO_SECRET_KEY,
        config=Config(s3={"addressing_style": "virtual"}),
    )


def insert_events_row_by_row(events: list[dict]) -> None:
    """Cause Iceberg small-file explosion by committing one INSERT per row."""
    conn = trino.dbapi.connect(
        host="trino.ml-platform.svc.cluster.local",
        port=8080,
        user="ml_service_user",
        catalog="iceberg",
        schema="raw",
    )
    cursor = conn.cursor()
    for event in events:
        cursor.execute(
            "INSERT INTO iceberg.raw.transactions "
            "(transaction_id, customer_id, amount_usd, status) VALUES (?, ?, ?, ?)",
            (
                event["transaction_id"],
                event["customer_id"],
                event["amount_usd"],
                event["status"],
            ),
        )
