import logging
import os
import pandas as pd
from pymongo import MongoClient
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

from etl.config import (
    MONGODB_URI,
    HEALTH_MONGODB_DB,
    Health_POSTGRESQL_URI,
    TRANSFORMED_DATA_DIR,
    HEALTH_TRANSFORMED_DATA_PATH,
)

collection_to_columns = {
    'ncd_bmi_30a': 'obesity_adults_percentage',
    'ncd_pac': 'adult_physical_activity_percentage',
    'hiv_0000000001': 'hiv_data',
    'whosis_000001': 'life_expectancy_at_birth',
    'mdg_0000000026': 'maternal_mortality_ratio',
    'whosis_000004': 'adult_mortality_rate',
    'wsh_water_basic': 'fresh_water_data',
    'mdg_0000000020': 'tuberculosis_data'
}

def transform_health_data():
    """
    Orchestrates the transformation of health data from MongoDB and loads it into PostgreSQL.
    """
    logging.info("Starting health data transformation.")
    try:
        # Connect to MongoDB
        client = MongoClient(MONGODB_URI)
        db = client[HEALTH_MONGODB_DB]
        collections = db.list_collection_names()
        logging.info(f"Found collections: {collections}")

        # Step 1: Clean MongoDB Collections
        for collection_name in collections:
            collection = db[collection_name]

            # Remove documents missing key fields
            collection.delete_many({
                "$or": [
                    {"SpatialDim": {"$exists": False}},  # Missing country code
                    {"TimeDim": {"$exists": False}},    # Missing year
                    {"ParentLocation": {"$exists": False}}  # Missing region
                ]
            })

            # Remove duplicates based on key fields (SpatialDim + TimeDim)
            pipeline = [
                {
                    "$group": {
                        "_id": {"SpatialDim": "$SpatialDim", "TimeDim": "$TimeDim"},  # Group by country + year
                        "duplicates": {"$push": "$$ROOT"},  # Push entire document into group
                        "count": {"$sum": 1}  # Count the number of documents in the group
                    }
                },
                {
                    "$match": {"count": {"$gt": 1}}  # Only groups with more than 1 document are duplicates
                }
            ]

            # Execute the pipeline and process duplicates
            duplicates = list(collection.aggregate(pipeline))
            for doc in duplicates:
                documents_to_remove = doc["duplicates"][1:]  # Keep one document, remove others
                for document in documents_to_remove:
                    collection.delete_one({
                        "SpatialDim": document["SpatialDim"],
                        "TimeDim": document["TimeDim"],
                        "ParentLocation": document["ParentLocation"]
                    })

        # Step 2: Extract Data from MongoDB
        indicator_data = {}
        for collection_name in collections:
            collection = db[collection_name]
            # Extract relevant fields for Europe region
            records = list(collection.find({"ParentLocation": "Europe"}))

            # Convert to a DataFrame
            df = pd.DataFrame(records)
            if df.empty:
                logging.warning(f"No data found in collection '{collection_name}' for Europe. Skipping.")
                continue

            df = df[["SpatialDim", "TimeDim", "ParentLocation", "NumericValue"]]
            # Rename columns
            df.rename(columns={
                "SpatialDim": "country_code",
                "TimeDim": "year",
                "ParentLocation": "region",
                "NumericValue": collection_to_columns.get(collection_name, collection_name)  # Use collection name as the indicator name
            }, inplace=True)

            # Store the DataFrame
            indicator_data[collection_name] = df

        # Step 3: Merge DataFrames
        merged_data = list(indicator_data.values())[0]
        for df in list(indicator_data.values())[1:]:
            merged_data = pd.merge(merged_data, df, on=["country_code", "year", "region"], how="inner")
        logging.info(f"Merged data has {merged_data.shape[0]} records.")

        # Step 4: Sort and Reset Index
        merged_data.reset_index(drop=True, inplace=True)
        merged_data.sort_values(by=["country_code", "year"], inplace=True)
        logging.debug(f"Columns in merged DataFrame: {list(merged_data.columns)}")

        # Step 5: Handle Missing Values (Median Imputation for 'hiv_data')
        hiv_column = next((col for col in merged_data.columns if "hiv" in col.lower()), None)
        if hiv_column:
            hiv_median = merged_data[hiv_column].median()
            merged_data[hiv_column] = merged_data[hiv_column].fillna(hiv_median)
            logging.info(f"Filled missing values in '{hiv_column}' column using median imputation.")
        else:
            logging.warning("No column related to 'hiv_data' found in the merged DataFrame.")

        # Save the transformed data to a CSV file
        os.makedirs(TRANSFORMED_DATA_DIR, exist_ok=True)
        merged_data.to_csv(HEALTH_TRANSFORMED_DATA_PATH, index=False)
        logging.info(f"Transformed health data saved to {HEALTH_TRANSFORMED_DATA_PATH}")

        # Step 6: Load Data into PostgreSQL
        load_health_data_to_postgresql(merged_data)

    except Exception as e:
        logging.error(f"Error during health data transformation: {e}")
        raise


def load_health_data_to_postgresql(df):
    """
    Loads the transformed health data into the PostgreSQL database.
    """
    logging.info("Loading health data into PostgreSQL.")
    try:
        # Connect to PostgreSQL
        engine = create_engine(Health_POSTGRESQL_URI)

        # Define table name
        table_name = "structured_data_health"

        # Load data into PostgreSQL
        df.to_sql(table_name, engine, if_exists="replace", index=False)
        logging.info(f"Data successfully loaded into PostgreSQL table: {table_name}")

    except SQLAlchemyError as e:
        logging.error(f"Error loading health data into PostgreSQL: {e}")
        raise
