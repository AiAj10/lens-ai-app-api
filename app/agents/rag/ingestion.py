"""Document ingestion pipeline: PDF/PPT → chunks → ChromaDB."""

import uuid
from io import BytesIO

from pypdf import PdfReader
from pptx import Presentation

from app.db.chroma import add_documents


def extract_text_from_pdf(file_bytes: bytes) -> list[dict]:
    """Extract text from PDF, one chunk per page."""
    reader = PdfReader(BytesIO(file_bytes))
    pages = []
    for i, page in enumerate(reader.pages):
        text = page.extract_text()
        if text and text.strip():
            pages.append({
                "text": text.strip(),
                "page": i + 1,
            })
    return pages


def extract_text_from_pptx(file_bytes: bytes) -> list[dict]:
    """Extract text from PowerPoint, one chunk per slide."""
    prs = Presentation(BytesIO(file_bytes))
    slides = []
    for i, slide in enumerate(prs.slides):
        texts = []
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text.strip():
                texts.append(shape.text.strip())
        if texts:
            slides.append({
                "text": "\n".join(texts),
                "slide": i + 1,
            })
    return slides


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    """Split text into overlapping chunks."""
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size - overlap):
        chunk = " ".join(words[i : i + chunk_size])
        if chunk:
            chunks.append(chunk)
    return chunks


def ingest_document(filename: str, file_bytes: bytes) -> dict:
    """Process a document and store chunks in ChromaDB.

    Returns ingestion stats.
    """
    # Extract text based on file type
    if filename.lower().endswith(".pdf"):
        pages = extract_text_from_pdf(file_bytes)
        source_key = "page"
    elif filename.lower().endswith((".pptx", ".ppt")):
        pages = extract_text_from_pptx(file_bytes)
        source_key = "slide"
    else:
        raise ValueError(f"Unsupported document type: {filename}")

    # Chunk and prepare for ChromaDB
    doc_ids = []
    texts = []
    metadatas = []

    for page_info in pages:
        chunks = chunk_text(page_info["text"])
        for j, chunk in enumerate(chunks):
            doc_id = f"{filename}_{page_info[source_key]}_{j}_{uuid.uuid4().hex[:6]}"
            doc_ids.append(doc_id)
            texts.append(chunk)
            metadatas.append({
                "source": filename,
                source_key: page_info[source_key],
                "chunk_index": j,
            })

    # Store in ChromaDB
    if texts:
        add_documents(doc_ids, texts, metadatas)

    return {
        "filename": filename,
        "pages_processed": len(pages),
        "chunks_created": len(texts),
    }
