"""Research Planner sub-agent: creates a research plan with search queries."""

import json

from langchain_core.messages import AIMessage

from app.agents.state import RAGState
from app.services.llm import get_llm


async def create_research_plan(state: RAGState) -> dict:
    """Generate a research plan with 2-3 search queries per user question."""
    llm = get_llm()
    user_query = state["messages"][-1].content

    prompt = f"""You are a research planner. Given the user's question, create a structured research plan.

User question: {user_query}

Create a research plan with:
1. A brief description of the research approach
2. Exactly 2-3 specific search queries that will help answer the question comprehensively

Respond in this exact JSON format:
{{
    "description": "Brief description of the research approach",
    "queries": [
        "search query 1",
        "search query 2",
        "search query 3"
    ]
}}

Return ONLY the JSON, no other text."""

    response = await llm.ainvoke(prompt)
    content = response.content.strip()

    # Parse JSON from response
    try:
        # Handle markdown code blocks
        if "```" in content:
            content = content.split("```json")[-1].split("```")[0].strip()
            if not content:
                content = response.content.split("```")[-2].strip()
        plan = json.loads(content)
    except (json.JSONDecodeError, IndexError):
        plan = {
            "description": "Research plan for: " + user_query,
            "queries": [user_query],
        }

    return {
        "research_plan": plan,
        "plan_approved": False,
        "messages": [AIMessage(content=f"**Research Plan:**\n\n{plan['description']}\n\n**Search Queries:**\n" +
                               "\n".join(f"- {q}" for q in plan["queries"]))],
    }
