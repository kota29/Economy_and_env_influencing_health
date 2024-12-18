# visualization/health_visualization.py

import os
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import logging
from sqlalchemy import create_engine
from etl.config import Health_POSTGRESQL_URI,TRANSFORMED_DATA_DIR

def visualize_health_data():
    logging.info("Starting health data visualization.")

    try:
        # Connect to PostgreSQL
        engine = create_engine(Health_POSTGRESQL_URI)
        logging.info("Connected to PostgreSQL database.")

        # Load the data from PostgreSQL
        query = "SELECT * FROM structured_data_health"
        data = pd.read_sql(query, engine)
        logging.info("Data loaded from PostgreSQL into DataFrame.")

        # Check the loaded data
        print("First few rows of the data:")
        print(data.head())

        # Summary statistics
        print("\nSummary statistics:")
        print(data.describe())

        # Check for missing values
        print("\nMissing values in each column:")
        print(data.isnull().sum())

        # Visualizations directory
        visualizations_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'figures')
        os.makedirs(visualizations_dir, exist_ok=True)

        # Boxplot of key indicators
        indicators = ['hiv_data', 'tuberculosis_data', 'fresh_water_data']
        plt.figure(figsize=(10, 6))
        sns.boxplot(data=data[indicators])
        plt.title("Boxplot of Key Indicators")
        plt.savefig(os.path.join(visualizations_dir, 'boxplot_key_indicators.png'))
        plt.close()
        logging.info("Boxplot of key indicators saved.")

        # Missing Data Heatmap
        plt.figure(figsize=(12, 8))
        sns.heatmap(data.isnull(), cbar=False, cmap='viridis')
        plt.title("Missing Data Heatmap")
        plt.savefig(os.path.join(visualizations_dir, 'missing_data_heatmap.png'))
        plt.close()
        logging.info("Missing data heatmap saved.")

        # Bar plot for average HIV prevalence by country
        country_hiv = data.groupby("country_code")["hiv_data"].mean().reset_index()
        plt.figure(figsize=(12, 8))
        sns.barplot(data=country_hiv, x="country_code", y="hiv_data")
        plt.title("Average HIV Prevalence by Country")
        plt.xlabel("Country Code")
        plt.ylabel("Average HIV Prevalence")
        plt.xticks(rotation=90)
        plt.tight_layout()
        plt.savefig(os.path.join(visualizations_dir, 'hiv_prevalence_by_country.png'))
        plt.close()
        logging.info("Bar plot of HIV prevalence by country saved.")

        # Histogram of life expectancy
        plt.figure(figsize=(10, 6))
        plt.hist(data['life_expectancy_at_birth'], bins=20, edgecolor='black')
        plt.xlabel('Life Expectancy at Birth')
        plt.ylabel('Frequency')
        plt.title('Distribution of Life Expectancy at Birth')
        plt.savefig(os.path.join(visualizations_dir, 'life_expectancy_histogram.png'))
        plt.close()
        logging.info("Histogram of life expectancy saved.")

        # Pair plot to examine relationships
        pairplot_indicators = [
            'hiv_data', 'tuberculosis_data', 'maternal_mortality_ratio',
            'life_expectancy_at_birth', 'adult_mortality_rate',
            'obesity_adults_percentage', 'adult_physical_activity_percentage',
            'fresh_water_data'
        ]
        sns.pairplot(data[pairplot_indicators])
        plt.savefig(os.path.join(visualizations_dir, 'pairplot_indicators.png'))
        plt.close()
        logging.info("Pair plot of indicators saved.")

        # Correlation matrix heatmap
        correlation_indicators = pairplot_indicators
        correlation_matrix = data[correlation_indicators].corr()
        plt.figure(figsize=(10, 8))
        sns.heatmap(correlation_matrix, annot=True, cmap="coolwarm", fmt=".2f")
        plt.title("Correlation Matrix of Health Indicators")
        plt.savefig(os.path.join(visualizations_dir, 'correlation_matrix.png'))
        plt.close()
        logging.info("Correlation matrix heatmap saved.")

        # Trend analysis for Ireland (IRL)
        country_code = 'IRL'
        country_data = data[data['country_code'] == country_code]

        for indicator in pairplot_indicators:
            plt.figure(figsize=(10, 6))
            sns.lineplot(data=country_data, x="year", y=indicator)
            plt.title(f"{indicator.replace('_', ' ').title()} Trend Over Years for {country_code}")
            plt.xlabel("Year")
            plt.ylabel(indicator.replace("_", " ").title())
            plt.grid(True)
            plt.savefig(os.path.join(visualizations_dir, f"{indicator}_trend_{country_code}.png"))
            plt.close()
            logging.info(f"Trend plot for {indicator} in {country_code} saved.")

        logging.info("Health data visualization completed successfully.")

    except Exception as e:
        logging.error(f"Error during health data visualization: {e}")

if __name__ == "__main__":
    visualize_health_data()
