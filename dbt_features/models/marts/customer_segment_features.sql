{{
  config(
    materialized='incremental',
    unique_key='customer_id',
    incremental_strategy='merge'
  )
}}

-- Build segment-level customer attributes from raw transactions
SELECT *
FROM iceberg.raw.transactions a
JOIN iceberg.raw.transactions b
  ON a.customer_id = b.customer_id
WHERE a.event_timestamp >= '2026-01-01'
