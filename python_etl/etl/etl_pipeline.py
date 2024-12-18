import logging
import argparse
from etl.economy.extract import extract_data as extract_economy_data
from etl.economy.transform import transform_data as transform_economy_data
from etl.economy.load import load_data as load_economy_data
from etl.health.extract import extract_and_load_raw_data
from etl.health.transform import transform_health_data
from etl.visualisation.health_visualization import visualize_health_data
from etl.visualization_dashboard.extract_transform import extract_and_transform
from etl.visualization_dashboard.visualize import generate_visualizations
from etl.visualization_dashboard.dashboard import create_dashboard
from etl.climate.extract import extract_climate_data
from etl.climate.transform import clean_climate_data
from etl.climate.load import load_cleaned_climate_data
from etl.visualisation.env_visualization import visualize_climate_data
from etl.config import (
    RAW_CLIMATE_DATA_PATHS,
    INDICATOR_NAMES
)
import os

def run_etl(run_economy=False, run_health=False, run_visualization=False, run_env=False, run_env_visualization=False, run_visualisation_etl=False, country="Ireland"):
    logging.info("ETL process started.")
    
    try:
        if run_economy:
            # Run economy ETL
            logging.info("Starting economy ETL process.")
            extract_economy_data()
            transform_economy_data()
            load_economy_data()
            logging.info("Economy ETL process completed.")

        if run_health:
            # Run health ETL
            logging.info("Starting health ETL process.")
            extract_and_load_raw_data()
            transform_health_data()
            logging.info("Health ETL process completed.")

            if run_visualization:
                # Run health data visualization
                logging.info("Starting health data visualization.")
                visualize_health_data()
                logging.info("Health data visualization completed.")
        
        if run_env:
            # Run climate (environment) ETL
            logging.info("Starting climate ETL process.")
            extract_climate_data(RAW_CLIMATE_DATA_PATHS, INDICATOR_NAMES)
            logging.info("Data extraction completed and loaded into 'raw_climate_data' table.")

            # Transform
            clean_climate_data()
            logging.info("Data cleaning completed and loaded into 'cleaned_climate_data' table.")

            # Load
            cleaned_data = load_cleaned_climate_data()
            logging.info("Cleaned data loaded from 'cleaned_climate_data' table.")
            logging.info("Climate ETL process completed.")

            if run_env_visualization:
                # Run climate data visualization
                logging.info("Starting climate data visualization.")
                visualize_climate_data(cleaned_data, country=country)
                logging.info("Climate data visualization completed.")

        if run_visualisation_etl:
            # Run visualization ETL (extract_transform.py)
            logging.info("Starting visualization ETL process.")
            extract_and_transform()
            logging.info("Visualization ETL process completed.")
        
        # If visualization is requested, generate visualizations
        if run_visualization:
            logging.info("Starting visualization generation.")
            generate_visualizations()
            logging.info("Visualization generation completed.")

            # Create dashboard after visualizations
            logging.info("Starting dashboard creation.")
            create_dashboard()
            logging.info("Dashboard creation completed.")
        
    except Exception as e:
        logging.error(f"ETL process failed: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the ETL pipeline.")
    parser.add_argument('--economy', action='store_true', help="Run economy ETL process.")
    parser.add_argument('--health', action='store_true', help="Run health ETL process.")
    parser.add_argument('--health_visualize', action='store_true', help="Run health data visualization after ETL.")
    parser.add_argument('--env', action='store_true', help="Run environment (climate) ETL process.")
    parser.add_argument('--env_visualize', action='store_true', help="Run environment (climate) data visualization after ETL.")
    parser.add_argument('--visualisation_etl', action='store_true', help="Run visualization ETL process (extract and transform).")
    parser.add_argument('--visualize', action='store_true', help="Run visualization generation and dashboard.")
    args = parser.parse_args()
    
    # Determine which processes to run
    if not any(vars(args).values()):
        run_economy = True
        run_health = True
        run_env = True
        run_visualization = True
        run_env_visualization = False
        run_visualisation_etl = True
    else:
        run_economy = args.economy
        run_health = args.health
        run_env = args.env
        run_visualization = args.visualize or args.health_visualize
        run_env_visualization = args.env_visualize
        run_visualisation_etl = args.visualisation_etl
    
    run_etl(
        run_economy=run_economy,
        run_health=run_health,
        run_visualization=run_visualization,
        run_env=run_env,
        run_env_visualization=run_env_visualization,
        run_visualisation_etl=run_visualisation_etl
    )
