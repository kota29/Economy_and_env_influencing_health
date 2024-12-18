# extract.py

import requests
import logging
from pymongo import MongoClient
from etl.config import (
    API_URL, INDICATORS, EUROPEAN_COUNTRY_CODES,
    MONGODB_URI, MONGODB_DB, MONGODB_COLLECTION
)

def extract_data():
    logging.info("Starting data extraction from World Bank API.")

    try:
        # Initialize MongoDB client
        client = MongoClient(MONGODB_URI)
        db = client[MONGODB_DB]
        collection = db[MONGODB_COLLECTION]

        # Drop existing collection to avoid duplicates
        collection.drop()
        logging.info(f"Dropped existing collection '{MONGODB_COLLECTION}' to avoid duplicates.")

        # Define the years range
        years = list(range(2000, 2024))  # 2000 to 2023 inclusive

        total_records = 0

        for country_code in EUROPEAN_COUNTRY_CODES:
            for indicator in INDICATORS:
                url = f"{API_URL}/{country_code}/indicator/{indicator}?format=json&per_page=1000&date=2000:2023"
                try:
                    response = requests.get(url)
                    if response.status_code == 200:
                        data = response.json()
                        if data and len(data) == 2:
                            records = data[1]
                            for record in records:
                                # Filter out years outside the desired range
                                date = int(record.get('date'))
                                if date in years:
                                    value = record.get('value')
                                    if value is not None:
                                        document = {
                                            'country': record.get('country', {}).get('value'),
                                            'country_code': record.get('countryiso3code'),
                                            'indicator': record.get('indicator', {}).get('id'),
                                            'indicator_name': record.get('indicator', {}).get('value'),
                                            'year': date,
                                            'value': value
                                        }
                                        collection.insert_one(document)
                                        total_records += 1
                        logging.info(f"Fetched data for {country_code} - {indicator}")
                    else:
                        logging.error(f"Failed to fetch data for {country_code} - {indicator}. Status code: {response.status_code}")
                except Exception as e:
                    logging.error(f"Error fetching data for {country_code} - {indicator}: {e}")

        logging.info(f"Inserted {total_records} records into MongoDB.")

    except Exception as e:
        logging.error(f"Error during data extraction: {e}")

if __name__ == "__main__":
    extract_data()
