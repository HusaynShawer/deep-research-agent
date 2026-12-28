"""Planner node: decomposes the user question into focused search queries."""

from langchain_core.messages import AIMessage
from pydantic import BaseModel, Field
from tenacity import retry, stop_after_attempt, wait_exponential

from src.exceptions import LLMError, PlanningError
from src.llm import get_llm
from src.logging_config import get_logger
from src.state import ResearchState

logger = get_logger(__name__)


class PlannedQuery(BaseModel):
    query: str = Field(
        description="A focused, self-contained web search query, in the user's language"
    )
    rationale: str = Field(
        description="Why this query is needed to comprehensively answer the main question"
    )


class Plan(BaseModel):
    queries: list[PlannedQuery] = Field(
        description="3 to 5 complementary search queries that together cover the question"
    )


PLANNER_PROMPT = """You are an expert research strategist.

Decompose the user's question into 3 to 5 focused search queries that,
together, will let a researcher answer the question comprehensively.

Rules:
- Every query must be self-contained and searchable in a web search engine.
- Queries must be complementary (different angles), not redundant.
- Prefer specific, actionable queries over vague ones.
- Write the queries in the SAME language as the user's question.

User question:
{question}
"""


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    reraise=True,
)
def _invoke_planner(question: str) -> Plan:
    llm = get_llm()
    structured = llm.with_structured_output(Plan)
    return structured.invoke(PLANNER_PROMPT.format(question=question))


def planner_node(state: ResearchState) -> dict:
    logger.info(
        "planner.start",
        question=state["original_question"][:120],
        loop=state["research_loop_count"],
    )

    try:
        plan = _invoke_planner(state["original_question"])
    except Exception as e:
        logger.exception("planner.failed")
        return {
            "status": "failed",
            "errors": [f"planner: {type(e).__name__}: {e}"],
        }

    if not plan.queries:
        raise PlanningError("Planner returned zero queries")

    queries = [q.query for q in plan.queries]
    rationale = "\n".join(f"- {q.query}\n  ↳ {q.rationale}" for q in plan.queries)

    logger.info("planner.done", num_queries=len(queries), queries=queries)

    return {
        "status": "planning",
        "search_query": queries,
        "plan_rationale": rationale,
        "messages": [
            AIMessage(
                content=(
                    f"Planned {len(queries)} search queries for the question:\n"
                    + "\n".join(f"- {q}" for q in queries)
                )
            )
        ],
    }