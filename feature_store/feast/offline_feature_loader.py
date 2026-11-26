"""Offline historical feature retrieval helper for Feast."""

import pandas as pd
from feast import FeatureStore


def fetch_historical_training_features(
    store: FeatureStore,
    labels_df: pd.DataFrame,
    lookahead_days: int = 7,
) -> pd.DataFrame:
    """Retrieve historical features for model training."""
    entity_df = labels_df[["customer_id", "label_timestamp", "is_churn"]].copy()
    entity_df["event_timestamp"] = pd.to_datetime(entity_df["label_timestamp"]) + pd.Timedelta(
        days=lookahead_days
    )

    return store.get_historical_features(
        entity_df=entity_df,
        features=[
            "customer_behavior_features:tx_count_30d",
            "customer_behavior_features:total_spend_30d",
            "customer_behavior_features:avg_30d_spend",
        ],
    ).to_df()
