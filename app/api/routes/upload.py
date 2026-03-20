"""File upload endpoint for CSV/Excel files."""

import json

from fastapi import APIRouter, HTTPException, UploadFile, File
from sqlalchemy import text

from app.db.postgres import engine
from app.services.file_processor import process_uploaded_file

router = APIRouter()

MAX_FILES = 3
ALLOWED_EXTENSIONS = {".csv", ".xlsx", ".xls"}


@router.post("/upload/{session_id}")
async def upload_files(session_id: str, files: list[UploadFile] = File(...)):
    """Upload CSV/Excel files for data analysis.

    Max 3 files per session. Files are stored in PostgreSQL tables.
    """
    if len(files) > MAX_FILES:
        raise HTTPException(
            status_code=400,
            detail=f"Maximum {MAX_FILES} files allowed per session.",
        )

    # Validate file types
    for f in files:
        ext = "." + f.filename.rsplit(".", 1)[-1].lower() if "." in f.filename else ""
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"File '{f.filename}' has unsupported type. Only CSV and Excel files are allowed.",
            )

    results = []
    for f in files:
        file_bytes = await f.read()
        info = await process_uploaded_file(session_id, f.filename, file_bytes)
        results.append(info)

        # Track in uploaded_files table
        async with engine.begin() as conn:
            await conn.execute(
                text(
                    "INSERT INTO uploaded_files (session_id, table_name, original_filename, columns, row_count) "
                    "VALUES (:sid, :tn, :fn, :cols, :rc)"
                ),
                {
                    "sid": session_id,
                    "tn": info["table_name"],
                    "fn": info["filename"],
                    "cols": json.dumps(info["columns"]),
                    "rc": info["row_count"],
                },
            )

    return {"uploaded": results}


@router.get("/upload/{session_id}/files")
async def list_uploaded_files(session_id: str):
    """List uploaded files for a session."""
    async with engine.begin() as conn:
        result = await conn.execute(
            text("SELECT table_name, original_filename, columns, row_count FROM uploaded_files WHERE session_id = :sid"),
            {"sid": session_id},
        )
        rows = result.fetchall()
        return [
            {
                "table_name": row[0],
                "filename": row[1],
                "columns": row[2] if row[2] else [],
                "row_count": row[3],
            }
            for row in rows
        ]
