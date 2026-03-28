import duckdb
import os
from config import DUCKDB_PATH, DATASET_DIR
from utils.helpers import get_logger

logger = get_logger(__name__)

def load_data():
    """
    Connects to DuckDB and creates tables from the CSV files in `dataset-csv` if they don't exist.
    """
    db_file_exists = os.path.exists(DUCKDB_PATH)
    con = duckdb.connect(str(DUCKDB_PATH))
    
    if db_file_exists:
        # Verify if tables are present. If yes, we can skip loading.
        tables = con.sql("SHOW TABLES").fetchall()
        if len(tables) >= 6:
            logger.info("DuckDB database already contains tables. Skipping data ingestion.")
            return

    logger.info("Starting data ingestion into DuckDB...")
    
    csv_files = {
        "aisles": "aisles.csv",
        "departments": "departments.csv",
        "products": "products.csv",
        "orders": "orders.csv",
        "order_products__prior": "order_products__prior.csv",
        "order_products__train": "order_products__train.csv",
    }
    
    for table_name, file_name in csv_files.items():
        csv_path = DATASET_DIR / file_name
        if not csv_path.exists():
            logger.error(f"File not found: {csv_path}")
            continue
            
        logger.info(f"Loading {table_name}...")
        # read_csv_auto automatically infers schema
        con.execute(f"CREATE TABLE IF NOT EXISTS {table_name} AS SELECT * FROM read_csv_auto('{csv_path}')")
        
    logger.info("Creating a united view for order_products...")
    con.execute('''
        CREATE VIEW IF NOT EXISTS order_products AS 
        SELECT *, 'prior' as eval_set FROM order_products__prior
        UNION ALL
        SELECT *, 'train' as eval_set FROM order_products__train
    ''')
    
    # Adding some simple indexes to speed up joins.
    # DuckDB is very fast, but defining indexes helps explicitly.
    logger.info("Creating indexes on frequently joined columns...")
    con.execute("CREATE INDEX IF NOT EXISTS idx_orders_user_id ON orders(user_id)")
    con.execute("CREATE INDEX IF NOT EXISTS idx_orders_order_id ON orders(order_id)")
    con.execute("CREATE INDEX IF NOT EXISTS idx_products_product_id ON products(product_id)")
    con.execute("CREATE INDEX IF NOT EXISTS idx_products_department_id ON products(department_id)")
    con.execute("CREATE INDEX IF NOT EXISTS idx_products_aisle_id ON products(aisle_id)")
    
    logger.info("Data ingestion completed successfully.")
    
    # Let's verify counts
    for table_name in csv_files.keys():
        count = con.sql(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
        logger.info(f"Table {table_name} loaded with {count} rows.")
        
    con.close()

if __name__ == "__main__":
    load_data()
