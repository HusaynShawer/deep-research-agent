from langchain_core.messages import AIMessage
from deep_research_agent.state import ResearchState


def planner_node(state: ResearchState) -> dict:
    """Generate 2 search queries from the user's question."""
    
    question = state["messages"][-1].content

    gen_queries = [
        f"introduction to {question}",
        f"challenges related to {question}",
    ]

    return {
        "status": "planning",
        "original_question": question,      
        "search_query": gen_queries,        
        "plan_rationale": "One query for background, one for challenges.",
        "messages": [
            AIMessage(content=f"I generated {len(gen_queries)} search queries.")
        ],
    }