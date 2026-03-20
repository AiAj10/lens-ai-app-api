"""Synthesis endpoint: combines reports from multiple sessions."""

import json

from fastapi import APIRouter, HTTPException
from langchain_core.messages import HumanMessage
from sqlalchemy import text

from app.agents.orchestrator import run_agent
from app.db.postgres import engine
from app.models.schemas import SynthesisRequest

router = APIRouter()


@router.post("/synthesis")
async def run_synthesis(req: SynthesisRequest):
    """Trigger synthesis agent to combine reports from selected sessions."""
    if not req.session_ids:
        raise HTTPException(status_code=400, detail="No sessions selected.")

    # Fetch reports from selected sessions
    session_reports = []
    for sid in req.session_ids:
        async with engine.begin() as conn:
            result = await conn.execute(
                text("SELECT agent_type, final_report FROM sessions WHERE id = :id"),
                {"id": sid},
            )
            row = result.fetchone()
            if row and row[1]:
                session_reports.append({
                    "session_id": sid,
                    "agent_type": row[0],
                    "report": row[1],
                })

    if not session_reports:
        raise HTTPException(status_code=400, detail="No reports found in selected sessions.")

    # Run synthesis agent
    state = {
        "messages": [HumanMessage(content="Synthesize the following session reports.")],
        "session_id": "synthesis",
        "agent_type": "synthesis",
        "session_reports": session_reports,
        "final_report": None,
    }

    result = await run_agent("synthesis", state)

    return {
        "final_report": result.get("final_report", ""),
        "sessions_used": len(session_reports),
    }
