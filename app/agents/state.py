"""Shared LangGraph state definitions for all agents."""

from typing import Annotated, Optional

from langgraph.graph.message import add_messages
from typing_extensions import TypedDict


class AgentState(TypedDict):
    """Base state shared across all agent graphs."""
    messages: Annotated[list, add_messages]
    session_id: str
    agent_type: str


class DataAnalystState(AgentState):
    """State for the Data Analyst agent pipeline."""
    # Uploaded file info
    uploaded_tables: list[dict]  # [{table_name, columns, filename}]
    # BigQuery tables selected
    bq_tables: list[str]
    # Sub-agent outputs
    file_analysis: Optional[str]
    bq_analysis: Optional[str]
    combined_insight: Optional[str]
    # SQL queries generated
    file_sql: Optional[str]
    bq_sql: Optional[str]
    file_sql_results: Optional[list[dict]]
    bq_sql_results: Optional[list[dict]]


class RAGState(AgentState):
    """State for the RAG research agent pipeline."""
    # Research plan
    research_plan: Optional[dict]  # {queries: [...], description: str}
    plan_approved: bool
    # Search results per query
    search_results: list[dict]
    # Final report
    report: Optional[str]


class SynthesisState(AgentState):
    """State for the Synthesis agent."""
    session_reports: list[dict]  # [{session_id, report, agent_type}]
    final_report: Optional[str]
