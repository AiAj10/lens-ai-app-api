"""Insight Combiner sub-agent: merges analyses from file and BigQuery agents."""

from langchain_core.messages import AIMessage

from app.agents.state import DataAnalystState
from app.services.llm import get_llm


async def combine_insights(state: DataAnalystState) -> dict:
    """Combine insights from file analysis and BigQuery analysis into a unified report."""
    llm = get_llm()
    user_query = state["messages"][-1].content
    file_analysis = state.get("file_analysis", "No file analysis available.")
    bq_analysis = state.get("bq_analysis", "No BigQuery analysis available.")

    prompt = f"""You are a senior data analyst. Combine the following analysis results into a clear,
insightful report that answers the user's question.

## User Question
{user_query}

## Analysis from Uploaded Files
{file_analysis}

## Analysis from BigQuery
{bq_analysis}

## Instructions
- Synthesize findings from both data sources
- Highlight key metrics, trends, and patterns
- Note any discrepancies between the two sources
- Provide actionable insights
- Format as a structured report with sections and bullet points
- Include relevant numbers and statistics"""

    response = await llm.ainvoke(prompt)

    return {
        "combined_insight": response.content,
        "messages": [AIMessage(content=response.content)],
    }
