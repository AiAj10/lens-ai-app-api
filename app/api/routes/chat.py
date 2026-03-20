"""WebSocket chat endpoint for streaming agent responses."""

import json

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from langchain_core.messages import HumanMessage
from sqlalchemy import text

from app.agents.orchestrator import run_agent
from app.db.postgres import engine

router = APIRouter()


@router.websocket("/chat/{session_id}")
async def chat_websocket(websocket: WebSocket, session_id: str):
    """WebSocket endpoint for real-time chat with agents."""
    await websocket.accept()

    # Get session info
    async with engine.begin() as conn:
        result = await conn.execute(
            text("SELECT agent_type, messages FROM sessions WHERE id = :id"),
            {"id": session_id},
        )
        row = result.fetchone()
        if not row:
            await websocket.send_json({"error": "Session not found"})
            await websocket.close()
            return

    agent_type = row[0]
    existing_messages = row[1] if row[1] else []

    try:
        while True:
            data = await websocket.receive_json()
            user_message = data.get("message", "")

            if not user_message:
                continue

            # Build state based on agent type
            state = {
                "messages": [HumanMessage(content=user_message)],
                "session_id": session_id,
                "agent_type": agent_type,
            }

            # Add agent-specific state from the message
            if agent_type == "data_analyst":
                state["uploaded_tables"] = data.get("uploaded_tables", [])
                state["bq_tables"] = data.get("bq_tables", [])
                state["file_analysis"] = None
                state["bq_analysis"] = None
                state["combined_insight"] = None
                state["file_sql"] = None
                state["bq_sql"] = None
                state["file_sql_results"] = None
                state["bq_sql_results"] = None

            elif agent_type == "rag":
                state["research_plan"] = data.get("research_plan")
                state["plan_approved"] = data.get("plan_approved", False)
                state["search_results"] = []
                state["report"] = None

            # Send typing indicator
            await websocket.send_json({"type": "typing", "content": ""})

            # Run the agent
            result = await run_agent(agent_type, state)

            # Extract response
            response_content = ""
            if result.get("messages"):
                last_msg = result["messages"][-1]
                response_content = last_msg.content if hasattr(last_msg, "content") else str(last_msg)

            # Build response payload
            response = {
                "type": "message",
                "content": response_content,
                "agent_type": agent_type,
            }

            # Add agent-specific data
            if agent_type == "rag" and result.get("research_plan"):
                response["research_plan"] = result["research_plan"]
                response["plan_approved"] = result.get("plan_approved", False)

            if agent_type == "data_analyst":
                response["file_analysis"] = result.get("file_analysis")
                response["bq_analysis"] = result.get("bq_analysis")

            await websocket.send_json(response)

            # Save messages to session
            new_messages = existing_messages + [
                {"role": "user", "content": user_message},
                {"role": "assistant", "content": response_content},
            ]
            async with engine.begin() as conn:
                await conn.execute(
                    text("UPDATE sessions SET messages = :msgs, final_report = :report WHERE id = :id"),
                    {
                        "msgs": json.dumps(new_messages),
                        "report": result.get("combined_insight") or result.get("report") or response_content,
                        "id": session_id,
                    },
                )
            existing_messages = new_messages

    except WebSocketDisconnect:
        pass
