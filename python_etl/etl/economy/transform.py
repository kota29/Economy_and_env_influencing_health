# transform.py

import pandas as pd
import logging
from pymongo import MongoClient
from etl.config import (
    MONGODB_URI, MONGODB_DB, MONGODB_COLLECTION,
    TRANSFORMED_ECONOMY_DATA_PATH
)

def transform_data():
    logging.info("Starting data transformation.")

    try:
        # Connect to MongoDB
        client = MongoClient(MONGODB_URI)
        db = client[MONGODB_DB]
        collection = db[MONGODB_COLLECTION]

        # Retrieve data from MongoDB
        cursor = collection.find()
        data = list(cursor)
        logging.info(f"Retrieved {len(data)} records from MongoDB.")

        if not data:
            logging.warning("No data found in MongoDB collection.")
            return

        # Create DataFrame
        df = pd.DataFrame(data)
        logging.info("Data loaded into DataFrame.")

        # Drop '_id' column
        if '_id' in df.columns:
            df = df.drop(columns=['_id'])
            logging.info("Dropped '_id' column.")

        # Convert 'value' to numeric
        df['value'] = pd.to_numeric(df['value'], errors='coerce')

        # Drop rows with null 'value' or 'year'
        df = df.dropna(subset=['value', 'year'])
        logging.info("Dropped rows with null 'value' or 'year'.")

        # Ensure 'year' is integer
        df['year'] = df['year'].astype(int)

        # Pivot data
        df_pivot = df.pivot_table(
            index=['country', 'country_code', 'year'],
            columns='indicator',
            values='value'
        ).reset_index()
        logging.info("Pivoted DataFrame to wide format.")

        # Save transformed data to CSV
        df_pivot.to_csv(TRANSFORMED_ECONOMY_DATA_PATH, index=False)
        logging.info(f"Transformed data saved to {TRANSFORMED_ECONOMY_DATA_PATH}")

        return df_pivot

    except Exception as e:
        logging.error(f"Error during data transformation: {e}")

if __name__ == "__main__":
    transform_data()
