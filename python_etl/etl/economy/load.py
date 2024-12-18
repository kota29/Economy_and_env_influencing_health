# load.py

import logging
import os  # New import for directory operations
import pandas as pd
from sqlalchemy import create_engine, text
from etl.config import (
    POSTGRESQL_URI, TRANSFORMED_ECONOMY_DATA_PATH, CLEANED_ECONOMY_DATA_PATH
)

def load_data():
    logging.info("Starting data loading into PostgreSQL.")

    try:
        # Read transformed data
        df = pd.read_csv(TRANSFORMED_ECONOMY_DATA_PATH)
        logging.info("Transformed data loaded into DataFrame.")

        # Connect to PostgreSQL
        engine = create_engine(POSTGRESQL_URI)

        with engine.connect() as connection:
            logging.info("Connected to PostgreSQL.")

            # Start transaction
            with connection.begin():
                # Drop dependent views if any
                drop_dependent_views_sql = """
                DO $$
                DECLARE
                    view_record RECORD;
                BEGIN
                    FOR view_record IN
                        SELECT dependent_ns.nspname AS dependent_schema,
                               dependent_view.relname AS dependent_view_name
                        FROM pg_depend
                        JOIN pg_rewrite ON pg_depend.objid = pg_rewrite.oid
                        JOIN pg_class AS dependent_view ON pg_rewrite.ev_class = dependent_view.oid
                        JOIN pg_class AS referenced_table ON pg_depend.refobjid = referenced_table.oid
                        JOIN pg_namespace AS dependent_ns ON dependent_ns.oid = dependent_view.relnamespace
                        WHERE referenced_table.relname IN ('population', 'gdp', 'unemployment', 'health_expenditure', 'poverty', 'consumer_price_inflation')
                            AND dependent_view.relkind = 'v'
                    LOOP
                        EXECUTE 'DROP VIEW IF EXISTS ' || quote_ident(view_record.dependent_schema) || '.' || quote_ident(view_record.dependent_view_name) || ' CASCADE;';
                        RAISE NOTICE 'Dropped view: %', view_record.dependent_view_name;
                    END LOOP;
                END $$;
                """
                connection.execute(text(drop_dependent_views_sql))
                logging.info("Dropped dependent views.")

                # Drop and recreate tables
                tables = {
                    'population': """CREATE TABLE population (
                        country VARCHAR(100),
                        country_code VARCHAR(10),
                        year INTEGER,
                        total_population BIGINT,
                        population_growth FLOAT,
                        labor_force_participation FLOAT
                    );""",
                    'gdp': """CREATE TABLE gdp (
                        country VARCHAR(100),
                        country_code VARCHAR(10),
                        year INTEGER,
                        gdp_current_usd NUMERIC,
                        gdp_per_capita_usd NUMERIC,
                        gdp_deflator NUMERIC
                    );""",
                    'unemployment': """CREATE TABLE unemployment (
                        country VARCHAR(100),
                        country_code VARCHAR(10),
                        year INTEGER,
                        unemployment_rate NUMERIC
                    );""",
                    'health_expenditure': """CREATE TABLE health_expenditure (
                        country VARCHAR(100),
                        country_code VARCHAR(10),
                        year INTEGER,
                        health_exp_pct_gdp NUMERIC,
                        health_exp_per_capita NUMERIC,
                        physicians_per_1000 NUMERIC
                    );""",
                    'poverty': """CREATE TABLE poverty (
                        country VARCHAR(100),
                        country_code VARCHAR(10),
                        year INTEGER,
                        poverty_headcount_ratio NUMERIC
                    );""",
                    'consumer_price_inflation': """CREATE TABLE consumer_price_inflation (
                        country VARCHAR(100),
                        country_code VARCHAR(10),
                        year INTEGER,
                        inflation_pct NUMERIC
                    );"""
                }

                for table_name, create_table_sql in tables.items():
                    # Drop table if exists
                    drop_table_sql = f"DROP TABLE IF EXISTS {table_name};"
                    connection.execute(text(drop_table_sql))
                    logging.info(f"Dropped table if exists: {table_name}")

                    # Create table
                    connection.execute(text(create_table_sql))
                    logging.info(f"Created table: {table_name}")

                # Insert data into tables
                insert_data_into_tables(df, connection)

                # Recreate views
                recreate_views_sql = """
                CREATE OR REPLACE VIEW european_economic_indicators_vw AS
                SELECT
                    p.country,
                    p.country_code,
                    p.year,
                    p.total_population,
                    p.population_growth,
                    p.labor_force_participation,
                    g.gdp_current_usd,
                    g.gdp_per_capita_usd,
                    g.gdp_deflator,
                    u.unemployment_rate,
                    h.health_exp_pct_gdp,
                    h.health_exp_per_capita,
                    h.physicians_per_1000,
                    pov.poverty_headcount_ratio,
                    cpi.inflation_pct
                FROM population p
                LEFT JOIN gdp g ON p.country_code = g.country_code AND p.year = g.year
                LEFT JOIN unemployment u ON p.country_code = u.country_code AND p.year = u.year
                LEFT JOIN health_expenditure h ON p.country_code = h.country_code AND p.year = h.year
                LEFT JOIN poverty pov ON p.country_code = pov.country_code AND p.year = pov.year
                LEFT JOIN consumer_price_inflation cpi ON p.country_code = cpi.country_code AND p.year = cpi.year;
                """
                connection.execute(text(recreate_views_sql))
                logging.info("Recreated view 'european_economic_indicators_vw'.")

                # **Begin Addition: Export View to CSV**
                export_view_to_csv(connection)
                # **End Addition**

            logging.info("Data loaded into PostgreSQL successfully.")

    except Exception as e:
        logging.error(f"Error during data loading: {e}")

def insert_data_into_tables(df, connection):
    try:
        # Indicator mappings
        indicators = {
            'SP.POP.TOTL': 'total_population',
            'SP.POP.GROW': 'population_growth',
            'SL.TLF.ACTI.ZS': 'labor_force_participation',
            'NY.GDP.MKTP.CD': 'gdp_current_usd',
            'NY.GDP.PCAP.CD': 'gdp_per_capita_usd',
            'NY.GDP.DEFL.KD.ZG': 'gdp_deflator',
            'SL.UEM.TOTL.ZS': 'unemployment_rate',
            'SH.XPD.CHEX.GD.ZS': 'health_exp_pct_gdp',
            'SH.XPD.CHEX.PC.CD': 'health_exp_per_capita',
            'SH.MED.PHYS.ZS': 'physicians_per_1000',
            'SI.POV.DDAY': 'poverty_headcount_ratio',
            'FP.CPI.TOTL.ZG': 'inflation_pct'
        }

        # Rename columns
        df = df.rename(columns=indicators)
        logging.info("Renamed indicator columns.")

        # Prepare data for each table
        population_cols = ['country', 'country_code', 'year', 'total_population', 'population_growth', 'labor_force_participation']
        population_df = df[population_cols].dropna(subset=['total_population', 'population_growth', 'labor_force_participation'], how='all')

        gdp_cols = ['country', 'country_code', 'year', 'gdp_current_usd', 'gdp_per_capita_usd', 'gdp_deflator']
        gdp_df = df[gdp_cols].dropna(subset=['gdp_current_usd', 'gdp_per_capita_usd', 'gdp_deflator'], how='all')

        unemployment_df = df[['country', 'country_code', 'year', 'unemployment_rate']].dropna(subset=['unemployment_rate'])

        health_cols = ['country', 'country_code', 'year', 'health_exp_pct_gdp', 'health_exp_per_capita', 'physicians_per_1000']
        health_df = df[health_cols].dropna(subset=['health_exp_pct_gdp', 'health_exp_per_capita', 'physicians_per_1000'], how='all')

        poverty_df = df[['country', 'country_code', 'year', 'poverty_headcount_ratio']].dropna(subset=['poverty_headcount_ratio'])

        inflation_df = df[['country', 'country_code', 'year', 'inflation_pct']].dropna(subset=['inflation_pct'])

        # Insert data into tables
        population_df.to_sql('population', con=connection, if_exists='append', index=False)
        logging.info(f"Inserted {len(population_df)} records into 'population' table.")

        gdp_df.to_sql('gdp', con=connection, if_exists='append', index=False)
        logging.info(f"Inserted {len(gdp_df)} records into 'gdp' table.")

        unemployment_df.to_sql('unemployment', con=connection, if_exists='append', index=False)
        logging.info(f"Inserted {len(unemployment_df)} records into 'unemployment' table.")

        health_df.to_sql('health_expenditure', con=connection, if_exists='append', index=False)
        logging.info(f"Inserted {len(health_df)} records into 'health_expenditure' table.")

        poverty_df.to_sql('poverty', con=connection, if_exists='append', index=False)
        logging.info(f"Inserted {len(poverty_df)} records into 'poverty' table.")

        inflation_df.to_sql('consumer_price_inflation', con=connection, if_exists='append', index=False)
        logging.info(f"Inserted {len(inflation_df)} records into 'consumer_price_inflation' table.")

    except Exception as e:
        logging.error(f"Error inserting data into tables: {e}")
        raise

# **Begin Addition: Function to Export View to CSV**
def export_view_to_csv(connection):
    try:
        logging.info("Starting export of 'european_economic_indicators_vw' to CSV.")

        # Define the SQL query to select all data from the view
        select_view_sql = "SELECT * FROM european_economic_indicators_vw;"

        # Execute the query and load data into a DataFrame
        view_df = pd.read_sql(text(select_view_sql), connection)
        logging.info(f"Retrieved {len(view_df)} records from 'european_economic_indicators_vw'.")

        # Define the output directory and file path
        output_dir = os.path.join('data', 'transformed')
       # output_file = os.path.join(output_dir, 'european_economic_indicators.csv')

        # Ensure the output directory exists
        os.makedirs(output_dir, exist_ok=True)

        # Save the DataFrame to CSV
        view_df.to_csv(CLEANED_ECONOMY_DATA_PATH, index=False)
        logging.info(f"Exported 'european_economic_indicators_vw' to CSV at '{CLEANED_ECONOMY_DATA_PATH}'.")

    except Exception as e:
        logging.error(f"Error exporting view to CSV: {e}")
        raise
# **End Addition**

if __name__ == "__main__":
    load_data()
