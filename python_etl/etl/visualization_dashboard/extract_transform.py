# etl/visualisation/extract_transform.py

import pandas as pd
import numpy as np
import logging
import os

from etl.config import (
    CLEANED_ECONOMY_DATA_PATH,
    HEALTH_TRANSFORMED_DATA_PATH,
    CLEANED_CLIMATE_DATA_PATH,
    FINAL_MERGED_DATA_PATH
)

def setup_logging():
    """
    Configures the logging settings.
    Logs are written to both console and a log file.
    """
    # Define the log file path relative to the FINAL_MERGED_DATA_PATH
    log_file = os.path.join(os.path.dirname(FINAL_MERGED_DATA_PATH), '..', 'logs', 'extract_transform.log')
    os.makedirs(os.path.dirname(log_file), exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,  # Set to DEBUG for more detailed logs
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )

def rename_columns(df, column_mapping, dataset_name):
    """
    Renames columns in the DataFrame based on the provided mapping.

    :param df: pandas DataFrame
    :param column_mapping: dict mapping old column names to new column names
    :param dataset_name: str name of the dataset for logging
    :return: DataFrame with renamed columns
    """
    logging.info(f"Renaming columns for {dataset_name}.")
    df = df.rename(columns=column_mapping)
    logging.debug(f"Columns after renaming for {dataset_name}: {df.columns.tolist()}")
    return df

def verify_columns(df, required_columns, dataset_name):
    """
    Verifies that all required columns are present in the DataFrame.

    :param df: pandas DataFrame
    :param required_columns: list of required column names
    :param dataset_name: str name of the dataset for logging
    :raises KeyError: if any required column is missing
    """
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        error_msg = f"Missing columns in {dataset_name}: {missing_columns}"
        logging.error(error_msg)
        raise KeyError(error_msg)
    logging.info(f"All required columns are present in {dataset_name}.")

def load_and_prepare_data():
    """
    Loads, renames, and verifies the economic, health, and climate data.

    :return: Tuple of prepared DataFrames (economy_df, health_df, climate_df)
    """
    # 1. Load Economic Data
    logging.info(f"Loading economic data from {CLEANED_ECONOMY_DATA_PATH}")
    economy_df = pd.read_csv(CLEANED_ECONOMY_DATA_PATH)
    logging.debug(f"Economic Data Columns: {economy_df.columns.tolist()}")

    # Define column renaming mapping for Economic Data
    economy_column_mapping = {
        'country': 'country_name',
        'country_code': 'country_code',
        'year': 'year',
        'total_population': 'total_population',
        'population_growth': 'population_growth',
        'labor_force_participation': 'labor_force_participation',
        'gdp_current_usd': 'gdp_current_usd',
        'gdp_per_capita_usd': 'gdp_per_capita_usd',
        'gdp_deflator': 'gdp_deflator',
        'unemployment_rate': 'unemployment_rate',
        'health_exp_pct_gdp': 'health_exp_pct_gdp',
        'health_exp_per_capita': 'health_exp_per_capita',
        'physicians_per_1000': 'physicians_per_1000',
        'poverty_headcount_ratio': 'poverty_headcount_ratio',
        'inflation_pct': 'inflation_pct'
    }
    economy_df = rename_columns(economy_df, economy_column_mapping, 'Economic Data')

    # Verify required columns in Economic Data
    required_economy_columns = [
        'country_code', 'country_name', 'year', 'total_population', 'population_growth',
        'labor_force_participation', 'gdp_current_usd', 'gdp_per_capita_usd',
        'gdp_deflator', 'unemployment_rate', 'health_exp_pct_gdp',
        'health_exp_per_capita', 'physicians_per_1000', 'poverty_headcount_ratio',
        'inflation_pct'
    ]
    verify_columns(economy_df, required_economy_columns, 'Economic Data')

    # 2. Load Health Data
    logging.info(f"Loading health data from {HEALTH_TRANSFORMED_DATA_PATH}")
    health_df = pd.read_csv(HEALTH_TRANSFORMED_DATA_PATH)
    logging.debug(f"Health Data Columns: {health_df.columns.tolist()}")

    # Define column renaming mapping for Health Data
    health_column_mapping = {
        'country_code': 'country_code',
        'year': 'year',
        'region': 'region',
        'adult_physical_activity_percentage': 'adult_physical_activity_percentage',
        'obesity_adults_percentage': 'obesity_adults_percentage',
        'maternal_mortality_ratio': 'maternal_mortality_ratio',
        'fresh_water_data': 'fresh_water_data',
        'tuberculosis_data': 'tuberculosis_data',
        'life_expectancy_at_birth': 'life_expectancy_at_birth',
        'hiv_data': 'hiv_data',
        'adult_mortality_rate': 'adult_mortality_rate'
    }
    health_df = rename_columns(health_df, health_column_mapping, 'Health Data')

    # Verify required columns in Health Data
    required_health_columns = [
        'country_code', 'year', 'region', 'adult_physical_activity_percentage',
        'obesity_adults_percentage', 'maternal_mortality_ratio', 'fresh_water_data',
        'tuberculosis_data', 'life_expectancy_at_birth', 'hiv_data', 'adult_mortality_rate'
    ]
    verify_columns(health_df, required_health_columns, 'Health Data')

    # 3. Load Climate Data
    logging.info(f"Loading climate data from {CLEANED_CLIMATE_DATA_PATH}")
    climate_df = pd.read_csv(CLEANED_CLIMATE_DATA_PATH)
    logging.debug(f"Climate Data Columns: {climate_df.columns.tolist()}")

    # Define column renaming mapping for Climate Data
    climate_column_mapping = {
        'COUNTRY_NAME': 'country_name',
        'COUNTRY_CODE': 'country_code',
        'YEAR': 'year',
        'METHANE_EMISSION': 'methane_emission',
        'CARBON_DIOXIDE_EMISSION': 'carbon_dioxide_emission',
        'NITROUS_EMISSION': 'nitrous_emission',
        'TOTAL_EMISSIONS': 'total_emissions'
    }
    climate_df = rename_columns(climate_df, climate_column_mapping, 'Climate Data')

    # Verify required columns in Climate Data
    required_climate_columns = [
        'country_code', 'country_name', 'year', 'methane_emission',
        'carbon_dioxide_emission', 'nitrous_emission', 'total_emissions'
    ]
    verify_columns(climate_df, required_climate_columns, 'Climate Data')

    return economy_df, health_df, climate_df

def merge_datasets(economy_df, health_df, climate_df):
    """
    Merges the economic, health, and climate DataFrames on 'country_code' and 'year'.

    :param economy_df: pandas DataFrame for economic data
    :param health_df: pandas DataFrame for health data
    :param climate_df: pandas DataFrame for climate data
    :return: Merged pandas DataFrame
    """
    logging.info("Merging Economic and Health data on 'country_code' and 'year'.")
    merged_df = pd.merge(
        economy_df,
        health_df,
        on=['country_code', 'year'],
        how='inner',
        suffixes=('', '_health')
    )
    logging.debug(f"Merged Data Columns after Economic and Health merge: {merged_df.columns.tolist()}")

    # Drop redundant columns from Health Data if any
    redundant_health_cols = [col for col in merged_df.columns if col.endswith('_health')]
    if redundant_health_cols:
        logging.info(f"Dropping redundant Health Data columns: {redundant_health_cols}")
        merged_df.drop(columns=redundant_health_cols, inplace=True)

    logging.info("Merging with Climate data on 'country_code' and 'year'.")
    final_df = pd.merge(
        merged_df,
        climate_df,
        on=['country_code', 'year'],
        how='inner',
        suffixes=('', '_climate')
    )
    logging.debug(f"Final Merged Data Columns after Climate merge: {final_df.columns.tolist()}")

    # Drop redundant columns from Climate Data if any
    redundant_climate_cols = [col for col in final_df.columns if col.endswith('_climate')]
    if redundant_climate_cols:
        logging.info(f"Dropping redundant Climate Data columns: {redundant_climate_cols}")
        final_df.drop(columns=redundant_climate_cols, inplace=True)

    return final_df

def handle_missing_data(df):
    """
    Handles missing data by performing linear interpolation on numeric columns and forward filling on categorical columns.

    :param df: pandas DataFrame
    :return: DataFrame with missing data handled
    """
    logging.info("Handling missing data.")

    # Initial Missing Data Assessment
    missing_before = df.isnull().sum()
    logging.info(f"Missing values before handling:\n{missing_before}")

    # Identify numeric columns for interpolation
    numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()
    logging.info(f"Numeric columns for interpolation: {numeric_columns}")

    # Perform linear interpolation on numeric columns
    df[numeric_columns] = df[numeric_columns].interpolate(method='linear')

    # Identify categorical columns for forward filling
    categorical_columns = df.select_dtypes(include=['object', 'category']).columns.tolist()
    logging.info(f"Categorical columns for forward filling: {categorical_columns}")

    # Perform forward fill on categorical columns
    df[categorical_columns] = df[categorical_columns].fillna(method='ffill')

    # Final Missing Data Assessment
    missing_after = df.isnull().sum()
    if missing_after.any():
        logging.warning(f"Missing values after handling:\n{missing_after[missing_after > 0]}")
    else:
        logging.info("No missing values remaining after handling.")

    return df

def save_final_dataset(df):
    """
    Saves the final merged DataFrame to the specified CSV path.

    :param df: pandas DataFrame to save
    """
    logging.info(f"Saving the final merged dataset to {FINAL_MERGED_DATA_PATH}")
    os.makedirs(os.path.dirname(FINAL_MERGED_DATA_PATH), exist_ok=True)
    df.to_csv(FINAL_MERGED_DATA_PATH, index=False)
    logging.info("Final merged dataset saved successfully.")

def extract_and_transform():
    """
    Main function to execute the extraction and transformation process.
    """
    setup_logging()
    logging.info("Starting the Extract and Transform process.")

    try:
        # Load and prepare data
        economy_df, health_df, climate_df = load_and_prepare_data()

        # Merge datasets
        final_df = merge_datasets(economy_df, health_df, climate_df)

        # Handle missing data
        final_df = handle_missing_data(final_df)

        # Save the final dataset
        save_final_dataset(final_df)

        logging.info("Extract and Transform process completed successfully.")

    except KeyError as e:
        logging.error(f"KeyError during Extract and Transform: {e}")
    except Exception as e:
        logging.error(f"Unexpected error during Extract and Transform: {e}")

if __name__ == "__main__":
    extract_and_transform()
