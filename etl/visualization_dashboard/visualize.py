# etl/visualisation/visualize.py

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np
from scipy.ndimage import gaussian_filter1d
import logging
import os

from etl.config import FINAL_MERGED_DATA_PATH

def setup_logging():
    """
    Configures the logging settings.
    Logs are written to both console and a log file.
    """
    # Define the log file path relative to the FINAL_MERGED_DATA_PATH
    log_file = os.path.join(os.path.dirname(FINAL_MERGED_DATA_PATH), '..', 'logs', 'visualize.log')
    os.makedirs(os.path.dirname(log_file), exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,  # Set to DEBUG for more detailed logs if needed
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )

def generate_visualizations():
    logging.info("Starting visualization generation.")
    
    try:
        # Load the final merged dataset
        logging.info(f"Loading final merged dataset from {FINAL_MERGED_DATA_PATH}")
        final_data = pd.read_csv(FINAL_MERGED_DATA_PATH)
        
        # Check for data integrity
        logging.info("Checking data integrity.")
        logging.info(f"Dataset shape: {final_data.shape}")
        missing_values = final_data.isnull().sum()
        logging.info(f"Missing values:\n{missing_values[missing_values > 0]}")
        
        # Define the visualisation directory path
        visualisation_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'figures')
        os.makedirs(visualisation_dir, exist_ok=True)
        logging.info(f"Visualisation directory set to: {visualisation_dir}")
        
        # 1. Correlation Matrix
        logging.info("Generating correlation matrix heatmap.")
        plt.figure(figsize=(16, 12))
        numeric_data = final_data.select_dtypes(include=[np.number])
        correlation_matrix = numeric_data.corr()
        sns.heatmap(correlation_matrix, annot=True, fmt=".2f", cmap='coolwarm', cbar_kws={"shrink": .5})
        plt.title('Correlation Matrix of Variables', fontsize=18, pad=20)
        plt.xlabel('Dataset Variables', fontsize=14)
        plt.ylabel('Dataset Variables', fontsize=14)
        plt.tight_layout()
        correlation_matrix_path = os.path.join(visualisation_dir, 'correlation_matrix.png')
        plt.savefig(correlation_matrix_path)
        plt.close()
        logging.info(f"Correlation matrix heatmap saved to {correlation_matrix_path}")
        
        # 2. GDP per Capita vs. Life Expectancy at Birth
        logging.info("Generating GDP per Capita vs. Life Expectancy plot.")
        final_data_sorted = final_data.sort_values(by='gdp_per_capita_usd')
        final_data_sorted['smoothed_life_expectancy'] = gaussian_filter1d(
            final_data_sorted['life_expectancy_at_birth'], sigma=10
        )
        
        plt.figure(figsize=(12, 8))
        sns.lineplot(
            x='gdp_per_capita_usd',
            y='smoothed_life_expectancy',
            data=final_data_sorted,
            linewidth=2.5,
            color='blue',
            label='Smoothed Life Expectancy'
        )
        plt.title('GDP per Capita vs. Life Expectancy at Birth', fontsize=16, fontweight='bold', pad=20)
        plt.xlabel('GDP per Capita (USD)', fontsize=14)
        plt.ylabel('Life Expectancy at Birth (Years)', fontsize=14)
        plt.grid(visible=True, linestyle='--', alpha=0.5)
        plt.legend(fontsize=12, loc='upper left')
        plt.tight_layout()
        gdp_life_expectancy_path = os.path.join(visualisation_dir, 'gdp_vs_life_expectancy.png')
        plt.savefig(gdp_life_expectancy_path)
        plt.close()
        logging.info(f"GDP per Capita vs. Life Expectancy plot saved to {gdp_life_expectancy_path}")
        
        # 3. Health Expenditure per Capita vs. Physicians per 1,000 People
        logging.info("Generating Health Expenditure per Capita vs. Physicians per 1,000 People plot.")
        # Sort data and apply Gaussian smoothing
        final_data_sorted = final_data.sort_values(by='health_exp_per_capita')
        final_data_sorted['smoothed_physicians'] = gaussian_filter1d(
        final_data_sorted['physicians_per_1000'], sigma=10
        )

        plt.figure(figsize=(12, 8))
        sns.lineplot(
            x=final_data_sorted['health_exp_per_capita'],
            y=final_data_sorted['smoothed_physicians'],
            linewidth=2.5,
            color='green',
            label='Smoothed Line'
        )
        plt.title('Health Expenditure per Capita vs. Physicians per 1,000 People', fontsize=16, fontweight='bold', pad=20)
        plt.xlabel('Health Expenditure per Capita (USD)', fontsize=14)
        plt.ylabel('Physicians per 1,000 People', fontsize=14)
        plt.grid(visible=True, linestyle='--', alpha=0.5)
        plt.legend(fontsize=12, loc='upper left')
        plt.tight_layout()
        health_exp_physicians_path = os.path.join(visualisation_dir, 'health_expenditure_vs_physicians.png')
        plt.savefig(health_exp_physicians_path)
        plt.close()
        logging.info(f"Health Expenditure per Capita vs. Physicians plot saved to {health_exp_physicians_path}")
        
        # 4. Poverty Ratio vs. Maternal Mortality Ratio
        logging.info("Generating Poverty Ratio vs. Maternal Mortality Ratio plot.")
        final_data_sorted = final_data.sort_values(by='poverty_headcount_ratio')
        final_data_sorted['smoothed_maternal_mortality_ratio'] = gaussian_filter1d(
        final_data_sorted['maternal_mortality_ratio'], sigma=10
        )

        plt.figure(figsize=(12, 8))
        sns.lineplot(
            x=final_data_sorted['poverty_headcount_ratio'],
            y=final_data_sorted['smoothed_maternal_mortality_ratio'],
            linewidth=2.5,
            color='red',
            label='Smoothed Line'
        )
        plt.title('Poverty Headcount Ratio vs. Maternal Mortality Ratio', fontsize=16, fontweight='bold', pad=20)
        plt.xlabel('Poverty Headcount Ratio (%)', fontsize=14)
        plt.ylabel('Maternal Mortality Ratio (per 100,000 live births)', fontsize=14)
        plt.grid(visible=True, linestyle='--', alpha=0.5)
        plt.legend(title='Country', bbox_to_anchor=(1.05, 1), loc='upper left')
        plt.tight_layout()
        poverty_mortality_path = os.path.join(visualisation_dir, 'poverty_vs_maternal_mortality.png')
        plt.savefig(poverty_mortality_path)
        plt.close()
        logging.info(f"Poverty Ratio vs. Maternal Mortality Ratio plot saved to {poverty_mortality_path}")
        
        # 5. Total Emissions vs. Life Expectancy at Birth
        logging.info("Generating Total Emissions vs. Life Expectancy at Birth plot.")
        final_data_sorted = final_data.sort_values(by='total_emissions')
        final_data_sorted['smoothed_life_expectancy_at_birth'] = gaussian_filter1d(
        final_data_sorted['life_expectancy_at_birth'], sigma=10
        )

        plt.figure(figsize=(12, 8))
        sns.lineplot(
            x=final_data_sorted['total_emissions'],
            y=final_data_sorted['smoothed_life_expectancy_at_birth'],
            linewidth=2.5,
            color='purple',
            label='Smoothed Line'
        )
        plt.title('Total Emissions vs. Life Expectancy at Birth', fontsize=16, fontweight='bold', pad=20)
        plt.xlabel('Total Emissions (Metric Tons per Capita)', fontsize=14)
        plt.ylabel('Life Expectancy at Birth (Years)', fontsize=14)
        plt.grid(visible=True, linestyle='--', alpha=0.5)
        plt.legend(title='Country', bbox_to_anchor=(1.05, 1), loc='upper left')
        plt.tight_layout()
        emissions_life_expectancy_path = os.path.join(visualisation_dir, 'emissions_vs_life_expectancy.png')
        plt.savefig(emissions_life_expectancy_path)
        plt.close()
        logging.info(f"Total Emissions vs. Life Expectancy plot saved to {emissions_life_expectancy_path}")
        
        # 6. Carbon Dioxide Emission vs. Adult Mortality Rate
        logging.info("Generating Carbon Dioxide Emission vs. Adult Mortality Rate plot.")
        final_data_sorted = final_data.sort_values(by='carbon_dioxide_emission')
        final_data_sorted['smoothed_adult_mortality_rate'] = gaussian_filter1d(
        final_data_sorted['adult_mortality_rate'], sigma=10
        )

        plt.figure(figsize=(12, 8))
        sns.lineplot(
            x=final_data_sorted['carbon_dioxide_emission'],
            y=final_data_sorted['smoothed_adult_mortality_rate'],
            linewidth=2.5,
            color='orange',
            label='Smoothed Line'
        )
        plt.title('Carbon Dioxide Emission vs. Adult Mortality Rate', fontsize=16, fontweight='bold', pad=20)
        plt.xlabel('Carbon Dioxide Emission (Metric Tons per Capita)', fontsize=14)
        plt.ylabel('Adult Mortality Rate (per 1,000 Adults)', fontsize=14)
        plt.grid(visible=True, linestyle='--', alpha=0.5)
        plt.legend(title='Country', bbox_to_anchor=(1.05, 1), loc='upper left')
        plt.tight_layout()
        co2_mortality_path = os.path.join(visualisation_dir, 'co2_vs_adult_mortality.png')
        plt.savefig(co2_mortality_path)
        plt.close()
        logging.info(f"Carbon Dioxide Emission vs. Adult Mortality Rate plot saved to {co2_mortality_path}")
        
        # 7. GDP per Capita vs. Total Emissions vs. Life Expectancy (3D Scatter Plot)
        logging.info("Generating GDP per Capita vs. Total Emissions vs. Life Expectancy 3D scatter plot.")
        from mpl_toolkits.mplot3d import Axes3D  # Required for 3D plotting
        
        fig = plt.figure(figsize=(14, 10))
        ax = fig.add_subplot(111, projection='3d')
        
        x = final_data['gdp_per_capita_usd']
        y = final_data['total_emissions']
        z = final_data['life_expectancy_at_birth']
        regions = final_data['region'].astype('category')
        region_codes = regions.cat.codes
        region_labels = regions.cat.categories
        cmap = plt.get_cmap('viridis')
        scatter = ax.scatter(
            x, y, z, c=region_codes, cmap=cmap, s=50, alpha=0.8, edgecolor='k'
        )
        # Add color bar for regions
        cbar = fig.colorbar(scatter, ax=ax, shrink=0.7, aspect=10, pad=0.1)
        cbar.set_label('Region', fontsize=12)
        cbar.set_ticks(range(len(region_labels)))
        cbar.set_ticklabels(region_labels)
        
        # Create a legend for regions
        handles, _ = scatter.legend_elements(prop="colors")
        legend_labels = region_labels
        ax.legend(handles, legend_labels, title="Region", bbox_to_anchor=(1.05, 1), loc='upper left')
        
        # Set axis labels and title
        ax.set_xlabel('GDP per Capita (USD)', fontsize=12, labelpad=15)
        ax.set_ylabel('Total Emissions (Metric Tons per Capita)', fontsize=12, labelpad=15)
        ax.set_zlabel('Life Expectancy at Birth (Years)', fontsize=12, labelpad=15)
        ax.set_title('GDP per Capita vs. Total Emissions vs. Life Expectancy', fontsize=16, pad=20, fontweight='bold')
        
        # Rotate for better perspective
        ax.view_init(elev=20, azim=135)
        
        # Adjust layout and save
        plt.tight_layout()
        three_d_plot_path = os.path.join(visualisation_dir, 'gdp_emissions_life_expectancy_3d.png')
        plt.savefig(three_d_plot_path)
        plt.close()
        logging.info(f"GDP per Capita vs. Total Emissions vs. Life Expectancy 3D plot saved to {three_d_plot_path}")
        
        # Additional Visualizations can be added here following the same pattern
        
        logging.info("All visualizations generated and saved successfully.")
        
    except Exception as e:
        logging.error(f"Error during visualization generation: {e}")
        raise

if __name__ == "__main__":
    # Configure logging to display messages on the console
    setup_logging()
    generate_visualizations()
