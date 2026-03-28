# Conversational BI Agent

A natural-language-powered Business Intelligence (BI) agent built over the **Instacart Market Basket Analysis dataset**. 
This application allows users to ask plain English questions about 34 million grocery orders and receive instant SQL-generated tables, insights, and dynamic charts.

## Features

- **Natural Language to SQL**: Powered by **Gemini (Google GenAI)**, translating complex analytical questions into read-only DuckDB SQL queries.
- **Massive Scale**: Leverages **DuckDB**, an in-process OLAP database, to process and join ~37 million rows of data effortlessly on a local machine without crashing.
- **Dynamic Visualizations**: Uses heuristics to automatically generate the appropriate **Plotly** charts (Bar, Line, Pie, Scatter) based on the structure of the data returned by the query.
- **Conversational Memory**: Built with **LangGraph**, it remembers previous questions so you can ask contextual follow-ups (e.g., *"Show the top 5 departments by order count"* ➔ *"Now show it as a pie chart"*).
- **Error Recovery**: Self-correcting loop that analyzes SQL execution errors and retries generating fixed queries up to 3 times before giving up.
- **Streamlit Web UI**: Clean, interactive chat conversational interface.

---

## Tech Stack

- **Data Layer**: DuckDB
- **LLM / Agent**: LangChain, LangGraph, Google Gemini API (`gemini-1.5-flash` by default)
- **Frontend / UI**: Streamlit
- **Visualizations**: Plotly, Pandas
- **Language**: Python 3.10+

---

## Project Structure

```text
.
├── app.py                   # Main Streamlit web interface
├── config.py                # Environment configurations & variables
├── requirements.txt         # Python dependencies
├── .env                     # API keys (create this from .env.example)
├── db/
│   ├── loader.py            # Data ingestion pipeline (CSVs → DuckDB)
│   └── schema.py            # Instacart database schema context for the LLM
├── agent/
│   ├── graph.py             # LangGraph state machine orchestration
│   ├── nodes.py             # Agent nodes (SQL generation, error handling, formatting)
│   ├── prompts.py           # LLM prompt templates
│   ├── state.py             # TypedDict defining the state of the agent
│   └── tools.py             # DuckDB SQL execution tool
├── charts/
│   └── renderer.py          # Auto-selects and renders Plotly charts
└── data/                    # Generated DuckDB database file (ignored in git)
```

---

## Setup Instructions

### 1. Prerequisites
- Python 3.10+ installed
- Google Gemini API Key
- The Instacart CSV dataset placed in `dataset-csv/` (aisles.csv, departments.csv, products.csv, orders.csv, order_products__prior.csv, order_products__train.csv)

### 2. Environment Setup

Clone the project and create a Python virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

### 3. Add API Keys

Copy the `.env.example` file to create a `.env` file at the root of the project:

```bash
cp .env.example .env
```

Edit `.env` and insert your Gemini API key:
```ini
GEMINI_API_KEY=your_gemini_api_key_here
LLM_MODEL=gemini-1.5-flash
```

### 4. Run the Application

Start the Streamlit app. The first time you run it, the data loader will automatically ingest the 37 million rows of CSV data into a new DuckDB database file in the `data/` folder. This takes about 20-30 seconds.

```bash
streamlit run app.py
```

The app will become available in your browser at `http://localhost:8501`.

---

## Example Queries

Try asking the agent these questions in the Streamlit UI:
- *"How many orders are in the dataset?"*
- *"What are the top 5 most ordered products?"*
- *"Show the top 5 departments by order count."*
- *"Which aisle has the highest number of orders?"*
- *"Plot a bar chart of orders by day of week."*
- *"Show me the top 10 products reordered the most."*

## License
Dataset provided by Instacart for research and non-commercial use.


## store the tables in folder name "dataset-csv"