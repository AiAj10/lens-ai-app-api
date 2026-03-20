"""Pydantic models for API request/response schemas."""

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel


class AgentType(str, Enum):
    DATA_ANALYST = "data_analyst"
    RAG = "rag"
    SYNTHESIS = "synthesis"


class SessionCreate(BaseModel):
    agent_type: AgentType
    title: Optional[str] = None


class SessionResponse(BaseModel):
    id: str
    agent_type: AgentType
    title: str
    created_at: datetime
    final_report: Optional[str] = None


class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str
    metadata: Optional[dict] = None


class ChatRequest(BaseModel):
    message: str
    session_id: str


class ResearchPlan(BaseModel):
    session_id: str
    queries: list[str]
    description: str


class ResearchPlanApproval(BaseModel):
    session_id: str
    approved: bool


class SynthesisRequest(BaseModel):
    session_ids: list[str]


class ExportRequest(BaseModel):
    content: str
    format: str  # "docx" or "pptx"
    title: Optional[str] = "Lens AI Report"


class UploadedFileInfo(BaseModel):
    filename: str
    table_name: str
    row_count: int
    columns: list[str]


class BQTableInfo(BaseModel):
    project: str
    dataset: str
    table: str
    columns: list[dict]
