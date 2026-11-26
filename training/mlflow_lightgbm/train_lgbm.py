"""Static mock LightGBM training pipeline with Feast + MLflow tracking/registry."""

import os
from typing import Tuple

import lightgbm as lgb
import mlflow
import mlflow.lightgbm
import pandas as pd
from feast import FeatureStore
from mlflow.models import infer_signature
from sklearn.metrics import roc_auc_score

FEATURE_COLS = ["tx_count_30d", "total_spend_30d", "avg_30d_spend"]
TARGET_COL = "is_churn"
MODEL_NAME = "customer_churn_lgbm"


def load_training_dataset(
    store: FeatureStore, entity_df: pd.DataFrame
) -> pd.DataFrame:
    """Retrieve point-in-time correct historical features from Feast."""
    features = [f"customer_behavior_features:{col}" for col in FEATURE_COLS]
    training_df = store.get_historical_features(
        entity_df=entity_df,
        features=features,
    ).to_df()
    return training_df.sort_values("event_timestamp").reset_index(drop=True)


def time_based_split(
    df: pd.DataFrame, train_frac: float = 0.8
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
    """Chronological split to avoid temporal data leakage."""
    split_idx = int(len(df) * train_frac)
    train_df = df.iloc[:split_idx]
    val_df = df.iloc[split_idx:]
    return (
        train_df[FEATURE_COLS],
        val_df[FEATURE_COLS],
        train_df[TARGET_COL],
        val_df[TARGET_COL],
    )


def train_and_register(entity_df: pd.DataFrame) -> str:
    """Train LightGBM classifier and log model/metrics to MLflow + MinIO."""
    mlflow.set_tracking_uri(os.environ["MLFLOW_TRACKING_URI"])
    mlflow.set_experiment("customer_churn_training")

    store = FeatureStore(repo_path=os.environ.get("FEAST_REPO_PATH", "feature_store/feast"))
    df = load_training_dataset(store, entity_df)
    x_train, x_val, y_train, y_val = time_based_split(df)

    params = {
        "objective": "binary",
        "metric": "auc",
        "learning_rate": 0.05,
        "num_leaves": 31,
        "random_state": 42,
        "n_estimators": 300,
    }

    with mlflow.start_run(run_name="lgbm_churn_baseline") as run:
        mlflow.log_params(params)

        model = lgb.LGBMClassifier(**params)
        model.fit(
            x_train,
            y_train,
            eval_set=[(x_val, y_val)],
            callbacks=[lgb.early_stopping(stopping_rounds=30, verbose=False)],
        )

        val_preds = model.predict_proba(x_val)[:, 1]
        val_auc = roc_auc_score(y_val, val_preds)
        mlflow.log_metric("val_auc", float(val_auc))

        importance = dict(zip(FEATURE_COLS, model.feature_importances_.tolist()))
        mlflow.log_dict(importance, "feature_importance.json")

        signature = infer_signature(x_train, model.predict_proba(x_train)[:, 1])
        mlflow.lightgbm.log_model(
            lgb_model=model,
            artifact_path="model",
            signature=signature,
            registered_model_name=MODEL_NAME,
        )
        return run.info.run_id
