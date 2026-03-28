from typing import TypedDict, Annotated, List, Optional, Dict, Any
import operator

class AgentState(TypedDict):
    """
    State object flowing through the LangGraph graph for Conversational BI.
    """
    question: str
    chat_history: List[dict]  # [{"role": "user/assistant", "content": "..."}]
    
    # Optional fields generated during the process
    plan: Optional[str]
    sql_query: Optional[str]
    query_result: Optional[List[Dict]]  # stored as list of dicts (msgpack-safe)
    error: Optional[str]
    retry_count: Annotated[int, operator.add]
    
    chart_config: Optional[dict]  # {"type": "bar", "x": "col1", "y": "col2", "title": "..."}
    response: Optional[str]       # Final natural language summary
