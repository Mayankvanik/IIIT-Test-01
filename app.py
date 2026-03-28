import streamlit as st
import pandas as pd

from db.loader import load_data
from agent.graph import build_agent
from charts.renderer import render_chart, auto_select_chart_type
from utils.helpers import get_logger

logger = get_logger(__name__)

st.set_page_config(page_title="Instacart BI Agent", layout="wide")

@st.cache_resource
def initialize():
    """Ensure data is loaded and agent is built only once"""
    logger.info("Initializing application and loading data...")
    load_data()
    return build_agent()

# Initialize Backend
agent = initialize()

# Initialize session state for UI history
if "messages" not in st.session_state:
    st.session_state["messages"] = []
    
if "thread_id" not in st.session_state:
    import uuid
    st.session_state["thread_id"] = str(uuid.uuid4())

# Sidebar
with st.sidebar:
    st.title("🛒 Instacart BI")
    st.markdown("""
    Ask natural language questions about the 3.4M Instacart orders dataset!
    
    **Example Questions:**
    - "How many orders are in the dataset?"
    - "What are the top 5 most ordered products?"
    - "Show the top 5 departments by order count."
    - "Which aisle has the highest number of orders?"
    - "Plot a bar chart of orders by day of week."
    """)
    st.markdown("---")
    st.markdown("**Powered by**")
    st.markdown("DuckDB + LangGraph + Gemini + Plotly")

# Main Chat View
st.title("Conversational BI Agent")

# Render previous messages
for msg in st.session_state["messages"]:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        if msg.get("data") is not None and not msg["data"].empty:
            with st.expander("View Data"):
                st.dataframe(msg["data"])
        if msg.get("chart") is not None:
            st.plotly_chart(msg["chart"], use_container_width=True)

# User Input
if prompt := st.chat_input("Ask about your dataset..."):
    # Add user message to UI state
    st.session_state["messages"].append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    # Convert UI messages to LangGraph chat history logic
    chat_history = [{"role": m["role"], "content": m["content"]} for m in st.session_state["messages"]]
    
    # Process with Agent
    with st.chat_message("assistant"):
        with st.status("Analyzing...", expanded=True) as status:
            config = {"configurable": {"thread_id": st.session_state["thread_id"]}}
            
            # Formulate state for the graph
            init_state = {
                "question": prompt,
                "chat_history": chat_history,
                "retry_count": 0
            }
            
            accumulated_state = {}
            try:
                for s in agent.stream(init_state, config=config):
                    node_name = list(s.keys())[0]
                    status.update(label=f"Running {node_name}...", state="running")
                    accumulated_state.update(s[node_name])  # merge each node's partial delta
                final_state = accumulated_state
                status.update(label="Done!", state="complete")
            except Exception as e:
                logger.error(f"Agent error: {e}")
                status.update(label="Failed!", state="error")
                st.error("Failed to generate response. Check logs.")
        
        if final_state:
            # Display language response
            response_text = final_state.get("response", "I'm sorry, I couldn't figure it out.")
            
            # Display explicitly any SQL errors
            error_msg = final_state.get("error")
            if error_msg and error_msg != "CONVERSATIONAL":
                st.error(f"SQL Error: {error_msg}")
            else:
                st.write(response_text)
                
            # Process table results & optional charts
            records = final_state.get("query_result")
            df = pd.DataFrame(records) if records else None
            chart_fig = None
            if df is not None and not df.empty:
                # Is user asking for a chart? Or maybe heuristic suggests one?
                user_wants_chart = any(keyword in prompt.lower() for keyword in ["chart", "plot", "graph", "histogram"])
                implied_chart_type = None
                
                if "pie" in prompt.lower(): implied_chart_type = "pie"
                elif "bar" in prompt.lower(): implied_chart_type = "bar"
                elif "line" in prompt.lower() or "trend" in prompt.lower(): implied_chart_type = "line"
                elif "scatter" in prompt.lower(): implied_chart_type = "scatter"
                
                # Check heuristics
                auto_type = auto_select_chart_type(df)
                
                if implied_chart_type or (user_wants_chart and auto_type):
                    chart_type = implied_chart_type or auto_type
                    chart_fig = render_chart(df, chart_type=chart_type)
                    
            if df is not None:
                with st.expander("View Data"):
                    st.dataframe(df)
                    st.code(final_state.get("sql_query"), language="sql")
                    
            if chart_fig:
                st.plotly_chart(chart_fig, use_container_width=True)
                
            # Store assistant response to session state (store records, not df)
            st.session_state["messages"].append({
                "role": "assistant",
                "content": response_text,
                "data": df,
                "chart": chart_fig
            })
