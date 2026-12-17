# FreshFlow AI

## Project Overview

FreshFlow AI is an intelligent agricultural
supply chain data engineering platform.

## Problem Statement

Agricultural supply chains face challenges
in inventory management, market price
monitoring, demand forecasting and
avoidable product wastage.

## Project Objectives

1. Collect agricultural market data.
2. Build automated ETL pipelines.
3. Develop an agricultural data warehouse.
4. Monitor inventory and wastage risks.
5. Forecast agricultural product demand.
6. Build an interactive analytics dashboard.

## Technologies

Python, SQL, PostgreSQL, Apache Airflow,
Apache Spark, AWS, Power BI.

## Project Status

Planning and development.

## Data Engineering Progress

### 1. Data Ingestion
- Collected agricultural market price data.
- Loaded 8,950 records from CSV.

### 2. Data Cleaning
- Standardized column names.
- Converted arrival dates.
- Converted price columns into numeric format.
- Saved cleaned data as CSV.

### 3. Data Validation
- Checked missing values.
- Checked duplicate records.
- Validated minimum, maximum and modal prices.
- All four SQL data-quality checks passed.

### 4. PostgreSQL Database
- Created FreshFlow AI database.
- Created market_prices table.
- Loaded 8,950 records successfully.

### 5. SQL Market Analytics
- Top 10 commodities in Tamil Nadu.
- Highest average-price market for each commodity.
- District-wise market data coverage.
- Top 10 markets by commodity records.

### 6. Python Market Insights
- Connected Python to PostgreSQL using SQLAlchemy.
- Generated commodity insights.
- Generated district-wise insights.
- Generated overall market summary.

### 7. Generated Reports
- tamil_nadu_market_insights.csv
- district_market_insights.csv
- overall_market_summary.csv