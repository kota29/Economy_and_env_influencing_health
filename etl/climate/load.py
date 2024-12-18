# etl/climate/load.py

import pandas as pd
from sqlalchemy import create_engine
from etl.config import env_POSTGRESQL_URI
import logging

def load_cleaned_climate_data(cleaned_table_name="cleaned_climate_data"):
    """
    Loads the cleaned climate data from PostgreSQL into a pandas DataFrame.

    Parameters:
    - cleaned_table_name (str): Name of the cleaned data table in PostgreSQL.

    Returns:
    - data (DataFrame): The cleaned climate data.
    """
    logging.info(f"Loading cleaned climate data from table: '{cleaned_table_name}'.")
    engine = create_engine(env_POSTGRESQL_URI)
    try:
        with engine.connect() as conn:
            data = pd.read_sql(f"SELECT * FROM {cleaned_table_name}", conn)
        logging.info(f"Successfully loaded {len(data)} records from '{cleaned_table_name}'.")
        return data
    except Exception as e:
        logging.error(f"Failed to load data from '{cleaned_table_name}': {e}")
        raise
