"""BigQuery Analyst sub-agent: generates and executes SQL on BigQuery tables."""

from app.agents.state import DataAnalystState
from app.db.bigquery import execute_bq_query, get_table_schema
from app.config import settings
from app.services.llm import get_llm


async def analyze_bigquery(state: DataAnalystState) -> dict:
    """Generate SQL to analyze BigQuery data and execute it."""
    bq_tables = state.get("bq_tables", [])
    if not bq_tables:
        return {
            "bq_analysis": "No BigQuery tables selected for analysis.",
            "bq_sql": None,
            "bq_sql_results": None,
        }

    llm = get_llm()
    user_query = state["messages"][-1].content

    # Build schema context
    schema_parts = []
    for table_id in bq_tables:
        schema = get_table_schema(table_id)
        full_name = f"`{settings.gcp_project_id}.{settings.gcp_dataset_id}.{table_id}`"
        cols = ", ".join(
            f'{c["name"]} ({c["type"]})' for c in schema
        )
        schema_parts.append(f"Table: {full_name}\nColumns: {cols}")
    schema_context = "\n\n".join(schema_parts)

    prompt = f"""You are a BigQuery SQL analyst. Generate a BigQuery SQL query to answer the user's question.

Available tables:
{schema_context}

Important:
- Use fully qualified table names with backticks.
- Use BigQuery SQL dialect (SAFE_CAST, STRUCT, ARRAY, etc.).
- Return ONLY the SQL query, no explanation.

User question: {user_query}"""

    response = await llm.ainvoke(prompt)
    sql_query = response.content.strip().strip("```sql").strip("```").strip()

    try:
        results = execute_bq_query(sql_query)
        analysis = f"**BigQuery SQL:**\n```sql\n{sql_query}\n```\n\n**Results:**\n"
        if results:
            headers = list(results[0].keys())
            analysis += " | ".join(headers) + "\n"
            analysis += " | ".join(["---"] * len(headers)) + "\n"
            for row in results[:50]:
                analysis += " | ".join(str(row.get(h, "")) for h in headers) + "\n"
        else:
            analysis += "No results returned."
    except Exception as e:
        analysis = f"**BigQuery SQL:**\n```sql\n{sql_query}\n```\n\n**Error:** {str(e)}"
        results = None

    return {
        "bq_analysis": analysis,
        "bq_sql": sql_query,
        "bq_sql_results": results,
    }
