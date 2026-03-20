"""Search sub-agent: executes vector searches on ChromaDB for each query in the plan."""

from app.agents.state import RAGState
from app.db.chroma import search_documents


async def execute_searches(state: RAGState) -> dict:
    """Run each search query from the research plan against ChromaDB."""
    plan = state.get("research_plan", {})
    queries = plan.get("queries", [])

    all_results = []
    for query in queries:
        results = search_documents(query, n_results=5)
        all_results.append({
            "query": query,
            "results": results,
        })

    return {"search_results": all_results}
