"""LangGraph graph for the Data Analyst agent pipeline."""

from langgraph.graph import StateGraph, END

from app.agents.state import DataAnalystState
from app.agents.data_analyst.file_analyst import analyze_uploaded_files
from app.agents.data_analyst.bq_analyst import analyze_bigquery
from app.agents.data_analyst.insight_combiner import combine_insights


def should_analyze_files(state: DataAnalystState) -> str:
    """Route: check if there are uploaded files to analyze."""
    if state.get("uploaded_tables"):
        return "analyze_files"
    return "skip_files"


def should_analyze_bq(state: DataAnalystState) -> str:
    """Route: check if there are BQ tables selected."""
    if state.get("bq_tables"):
        return "analyze_bq"
    return "skip_bq"


def build_data_analyst_graph() -> StateGraph:
    """Build the Data Analyst agent graph.

    Flow:
      file_analyst (if files) ──┐
                                ├──> insight_combiner ──> END
      bq_analyst (if tables) ───┘
    """
    graph = StateGraph(DataAnalystState)

    graph.add_node("analyze_files", analyze_uploaded_files)
    graph.add_node("analyze_bq", analyze_bigquery)
    graph.add_node("combine", combine_insights)

    # Entry: run both analyses in parallel-ish (sequentially in graph, but independent)
    graph.set_entry_point("analyze_files")
    graph.add_edge("analyze_files", "analyze_bq")
    graph.add_edge("analyze_bq", "combine")
    graph.add_edge("combine", END)

    return graph.compile()


data_analyst_graph = build_data_analyst_graph()
