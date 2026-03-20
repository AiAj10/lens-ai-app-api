"""LangGraph graph for the Synthesis agent."""

from langgraph.graph import StateGraph, END
from langchain_core.messages import AIMessage

from app.agents.state import SynthesisState
from app.services.llm import get_llm


async def synthesize_reports(state: SynthesisState) -> dict:
    """Combine multiple session reports into a final synthesis report."""
    llm = get_llm()
    session_reports = state.get("session_reports", [])

    if not session_reports:
        return {
            "final_report": "No session reports provided for synthesis.",
            "messages": [AIMessage(content="No session reports provided for synthesis.")],
        }

    # Build context from all session reports
    report_sections = []
    for i, report in enumerate(session_reports, 1):
        agent_type = report.get("agent_type", "unknown")
        content = report.get("report", "No report available")
        report_sections.append(
            f"## Session {i} ({agent_type.upper()})\n{content}"
        )
    all_reports = "\n\n---\n\n".join(report_sections)

    prompt = f"""You are a senior research analyst. Synthesize the following reports from multiple
research sessions into a single comprehensive final report.

{all_reports}

## Instructions
- Create a unified executive summary combining all findings
- Identify common themes and patterns across sessions
- Highlight unique insights from each session
- Note any contradictions or areas needing further investigation
- Structure the report with clear sections:
  1. Executive Summary
  2. Key Findings
  3. Detailed Analysis
  4. Cross-Session Insights
  5. Recommendations
  6. Conclusion
- Use markdown formatting with headers, bullet points, and tables where appropriate
- Make it presentation-ready"""

    response = await llm.ainvoke(prompt)

    return {
        "final_report": response.content,
        "messages": [AIMessage(content=response.content)],
    }


def build_synthesis_graph() -> StateGraph:
    """Build the Synthesis agent graph."""
    graph = StateGraph(SynthesisState)
    graph.add_node("synthesize", synthesize_reports)
    graph.set_entry_point("synthesize")
    graph.add_edge("synthesize", END)
    return graph.compile()


synthesis_graph = build_synthesis_graph()
