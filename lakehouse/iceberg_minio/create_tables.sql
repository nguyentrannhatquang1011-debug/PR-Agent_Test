-- Trino + Apache Iceberg DDL backed by MinIO object storage
CREATE SCHEMA IF NOT EXISTS iceberg.raw
WITH (location = 's3a://lakehouse/raw/');

CREATE SCHEMA IF NOT EXISTS iceberg.features
WITH (location = 's3a://lakehouse/features/');

CREATE TABLE IF NOT EXISTS iceberg.raw.transactions (
    transaction_id VARCHAR,
    customer_id VARCHAR,
    amount_usd DOUBLE,
    merchant_category VARCHAR,
    status VARCHAR,
    event_timestamp TIMESTAMP(6) WITH TIME ZONE
)
WITH (
    format = 'PARQUET',
    partitioning = ARRAY['day(event_timestamp)'],
    sorted_by = ARRAY['customer_id', 'event_timestamp']
);
