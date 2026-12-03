# Bluestock Mutual Fund Data Analysis

An end-to-end data analytics project developed as part of the **Bluestock Fintech Pvt. Ltd. Internship**. This project focuses on mutual fund data collection, cleaning, database management, exploratory data analysis, performance evaluation, risk analysis, and interactive dashboard development.

## Project Overview

The project analyzes mutual fund schemes using historical NAV data, investor transactions, fund information, benchmark indices, portfolio holdings, and industry-level datasets.

Python is used for data processing and analytics, SQLite for database management, SQL for querying, Jupyter Notebook for analysis, and Power BI for dashboard visualization.

## Project Objectives

- Collect and organize mutual fund datasets.
- Perform data cleaning and preprocessing using Python and Pandas.
- Fetch live NAV data using the MFAPI.
- Store structured data in an SQLite database.
- Perform SQL-based analysis and generate insights.
- Analyze fund returns, risk, and performance.
- Compare mutual funds with market benchmarks.
- Build an interactive Power BI dashboard.
- Generate analytical reports and visualizations.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Data Visualization | Matplotlib, Seaborn, Plotly |
| Database | SQLite |
| Query Language | SQL |
| Analytics | Jupyter Notebook, SciPy |
| Dashboard | Microsoft Power BI |
| API | MFAPI |
| Development Tools | VS Code, Git, GitHub |

## Project Structure

```text
Mutual-Fund-Data-Analysis/
│
├── Data/
│   ├── raw/
│   ├── Processed/
│   └── live_nav/
│
├── Advanced_Analytics/
│   ├── Advanced_Analytics.ipynb
│   ├── alpha_beta.csv
│   ├── benchmark_comparison_chart.png
│   ├── cagr_comparison.csv
│   ├── daily_returns.csv
│   ├── fund_scorecard.csv
│   ├── max_drawdown_report.csv
│   ├── sharpe_ratio.csv
│   ├── sortino_ratio.csv
│   └── tracking_error.csv
│
├── Dashboard/
│   └── Bluestock_Mutual_Fund_Dashboard.pbix
│
├── Notebooks/
│   └── EDA_Analysis.ipynb
│
├── Reports/
│   ├── BLUESTOCK FINTECH PVT.docx
│   ├── Bluestock_Mutual_Fund_Dashboard.pdf
│   └── Bluestock_Mutual_Fund_Final_Report.pdf
│
├── SQL/
│   ├── schema.sql
│   └── queries.sql
│
├── charts/
│
├── calculate_var_cvar.py
├── charts.py
├── clean_data.py
├── data_dictionary.md
├── data_ingestion.py
├── investor_cohort_analysis.py
├── live_nav_fetch.py
├── load_data.py
├── recommender.py
├── rolling_sharpe.py
├── run_pipeline.py
├── run_queries.py
├── sector_hhi_analysis.py
├── sip_continuity_analysis.py
├── verify_data.py
│
├── Performance_Analytics.ipynb
├── bluestock_mf.db
├── requirements.txt
└── README.md
```

## Datasets

The project works with the following major datasets:

| Dataset | Description |
|---|---|
| NAV History | Historical NAV records of mutual fund schemes |
| Fund Master | Mutual fund scheme information |
| Investor Transactions | SIP, lumpsum, and redemption transactions |
| Portfolio Holdings | Fund portfolio and holdings information |
| Benchmark Indices | Historical benchmark index values |
| Scheme Performance | Mutual fund performance metrics |
| AUM by Fund House | Assets Under Management information |
| Monthly SIP Inflows | Monthly SIP investment trends |
| Category Inflows | Mutual fund category-wise inflows |
| Industry Folio Count | Industry-level investor folio information |

**Data organization:**
- `Data/raw/` – Original source datasets.
- `Data/Processed/` – Cleaned and processed datasets.
- `Data/live_nav/` – Live NAV data fetched for selected schemes.

## Data Cleaning and ETL

The ETL workflow includes:

1. Extracting source datasets.
2. Cleaning and preprocessing data using Pandas.
3. Handling missing values and data inconsistencies.
4. Standardizing dataset structures and column names.
5. Saving cleaned datasets in CSV format.
6. Loading processed data into SQLite.
7. Verifying database tables and records.

The main ETL scripts are:

- `clean_data.py`
- `load_data.py`
- `verify_data.py`
- `run_pipeline.py`

## Database Management

The project uses SQLite with the database file:

`bluestock_mf.db`

The database includes the following analytical tables:

- `dim_date`
- `dim_fund`
- `fact_nav`
- `fact_transactions`
- `fact_performance`
- `fact_aum`

Database design and SQL queries are available in the `SQL/` directory.

## SQL Analysis

SQL queries are used to analyze:

- Fund-wise NAV information.
- Mutual fund performance.
- Fund house AUM comparison.
- Investor transaction patterns.
- SIP and redemption trends.
- Fund category distribution.
- Date-wise and scheme-wise analysis.

## Exploratory Data Analysis (EDA)

EDA is performed using Python and Jupyter Notebook.

Notebook: `Notebooks/EDA_Analysis.ipynb`

Major analysis areas:

- Mutual fund scheme distribution.
- Equity and debt fund comparison.
- NAV trends and movements.
- Fund house AUM comparison.
- Monthly SIP inflows.
- Investor transaction analysis.
- Investor age-group distribution.
- State-wise investment analysis.
- Industry and sector allocation.
- Performance and trend visualizations.

Generated visualizations are stored in the `charts/` directory.

## Advanced Analytics

Advanced analytics evaluates mutual fund risk, investor behavior, and portfolio characteristics.

| Analysis | Output |
|---|---|
| Value at Risk and Conditional VaR | `var_cvar_report.csv` |
| Rolling Sharpe Ratio | `rolling_sharpe_chart.png` |
| Investor Cohort Analysis | `investor_cohort_report.csv` |
| SIP Continuity Analysis | `sip_continuity_report.csv` |
| Risk-Based Fund Recommendations | Generated by `recommender.py` |
| Sector Concentration / HHI | `sector_hhi_report.csv` |

Additional analysis and insights are documented in:

`Advanced_Analytics/Advanced_Analytics.ipynb`

## Performance Analytics

Performance analytics evaluates all 40 mutual fund schemes using historical NAV and benchmark data.

| Metric | Description |
|---|---|
| Daily Returns | Daily percentage change in NAV |
| CAGR | Compound Annual Growth Rate |
| Sharpe Ratio | Risk-adjusted return |
| Sortino Ratio | Return relative to downside risk |
| Alpha and Beta | Benchmark-relative performance and sensitivity |
| Maximum Drawdown | Maximum observed peak-to-trough decline |
| Fund Scorecard | Weighted comparative fund ranking |
| Benchmark Comparison | Comparison against NIFTY50 and NIFTY100 |
| Tracking Error | Volatility of fund returns relative to benchmark returns |

Notebook: `Performance_Analytics.ipynb`

Generated results are stored in `Advanced_Analytics/`.

## Power BI Dashboard

The interactive dashboard is developed using Microsoft Power BI.

Dashboard file:

`Dashboard/Bluestock_Mutual_Fund_Dashboard.pbix`

Dashboard PDF:

`Reports/Bluestock_Mutual_Fund_Dashboard.pdf`

The dashboard presents key mutual fund metrics and analytical visualizations to support data-driven insights.

## Final Project Report

The final project report is available at:

`Reports/Bluestock_Mutual_Fund_Final_Report.pdf`

An editable Word document is also included in the `Reports/` directory.

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/sanket180920/-Mutual-Fund-Data-Analysis.git
```

### 2. Navigate to the Project Directory

```bash
cd -Mutual-Fund-Data-Analysis
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Main ETL and Analysis Pipeline

```bash
python run_pipeline.py
```

The pipeline executes these scripts in sequence:

1. `clean_data.py`
2. `load_data.py`
3. `verify_data.py`
4. `run_queries.py`
5. `charts.py`

### 5. Run Advanced Analytics

Run individual analysis scripts when required:

```bash
python calculate_var_cvar.py
python rolling_sharpe.py
python investor_cohort_analysis.py
python sip_continuity_analysis.py
python recommender.py
python sector_hhi_analysis.py
```

### 6. Run Performance Analytics

Open `Performance_Analytics.ipynb` in Jupyter Notebook or VS Code and execute the notebook cells.

### 7. Open the Power BI Dashboard

Open:

`Dashboard/Bluestock_Mutual_Fund_Dashboard.pbix`

using Microsoft Power BI Desktop.

## Key Project Highlights

- Analysis of 40 mutual fund schemes.
- Historical NAV data covering January 2022 to May 2026.
- Data cleaning and ETL automation using Python.
- SQLite database with dimension and fact tables.
- SQL-based analytical queries.
- Exploratory data analysis and visualizations.
- Risk and return evaluation using financial metrics.
- Benchmark comparison against NIFTY50 and NIFTY100.
- Investor cohort and SIP continuity analysis.
- Risk-based mutual fund recommendation logic.
- Interactive Power BI dashboard.
- Final analytical report and presentation deliverables.

## Analytical Assumptions and Limitations

- Historical data is limited to the available dataset period.
- A complete five-year CAGR cannot be calculated for every scheme because the available NAV history does not cover a full five years.
- A 6.5% annual risk-free rate is used as an analytical assumption for risk-adjusted metrics.
- SIP continuity analysis uses transaction gaps as an indicator of potential investor inactivity; it does not predict actual SIP cancellation.
- Historical performance and risk metrics do not guarantee future returns.
- Benchmark comparisons depend on the available historical benchmark data.

## Author

**Sanket Jadhav**

B.Tech – Computer Engineering

GitHub: https://github.com/sanket180920

LinkedIn: https://www.linkedin.com/in/sanket-jadhav-060691352/

## Internship

**Bluestock Fintech Pvt. Ltd.**

Project: Mutual Fund Data Analysis
