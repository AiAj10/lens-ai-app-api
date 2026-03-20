"""Session management endpoints."""

import json
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException
from sqlalchemy import text

from app.db.postgres import engine
from app.models.schemas import SessionCreate, SessionResponse

router = APIRouter()


@router.post("/sessions", response_model=SessionResponse)
async def create_session(req: SessionCreate):
    """Create a new chat session."""
    session_id = str(uuid.uuid4())
    title = req.title or f"{req.agent_type.value} session"
    now = datetime.now(timezone.utc)

    async with engine.begin() as conn:
        await conn.execute(
            text(
                "INSERT INTO sessions (id, agent_type, title, created_at) "
                "VALUES (:id, :agent_type, :title, :created_at)"
            ),
            {
                "id": session_id,
                "agent_type": req.agent_type.value,
                "title": title,
                "created_at": now,
            },
        )

    return SessionResponse(
        id=session_id,
        agent_type=req.agent_type,
        title=title,
        created_at=now,
    )


@router.get("/sessions")
async def list_sessions():
    """List all active sessions."""
    async with engine.begin() as conn:
        result = await conn.execute(
            text("SELECT id, agent_type, title, created_at, final_report FROM sessions ORDER BY created_at DESC")
        )
        rows = result.fetchall()
        return [
            {
                "id": row[0],
                "agent_type": row[1],
                "title": row[2],
                "created_at": row[3].isoformat() if row[3] else None,
                "final_report": row[4],
            }
            for row in rows
        ]


@router.get("/sessions/{session_id}")
async def get_session(session_id: str):
    """Get session details including messages."""
    async with engine.begin() as conn:
        result = await conn.execute(
            text("SELECT id, agent_type, title, created_at, final_report, messages FROM sessions WHERE id = :id"),
            {"id": session_id},
        )
        row = result.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Session not found")
        return {
            "id": row[0],
            "agent_type": row[1],
            "title": row[2],
            "created_at": row[3].isoformat() if row[3] else None,
            "final_report": row[4],
            "messages": row[5] if row[5] else [],
        }


@router.delete("/sessions/{session_id}")
async def delete_session(session_id: str):
    """Delete a session."""
    async with engine.begin() as conn:
        await conn.execute(text("DELETE FROM sessions WHERE id = :id"), {"id": session_id})
    return {"status": "deleted"}
