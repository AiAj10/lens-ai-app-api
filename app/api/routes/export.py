"""Report export endpoints for .docx and .pptx."""

from fastapi import APIRouter
from fastapi.responses import Response

from app.models.schemas import ExportRequest
from app.services.export_service import export_to_docx, export_to_pptx

router = APIRouter()


@router.post("/export/docx")
async def export_docx(req: ExportRequest):
    """Export report content as .docx file."""
    doc_bytes = export_to_docx(req.content, req.title)
    return Response(
        content=doc_bytes,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f'attachment; filename="{req.title}.docx"'},
    )


@router.post("/export/pptx")
async def export_pptx(req: ExportRequest):
    """Export report content as .pptx file."""
    pptx_bytes = export_to_pptx(req.content, req.title)
    return Response(
        content=pptx_bytes,
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        headers={"Content-Disposition": f'attachment; filename="{req.title}.pptx"'},
    )
