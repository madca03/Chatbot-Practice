"""Agno client initialization and configuration"""
import logging
from typing import Any

from agno.agent import Agent
from agno.models.openrouter import OpenRouter

from agent.linkup_tools import search_web
from agent.prompt import SYSTEM_PROMPT
from config import settings

from agno.models.openai.like import OpenAILike
from agno.models.openai import OpenAIChat

logger = logging.getLogger(__name__)


def get_agno_client() -> Agent:
    """Initialize and return configured Agno Agent"""
    # Check provider setting
    provider = settings.agno_provider.lower()

    # Initialize model based on provider
    if provider == "openai" or provider == "openai-compatible":
        # Use OpenAI-compatible provider (z.ai)

        # Use ZAI_API_KEY if set, otherwise fall back to AGNO_API_KEY
        api_key = settings.zai_api_key or settings.agno_api_key

        if not api_key:
            logger.warning("ZAI_API_KEY or AGNO_API_KEY not set - API calls may fail")

        model = OpenAILike(
            id=settings.zai_model,
            api_key=api_key,
            base_url=settings.zai_base_url,
        )

        logger.info(
            f"Using OpenAI-compatible provider: base_url={settings.zai_base_url}, "
            f"model={settings.zai_model}"
        )

    else:
        # Default to OpenRouter provider
        # Use AGNO_API_KEY (which may be mapped from OPENROUTER_API_KEY)
        api_key = settings.agno_api_key

        if not api_key:
            logger.warning("AGNO_API_KEY not set - API calls may fail")

        model = OpenRouter(
            id=settings.agno_model,
            api_key=api_key,
            max_completion_tokens=settings.agno_max_completion_tokens,
        )

        logger.info(
            f"Using OpenRouter provider: model={settings.agno_model}, "
            f"max_completion_tokens={settings.agno_max_completion_tokens}"
        )

    # Initialize tools
    tools = []
    if settings.linkup_api_key:
        tools.append(search_web)
        logger.info("Linkup search tool enabled")
    else:
        logger.info("LINKUP_API_KEY not set - Linkup search tool not enabled")

    agent = Agent(
        name="Aria",
        model=model,
        tools=tools,
        debug_mode=settings.debug_mode,
        instructions=SYSTEM_PROMPT
    )

    logger.info("Agno Agent initialized successfully")

    return agent


# Global client instance
agno_client = get_agno_client()
