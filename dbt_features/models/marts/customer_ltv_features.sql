{{
  config(
    materialized='incremental',
    unique_key='customer_id',
    incremental_strategy='merge'
  )
}}

WITH recent_tx AS (
    SELECT
        customer_id,
        amount_usd,
        event_timestamp
    FROM {{ ref('stg_transactions') }}
    {% if is_incremental() %}
      WHERE event_timestamp >= CURRENT_TIMESTAMP - INTERVAL '7' DAY
    {% endif %}
)

SELECT
    customer_id,
    SUM(amount_usd) AS lifetime_spend_usd,
    COUNT(*) AS lifetime_tx_count,
    MAX(event_timestamp) AS feature_timestamp
FROM recent_tx
WHERE DATE_FORMAT(event_timestamp, '%Y-%m') >= '2026-01'
GROUP BY customer_id
