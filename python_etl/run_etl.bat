@echo off
cd "C:\Users\kota karthik\Desktop\APDV Lab 1\python_etl\python_etl"
python -m etl.etl_pipeline --economy --health --health_visualize --env --env_visualize 
--visualisation_etl --visualize
pause
