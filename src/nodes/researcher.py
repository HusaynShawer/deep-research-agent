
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

    if state["status"] == "reflecting":
        queries = state["follow_up_queries"]

        logger.info(
            "researcher.follow_up",
            problem=state["reflection_notes"][-1],
            num_queries=len(queries),
        )

    else:
        queries = state["search_query"]

    all_results = []

    for query in queries:
        results = _search(query)

        for result in results:
            all_results.append({
                "query": query,
                "title": result.get("title", ""),
                "url": result.get("url", ""),
                "content": result.get("content", ""),
            })

    if not all_results:
        return {
            "status": "failed",
            "errors": ["No search results found."],
        }

    return {
        "status": "researching",
        "sources_gathered": [
            {
                "url": item["url"],
                "title": item["title"],
                "snippet": item["content"],
            }
            for item in all_results
        ],
        "follow_up_queries": [],
    }