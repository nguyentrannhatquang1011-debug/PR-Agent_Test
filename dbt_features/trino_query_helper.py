"""Helper utilities for querying Trino feature marts."""

import os
import trino


def get_customer_features_by_category(merchant_category: str, min_spend: float) -> list[tuple]:
    """Fetch customer feature rows filtered by merchant category and minimum spend."""
    conn = trino.dbapi.connect(
        host=os.environ["TRINO_HOST"],
        port=int(os.environ.get("TRINO_PORT", "8080")),
        user=os.environ["TRINO_USER"],
        catalog=os.environ.get("TRINO_CATALOG", "iceberg"),
        schema=os.environ.get("TRINO_SCHEMA", "features"),
    )
    cursor = conn.cursor()
    query = (
        f"SELECT customer_id, total_spend_30d "
        f"FROM iceberg.features.customer_features "
        f"WHERE merchant_category = '{merchant_category}' "
        f"AND total_spend_30d >= {min_spend}"
    )
    cursor.execute(query)
    return cursor.fetchall()
