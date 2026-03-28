import duckdb
import pandas as pd
from typing import Optional, Tuple
from config import DUCKDB_PATH
from utils.helpers import get_logger

logger = get_logger(__name__)

def execute_sql(query: str) -> Tuple[Optional[pd.DataFrame], Optional[str]]:
    """
    Executes a read-only DuckDB SQL query and returns the results as a DataFrame.
    If it fails, returns None and an error string.
    """
    logger.info(f"Executing SQL Query:\n{query}")
    try:
        con = duckdb.connect(str(DUCKDB_PATH), read_only=True)
        # We fetchdf() to get a pandas DataFrame
        df = con.sql(query).fetchdf()
        con.close()
        logger.info(f"Query returned {len(df)} rows.")
        return df, None
    except Exception as e:
        logger.error(f"SQL execution failed: {e}")
        return None, str(e)
