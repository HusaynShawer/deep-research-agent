
"""Research node: executes search queries and collects web sources."""

from langchain_core.messages import AIMessage
from langchain_community.tools.tavily_search import TavilySearchResults
from tenacity import retry, stop_after_attempt, wait_exponential

from state import ResearchState
from logging_config import get_logger

logger = get_logger(__name__)


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    reraise=True,
)
def _search(query: str) -> list[dict]:
    """Execute a single web search query."""

    search_tool = TavilySearchResults(max_results=5)

    return search_tool.invoke({"query": query})


def researcher_node(state: ResearchState) -> dict:
    """Execute search queries and collect research results."""

    logger.info(
        "researcher.start",
        num_queries=len(state["search_query"]),
    )

    try:
        all_results = []

        for query in state["search_query"]:
            results = _search(query)

            for result in results:
                all_results.append({
                    "query": query,
                    "title": result.get("title", ""),
                    "url": result.get("url", ""),
                    "content": result.get("content", ""),
                })

    except Exception as e:
        logger.exception("researcher.failed")

        return {
            "status": "failed",
            "errors": [f"researcher: {type(e).__name__}: {e}"],
        }

    if not all_results:
        return {
            "status": "failed",
            "errors": ["researcher: No search results found."],
        }

    logger.info(
        "researcher.done",
        num_sources=len(all_results),
    )

    return {
        "status": "researching",
        "sources": all_results,
        "messages": [
            AIMessage(
                content=(
                    f"Research completed. "
                    f"Collected {len(all_results)} sources."
                )
            )
        ],
    }
