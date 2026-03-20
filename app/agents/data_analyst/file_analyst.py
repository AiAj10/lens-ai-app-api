"""File Analyst sub-agent: generates and executes SQL on uploaded file data in PostgreSQL."""

from langchain_core.messages import AIMessage

from app.agents.state import DataAnalystState
from app.db.postgres import execute_sql, get_table_schema
from app.services.llm import get_llm


async def analyze_uploaded_files(state: DataAnalystState) -> dict:
    """Generate SQL to analyze uploaded file data and execute it."""
    uploaded_tables = state.get("uploaded_tables", [])
    if not uploaded_tables:
        return {
            "file_analysis": "No files uploaded for analysis.",
            "file_sql": None,
            "file_sql_results": None,
        }

    llm = get_llm()
    user_query = state["messages"][-1].content

    # Build schema context
    schema_parts = []
    for table in uploaded_tables:
        schema = await get_table_schema(table["table_name"])
        cols = ", ".join(f'{c["name"]} ({c["type"]})' for c in schema) if schema else ", ".join(table["columns"])
        schema_parts.append(
            f"Table: \"{table['table_name']}\" (from file: {table['filename']})\n"
            f"Columns: {cols}"
        )
    schema_context = "\n\n".join(schema_parts)

    prompt = f"""You are a SQL analyst. Generate a PostgreSQL query to answer the user's question.

Available tables:
{schema_context}

Important:
- All columns are TEXT type. Use CAST for numeric operations.
- Always quote table and column names with double quotes.
- Return ONLY the SQL query, no explanation.

User question: {user_query}"""

    response = await llm.ainvoke(prompt)
    sql_query = response.content.strip().strip("```sql").strip("```").strip()

    try:
        results = await execute_sql(sql_query)
        analysis = f"**SQL Query:**\n```sql\n{sql_query}\n```\n\n**Results:**\n"
        if results:
            headers = list(results[0].keys())
            analysis += " | ".join(headers) + "\n"
            analysis += " | ".join(["---"] * len(headers)) + "\n"
            for row in results[:50]:  # Limit to 50 rows
                analysis += " | ".join(str(row.get(h, "")) for h in headers) + "\n"
        else:
            analysis += "No results returned."
    except Exception as e:
        analysis = f"**SQL Query:**\n```sql\n{sql_query}\n```\n\n**Error:** {str(e)}"
        results = None

    return {
        "file_analysis": analysis,
        "file_sql": sql_query,
        "file_sql_results": results,
    }
