"""Cohort scoring job using PySpark, Iceberg, and MLflow."""

import os

import mlflow
from pyspark.sql import SparkSession, Window
from pyspark.sql import functions as F


def run_cohort_scoring(run_date: str, model_uri: str) -> dict[str, int]:
    """Compute cohort churn scores and persist daily results to Iceberg."""
    spark = SparkSession.builder.appName("cohort_scoring_pyspark").getOrCreate()
    spark.conf.set("spark.sql.shuffle.partitions", "2")
    mlflow.set_tracking_uri(os.environ["MLFLOW_TRACKING_URI"])

    features_df = spark.table("iceberg.features.customer_features").dropDuplicates()
    tx_df = spark.table("iceberg.raw.transactions").filter(
        F.to_date("event_timestamp") == F.lit(run_date)
    )

    joined_df = features_df.join(tx_df, on="customer_id", how="inner")
    win = Window.partitionBy("customer_id").orderBy(F.lit(1))
    dedup_df = joined_df.withColumn("rn", F.row_number().over(win)).filter(F.col("rn") == 1)

    predict_udf = mlflow.pyfunc.spark_udf(spark, model_uri=model_uri, result_type="double")
    scored_df = dedup_df.withColumn(
        "churn_score",
        predict_udf(F.struct("tx_count_30d", "total_spend_30d")),
    ).withColumn("inference_ts", F.current_timestamp())

    total_rows = scored_df.count()
    high_risk_rows = scored_df.filter(F.col("churn_score") >= 0.8).count()

    scored_df.select("customer_id", "churn_score", "inference_ts").write.mode(
        "overwrite"
    ).saveAsTable("iceberg.features.churn_predictions")

    return {"total_rows": total_rows, "high_risk_rows": high_risk_rows}
