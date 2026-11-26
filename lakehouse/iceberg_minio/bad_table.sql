-- Deliberately buggy Iceberg + MinIO SQL for PR #4 (Lakehouse Error Case)

-- Bug 1: Partitioning on high-cardinality transaction_id creates millions of tiny partitions/files
CREATE TABLE IF NOT EXISTS iceberg.raw.bad_transactions_partitioned (
    transaction_id VARCHAR,
    customer_id VARCHAR,
    amount_usd DOUBLE,
    event_timestamp TIMESTAMP(6) WITH TIME ZONE
)
WITH (
    format = 'PARQUET',
    partitioning = ARRAY['transaction_id']
);

-- Bug 2: Unbounded DELETE without any partition predicate (full table rewrite / scan)
DELETE FROM iceberg.raw.transactions
WHERE status = 'FAILED';
