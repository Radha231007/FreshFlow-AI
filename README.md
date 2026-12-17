# FreshFlow AI
### An Intelligent Perishable Supply Chain Data Platform

FreshFlow AI is a data engineering project designed to organize and analyze agricultural market data to support better supply chain visibility and data-driven decision-making.

The platform currently processes agricultural market price data, performs data cleaning and validation, stores structured records in PostgreSQL, and generates market insights using Python and SQL.

## Problem Statement

Agricultural supply chains involve multiple markets, commodities, and price variations. When this information is scattered across different sources, it becomes difficult to analyze market conditions and make informed decisions.

FreshFlow AI aims to build a centralized data platform that makes agricultural market information easier to process, validate, store, and analyze.

## Technology Stack

The project currently uses:

- **Python** – Data processing and automation.
- **Pandas** – Data cleaning and transformation.
- **PostgreSQL** – Relational database storage.
- **SQL** – Data analysis and quality checks.
- **SQLAlchemy** – Python-to-database connectivity.
- **Git and GitHub** – Version control and project management.

### Planned Technologies

The following technologies are planned for future development:

- Apache Airflow – Workflow orchestration.
- Apache Spark – Large-scale data processing.
- AWS S3 – Cloud data storage.
- Power BI – Data visualization.

## Project Workflow

The current data engineering workflow:

1. **Data Ingestion** – Collect agricultural market price data from a CSV dataset.
2. **Data Inspection** – Examine dataset structure, columns, and data types.
3. **Data Cleaning** – Standardize column names, convert data types, and clean text values.
4. **Data Validation** – Check missing values, duplicate records, and price consistency.
5. **Database Loading** – Load cleaned records into PostgreSQL.
6. **SQL Analytics** – Analyze commodity prices, markets, and districts.
7. **Python Reporting** – Generate market insights and export analytical reports as CSV files.

## Current Dataset

- Total records: 8,950
- Total columns: 10
- States represented: 23
- Districts represented: 294
- Markets represented: 664
- Commodities represented: 177
- Dataset date: 12 December 2026

**Note:** The current dataset is a single-day snapshot. Historical data will be needed for reliable time-series forecasting.

## Project Structure

FreshFlow-AI/
│
├── data/
│   ├── raw/
│   │   └── market_prices.csv
│   │
│   └── processed/
│       ├── cleaned_market_prices.csv
│       ├── tamil_nadu_market_insights.csv
│       ├── district_market_insights.csv
│       └── overall_market_summary.csv
│
├── sql/
│   ├── data_quality_checks.sql
│   ├── market_analysis.sql
│   └── market_insights.sql
│
├── inspect_data.py
├── clean_data.py
├── validate_data.py
├── load_data.py
├── market_insights.py
├── main.py
├── requirements.txt
├── .gitignore
└── README.md

## Installation and Setup



### 1. Clone the Repository

```bash
git clone https://github.com/Radha231007/FreshFlow-AI.git
```

### 2. Open the Project Folder

```bash
cd FreshFlow-AI
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Database Configuration

Install PostgreSQL and create a database named `freshflow_ai`.

Create a `.env` file in the project root with your own local database settings.

Do not upload your `.env` file or database password to GitHub.

### 7. Run the Project

```bash
python inspect_data.py
```

Other scripts can be run individually after configuring the database where required.

## Project Status

**Current Stage: Core Data Engineering Foundation Completed**

Completed:
- [x] Project environment setup
- [x] Agricultural dataset inspection
- [x] Data cleaning and preprocessing
- [x] Data quality validation
- [x] PostgreSQL database creation
- [x] CSV data loading into PostgreSQL
- [x] SQL market analysis
- [x] Python-based market insights
- [x] CSV report generation
- [x] Git and GitHub integration

Planned:
- [ ] Historical agricultural data integration
- [ ] Automated data pipelines
- [ ] Apache Airflow orchestration
- [ ] Apache Spark processing
- [ ] AWS cloud integration
- [ ] Interactive Power BI dashboard
- [ ] Demand forecasting

## Author

**Radha Kumari**

BCA Data Science Honours Student

GitHub: https://github.com/Radha231007