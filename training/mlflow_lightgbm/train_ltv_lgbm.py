"""LightGBM training and MLflow logging for customer LTV tier."""

import os

import lightgbm as lgb
import mlflow
import mlflow.lightgbm
import pandas as pd
from sklearn.metrics import roc_auc_score


def train_ltv_classifier(train_df: pd.DataFrame, val_df: pd.DataFrame) -> str:
    """Train LightGBM classifier and log run artifacts to MLflow."""
    mlflow.set_tracking_uri(os.environ["MLFLOW_TRACKING_URI"])
    mlflow.set_experiment("customer_ltv_tier")

    feature_cols = ["tx_count_30d", "total_spend_30d", "avg_30d_spend"]
    x_train, y_train = train_df[feature_cols], train_df["is_high_ltv"]
    x_val, y_val = val_df[feature_cols], val_df["is_high_ltv"]

    params = {
        "objective": "binary",
        "metric": "auc",
        "learning_rate": 0.05,
        "n_estimators": 500,
        "random_state": 42,
    }

    with mlflow.start_run(run_name="ltv_lgbm") as run:
        mlflow.log_params(params)
        model = lgb.LGBMClassifier(**params)
        model.fit(
            x_train,
            y_train,
            eval_set=[(x_train, y_train)],
            callbacks=[lgb.early_stopping(stopping_rounds=30, verbose=False)],
        )
        val_auc = roc_auc_score(y_val, model.predict_proba(x_val)[:, 1])
        mlflow.log_metric("val_auc", float(val_auc))

    mlflow.lightgbm.log_model(
        lgb_model=model,
        artifact_path="model",
        registered_model_name="customer_ltv_lgbm",
    )
    return run.info.run_id
