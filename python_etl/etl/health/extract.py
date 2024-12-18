import logging
import os
import json
import requests
from pymongo import MongoClient
from etl.config import (
    WHO_API_BASE_URL, HEALTH_INDICATORS,
    MONGODB_URI, HEALTH_MONGODB_DB,
    RAW_HEALTH_DATA_PATH
)

def extract_and_load_raw_data():
    """
    Extract health data from WHO API and load it into MongoDB.
    """
    logging.info("Starting health data extraction and loading to MongoDB.")
    try:
        # Ensure the raw data directory exists
        os.makedirs(RAW_HEALTH_DATA_PATH, exist_ok=True)

        # Connect to MongoDB
        client = MongoClient(MONGODB_URI)
        db = client[HEALTH_MONGODB_DB]

        # Step 1: Fetch and Save WHO Indicators Metadata
        indicators_url = f"{WHO_API_BASE_URL}/Indicator"
        all_indicators = fetch_all_pages(indicators_url)
        with open(os.path.join(RAW_HEALTH_DATA_PATH, 'all_who_indicators.json'), 'w') as f:
            json.dump(all_indicators, f)
        logging.info("Saved WHO indicators metadata to JSON.")

        # Step 2: Fetch and Load Data for Each Indicator
        for indicator_code in HEALTH_INDICATORS:
            logging.info(f"Fetching data for indicator: {indicator_code}")
            indicator_url = f"{WHO_API_BASE_URL}/{indicator_code}"
            indicator_data = fetch_all_pages(indicator_url)

            # Save raw data to file
            raw_file_path = os.path.join(RAW_HEALTH_DATA_PATH, f"{indicator_code}_data.json")
            with open(raw_file_path, 'w') as f:
                json.dump(indicator_data, f)

            # Remove existing data in MongoDB collection before inserting new data
            collection_name = indicator_code.lower()
            collection = db[collection_name]
            collection.drop()  # Drop the collection to avoid duplicates
            logging.info(f"Removed existing collection: {collection_name}")

            # Insert all data into MongoDB as raw JSON
            if indicator_data:
                collection.insert_many(indicator_data)
                logging.info(f"Inserted {len(indicator_data)} records for indicator: {indicator_code}.")
            else:
                logging.warning(f"No data found for indicator: {indicator_code}")

    except Exception as e:
        logging.error(f"Error during data extraction and loading: {e}")
        raise


def fetch_all_pages(url):
    """
    Fetch all pages of data from a paginated API endpoint.
    """
    data = []
    try:
        while url:
            response = requests.get(url)
            if response.status_code == 200:
                page_data = response.json()
                data.extend(page_data.get('value', []))
                url = page_data.get('@odata.nextLink')  # Get the next page URL
            else:
                logging.error(f"Failed to fetch data from {url}. Status code: {response.status_code}")
                break
    except Exception as e:
        logging.error(f"Error fetching data from API: {e}")
        raise
    return data
