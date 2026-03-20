"""Application configuration loaded from environment variables."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # LLM
    llm_provider: str = "litellm"
    anthropic_api_key: str = ""
    litellm_api_key: str = ""
    llm_model: str = "anthropic/claude-sonnet-4-5-20241022"

    # BigQuery
    gcp_project_id: str = ""
    gcp_dataset_id: str = ""
    google_application_credentials: str = ""

    # PostgreSQL
    database_url: str = "postgresql+asyncpg://localhost:5432/lensai"

    # ChromaDB
    chroma_persist_dir: str = "./chroma_data"

    # Embedding
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    # App
    ttl_hours: int = 24
    frontend_url: str = "http://localhost:3000"
    port: int = 8000

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
