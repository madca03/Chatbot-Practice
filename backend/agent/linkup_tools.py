"""Linkup search tools for Agno Agent"""
import logging
import os
from typing import Optional

from agno.tools import tool
from linkup import LinkupClient

from config import settings

logger = logging.getLogger(__name__)


# Initialize Linkup client
_linkup_client: Optional[LinkupClient] = None


def get_linkup_client() -> LinkupClient:
    """Get or initialize the Linkup client"""
    global _linkup_client
    if _linkup_client is None:
        api_key = settings.linkup_api_key
        if not api_key:
            logger.warning("LINKUP_API_KEY not set - Linkup search will not work")
            raise ValueError("LINKUP_API_KEY not configured")
        _linkup_client = LinkupClient(api_key=api_key)
        logger.info("Linkup client initialized")
    return _linkup_client


@tool
def search_web(query: str, depth: str = "standard") -> str:
    """
    Search the web using Linkup to find current information.

    Linkup provides state-of-the-art factuality by connecting AI applications
    to the internet for grounding data.

    Args:
        query: The search query to look up
        depth: Search depth - "standard" for quick results or "deep" for comprehensive research

    Returns:
        str: Search results with sources and citations

    Example:
        >>> search_web("What are the latest developments in AI?")
        Returns sourced answer with citations
    """
    try:
        logger.info(f"Searching Linkup for: {query}")

        client = get_linkup_client()
        response = client.search(
            query=query,
            depth=depth,
            output_type="sourcedAnswer"
        )

        # Format the response
        if hasattr(response, 'answer'):
            result = f"Answer: {response.answer}\n\n"
        else:
            result = "Search completed. Results:\n\n"

        # Add sources if available
        if hasattr(response, 'sources') and response.sources:
            result += "Sources:\n"
            for i, source in enumerate(response.sources, 1):
                if hasattr(source, 'url') and hasattr(source, 'title'):
                    result += f"{i}. {source.title}\n   {source.url}\n"

        logger.info(f"Linkup search completed for query: {query}")
        return result

    except Exception as e:
        logger.error(f"Linkup search error: {e}", exc_info=True)
        return f"Error performing search: {str(e)}"
