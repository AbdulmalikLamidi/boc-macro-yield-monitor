# boc-macro-yield-monitor
Bank of Canada yield curve and macro indicator monitor built with Python.
# Bank of Canada Macro & Yield Curve Monitor

**Live Interactive Dashboard:** https://boc-macro-yield-monitor-sagspgzzow3tav4yrmuj4t.streamlit.app/

## Overview
An automated financial and macroeconomic data pipeline that ingests daily Government of Canada benchmark bond yields and USD/CAD exchange rates from the Bank of Canada Valet API, computes yield-curve inversion regimes and rolling rate-FX correlations, and visualizes them in an interactive web application.

## Key Features
- **Automated Data Ingestion (`data_fetcher.py`):** Queries the Bank of Canada Valet REST API (`BD.CDN.2YR.DQ.YLD`, `BD.CDN.10YR.DQ.YLD`, `FXUSDCAD`), safely handles non-trading holidays, and structures chronological time-series DataFrames.
- **Macroeconomic Analytics (`analytics.py`):** Computes the `10Y–2Y` yield curve spread, flags historical yield-curve inversions (`spread < 0`), smooths daily noise via a 30-day rolling average, and tracks 90-day rolling correlations between 2-year yields and USD/CAD.
- **Interactive Dashboard (`app.py`):** Built with Streamlit to allow dynamic timeframe filtering (`2020`, `2022`, `2024`), real-time KPI summary cards, and interactive time-series charts.

## Tech Stack
- **Language:** Python 3
- **Libraries:** `pandas`, `requests`, `Streamlit`
- **Data Source:** Bank of Canada Valet API
