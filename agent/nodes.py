import json
import pandas as pd
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from config import LLM_MODEL, MAX_RETRIES
from agent.state import AgentState
from agent.prompts import SQL_GENERATION_PROMPT, FORMAT_RESPONSE_PROMPT, ERROR_RECOVERY_PROMPT
from agent.tools import execute_sql
from utils.helpers import get_logger

logger = get_logger(__name__)

def get_llm():
    return ChatGoogleGenerativeAI(model=LLM_MODEL, temperature=0.0)

def generate_sql(state: AgentState) -> dict:
    """ Generates duckdb sql from natural language context. """
    logger.info("Node: generate_sql")
    llm = get_llm()
    
    # We pass the chat history to the LLM to give context for follow-ups
    history_str = json.dumps(state.get("chat_history", []), indent=2)
    question = state["question"]
    
    prompt = f"{SQL_GENERATION_PROMPT}\n\nChat History (for context):\n{history_str}\n\nUser Question:\n{question}\n\nSQL query:"
    
    response = llm.invoke(prompt)
    sql_query = response.content.strip()
    print('llll',type(sql_query))
    print(sql_query)
#     sql_query = """SELECT p.product_name, a.aisle, COUNT(*) AS total_orders
# FROM order_products op
# JOIN products p ON op.product_id = p.product_id
# JOIN aisles a ON p.aisle_id = a.aisle_id
# GROUP BY p.product_name, a.aisle
# ORDER BY total_orders DESC
# LIMIT 10;"""
    
    # Remove any markdown formatting if present
    if sql_query.startswith("```sql"):
        sql_query = sql_query.replace("```sql", "", 1).strip()
    if sql_query.endswith("```"):
        sql_query = sql_query.rsplit("```", 1)[0].strip()
        
    return {"sql_query": sql_query}

def execute_sql_node(state: AgentState) -> dict:
    """ Executes sql and advances state depending on error/success. """
    logger.info("Node: execute_sql")
    sql_query = state.get("sql_query", "")
    
    # Check if the generator decided it was just a conversational response
    if sql_query.startswith("NOT_SQL:"):
        response = sql_query.split("NOT_SQL:")[1].strip()
        return {
            "query_result": None,
            "error": "CONVERSATIONAL",  # Using error field gracefully as a flag
            "response": response
        }
        
    df, error_msg = execute_sql(sql_query)
        
    if error_msg:
        return {"query_result": None, "error": error_msg}
    
    # Convert DataFrame → list of dicts so LangGraph MemorySaver can serialize it
    result_records = df.to_dict(orient="records") if df is not None else None
        
    return {"query_result": result_records, "error": None}

def handle_error(state: AgentState) -> dict:
    """ On error, asks the LLM to fix the query. """
    logger.info("Node: handle_error")
    llm = get_llm()
    
    prompt_template = PromptTemplate(
        input_variables=["question", "sql_query", "error"],
        template=ERROR_RECOVERY_PROMPT
    )
    
    prompt = prompt_template.format(
        question=state["question"],
        sql_query=state.get("sql_query", ""),
        error=state.get("error", "")
    )
    
    response = llm.invoke(prompt)
    new_sql = response.content.strip()
    
    if new_sql.startswith("```sql"):
        new_sql = new_sql.replace("```sql", "", 1).strip()
    if new_sql.endswith("```"):
        new_sql = new_sql.rsplit("```", 1)[0].strip()
        
    return {
        "sql_query": new_sql, 
        "error": None, 
        "retry_count": state.get("retry_count", 0) + 1
    }

def format_response(state: AgentState) -> dict:
    """ Format natural language answer of the query. """
    logger.info("Node: format_response")
    
    if state.get("error") == "CONVERSATIONAL":
        return {"response": state.get("response")}
        
    records = state.get("query_result")
    df = pd.DataFrame(records) if records else None
    
    # Limit to string summary to prevent huge context token usage
    result_summary = df.head(10).to_string() if df is not None and not df.empty else "No results found."
    
    llm = ChatGoogleGenerativeAI(model=LLM_MODEL, temperature=0.7)
    
    prompt_template = PromptTemplate(
        input_variables=["question", "sql_query", "result_summary"],
        template=FORMAT_RESPONSE_PROMPT
    )
    
    prompt = prompt_template.format(
        question=state["question"],
        sql_query=state.get("sql_query", ""),
        result_summary=result_summary
    )
    
    response = llm.invoke(prompt)
    
    return {"response": response.content}
