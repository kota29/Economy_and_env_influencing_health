# etl/climate/visualize_climate_data.py

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import logging
import os
from etl.config import (
    CLEANED_CLIMATE_DATA_PATH
    )
def visualize_climate_data(data, country="Ireland", output_dir="visualizations_pictures"):
    """
    Generates various visualizations for the specified country's climate data and saves the cleaned data to CSV.
    
    Parameters:
    - data (DataFrame): The cleaned climate data.
    - country (str): The country to visualize data for.
    - output_dir (str): Directory to save the generated plots.
    """
    # Set up logging
    logger = logging.getLogger(__name__)
    logger.setLevel(logging.INFO)
    
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Save the cleaned data to CSV
    transformed_dir = os.path.join("data", "transformed")
    os.makedirs(transformed_dir, exist_ok=True)
   # csv_path = os.path.join(transformed_dir, "european_climate_data.csv")
    
    try:
        data.to_csv(CLEANED_CLIMATE_DATA_PATH, index=False)
        logger.info(f"Cleaned climate data saved as '{CLEANED_CLIMATE_DATA_PATH}'.")
    except Exception as e:
        logger.error(f"Failed to save cleaned climate data to '{CLEANED_CLIMATE_DATA_PATH}': {e}")
    
    # Filter data for the specified country (case-insensitive)
    country_data = data[data["COUNTRY_NAME"].str.upper() == country.upper()]
    
    if country_data.empty:
        logger.warning(f"No data found for country: {country}")
        return
    
    # Ensure the data is sorted by year
    country_data = country_data.sort_values(by="YEAR")
    
    # Line Plot for Emission Trends
    plt.figure(figsize=(14, 7))
    sns.lineplot(data=country_data, x="YEAR", y="METHANE_EMISSION", label="Methane Emission", marker='o')
    sns.lineplot(data=country_data, x="YEAR", y="CARBON_DIOXIDE_EMISSION", label="Carbon Dioxide Emission", marker='o')
    sns.lineplot(data=country_data, x="YEAR", y="NITROUS_EMISSION", label="Nitrous Emission", marker='o')
    sns.lineplot(data=country_data, x="YEAR", y="TOTAL_EMISSIONS", label="Total Emissions", linestyle="--", marker='o')
    plt.title(f"Emission Trends Over Time for {country}")
    plt.xlabel("Year")
    plt.ylabel("Emissions (Metric Tons)")
    plt.legend(title="Emission Type")
    plt.grid(True)
    plt.tight_layout()
    line_plot_path = os.path.join(output_dir, f"{country.lower()}_emission_trends.png")
    plt.savefig(line_plot_path)
    plt.close()
    logger.info(f"Line plot saved as '{line_plot_path}'.")
    
    # Bar Chart: Total Emissions by Year
    plt.figure(figsize=(14, 7))
    sns.barplot(data=country_data, x='YEAR', y='TOTAL_EMISSIONS', color='skyblue')
    plt.title(f"Total Emissions by Year for {country}")
    plt.xlabel("Year")
    plt.ylabel("Total Emissions (Metric Tons)")
    plt.xticks(rotation=90)
    plt.tight_layout()
    bar_chart_path = os.path.join(output_dir, f"{country.lower()}_total_emissions_bar.png")
    plt.savefig(bar_chart_path)
    plt.close()
    logger.info(f"Bar chart saved as '{bar_chart_path}'.")
    
    # Pie Chart: Emissions Composition for the Latest Year
    latest_year = country_data["YEAR"].max()
    latest_data = country_data[country_data["YEAR"] == latest_year]
    
    if latest_data.empty:
        logger.warning(f"No data available for the latest year: {latest_year}")
    else:
        emissions = ["METHANE_EMISSION", "CARBON_DIOXIDE_EMISSION", "NITROUS_EMISSION"]
        sizes = latest_data[emissions].iloc[0].values
        labels = ["Methane Emission", "Carbon Dioxide Emission", "Nitrous Emission"]
        colors = ['green', 'red', 'orange']
        
        plt.figure(figsize=(8, 8))
        plt.pie(sizes, labels=labels, autopct="%1.1f%%", startangle=90, colors=colors)
        plt.title(f"Emissions Breakdown for {country} in {latest_year}")
        plt.axis('equal')  # Equal aspect ratio ensures the pie chart is circular.
        plt.tight_layout()
        pie_chart_path = os.path.join(output_dir, f"{country.lower()}_emissions_pie_{latest_year}.png")
        plt.savefig(pie_chart_path)
        plt.close()
        logger.info(f"Pie chart saved as '{pie_chart_path}'.")
    
    # Stacked Bar Chart: Emissions Breakdown by Year
    plt.figure(figsize=(14, 7))
    emissions = ["METHANE_EMISSION", "CARBON_DIOXIDE_EMISSION", "NITROUS_EMISSION"]
    colors = ['green', 'red', 'orange']
    
    bottom = None
    for i, emission in enumerate(emissions):
        if i == 0:
            plt.bar(country_data["YEAR"], country_data[emission], label=emission.replace('_', ' ').title(), color=colors[i])
            bottom = country_data[emission].copy()
        else:
            plt.bar(country_data["YEAR"], country_data[emission], bottom=bottom, label=emission.replace('_', ' ').title(), color=colors[i])
            bottom += country_data[emission]
    
    plt.title(f"Breakdown of Emissions by Year for {country}")
    plt.xlabel("Year")
    plt.ylabel("Emissions (Metric Tons)")
    plt.xticks(rotation=90)
    plt.legend(title="Emission Type")
    plt.tight_layout()
    stacked_bar_chart_path = os.path.join(output_dir, f"{country.lower()}_emissions_stacked_bar.png")
    plt.savefig(stacked_bar_chart_path)
    plt.close()
    logger.info(f"Stacked bar chart saved as '{stacked_bar_chart_path}'.")
