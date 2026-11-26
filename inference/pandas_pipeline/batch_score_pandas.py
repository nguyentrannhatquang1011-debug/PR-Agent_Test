"""Small-to-medium batch inference pipeline using Feast + Trino + MLflow + pandas -> MinIO."""

import io
import os
from datetime import datetime, timezone
from typing import List

import boto3
import mlflow
import pandas as pd
import trino
from feast import FeatureStore

FEATURE_COLS: List[str] = ["tx_count_30d", "total_spend_30d", "avg_30d_spend"]


def fetch_active_customers(as_of_date: str) -> pd.DataFrame:
    """Query active customer IDs from Trino/Iceberg using parameterized SQL."""
    conn = trino.dbapi.connect(
        host=os.environ["TRINO_HOST"],
        port=int(os.environ.get("TRINO_PORT", "8080")),
        user=os.environ["TRINO_USER"],
        catalog=os.environ.get("TRINO_CATALOG", "iceberg"),
        schema=os.environ.get("TRINO_SCHEMA", "features"),
    )
    try:
        cursor = conn.cursor()
        try:
            query = """
                SELECT DISTINCT customer_id, CAST(? AS TIMESTAMP) AS event_timestamp
                FROM iceberg.features.customer_features
                WHERE feature_timestamp >= CAST(? AS TIMESTAMP) - INTERVAL '30' DAY
            """
            cursor.execute(query, (as_of_date, as_of_date))
            rows = cursor.fetchall()
            return pd.DataFrame(rows, columns=["customer_id", "event_timestamp"])
        finally:
            cursor.close()
    finally:
        conn.close()


def score_batch_pandas(as_of_date: str, model_uri: str) -> str:
    """Fetch Feast features, score with MLflow LightGBM model, and write Parquet to MinIO."""
    mlflow.set_tracking_uri(os.environ["MLFLOW_TRACKING_URI"])
    store = FeatureStore(repo_path=os.environ.get("FEAST_REPO_PATH", "feature_store/feast"))

    entity_df = fetch_active_customers(as_of_date)
    if entity_df.empty:
        raise ValueError(f"No active customers found for as_of_date={as_of_date}")

    feature_refs = [f"customer_behavior_features:{col}" for col in FEATURE_COLS]
    features_df = store.get_historical_features(
        entity_df=entity_df,
        features=feature_refs,
    ).to_df()

    model = mlflow.pyfunc.load_model(model_uri)
    x_infer = features_df[FEATURE_COLS].fillna(0.0).copy()
    x_infer["avg_30d_spend"] = x_infer["avg_30d_spend"].clip(lower=0.0, upper=10000.0)

    scored_df = pd.DataFrame(
        {
            "customer_id": features_df["customer_id"],
            "churn_score": model.predict(x_infer),
            "scored_at": datetime.now(timezone.utc).isoformat(),
        }
    )

    buffer = io.BytesIO()
    scored_df.to_parquet(buffer, index=False)
    buffer.seek(0)

    s3 = boto3.client(
        "s3",
        endpoint_url=os.environ["MINIO_ENDPOINT"],
        aws_access_key_id=os.environ["MINIO_ACCESS_KEY"],
        aws_secret_access_key=os.environ["MINIO_SECRET_KEY"],
    )
    output_key = f"predictions/churn/dt={as_of_date[:10]}/scores.parquet"
    s3.put_object(
        Bucket=os.environ.get("MINIO_BUCKET", "lakehouse"),
        Key=output_key,
        Body=buffer.getvalue(),
    )
    return output_key
