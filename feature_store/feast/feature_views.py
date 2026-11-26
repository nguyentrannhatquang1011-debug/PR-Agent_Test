from datetime import timedelta

from feast import FeatureView, Field
from feast.infra.offline_stores.contrib.trino_offline_store.trino_source import (
    TrinoSource,
)
from feast.types import Float32, Int64

from feature_store.feast.entities import customer

customer_features_source = TrinoSource(
    name="customer_features_source",
    table="iceberg.features.customer_features",
    timestamp_field="feature_timestamp",
)

customer_behavior_fv = FeatureView(
    name="customer_behavior_features",
    entities=[customer],
    ttl=timedelta(days=30),
    schema=[
        Field(name="tx_count_30d", dtype=Int64),
        Field(name="total_spend_30d", dtype=Float32),
        Field(name="avg_30d_spend", dtype=Float32),
    ],
    online=True,
    source=customer_features_source,
    tags={"team": "ml-platform", "source": "dbt"},
)
