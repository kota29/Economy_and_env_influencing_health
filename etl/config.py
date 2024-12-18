# config.py

import os
import logging

# Determine the base directory (project root)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# MongoDB configuration
MONGODB_URI = 'mongodb://localhost:27017/'
MONGODB_DB = 'ca_2'
MONGODB_COLLECTION = 'european_indicators'
HEALTH_MONGODB_DB = 'health_indicators_db'

# PostgreSQL configuration
POSTGRESQL_URI = 'postgresql+psycopg2://postgres:Madhavi%402028@localhost:5432/ca2_economic_environmental_indicators'
Health_POSTGRESQL_URI = 'postgresql+psycopg2://postgres:Madhavi%402028@localhost:5432/Health_data'
env_POSTGRESQL_URI = 'postgresql+psycopg2://postgres:Madhavi%402028@localhost:5432/env_data'

# Data paths
DATA_DIR = os.path.join(BASE_DIR, 'data')
RAW_DATA_DIR = os.path.join(DATA_DIR, 'raw')
TRANSFORMED_DATA_DIR = os.path.join(DATA_DIR, 'transformed')
FINAL_DATA_DIR = os.path.join(DATA_DIR, 'final')

# Raw data paths
RAW_ECONOMY_DATA_PATH = os.path.join(RAW_DATA_DIR, 'economic_data.xml')
RAW_HEALTH_DATA_PATH = os.path.join(RAW_DATA_DIR, 'health_indicators')
RAW_CLIMATE_DATA_PATHS = [
    os.path.join(RAW_DATA_DIR, 'climate_data', 'API_EN.GHG.CH4.MT.CE.AR5_DS2_en_csv_v2_12741.csv'),
    os.path.join(RAW_DATA_DIR, 'climate_data', 'API_EN.GHG.CO2.MT.CE.AR5_DS2_en_csv_v2_9144.csv'),
    os.path.join(RAW_DATA_DIR, 'climate_data', 'API_EN.GHG.N2O.MT.CE.AR5_DS2_en_csv_v2_12757.csv')
]

# Transformed data paths
TRANSFORMED_ECONOMY_DATA_PATH = os.path.join(TRANSFORMED_DATA_DIR, 'european_economic_indicators.csv')
CLEANED_ECONOMY_DATA_PATH = os.path.join(TRANSFORMED_DATA_DIR, 'final_economic_indicators.csv')
HEALTH_TRANSFORMED_DATA_PATH = os.path.join(TRANSFORMED_DATA_DIR, 'structured_health_data.csv')
CLEANED_CLIMATE_DATA_PATH = os.path.join(TRANSFORMED_DATA_DIR, 'cleaned_climate_data.csv')

# Final merged dataset path
FINAL_MERGED_DATA_PATH = os.path.join(FINAL_DATA_DIR, 'final_merged_dataset_2000_2020.csv')

INDICATOR_NAMES = ["Methane Emission", "Carbon dioxide emission", "Nitrous emission"]

# World Bank API configuration
API_URL = 'http://api.worldbank.org/v2/country'
INDICATORS = [
    'SP.POP.TOTL',        # Total population
    'SP.POP.GROW',        # Population growth
    'NY.GDP.DEFL.KD.ZG',  # GDP deflator (inflation)
    'NY.GDP.MKTP.CD',     # GDP (current US$)
    'NY.GDP.PCAP.CD',     # GDP per capita (current US$)
    'FP.CPI.TOTL.ZG',     # Consumer price inflation
    'SL.UEM.TOTL.ZS',     # Unemployment rate
    'SH.MED.PHYS.ZS',     # Physicians per 1000 people
    'SI.POV.DDAY',        # Poverty headcount ratio
    'SH.XPD.CHEX.GD.ZS',  # Health expenditure (% of GDP)
    'SH.XPD.CHEX.PC.CD',  # Health expenditure per capita
    'SL.TLF.ACTI.ZS'      # Labor force participation rate
]

WHO_API_BASE_URL = 'https://ghoapi.azureedge.net/api'
HEALTH_INDICATORS = [
    'NCD_BMI_30A',         # Obesity among adults (%)
    'NCD_PAC',             # Physical activity among adults (%)
    'HIV_0000000001',      # Number of people living with HIV
    'WHOSIS_000001',       # Life expectancy at birth
    'MDG_0000000026',      # Maternal mortality ratio
    'WHOSIS_000004',       # Adult mortality rate
    'WSH_WATER_BASIC',     # Access to basic drinking water services
    'MDG_0000000020'       # Incidence of tuberculosis
]

# European country codes
EUROPEAN_COUNTRY_CODES = [
    'ALB', 'AND', 'ARM', 'AUT', 'AZE', 'BLR', 'BEL', 'BIH', 'BGR', 'HRV',
    'CYP', 'CZE', 'DNK', 'EST', 'FIN', 'FRA', 'GEO', 'DEU', 'GRC', 'HUN',
    'ISL', 'IRL', 'ITA', 'KAZ', 'XKX', 'LVA', 'LIE', 'LTU', 'LUX', 'MKD',
    'MLT', 'MDA', 'MCO', 'MNE', 'NLD', 'NOR', 'POL', 'PRT', 'ROU', 'RUS',
    'SMR', 'SRB', 'SVK', 'SVN', 'ESP', 'SWE', 'CHE', 'TUR', 'UKR', 'GBR'
]

# Logging configuration
LOG_FILE_PATH = os.path.join(BASE_DIR, 'logs', 'etl.log')
LOG_LEVEL = logging.INFO
LOG_FORMAT = '%(asctime)s - %(levelname)s - %(module)s - %(message)s'

# Ensure the logs directory exists
os.makedirs(os.path.dirname(LOG_FILE_PATH), exist_ok=True)

# Configure logging to log to both file and console
logging.basicConfig(
    level=LOG_LEVEL,
    format=LOG_FORMAT,
    handlers=[
        logging.FileHandler(LOG_FILE_PATH),
        logging.StreamHandler()
    ]
)
