"""Feast FeatureView definitions for customer segment metrics."""

from feast import Entity, FeatureView, Field, ValueType
from feast.infra.offline_stores.contrib.trino_offline_store.trino_source import (
    TrinoSource,
)
from feast.types import Int64, String

segment_user = Entity(
    name="user",
    join_keys=["user_id"],
    value_type=ValueType.STRING,
    description="User entity for segment features.",
)

segment_features_source = TrinoSource(
    name="segment_features_source",
    table="iceberg.features.customer_features",
    timestamp_field="feature_timestamp",
)

customer_segment_fv = FeatureView(
    name="customer_segment_features",
    entities=[segment_user],
    ttl=None,
    schema=[
        Field(name="avg_30d_spend", dtype=Int64),
        Field(name="merchant_category", dtype=String),
    ],
    online=True,
    source=segment_features_source,
)
