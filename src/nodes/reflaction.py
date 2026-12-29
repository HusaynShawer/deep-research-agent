
"""Reflection node: evaluates research quality and suggests improvements."""

from pydantic import BaseModel, Field

from src.state import ResearchState
from src.llm import get_llm
from src.logging_config import get_logger

logger = get_logger(__name__)


class ReflectionOutput(BaseModel):
    is_sufficient: bool = Field(
        description="Whether the collected research is sufficient."
    )

    reasoning: str = Field(
        description="Explain the research evaluation."
    )

    missing_information: list[str] = Field(
        description="Important missing information."
    )

    follow_up_queries: list[str] = Field(
        description="Additional search queries if research is insufficient."
    )


PROMPT = """
You are an AI research reflection assistant.

Your task is to evaluate the quality and completeness of collected research.

Original Question:
{question}

Collected Sources:
{sources}

Evaluate the research based on:

1. Relevance: Do the sources answer the original question?
2. Completeness: Is important information missing?
3. Reliability: Are the sources trustworthy?
4. Consistency: Do the sources contradict each other?

If the research is sufficient:
- Set is_sufficient to True.
- Explain your reasoning.
- Return empty missing_information and follow_up_queries.

If the research is insufficient:
- Set is_sufficient to False.
- Explain what information is missing.
- Suggest specific follow-up search queries.

Important:
- Do not invent information.
- Do not suggest unnecessary searches.
- Focus on information needed to answer the original question.
- Evaluate the collected sources, not just their titles.
"""


def _invoke_llm(question: str, sources: list[dict]) -> ReflectionOutput:
    """Evaluate collected research using the LLM."""

    llm = get_llm()
    structured_llm = llm.with_structured_output(ReflectionOutput)

    prompt = PROMPT.format(
        question=question,
        sources=sources,
    )

    return structured_llm.invoke(prompt)


def reflection_node(state: ResearchState) -> dict:
    """Evaluate research and decide whether additional research is needed."""

    logger.info("reflection.start")

    try:
        reflection = _invoke_llm(
            question=state["question"],
            sources=state["sources"],
        )

        if not reflection.is_sufficient:
            logger.info(
                "reflection.insufficient",
                num_follow_up_queries=len(reflection.follow_up_queries),
            )

            return {
                "status": "reflecting",
                "search_query": reflection.follow_up_queries,
                "reflection": reflection.reasoning,
            }

        logger.info("reflection.sufficient")

        return {
            "status": "completed",
            "reflection": reflection.reasoning,
        }

    except Exception as e:
        logger.exception("reflection.failed")

    return {
        "status": "reflecting",
        "reflection_notes": [reflection.reasoning],
        "follow_up_queries": reflection.follow_up_queries,
        "research_loop_count": state["research_loop_count"] + 1,
    }
