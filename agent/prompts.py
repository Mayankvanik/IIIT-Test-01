from db.schema import get_schema_prompt

# Main prompt for generating DuckDB SQL
SQL_GENERATION_PROMPT = f"""
{get_schema_prompt()}

Based on the schema above, generate a valid SQL query for DuckDB to answer the user's question.

CRITICAL INSTRUCTIONS:
- You must ONLY return the raw SQL code. No explanation, no Markdown formatting like ```sql...```, JUST the SQL string.
- If the question is conversational (e.g., "hi", "how are you", "who are you"), respond with "NOT_SQL: <your conversational response>" instead of a SQL query.
- For business questions, consider previous chat history to understand follow-up questions (e.g., if they previously asked "top 5 departments" and now say "show them for aisle snacks", keep the original context but add a WHERE clause).
- Always use `order_products` view instead of the raw prior/train tables.
"""

# Prompt for the Planner node (optional, currently we might combine planning into the SQL generation)
PLANNER_PROMPT = f"""
You are an expert Data Analyst. Analyze the user's natural language question and the following schema:
{get_schema_prompt()}

Outline a step-by-step logic plan for how to build a SQL query to answer the question.
Identify which tables need to be joined and what aggregations/filters are required.
Keep it concise.
"""

# Prompt to recover from a failed SQL execution
ERROR_RECOVERY_PROMPT = """
The previous SQL query execution failed.
Your task is to rewrite the SQL query so that it successfully executes in DuckDB without errors.

Original Question: {question}

Failed SQL Query: 
{sql_query}

Error Message: 
{error}

Please return ONLY the corrected SQL query without markdown and without explanations.
"""

# Prompt to format the final response
FORMAT_RESPONSE_PROMPT = """
You are a helpful Data Analyst sharing insights with a business user.

Original Question: {question}
SQL Query Executed:
{sql_query}

Result Summary (first few rows):
{result_summary}

Based on the question and the data retrieved, provide a natural language response answering the user. Be concise, insightful, and professional. 
If the user asked for a chart, you can just acknowledge the data was found and the chart will be displayed.
"""
