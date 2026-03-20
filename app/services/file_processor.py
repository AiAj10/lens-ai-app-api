"""Process uploaded CSV/Excel files into PostgreSQL tables."""

import uuid
from io import BytesIO

import pandas as pd

from app.db.postgres import create_dynamic_table, insert_dataframe


async def process_uploaded_file(
    session_id: str,
    filename: str,
    file_bytes: bytes,
) -> dict:
    """Read CSV/Excel file and load it into a PostgreSQL table.

    Returns table info including name, columns, and row count.
    """
    # Read file into DataFrame
    if filename.endswith(".csv"):
        df = pd.read_csv(BytesIO(file_bytes))
    elif filename.endswith((".xlsx", ".xls")):
        df = pd.read_excel(BytesIO(file_bytes))
    else:
        raise ValueError(f"Unsupported file type: {filename}")

    # Clean column names
    df.columns = [
        col.strip().replace(" ", "_").replace(".", "_").lower()
        for col in df.columns
    ]

    # Generate unique table name
    short_id = uuid.uuid4().hex[:8]
    table_name = f"upload_{session_id[:8]}_{short_id}"

    # Create table and insert data
    columns = {col: "TEXT" for col in df.columns}
    await create_dynamic_table(table_name, columns)

    # Convert all values to strings for TEXT columns
    rows = df.astype(str).to_dict(orient="records")
    row_count = await insert_dataframe(table_name, rows)

    return {
        "filename": filename,
        "table_name": table_name,
        "row_count": row_count,
        "columns": list(df.columns),
    }
