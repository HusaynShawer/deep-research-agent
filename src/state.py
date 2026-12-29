import operator
from typing import Annotated, Literal, TypedDict

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages


ResearchStatus = Literal[
    "idle", "planning", "researching", "reflecting",
    "synthesizing", "done", "failed",
]


class Source(TypedDict):
    url: str
    title: str
    snippet: str


class ResearchResult(TypedDict):
    query: str
    content: str
    source_ids: list[int]


class Citation(TypedDict):
    index: int
    url: str
    title: str


class ResearchState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]

    status: ResearchStatus
    research_loop_count: int
    max_loops: int

    original_question: str
    search_query: Annotated[list[str], operator.add]
    plan_rationale: str

    web_research_result: Annotated[list[ResearchResult], operator.add]
    sources_gathered: Annotated[list[Source], operator.add]
    reflection_notes: Annotated[list[str], operator.add]
    follow_up_queries: list[str]

    final_report: str
    citations: list[Citation]