# Economic and Environmental Factors Influencing Public Health

![Project Banner](https://img.icons8.com/color/480/public-health.png)

## Table of Contents

- [Project Overview](#project-overview)
- [Features](#features)
- [Data Sources](#data-sources)
- [Technologies Used](#technologies-used)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Usage](#usage)
- [Visualizations](#visualizations)
- [Dashboard](#dashboard)
- [Contributing](#contributing)


---

## Project Overview

The project **"Economic and Environmental Factors Influencing Public Health"** aims to analyze the impact of various economic and environmental indicators on public health outcomes across European countries. Utilizing comprehensive data pipelines, advanced visualization techniques, and an interactive dashboard, this project provides actionable insights into the interconnectedness of economic, environmental, and health factors.

---

## Features

- **Data Pipelines:** Robust ETL processes for Economy, Health, and Climate data.
- **Data Integration:** Merged datasets providing a holistic view of economic, health, and environmental factors.
- **Visualizations:** Detailed visual tools including boxplots, heatmaps, scatter plots, line charts, bar charts, pie charts, and 3D scatter plots.
- **Interactive Dashboard:** User-friendly interface built with Dash and Plotly for dynamic data exploration.
- **Logging & Error Handling:** Comprehensive logging to ensure data integrity and process transparency.

---

## Data Sources

- **Economy Data:** Extracted from the World Bank API, including indicators like GDP, poverty ratios, unemployment rates, and health expenditures.
- **Health Data:** Sourced from the World Health Organization (WHO) API, encompassing metrics such as life expectancy, maternal mortality ratios, HIV prevalence, and adult mortality rates.
- **Climate Data:** Gathered from various reputable CSV datasets focusing on emission indicators like methane, carbon dioxide, and nitrous oxide emissions.

---

## Technologies Used

- **Programming Languages:** Python
- **Data Storage:** MongoDB, PostgreSQL
- **Libraries & Frameworks:** pandas, numpy, SQLAlchemy, requests, seaborn, matplotlib, Plotly, Dash
- **Visualization Tools:** Matplotlib, Seaborn, Plotly, Dash
- **Version Control:** Git, GitHub

---

## Project Structure

Economic-Environmental-Public-Health/ │ ├── etl/ │ ├── economy/ │ │ ├── extract.py │ │ ├── transform.py │ │ └── load.py │ ├── health/ │ │ ├── extract_and_load_raw_data.py │ │ ├── transform_health_data.py │ │ ├── load_health_data_to_postgresql.py │ │ └── health_visualization.py │ ├── climate/ │ │ ├── extract_climate_data.py │ │ ├── transform.py │ │ ├── load_cleaned_climate_data.py │ │ └── visualize_climate_data.py │ └── visualization/ │ ├── extract_transform.py │ ├── visualize.py │ └── dashboard.py │ ├── data/ │ ├── raw/ │ ├── transformed/ │ └── final/ │ ├── visualizations_pictures/ │ ├── dashboard/ │ ├── config/ │ └── config.py │ ├── README.md └── requirements.txt

## Installation

1. **Clone the Repository**  
   ```bash
   git clone https://github.com/yourusername/Economic-Environmental-Public-Health.git
   cd Economic-Environmental-Public-Health
   ```

2. **Create a Virtual Environment**  
   ```bash
   python3 -m venv env
   source env/bin/activate  # On Windows: env\Scripts\activate
   ```

3. **Install Dependencies**  
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Environment Variables**  
   Update `config/config.py` with your MongoDB URI, PostgreSQL URI, and any required API keys.

5. **Set Up Databases**  
   Ensure MongoDB and PostgreSQL are running. Create any necessary databases and user accounts as specified in `config.py`.

---

## Usage

1. **Run ETL Pipelines:**

   **Economy Data Pipeline:**
   ```bash
   python etl/economy/extract.py
   python etl/economy/transform.py
   python etl/economy/load.py
   ```

   **Health Data Pipeline:**
   ```bash
   python etl/health/extract_and_load_raw_data.py
   python etl/health/transform_health_data.py
   python etl/health/load_health_data_to_postgresql.py
   python etl/health/health_visualization.py
   ```

   **Climate Data Pipeline:**
   ```bash
   python etl/climate/extract_climate_data.py
   python etl/climate/transform.py
   python etl/climate/load_cleaned_climate_data.py
   python etl/climate/visualize_climate_data.py
   ```

2. **Generate Combined Visualizations:**
   ```bash
   python etl/visualization/extract_transform.py
   python etl/visualization/visualize.py
   ```

3. **Launch the Dashboard:**
   ```bash
   python etl/visualization/dashboard.py
   ```
   Visit `http://127.0.0.1:8050` in your browser.

---

## Visualizations

**Health Visualizations:** Boxplots, heatmaps, bar plots, histograms, pair plots, correlation matrices, and trend analyses.

**Climate Visualizations:** Emission trend line plots, bar charts, pie charts, stacked bar charts, and 3D scatter plots linking GDP, emissions, and life expectancy.

**Combined Visualizations:** Correlation matrices, scatter plots, dual-axis line charts, area charts, and interactive maps showcasing the interplay among economic, health, and environmental factors.

---

## Dashboard

The interactive dashboard (built with Dash and Plotly) provides dynamic exploration of integrated datasets:

- **Features:**  
  - Country and year selection  
  - Real-time key metrics display  
  - Interactive visualizations (scatter, line, bar, maps, 3D plots)  
  - User-friendly interface for intuitive data exploration

After running:
```bash
python etl/visualization/dashboard.py
```
Open `http://127.0.0.1:8050` in your browser.

---

## Contributing

1. **Fork the Repository**  
2. **Create a New Branch:**  
   ```bash
   git checkout -b feature/YourFeature
   ```
3. **Commit Your Changes:**  
   ```bash
   git commit -m "Add Your Feature"
   ```
4. **Push to the Branch:**  
   ```bash
   git push origin feature/YourFeature
   ```
5. **Create a Pull Request** on GitHub.

