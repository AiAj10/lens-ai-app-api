"""PostgreSQL connection and table management for uploaded files."""

from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy import text, MetaData
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from app.config import settings

engine = create_async_engine(settings.database_url, echo=False)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
metadata = MetaData()

# Track uploaded file tables with their creation time
_uploaded_tables: dict[str, datetime] = {}


async def init_db():
    """Initialize database and create session tracking table."""
    async with engine.begin() as conn:
        await conn.execute(text("""
            CREATE TABLE IF NOT EXISTS sessions (
                id VARCHAR(36) PRIMARY KEY,
                agent_type VARCHAR(20) NOT NULL,
                title VARCHAR(255) DEFAULT '',
                created_at TIMESTAMP DEFAULT NOW(),
                final_report TEXT,
                messages JSONB DEFAULT '[]'::jsonb
            )
        """))
        await conn.execute(text("""
            CREATE TABLE IF NOT EXISTS uploaded_files (
                id SERIAL PRIMARY KEY,
                session_id VARCHAR(36) NOT NULL,
                table_name VARCHAR(255) NOT NULL,
                original_filename VARCHAR(255) NOT NULL,
                columns JSONB DEFAULT '[]'::jsonb,
                row_count INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT NOW()
            )
        """))


async def close_db():
    """Close database engine."""
    await engine.dispose()


async def get_session() -> AsyncSession:
    """Get a new async session."""
    async with async_session() as session:
        yield session


async def create_dynamic_table(table_name: str, columns: dict[str, str]) -> None:
    """Create a table dynamically from CSV/Excel column definitions."""
    col_defs = ", ".join(
        f'"{col}" TEXT' for col in columns
    )
    async with engine.begin() as conn:
        await conn.execute(text(f'DROP TABLE IF EXISTS "{table_name}"'))
        await conn.execute(text(f'CREATE TABLE "{table_name}" ({col_defs})'))
    _uploaded_tables[table_name] = datetime.now(timezone.utc)


async def insert_dataframe(table_name: str, rows: list[dict]) -> int:
    """Insert rows from a pandas DataFrame into the dynamic table."""
    if not rows:
        return 0
    columns = list(rows[0].keys())
    col_names = ", ".join(f'"{c}"' for c in columns)
    placeholders = ", ".join(f":{c}" for c in columns)
    async with engine.begin() as conn:
        await conn.execute(
            text(f'INSERT INTO "{table_name}" ({col_names}) VALUES ({placeholders})'),
            rows,
        )
    return len(rows)


async def execute_sql(query: str) -> list[dict]:
    """Execute a SQL query and return results as list of dicts."""
    async with engine.begin() as conn:
        result = await conn.execute(text(query))
        columns = result.keys()
        return [dict(zip(columns, row)) for row in result.fetchall()]


async def cleanup_expired_tables() -> int:
    """Remove tables older than TTL_HOURS."""
    cutoff = datetime.now(timezone.utc) - timedelta(hours=settings.ttl_hours)
    removed = 0
    for table_name, created_at in list(_uploaded_tables.items()):
        if created_at < cutoff:
            async with engine.begin() as conn:
                await conn.execute(text(f'DROP TABLE IF EXISTS "{table_name}"'))
                await conn.execute(
                    text("DELETE FROM uploaded_files WHERE table_name = :tn"),
                    {"tn": table_name},
                )
            del _uploaded_tables[table_name]
            removed += 1
    return removed


async def get_table_schema(table_name: str) -> Optional[list[dict]]:
    """Get column info for a dynamic table."""
    async with engine.begin() as conn:
        result = await conn.execute(text(
            "SELECT column_name, data_type FROM information_schema.columns "
            "WHERE table_name = :tn ORDER BY ordinal_position"
        ), {"tn": table_name})
        return [{"name": row[0], "type": row[1]} for row in result.fetchall()]
