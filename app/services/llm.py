"""LLM service with LiteLLM / Anthropic toggle."""

from langchain_anthropic import ChatAnthropic
from langchain_community.chat_models import ChatLiteLLM

from app.config import settings


def get_llm():
    """Get the configured LLM instance for LangGraph agents."""
    if settings.llm_provider == "anthropic":
        return ChatAnthropic(
            model="claude-sonnet-4-5-20241022",
            anthropic_api_key=settings.anthropic_api_key,
            temperature=0,
            max_tokens=4096,
        )
    else:
        return ChatLiteLLM(
            model=settings.llm_model,
            api_key=settings.litellm_api_key or settings.anthropic_api_key,
            temperature=0,
            max_tokens=4096,
        )
