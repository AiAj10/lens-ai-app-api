"""BigQuery client for querying company data."""

from google.cloud import bigquery

from app.config import settings

_client = None


def get_bq_client() -> bigquery.Client:
    """Get or create BigQuery client."""
    global _client
    if _client is None:
        _client = bigquery.Client(project=settings.gcp_project_id)
    return _client


def execute_bq_query(query: str) -> list[dict]:
    """Execute a BigQuery SQL query and return results."""
    client = get_bq_client()
    query_job = client.query(query)
    results = query_job.result()
    return [dict(row) for row in results]


def list_tables() -> list[dict]:
    """List all tables in the configured dataset."""
    client = get_bq_client()
    dataset_ref = f"{settings.gcp_project_id}.{settings.gcp_dataset_id}"
    tables = client.list_tables(dataset_ref)
    result = []
    for table in tables:
        full_table = client.get_table(table.reference)
        result.append({
            "table_id": table.table_id,
            "num_rows": full_table.num_rows,
            "columns": [
                {"name": field.name, "type": field.field_type}
                for field in full_table.schema
            ],
        })
    return result


def get_table_schema(table_id: str) -> list[dict]:
    """Get schema for a specific BigQuery table."""
    client = get_bq_client()
    table_ref = f"{settings.gcp_project_id}.{settings.gcp_dataset_id}.{table_id}"
    table = client.get_table(table_ref)
    return [
        {"name": field.name, "type": field.field_type, "description": field.description}
        for field in table.schema
    ]
