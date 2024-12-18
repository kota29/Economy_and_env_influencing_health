# etl/visualisation/dashboard.py

import webbrowser
import threading
import time
import pandas as pd
from dash import dcc, html
from dash import Dash
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots 
from dash.dependencies import Input, Output
import dash_bootstrap_components as dbc
import os
import logging
from etl.config import FINAL_MERGED_DATA_PATH

def create_dashboard():
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(os.path.join(os.path.dirname(FINAL_MERGED_DATA_PATH), '..', 'logs', 'dashboard.log')),
            logging.StreamHandler()
        ]
    )
    
    logging.info("Starting dashboard creation.")
    
    try:
        # Load the final merged dataset
        logging.info(f"Loading final merged dataset from {FINAL_MERGED_DATA_PATH}")
        df = pd.read_csv(FINAL_MERGED_DATA_PATH)
        
        # Ensure correct data types for numeric columns
        numeric_columns = [
            'year', 'total_population', 'population_growth',
            'physicians_per_1000', 'health_exp_pct_gdp',
            'health_exp_per_capita', 'gdp_current_usd', 'gdp_per_capita_usd',
            'inflation_pct', 'gdp_deflator', 'poverty_headcount_ratio',
            'labor_force_participation', 'unemployment_rate', 'fresh_water_data',
            'hiv_data', 'obesity_adults_percentage', 'adult_physical_activity_percentage',
            'life_expectancy_at_birth', 'adult_mortality_rate', 'tuberculosis_data',
            'maternal_mortality_ratio', 'methane_emission',
            'carbon_dioxide_emission', 'nitrous_emission', 'total_emissions'
        ]
        
        for col in numeric_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # Remove rows where 'year' or 'country_name' is missing
        df = df.dropna(subset=['year', 'country_name'])
        
        # Initialize the Dash app
        app = Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
        app.title = "Economic and Environmental Factors Influencing Public Health"
        
        # Layout of the dashboard
        app.layout = html.Div([
            # Title Section
            html.Div([
                html.H1('Economic and Environmental Factors Influencing Public Health',
                        style={'textAlign': 'center', 'padding': '20px', 'backgroundColor': '#2b3e50', 'color': '#ffffff'}),
                html.P('An overview of how economic and environmental factors influence public health outcomes, such as life expectancy, health expenditure, and emissions.',
                       style={'textAlign': 'center', 'fontSize': '16px', 'color': '#d3d3d3'})
            ], style={'backgroundColor': '#2b3e50'}),
        
            # Country Selector and Year Slider with Icons
            html.Div([
                html.Div([
                    html.Label(['Select Country: ', html.Img(src='https://img.icons8.com/ios/452/worldwide-location.png', style={'height': '20px', 'vertical-align': 'middle'})]),
                    dcc.Dropdown(
                        id='country-dropdown',
                        options=[
                            {'label': 'All Countries', 'value': 'All Countries'}
                        ] + [
                            {'label': country, 'value': country}
                            for country in sorted(df['country_name'].unique())
                        ],
                        value='All Countries',
                        style={'width': '80%'}
                    ),
                ], style={'marginBottom': '20px', 'width': '50%'}),
        
                html.Div([
                    html.Label(['Select Year: ', html.Img(src='https://img.icons8.com/ios/452/calendar.png', style={'height': '20px', 'vertical-align': 'middle'})]),
                    dcc.RangeSlider(
                        id='year-slider',
                        min=int(df['year'].min()),
                        max=int(df['year'].max()),
                        value=[int(df['year'].min()), int(df['year'].max())],
                        marks={str(year): str(year) for year in sorted(df['year'].unique()) if int(year) % 5 == 0},
                        step=None
                    )
                ], style={'width': '50%'}),
            ], style={'display': 'flex', 'padding': '20px', 'justifyContent': 'space-between', 'backgroundColor': '#f0f0f0'}),
        
            # Key Metrics Section
            html.Div([
                html.Div([
                    html.H4('Life Expectancy', style={'color': '#4caf50'}),
                    html.P(id='life-expectancy-metric')
                ], className='metric-card', style={'backgroundColor': '#ffffff', 'padding': '20px', 'borderRadius': '10px',
                                                   'boxShadow': '2px 2px 5px rgba(0, 0, 0, 0.1)'}),
        
                html.Div([
                    html.H4('Poverty Ratio', style={'color': '#2196f3'}),
                    html.P(id='poverty-ratio-metric')
                ], className='metric-card', style={'backgroundColor': '#ffffff', 'padding': '20px', 'borderRadius': '10px',
                                                   'boxShadow': '2px 2px 5px rgba(0, 0, 0, 0.1)'}),
        
                html.Div([
                    html.H4('CO2 Emissions', style={'color': '#f44336'}),
                    html.P(id='co2-emissions-metric')
                ], className='metric-card', style={'backgroundColor': '#ffffff', 'padding': '20px', 'borderRadius': '10px',
                                                   'boxShadow': '2px 2px 5px rgba(0, 0, 0, 0.1)'}),
        
                html.Div([
                    html.H4('Health Expenditure per Capita', style={'color': '#ff9800'}),
                    html.P(id='health-exp-metric')
                ], className='metric-card', style={'backgroundColor': '#ffffff', 'padding': '20px', 'borderRadius': '10px',
                                                   'boxShadow': '2px 2px 5px rgba(0, 0, 0, 0.1)'}),
            ], className='metrics-container', style={'display': 'flex', 'justifyContent': 'space-around', 'padding': '20px',
                                                     'backgroundColor': '#f0f0f0'}),
        
            # GDP vs Life Expectancy Scatter Plot
            html.Div([
                dcc.Graph(
                    id='gdp-life-scatter'
                )
            ], style={'padding': '20px', 'backgroundColor': '#ffffff', 'margin': '20px', 'borderRadius': '10px',
                      'boxShadow': '2px 2px 5px rgba(0, 0, 0, 0.1)'}),
        
            # Health Expenditure vs Adult Mortality Dual-Axis Line Chart
            html.Div([
                dcc.Graph(
                    id='health-exp-adult-mortality-line'
                )
            ], style={'padding': '20px', 'backgroundColor': '#ffffff', 'margin': '20px', 'borderRadius': '10px',
                      'boxShadow': '2px 2px 5px rgba(0, 0, 0, 0.1)'}),
        
            # Health Expenditure vs Physicians Bar Chart
            html.Div([
                dcc.Graph(
                    id='health-exp-physicians-bar'
                )
            ], style={'padding': '20px', 'backgroundColor': '#ffffff', 'margin': '20px', 'borderRadius': '10px',
                      'boxShadow': '2px 2px 5px rgba(0, 0, 0, 0.1)'}),
        
            # Fresh Water vs Tuberculosis Dual-Axis Line Chart
            html.Div([
                dcc.Graph(
                    id='freshwater-tuberculosis-line'
                )
            ], style={'padding': '20px', 'backgroundColor': '#ffffff', 'margin': '20px', 'borderRadius': '10px',
                      'boxShadow': '2px 2px 5px rgba(0, 0, 0, 0.1)'}),
        
            # Total Emissions vs Population Total Dual-Axis Line Chart
            html.Div([
                dcc.Graph(
                    id='total-emissions-population-total-line'
                )
            ], style={'padding': '20px', 'backgroundColor': '#ffffff', 'margin': '20px', 'borderRadius': '10px',
                      'boxShadow': '2px 2px 5px rgba(0, 0, 0, 0.1)'}),
        
            # Emissions Trends Area Chart
            html.Div([
                dcc.Graph(
                    id='emissions-area-chart'
                )
            ], style={'padding': '20px', 'backgroundColor': '#ffffff', 'margin': '20px', 'borderRadius': '10px',
                      'boxShadow': '2px 2px 5px rgba(0, 0, 0, 0.1)'}),
        
            # Regional Overview Map
            html.Div([
                dcc.Graph(
                    id='regional-overview-map'
                )
            ], style={'padding': '20px', 'backgroundColor': '#ffffff', 'margin': '20px', 'borderRadius': '10px',
                      'boxShadow': '2px 2px 5px rgba(0, 0, 0, 0.1)'})
        ])
    
        # Callbacks for interactivity
        @app.callback(
            [
                Output('life-expectancy-metric', 'children'),
                Output('poverty-ratio-metric', 'children'),
                Output('co2-emissions-metric', 'children'),
                Output('health-exp-metric', 'children'),
                Output('gdp-life-scatter', 'figure'),
                Output('health-exp-adult-mortality-line', 'figure'),
                Output('health-exp-physicians-bar', 'figure'),
                Output('freshwater-tuberculosis-line', 'figure'),
                Output('total-emissions-population-total-line', 'figure'),
                Output('emissions-area-chart', 'figure'),
                Output('regional-overview-map', 'figure')
            ],
            [Input('country-dropdown', 'value'), Input('year-slider', 'value')]
        )
        def update_dashboard(selected_country, selected_year_range):
            # Filter the dataframe based on the selected year range
            filtered_df = df[(df['year'] >= selected_year_range[0]) & (df['year'] <= selected_year_range[1])]
            if selected_country != 'All Countries':
                filtered_df = filtered_df[filtered_df['country_name'] == selected_country]
        
            # Update key metrics
            def compute_metric(column_name):
                if column_name in filtered_df.columns:
                    value = filtered_df[column_name].mean()
                    if pd.notnull(value):
                        return value
                return None
        
            life_expectancy_value = compute_metric('life_expectancy_at_birth')
            poverty_ratio_value = compute_metric('poverty_headcount_ratio')
            co2_emissions_value = compute_metric('carbon_dioxide_emission')
            health_exp_value = compute_metric('health_exp_per_capita')
        
            life_expectancy = f"{life_expectancy_value:.2f} years" if life_expectancy_value is not None else 'No data available'
            poverty_ratio = f"{poverty_ratio_value:.2f}%" if poverty_ratio_value is not None else 'No data available'
            co2_emissions = f"{co2_emissions_value:.2f} tonnes per capita" if co2_emissions_value is not None else 'No data available'
            health_exp = f"${health_exp_value:.2f}" if health_exp_value is not None else 'No data available'
        
            # Function to create an empty figure with a message
            def create_empty_figure(message):
                fig = go.Figure()
                fig.add_annotation(text=message, xref="paper", yref="paper",
                                   x=0.5, y=0.5, showarrow=False, font_size=20)
                fig.update_layout(xaxis={'visible': False}, yaxis={'visible': False})
                return fig
        
            # Update GDP per Capita vs Life Expectancy Scatter Plot
            if not filtered_df.empty and 'gdp_per_capita_usd' in filtered_df.columns and 'life_expectancy_at_birth' in filtered_df.columns:
                plot_df = filtered_df.dropna(subset=['gdp_per_capita_usd', 'life_expectancy_at_birth'])
                if not plot_df.empty:
                    gdp_life_fig = px.scatter(
                        plot_df,
                        x='gdp_per_capita_usd', y='life_expectancy_at_birth',
                        title='GDP per Capita vs Life Expectancy',
                        labels={'gdp_per_capita_usd': 'GDP per Capita (USD)', 'life_expectancy_at_birth': 'Life Expectancy (Years)'},
                        color='country_name' if selected_country == 'All Countries' else 'year',
                        hover_data=['year'] if selected_country == 'All Countries' else ['country_name'],
                        trendline='ols'
                    )
                else:
                    gdp_life_fig = create_empty_figure('No data available for GDP vs Life Expectancy')
            else:
                gdp_life_fig = create_empty_figure('No data available for GDP vs Life Expectancy')
        
            # Update Health Expenditure vs Adult Mortality Dual-Axis Line Chart
            if not filtered_df.empty and 'health_exp_per_capita' in filtered_df.columns and 'adult_mortality_rate' in filtered_df.columns:
                data_to_plot = filtered_df[['year', 'health_exp_per_capita', 'adult_mortality_rate']].dropna()
                if not data_to_plot.empty:
                    if selected_country == 'All Countries':
                        data_to_plot = data_to_plot.groupby('year').mean().reset_index()
                    fig = make_subplots(specs=[[{"secondary_y": True}]])
                    fig.add_trace(
                        go.Scatter(x=data_to_plot['year'], y=data_to_plot['health_exp_per_capita'], name='Health Expenditure per Capita', line=dict(color='blue')),
                        secondary_y=False,
                    )
                    fig.add_trace(
                        go.Scatter(x=data_to_plot['year'], y=data_to_plot['adult_mortality_rate'], name='Adult Mortality Rate', line=dict(color='red')),
                        secondary_y=True,
                    )
                    fig.update_layout(
                        title_text='Health Expenditure per Capita vs Adult Mortality Rate Over Time'
                    )
                    fig.update_xaxes(title_text='Year')
                    fig.update_yaxes(title_text='Health Expenditure per Capita (USD)', secondary_y=False)
                    fig.update_yaxes(title_text='Adult Mortality Rate (per 1,000 Adults)', secondary_y=True)
                    health_exp_adult_mortality_fig = fig
                else:
                    health_exp_adult_mortality_fig = create_empty_figure('No data available for Health Expenditure vs Adult Mortality')
            else:
                health_exp_adult_mortality_fig = create_empty_figure('No data available for Health Expenditure vs Adult Mortality')
        
            # Update Health Expenditure vs Physicians Bar Chart
            required_cols = ['year', 'health_exp_pct_gdp', 'physicians_per_1000']
            if all(col in filtered_df.columns for col in required_cols):
                data_to_plot = filtered_df[required_cols].dropna()
                if not data_to_plot.empty:
                    if selected_country == 'All Countries':
                        data_to_plot = data_to_plot.groupby('year').mean().reset_index()
                    data_melted = data_to_plot.melt(id_vars='year', var_name='Metric', value_name='Value')
                    health_exp_physicians_fig = px.bar(
                        data_melted,
                        x='year', y='Value', color='Metric',
                        barmode='group',
                        title='Health Expenditure (% GDP) vs Physicians per 1000 People Over Time',
                        labels={'Value': 'Value', 'year': 'Year'}
                    )
                else:
                    health_exp_physicians_fig = create_empty_figure('No data available for Health Expenditure vs Physicians')
            else:
                health_exp_physicians_fig = create_empty_figure('No data available for Health Expenditure vs Physicians')
        
            # Update Fresh Water vs Tuberculosis Dual-Axis Line Chart
            if not filtered_df.empty and 'fresh_water_data' in filtered_df.columns and 'tuberculosis_data' in filtered_df.columns:
                data_to_plot = filtered_df[['year', 'fresh_water_data', 'tuberculosis_data']].dropna()
                if not data_to_plot.empty:
                    if selected_country == 'All Countries':
                        data_to_plot = data_to_plot.groupby('year').mean().reset_index()
                    fig = make_subplots(specs=[[{"secondary_y": True}]])
                    fig.add_trace(
                        go.Scatter(x=data_to_plot['year'], y=data_to_plot['fresh_water_data'], name='Fresh Water Data', line=dict(color='blue')),
                        secondary_y=False,
                    )
                    fig.add_trace(
                        go.Scatter(x=data_to_plot['year'], y=data_to_plot['tuberculosis_data'], name='Tuberculosis Data', line=dict(color='red')),
                        secondary_y=True,
                    )
                    fig.update_layout(
                        title_text='Fresh Water Data vs Tuberculosis Data Over Time'
                    )
                    fig.update_xaxes(title_text='Year')
                    fig.update_yaxes(title_text='Fresh Water Data', secondary_y=False)
                    fig.update_yaxes(title_text='Tuberculosis Data', secondary_y=True)
                    freshwater_tuberculosis_fig = fig
                else:
                    freshwater_tuberculosis_fig = create_empty_figure('No data available for Fresh Water vs Tuberculosis')
            else:
                freshwater_tuberculosis_fig = create_empty_figure('No data available for Fresh Water vs Tuberculosis')
        
            # Update Total Emissions vs Population Total Dual-Axis Line Chart
            if not filtered_df.empty and 'total_emissions' in filtered_df.columns and 'total_population' in filtered_df.columns:
                data_to_plot = filtered_df[['year', 'total_emissions', 'total_population']].dropna()
                if not data_to_plot.empty:
                    if selected_country == 'All Countries':
                        data_to_plot = data_to_plot.groupby('year').mean().reset_index()
                    fig = make_subplots(specs=[[{"secondary_y": True}]])
                    fig.add_trace(
                        go.Scatter(x=data_to_plot['year'], y=data_to_plot['total_emissions'], name='Total Emissions', line=dict(color='blue')),
                        secondary_y=False,
                    )
                    fig.add_trace(
                        go.Scatter(x=data_to_plot['year'], y=data_to_plot['total_population'], name='Population Total', line=dict(color='red')),
                        secondary_y=True,
                    )
                    fig.update_layout(
                        title_text='Total Emissions vs Population Total Over Time'
                    )
                    fig.update_xaxes(title_text='Year')
                    fig.update_yaxes(title_text='Total Emissions (Metric Tons per Capita)', secondary_y=False)
                    fig.update_yaxes(title_text='Population Total', secondary_y=True)
                    total_emissions_population_total_fig = fig
                else:
                    total_emissions_population_total_fig = create_empty_figure('No data available for Total Emissions vs Population Total')
            else:
                total_emissions_population_total_fig = create_empty_figure('No data available for Total Emissions vs Population Total')
        
            # Update Emissions Trends Area Chart
            required_cols = ['year', 'methane_emission', 'carbon_dioxide_emission', 'nitrous_emission']
            if all(col in filtered_df.columns for col in required_cols):
                data_to_plot = filtered_df[required_cols].dropna()
                if not data_to_plot.empty:
                    if selected_country == 'All Countries':
                        data_to_plot = data_to_plot.groupby('year').mean().reset_index()
                    data_melted = data_to_plot.melt(id_vars='year', var_name='Emission Type', value_name='Emissions')
                    emissions_area_fig = px.area(
                        data_melted,
                        x='year', y='Emissions', color='Emission Type',
                        title='Emissions Trends Over Time',
                        labels={'Emissions': 'Emissions (Metric Tons per Capita)', 'year': 'Year'}
                    )
                else:
                    emissions_area_fig = create_empty_figure('No data available for Emissions Trends')
            else:
                emissions_area_fig = create_empty_figure('No data available for Emissions Trends')
        
            # Update Regional Overview Map
            if 'country_code' in filtered_df.columns and 'obesity_adults_percentage' in filtered_df.columns:
                plot_df = filtered_df.dropna(subset=['country_code', 'obesity_adults_percentage'])
                if not plot_df.empty:
                    latest_year = plot_df['year'].max()
                    plot_df = plot_df[plot_df['year'] == latest_year]
                    regional_map_fig = px.choropleth(
                        plot_df,
                        locations='country_code', color='obesity_adults_percentage',
                        hover_name='country_name', title=f'Obesity Percentage by Country in {latest_year}',
                        labels={'obesity_adults_percentage': 'Obesity %'},
                        color_continuous_scale=px.colors.sequential.Plasma
                    )
                    if selected_country != 'All Countries':
                        # Update the map layout to focus on the selected country
                        regional_map_fig.update_geos(
                            fitbounds="locations",
                            visible=False
                        )
                else:
                    regional_map_fig = create_empty_figure('No data available for Regional Overview Map')
            else:
                regional_map_fig = create_empty_figure('No data available for Regional Overview Map')
        
            return (
                life_expectancy,
                poverty_ratio,
                co2_emissions,
                health_exp,
                gdp_life_fig,
                health_exp_adult_mortality_fig,
                health_exp_physicians_fig,
                freshwater_tuberculosis_fig,
                total_emissions_population_total_fig,
                emissions_area_fig,
                regional_map_fig
            )
        
        # Function to create an empty figure with a message
        def create_empty_figure(message):
            fig = go.Figure()
            fig.add_annotation(text=message, xref="paper", yref="paper",
                               x=0.5, y=0.5, showarrow=False, font_size=20)
            fig.update_layout(xaxis={'visible': False}, yaxis={'visible': False})
            return fig
        
        # Function to open the browser
        def open_browser():
            time.sleep(1)  # Give the server a second to start
            webbrowser.open("http://127.0.0.1:8050")
        
        # Run the Dash app in a new browser tab
        threading.Thread(target=open_browser).start()
        port = int(os.environ.get("PORT", 8050))
        app.run_server(debug=False, port=port, use_reloader=False)
    except KeyError as e:
        logging.error(f"KeyError during dashboard visualization: {e}")

if __name__ == '__main__':
    create_dashboard()
