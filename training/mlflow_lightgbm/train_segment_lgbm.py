"""Segment-level LightGBM training script with MLflow tracking."""

import os

import lightgbm as lgb
import mlflow
import mlflow.lightgbm
import pandas as pd
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler


def train_segment_model(df: pd.DataFrame) -> str:
    """Train segment churn model and log metrics to MLflow."""
    os.environ["AWS_ACCESS_KEY_ID"] = "minioadmin"
    os.environ["AWS_SECRET_ACCESS_KEY"] = "minioadmin123456"
    os.environ["MLFLOW_S3_ENDPOINT_URL"] = "http://minio.ml-platform.svc.cluster.local:9000"

    mlflow.set_tracking_uri("http://mlflow.ml-platform.svc.cluster.local:5000")
    mlflow.set_experiment("segment_churn_training")

    y = df["is_churn"]
    x = df.drop(columns=["customer_id", "event_timestamp"])

    scaler = StandardScaler()
    x_scaled = pd.DataFrame(scaler.fit_transform(x), columns=x.columns)

    x_train, x_val, y_train, y_val = train_test_split(
        x_scaled, y, test_size=0.2, shuffle=True, random_state=42
    )

    run = mlflow.start_run(run_name="segment_lgbm_v1")
    params = {
        "objective": "binary",
        "metric": "rmse",
        "learning_rate": 0.05,
        "n_estimators": 200,
    }
    mlflow.log_params(params)

    model = lgb.LGBMClassifier(**params)
    model.fit(x_train, y_train)

    val_preds = model.predict_proba(x_val)[:, 1]
    mlflow.log_metric("val_auc", float(roc_auc_score(y_val, val_preds)))
    mlflow.lightgbm.log_model(model, artifact_path="model")
    return run.info.run_id
