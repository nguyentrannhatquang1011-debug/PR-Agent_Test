-- Periodic Apache Iceberg table maintenance on MinIO via Trino
-- 1. Compact small Parquet files into target 256MB-512MB files
ALTER TABLE iceberg.features.customer_features
EXECUTE optimize(file_size_threshold => '256MB');

-- 2. Expire snapshots older than 7 days to reclaim MinIO storage
ALTER TABLE iceberg.features.customer_features
EXECUTE expire_snapshots(retention_threshold => '7d');

-- 3. Remove orphan files not referenced by any valid snapshot
ALTER TABLE iceberg.features.customer_features
EXECUTE remove_orphan_files(retention_threshold => '7d');

-- 4. Compact and clean up churn_predictions Iceberg table on MinIO
ALTER TABLE iceberg.features.churn_predictions
EXECUTE optimize(file_size_threshold => '256MB');

ALTER TABLE iceberg.features.churn_predictions
EXECUTE expire_snapshots(retention_threshold => '7d');

ALTER TABLE iceberg.features.churn_predictions
EXECUTE remove_orphan_files(retention_threshold => '7d');
