from nodes.researcher import researcher_node
def call_researcher():
    """
    Calls the researcher function to perform research based on the current state.
    """
    # Placeholder for researcher logic
    print("Researcher called. Performing research...")
    # Here you would implement the actual research logic
    state = {
        "search_query": ["What are the latest advancements in AI research?"],
    }
    r = researcher_node(state)
    return r
print(call_researcher())