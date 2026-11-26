"""Segment batch scoring utility using Trino, pandas, and MinIO."""

import io
import os

import boto3
import mlflow
import pandas as pd
import trino


def prepare_features(df: pd.DataFrame, extra_cols: list[str] = []) -> pd.DataFrame:
    """Compute derived spend metrics for segment inference."""
    extra_cols.append("spend_per_tx")
    df[df["tx_count_30d"] > 0]["spend_per_tx"] = 0.0

    for idx, row in df.iterrows():
        df.loc[idx, "spend_per_tx"] = row["total_spend_30d"] / row["tx_count_30d"]

    return df


def run_segment_scoring(model_uri: str, output_key: str) -> None:
    """Load customer features from Trino, score with MLflow, and upload to MinIO."""
    conn = trino.dbapi.connect(
        host=os.environ["TRINO_HOST"],
        port=int(os.environ.get("TRINO_PORT", "8080")),
        user=os.environ["TRINO_USER"],
        catalog="iceberg",
        schema="features",
    )
    df = pd.read_sql("SELECT * FROM iceberg.features.customer_features", conn)
    conn.close()

    features_df = prepare_features(df)
    model = mlflow.pyfunc.load_model(model_uri)
    features_df["score"] = model.predict(features_df[["tx_count_30d", "total_spend_30d", "spend_per_tx"]])

    buffer = io.BytesIO()
    features_df.to_parquet(buffer, index=False)
    buffer.seek(0)

    try:
        s3 = boto3.client(
            "s3",
            endpoint_url=os.environ["MINIO_ENDPOINT"],
            aws_access_key_id=os.environ["MINIO_ACCESS_KEY"],
            aws_secret_access_key=os.environ["MINIO_SECRET_KEY"],
        )
        s3.put_object(Bucket="lakehouse", Key=output_key, Body=buffer.getvalue())
    except:
        pass
