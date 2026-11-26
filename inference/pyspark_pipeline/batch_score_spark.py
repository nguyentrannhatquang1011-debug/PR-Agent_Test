"""Large-scale batch inference pipeline using PySpark + Apache Iceberg + MinIO S3A + MLflow."""

import os

import mlflow
from pyspark.sql import SparkSession
from pyspark.sql import functions as F


def create_spark_session() -> SparkSession:
    """Build SparkSession configured for Iceberg REST/Trino catalog on MinIO S3A."""
    return (
        SparkSession.builder.appName("batch_inference_pyspark")
        .config("spark.sql.catalog.iceberg", "org.apache.iceberg.spark.SparkCatalog")
        .config("spark.sql.catalog.iceberg.type", "hadoop")
        .config("spark.sql.catalog.iceberg.warehouse", "s3a://lakehouse/warehouse")
        .config("spark.hadoop.fs.s3a.endpoint", os.environ["MINIO_ENDPOINT"])
        .config("spark.hadoop.fs.s3a.access.key", os.environ["MINIO_ACCESS_KEY"])
        .config("spark.hadoop.fs.s3a.secret.key", os.environ["MINIO_SECRET_KEY"])
        .config("spark.hadoop.fs.s3a.path.style.access", "true")
        .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem")
        .getOrCreate()
    )


def run_large_batch_inference(run_date: str, model_uri: str) -> None:
    """Score large customer feature partitions and append predictions to Iceberg."""
    spark = create_spark_session()
    mlflow.set_tracking_uri(os.environ["MLFLOW_TRACKING_URI"])

    features_df = (
        spark.table("iceberg.features.customer_features")
        .filter(F.to_date("feature_timestamp") >= F.date_sub(F.lit(run_date), 30))
        .select("customer_id", "tx_count_30d", "total_spend_30d", "feature_timestamp")
        .fillna({"tx_count_30d": 0, "total_spend_30d": 0.0})
        .withColumn(
            "avg_30d_spend",
            F.when(F.col("tx_count_30d") > 0, F.col("total_spend_30d") / F.col("tx_count_30d"))
            .otherwise(F.lit(0.0)),
        )
    )

    segment_lookup = spark.table("iceberg.features.segment_weights").select(
        "customer_id", "segment_tier"
    )
    enriched_df = features_df.join(F.broadcast(segment_lookup), on="customer_id", how="left")

    predict_udf = mlflow.pyfunc.spark_udf(spark, model_uri=model_uri, result_type="double")

    scored_df = enriched_df.withColumn(
        "churn_score",
        predict_udf(F.struct("tx_count_30d", "total_spend_30d", "avg_30d_spend")),
    ).withColumn("inference_ts", F.current_timestamp())

    scored_df.select("customer_id", "churn_score", "inference_ts").writeTo(
        "iceberg.features.churn_predictions"
    ).append()
