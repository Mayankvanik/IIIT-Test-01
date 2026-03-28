from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from typing import Literal

from agent.state import AgentState
from agent.nodes import generate_sql, execute_sql_node, handle_error, format_response

# Compile condition logic
def check_execution_status(state: AgentState) -> str:
    if state.get("error") == "CONVERSATIONAL":
        return "format_response"
    elif state.get("error") is not None:
        if state.get("retry_count", 0) < 3:
            return "handle_error"
        else:
            return "format_response" # Give up and return the latest error to the user
    else:
        return "format_response"

def build_agent():
    # Define state type
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("generate_sql", generate_sql)
    graph.add_node("execute_sql", execute_sql_node)
    graph.add_node("handle_error", handle_error)
    graph.add_node("format_response", format_response)
    
    # Add edges
    graph.set_entry_point("generate_sql")
    graph.add_edge("generate_sql", "execute_sql")
    
    # Conditional edge on executed sql
    graph.add_conditional_edges(
        "execute_sql", 
        check_execution_status,
        {
            "handle_error": "handle_error",
            "format_response": "format_response"
        }
    )
    
    # Loop back handle_error
    graph.add_edge("handle_error", "execute_sql")
    
    # End node
    graph.add_edge("format_response", END)
    
    # Checkpointer for conversation history
    checkpointer = MemorySaver()
    
    # Compile
    app = graph.compile(checkpointer=checkpointer)
    return app
