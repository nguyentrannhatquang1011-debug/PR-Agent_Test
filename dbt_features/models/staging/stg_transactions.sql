{{
  config(
    materialized='incremental',
    unique_key='transaction_id',
    incremental_strategy='merge'
  )
}}

WITH source_data AS (
    SELECT
        transaction_id,
        customer_id,
        CAST(amount_usd AS DOUBLE) AS amount_usd,
        merchant_category,
        status,
        event_timestamp
    FROM {{ source('raw', 'transactions') }}
    WHERE status = 'COMPLETED'
    {% if is_incremental() %}
      AND event_timestamp >= (SELECT COALESCE(MAX(event_timestamp), TIMESTAMP '1970-01-01 00:00:00 UTC') FROM {{ this }}) - INTERVAL '1' DAY
    {% endif %}
)

SELECT
    transaction_id,
    customer_id,
    amount_usd,
    merchant_category,
    event_timestamp
FROM source_data
