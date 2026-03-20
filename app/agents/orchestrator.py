"""Orchestrator agent: routes user requests to the appropriate sub-agent."""

from app.agents.data_analyst.graph import data_analyst_graph
from app.agents.rag.graph import rag_graph
from app.agents.synthesis.graph import synthesis_graph
from app.models.schemas import AgentType


async def run_agent(agent_type: str, state: dict) -> dict:
    """Route to the appropriate agent graph based on type."""
    if agent_type == AgentType.DATA_ANALYST:
        result = await data_analyst_graph.ainvoke(state)
    elif agent_type == AgentType.RAG:
        result = await rag_graph.ainvoke(state)
    elif agent_type == AgentType.SYNTHESIS:
        result = await synthesis_graph.ainvoke(state)
    else:
        raise ValueError(f"Unknown agent type: {agent_type}")

    return result
