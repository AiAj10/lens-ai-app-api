"""Document ingestion endpoint for RAG pipeline."""

from fastapi import APIRouter, HTTPException, UploadFile, File

from app.agents.rag.ingestion import ingest_document

router = APIRouter()

ALLOWED_DOC_TYPES = {".pdf", ".pptx", ".ppt"}


@router.post("/documents/ingest")
async def ingest_documents(files: list[UploadFile] = File(...)):
    """Upload and ingest PDF/PPT documents into the vector store."""
    results = []
    for f in files:
        ext = "." + f.filename.rsplit(".", 1)[-1].lower() if "." in f.filename else ""
        if ext not in ALLOWED_DOC_TYPES:
            raise HTTPException(
                status_code=400,
                detail=f"File '{f.filename}' not supported. Only PDF and PPT files allowed.",
            )

        file_bytes = await f.read()
        info = ingest_document(f.filename, file_bytes)
        results.append(info)

    return {"ingested": results}
