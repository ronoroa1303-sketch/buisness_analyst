import os
import pandas as pd
from sqlalchemy import create_engine
from utils.logger import setup_logger

logger = setup_logger("ingest_csv")

# Paths
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(PROJECT_ROOT, "data", "business_data.db")
DB_URL = f"sqlite:///{DB_PATH}"
# The user's external data folder
EXTERNAL_DATA_DIR = os.path.join(os.path.dirname(PROJECT_ROOT), "data", "docs", "olist_dataset")

def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """Cleaning column names for SQL best practices."""
    df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_').str.replace('-', '_')
    return df

def validate_data_types(df: pd.DataFrame) -> pd.DataFrame:
    """Attempt basic type inference/validation."""
    # Convert obvious date columns
    for col in df.columns:
        if 'date' in col or 'time' in col:
            try:
                df[col] = pd.to_datetime(df[col], errors='coerce')
            except Exception:
                pass
    return df

def ingest_csvs():
    if not os.path.exists(EXTERNAL_DATA_DIR):
        logger.error(f"Cannot find CSV directory at {EXTERNAL_DATA_DIR}")
        return

    logger.info(f"Connecting to database at {DB_URL}")
    engine = create_engine(DB_URL)

    csv_files = [f for f in os.listdir(EXTERNAL_DATA_DIR) if f.endswith('.csv')]
    if not csv_files:
        logger.warning(f"No CSV files found in {EXTERNAL_DATA_DIR}")
        return

    for file in csv_files:
        file_path = os.path.join(EXTERNAL_DATA_DIR, file)
        table_name = file.replace('.csv', '')
        
        try:
            logger.info(f"Reading {file_path}")
            df = pd.read_csv(file_path)
            
            # Clean and validate
            df = clean_column_names(df)
            df = validate_data_types(df)
            
            logger.info(f"Inserting {len(df)} rows into table '{table_name}'")
            # Ingest to DB
            df.to_sql(table_name, con=engine, if_exists='replace', index=False)
            logger.info(f"Successfully processed {file}.")
            
        except Exception as e:
            logger.error(f"Failed to ingest {file}: {e}")

if __name__ == "__main__":
    ingest_csvs()
