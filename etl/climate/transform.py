# etl/climate/transform.py

import logging
from sqlalchemy import create_engine, text
from etl.config import env_POSTGRESQL_URI

def clean_climate_data(raw_table_name="raw_climate_data", cleaned_table_name="cleaned_climate_data"):
    """
    Cleans the raw climate data by removing incomplete records, calculating total emissions,
    and creating a cleaned table in PostgreSQL.

    Parameters:
    - raw_table_name (str): Name of the raw data table in PostgreSQL.
    - cleaned_table_name (str): Name of the cleaned data table to be created in PostgreSQL.
    """
    engine = create_engine(env_POSTGRESQL_URI)
    logging.info("Starting transformation of climate data.")

    # SQL Queries with standardized column names
    # Note: Removed semicolon inside the subquery
    clean_query = f"""
    SELECT *
    FROM {raw_table_name}
    WHERE "METHANE_EMISSION" IS NOT NULL
      AND "CARBON_DIOXIDE_EMISSION" IS NOT NULL
      AND "NITROUS_EMISSION" IS NOT NULL
    """

    # Adding TOTAL_EMISSIONS and selecting required columns
    transform_query = f"""
    CREATE TABLE {cleaned_table_name} AS
    SELECT
        "COUNTRY_NAME",
        "COUNTRY_CODE",
        "YEAR",
        "METHANE_EMISSION",
        "CARBON_DIOXIDE_EMISSION",
        "NITROUS_EMISSION",
        ("METHANE_EMISSION" + "CARBON_DIOXIDE_EMISSION" + "NITROUS_EMISSION") AS "TOTAL_EMISSIONS"
    FROM (
        {clean_query}
    ) AS cleaned_data
    """

    try:
        with engine.begin() as conn:  # Begin a transaction
            # Drop the cleaned_climate_data table if it exists to ensure replacement
            logging.info(f"Dropping table '{cleaned_table_name}' if it exists.")
            drop_table_query = f"DROP TABLE IF EXISTS {cleaned_table_name};"
            conn.execute(text(drop_table_query))
            logging.info(f"Table '{cleaned_table_name}' dropped successfully (if it existed).")

            # Create the cleaned_climate_data table with cleaned data
            logging.info(f"Creating table '{cleaned_table_name}' with cleaned data.")
            conn.execute(text(transform_query))
            logging.info(f"Table '{cleaned_table_name}' created successfully.")
    except Exception as e:
        logging.error(f"Error during transformation: {e}")
        raise
