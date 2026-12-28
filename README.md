# FreshFlow AI
### An Intelligent Agricultural Market Data Engineering Platform

FreshFlow AI is an end-to-end Data Engineering project designed to process, validate, store, and analyze agricultural market price data.

The platform uses Python, Pandas, PostgreSQL, Prefect, and Streamlit to build an automated data pipeline and provide insights into agricultural markets, commodities, and prices.

## Project Overview

Agricultural market information is spread across different states, districts, and markets. An organized data platform can make this information easier to process and analyze.

FreshFlow AI addresses this problem by building a centralized data pipeline that transforms raw agricultural market data into structured, validated, and useful information.

## Technology Stack

- **Python** – Data processing and pipeline development.
- **Pandas** – Data cleaning and transformation.
- **PostgreSQL** – Relational database and data warehouse.
- **SQL** – Data analysis and quality checks.
- **SQLAlchemy** – Python-to-database connectivity.
- **Prefect** – Workflow orchestration and pipeline automation.
- **Streamlit** – Pipeline monitoring dashboard.
- **psutil** – System resource monitoring.
- **Git and GitHub** – Version control and project management.

## Project Workflow

1. **Data Ingestion** – Read agricultural market price data from CSV files.
2. **Data Inspection** – Examine dataset structure, columns, and data types.
3. **Data Cleaning** – Standardize column names and clean data.
4. **Data Validation** – Check missing values, duplicates, and invalid prices.
5. **Database Loading** – Load validated records into PostgreSQL.
6. **Market Analytics** – Generate insights about states, districts, markets, and commodities.
7. **Pipeline Automation** – Execute and monitor pipeline tasks using Prefect.
8. **Quality Monitoring** – Generate data quality reports.
9. **Resource Monitoring** – Track pipeline execution time and resource utilization.
10. **Dashboard** – Monitor pipeline performance through Streamlit.

## Project Results

| Metric | Result |
|---|---:|
| Total records | 8,950 |
| Dataset columns | 10 |
| States | 23 |
| Districts | 294 |
| Markets | 664 |
| Commodities | 177 |
| Missing values | 0 |
| Duplicate records | 0 |
| Invalid price records | 0 |

The current dataset represents an agricultural market price snapshot. Historical data integration is planned for future time-series analysis and forecasting.

## What I Built

- Python-based data inspection and cleaning modules.
- Data validation and quality monitoring.
- PostgreSQL agricultural market database.
- SQL-based market analysis.
- Automated data pipeline using Prefect.
- Pipeline execution history and performance monitoring.
- Failure notification and recovery functionality.
- Resource utilization monitoring.
- Streamlit pipeline monitoring dashboard.
- Project Showcase webpage.

## Dashboard and Project Screenshots

The project includes a Streamlit monitoring dashboard and a separate Project Showcase webpage.

Project Showcase:

`dashboard/project_showcase.html`

Screenshots:

`dashboard/screenshots/`

## Project Structure

```text
FreshFlow-AI/
│
├── dashboard/
│   ├── pipeline_dashboard.py
│   ├── project_showcase.html
│   └── screenshots/
│
├── data/
│   ├── raw/
│   ├── processed/
│   ├── quality_reports/
│   ├── historical_quality_reports/
│   └── pipeline_history/
│
├── logs/
├── sql/
│
├── inspect_data.py
├── clean_data.py
├── validate_data.py
├── load_data.py
├── market_insights.py
├── data_quality_monitor.py
├── run_pipeline.py
├── prefect_pipeline.py
├── pipeline_run_history.py
├── failure_notifier.py
├── analyze_pipeline_history.py
├── requirements.txt
├── .gitignore
└── README.md
```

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

### 4. Activate the Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 6. Configure PostgreSQL

Install PostgreSQL and configure the database connection using your local `.env` file.

The project database is:

`marketplace_warehouse`

Do not upload your `.env` file or database credentials to GitHub.

### 7. Run the Data Pipeline

```powershell
python run_pipeline.py
```

### 8. Start the Streamlit Dashboard

```powershell
python -m streamlit run dashboard/pipeline_dashboard.py
```

## Project Status

**Current Stage: Core Data Engineering Platform Completed**

### Completed

- [x] Project environment setup
- [x] Agricultural dataset inspection
- [x] Data cleaning and preprocessing
- [x] Data quality validation
- [x] PostgreSQL database integration
- [x] SQL market analysis
- [x] Python market insights and reports
- [x] Automated pipeline using Prefect
- [x] Pipeline execution history
- [x] Failure monitoring and recovery
- [x] Resource utilization monitoring
- [x] Streamlit monitoring dashboard
- [x] Project Showcase webpage
- [x] GitHub integration and documentation

### Future Enhancements

- [ ] Historical agricultural data integration
- [ ] Apache Airflow orchestration
- [ ] Apache Spark processing
- [ ] AWS cloud integration
- [ ] Interactive Power BI dashboard
- [ ] Agricultural demand forecasting

## Author

**Radha Kumari**

BCA Data Science Honours Student

GitHub: https://github.com/Radha231007/FreshFlow-AI

---

*FreshFlow AI – Turning agricultural market data into structured and meaningful insights.*