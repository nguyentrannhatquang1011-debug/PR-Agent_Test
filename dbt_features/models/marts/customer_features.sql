{{
  config(
    materialized='incremental',
    unique_key='customer_id',
    incremental_strategy='merge',
    properties={
      "partitioning": "ARRAY['day(feature_timestamp)']"
    }
  )
}}

WITH tx AS (
    SELECT
        customer_id,
        amount_usd,
        event_timestamp
    FROM {{ ref('stg_transactions') }}
    {% if is_incremental() %}
      WHERE event_timestamp >= CURRENT_TIMESTAMP - INTERVAL '30' DAY
    {% endif %}
)

SELECT
    customer_id,
    COUNT(*) AS tx_count_30d,
    COALESCE(SUM(amount_usd), 0.0) AS total_spend_30d,
    COALESCE(SUM(amount_usd) / NULLIF(COUNT(*), 0), 0.0) AS avg_30d_spend,
    MAX(event_timestamp) AS feature_timestamp
FROM tx
GROUP BY customer_id
