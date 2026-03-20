"""LangGraph graph for the RAG research agent pipeline."""

from langgraph.graph import StateGraph, END

from app.agents.state import RAGState
from app.agents.rag.planner import create_research_plan
from app.agents.rag.searcher import execute_searches
from app.agents.rag.reporter import generate_report


def check_approval(state: RAGState) -> str:
    """Route: wait for user approval of research plan."""
    if state.get("plan_approved"):
        return "execute_searches"
    return "wait_for_approval"


def build_rag_graph() -> StateGraph:
    """Build the RAG agent graph.

    Flow:
      create_plan ──> [wait for approval] ──> execute_searches ──> generate_report ──> END
    """
    graph = StateGraph(RAGState)

    graph.add_node("create_plan", create_research_plan)
    graph.add_node("execute_searches", execute_searches)
    graph.add_node("generate_report", generate_report)

    graph.set_entry_point("create_plan")
    graph.add_conditional_edges(
        "create_plan",
        check_approval,
        {
            "execute_searches": "execute_searches",
            "wait_for_approval": END,  # Pause here, resume when approved
        },
    )
    graph.add_edge("execute_searches", "generate_report")
    graph.add_edge("generate_report", END)

    return graph.compile()


rag_graph = build_rag_graph()
