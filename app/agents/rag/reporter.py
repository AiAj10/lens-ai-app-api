"""Report Generator sub-agent: synthesizes search results into a research report."""

from langchain_core.messages import AIMessage

from app.agents.state import RAGState
from app.services.llm import get_llm


async def generate_report(state: RAGState) -> dict:
    """Generate a comprehensive research report from search results."""
    llm = get_llm()
    user_query = state["messages"][-1].content if state["messages"] else ""
    search_results = state.get("search_results", [])
    plan = state.get("research_plan", {})

    # Build context from search results
    context_parts = []
    for sr in search_results:
        query = sr["query"]
        results = sr["results"]
        context_parts.append(f"### Search: {query}")
        for r in results:
            source = r["metadata"].get("source", "unknown")
            context_parts.append(f"[Source: {source}]\n{r['content']}")

    context = "\n\n".join(context_parts)

    prompt = f"""You are a research analyst. Based on the search results below, write a comprehensive
research report that answers the user's question.

## User Question
{user_query}

## Research Plan
{plan.get('description', '')}

## Search Results
{context}

## Instructions
- Write a well-structured report with clear sections
- Cite sources where applicable
- Include key findings, analysis, and conclusions
- Use bullet points for clarity
- Add a summary section at the end
- Format with markdown headers and lists"""

    response = await llm.ainvoke(prompt)

    return {
        "report": response.content,
        "messages": [AIMessage(content=response.content)],
    }
