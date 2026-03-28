import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent
DATASET_DIR = BASE_DIR / "dataset-csv"
DB_DIR = BASE_DIR / "data"
DUCKDB_PATH = DB_DIR / "instacart.duckdb"

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL", "gemini-2.5-flash")

MAX_RETRIES = 3

# Ensure data dir exists
DB_DIR.mkdir(parents=True, exist_ok=True)
