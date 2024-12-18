# etl/climate/extract.py

import pandas as pd
from sqlalchemy import create_engine
from etl.config import env_POSTGRESQL_URI, EUROPEAN_COUNTRY_CODES
import logging

def extract_climate_data(file_paths, indicator_names, raw_table_name="raw_climate_data"):
    """
    Extracts climate data from CSV files, transforms it into a wide format,
    filters for European countries, and loads it into PostgreSQL.

    Parameters:
    - file_paths (list): List of file paths to the CSV files.
    - indicator_names (list): List of indicator names corresponding to each file.
    - raw_table_name (str): Name of the PostgreSQL table to load the raw data into.

    Returns:
    - pivoted_data (DataFrame): The transformed and filtered DataFrame in wide format.
    """
    data_frames = []

    # Process each file and corresponding indicator
    for file_path, indicator_name in zip(file_paths, indicator_names):
        logging.info(f"Processing file: {file_path} for indicator: {indicator_name}")
        
        # Read CSV file
        try:
            df = pd.read_csv(file_path)
            logging.info(f"Successfully read {file_path}.")
        except Exception as e:
            logging.error(f"Failed to read {file_path}: {e}")
            raise
        
        # Clean column names
        df.rename(columns=lambda x: x.strip().strip('"\ufeff'), inplace=True)
        df.columns = [col.strip().replace(' ', '_').upper() for col in df.columns]
        logging.info("Column names cleaned and standardized.")

        # Select relevant columns (COUNTRY_NAME, COUNTRY_CODE, and year columns)
        year_columns = [col for col in df.columns if col.isdigit()]
        selected_columns = ["COUNTRY_NAME", "COUNTRY_CODE"] + year_columns
        df = df[selected_columns]
        logging.info(f"Selected columns: {selected_columns}.")

        # Melt the DataFrame to long format with a generic 'value' column
        df_melted = df.melt(id_vars=["COUNTRY_NAME", "COUNTRY_CODE"], var_name="YEAR", value_name="value")
        df_melted["YEAR"] = pd.to_numeric(df_melted["YEAR"], errors='coerce')
        df_melted["indicator_name"] = indicator_name.upper().replace(' ', '_')  # Standardize indicator name
        logging.info(f"Melted DataFrame for indicator '{indicator_name}' with {len(df_melted)} records.")

        # Append to the list of DataFrames
        data_frames.append(df_melted)

    if not data_frames:
        logging.error("No data frames were extracted. Extraction aborted.")
        raise ValueError("No data frames were extracted. Please check the input files.")

    # Concatenate all DataFrames into one
    logging.info("Concatenating all extracted DataFrames.")
    merged_data = pd.concat(data_frames, axis=0)
    logging.info(f"Total records after concatenation: {len(merged_data)}.")

    # Filter for European countries
    logging.info("Filtering data for European countries.")
    filtered_data = merged_data[merged_data['COUNTRY_CODE'].isin(EUROPEAN_COUNTRY_CODES)]
    logging.info(f"Records after filtering for Europe: {len(filtered_data)}.")

    if filtered_data.empty:
        logging.error("No records found for European countries. Extraction aborted.")
        raise ValueError("No records found for European countries. Please check the country codes and data.")

    # Pivot the filtered data to wide format
    logging.info("Pivoting data to wide format.")
    try:
        pivoted_data = filtered_data.pivot_table(
            index=["COUNTRY_NAME", "COUNTRY_CODE", "YEAR"],
            columns="indicator_name",
            values="value",
            aggfunc='first'  # Handle duplicates by taking the first occurrence
        ).reset_index()
        pivoted_data.columns.name = None  # Remove the aggregation name
        logging.info("Pivoting successful. Data is now in wide format.")
    except Exception as e:
        logging.error(f"Error during pivoting: {e}")
        raise

    # Validate presence of required columns
    required_columns = ["COUNTRY_NAME", "COUNTRY_CODE", "YEAR", "METHANE_EMISSION", "CARBON_DIOXIDE_EMISSION", "NITROUS_EMISSION"]
    missing_columns = [col for col in required_columns if col not in pivoted_data.columns]
    if missing_columns:
        logging.error(f"Missing columns after pivoting: {missing_columns}")
        raise ValueError(f"Missing columns: {missing_columns}")
    else:
        logging.info("All required columns are present in the pivoted data.")

    # Load the pivoted data into PostgreSQL
    logging.info(f"Loading data into PostgreSQL table: {raw_table_name}.")
    engine = create_engine(env_POSTGRESQL_URI)
    try:
        pivoted_data.to_sql(raw_table_name, engine, if_exists="replace", index=False)
        logging.info(f"Successfully loaded data into '{raw_table_name}'.")
    except Exception as e:
        logging.error(f"Failed to load data into '{raw_table_name}': {e}")
        raise

    return pivoted_data
