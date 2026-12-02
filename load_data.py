
"""
Data Loading Script
Project: Mutual Fund Data Analysis
Company: Bluestock Fintech Pvt Ltd

Loads cleaned CSV datasets into the SQLite database.
"""

import logging
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine


# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
DB_PATH = BASE_DIR / "bluestock_mf.db"

engine = create_engine(
    f"sqlite:///{DB_PATH.as_posix()}"
)


# --------------------------------------------------
# 2. LOGGING CONFIGURATION
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# 3. CSV READING FUNCTION
# --------------------------------------------------

def read_dataset(filename, required_columns=None):
    """Read a cleaned CSV and validate its columns."""

    file_path = PROCESSED_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(
            f"Required CSV file not found: {file_path}"
        )

    df = pd.read_csv(file_path, low_memory=False)

    if required_columns:
        missing_columns = [
            col for col in required_columns
            if col not in df.columns
        ]

        if missing_columns:
            raise ValueError(
                f"{filename} is missing columns: {missing_columns}"
            )

    logger.info(
        "Loaded %s | Rows: %d | Columns: %d",
        filename,
        df.shape[0],
        df.shape[1]
    )

    return df


# --------------------------------------------------
# 4. PREPARE DATASETS
# --------------------------------------------------

def prepare_datasets():
    """Read and prepare all datasets before database loading."""

    logger.info("Preparing cleaned datasets.")

    # Fund Master
    fund = read_dataset(
        "fund_master_cleaned.csv",
        [
            "amfi_code",
            "fund_house",
            "scheme_name",
            "category",
            "sub_category",
            "plan",
            "risk_category"
        ]
    )

    fund_dim = fund[
        [
            "amfi_code",
            "fund_house",
            "scheme_name",
            "category",
            "sub_category",
            "plan",
            "risk_category"
        ]
    ].copy()

    # NAV History
    nav = read_dataset(
        "nav_history_cleaned.csv",
        ["amfi_code", "date", "nav"]
    )

    nav["date"] = pd.to_datetime(
        nav["date"],
        errors="coerce"
    )

    if nav["date"].isna().any():
        raise ValueError("Invalid dates found in NAV History.")

    nav["date_id"] = (
        nav["date"].dt.strftime("%Y%m%d").astype(int)
    )

    # AUM Data
    aum = read_dataset(
        "aum_by_fund_house_cleaned.csv",
        [
            "date",
            "fund_house",
            "aum_lakh_crore",
            "aum_crore",
            "num_schemes"
        ]
    )

    aum["date"] = pd.to_datetime(
        aum["date"],
        errors="coerce"
    )

    if aum["date"].isna().any():
        raise ValueError("Invalid dates found in AUM Data.")

    aum["date_id"] = (
        aum["date"].dt.strftime("%Y%m%d").astype(int)
    )

    # Create Date Dimension
    all_dates = pd.concat(
        [nav["date"], aum["date"]],
        ignore_index=True
    ).drop_duplicates().sort_values()

    date_dim = pd.DataFrame({
        "date_id": all_dates.dt.strftime("%Y%m%d").astype(int),
        "full_date": all_dates.dt.strftime("%Y-%m-%d"),
        "year": all_dates.dt.year,
        "month": all_dates.dt.month,
        "quarter": all_dates.dt.quarter
    })

    date_dim = date_dim[
        ["date_id", "full_date", "year", "month", "quarter"]
    ]

    # NAV Fact
    nav_fact = nav[
        ["amfi_code", "date_id", "nav"]
    ].copy()

    # Investor Transactions
    transactions = read_dataset(
        "investor_transactions_cleaned.csv"
    )

    # Scheme Performance
    performance = read_dataset(
        "scheme_performance_cleaned.csv",
        [
            "amfi_code",
            "return_1yr_pct",
            "return_3yr_pct",
            "return_5yr_pct",
            "benchmark_3yr_pct",
            "alpha",
            "beta",
            "sharpe_ratio",
            "sortino_ratio",
            "std_dev_ann_pct",
            "max_drawdown_pct",
            "aum_crore",
            "expense_ratio_pct",
            "morningstar_rating",
            "risk_grade"
        ]
    )

    performance_fact = performance[
        [
            "amfi_code",
            "return_1yr_pct",
            "return_3yr_pct",
            "return_5yr_pct",
            "benchmark_3yr_pct",
            "alpha",
            "beta",
            "sharpe_ratio",
            "sortino_ratio",
            "std_dev_ann_pct",
            "max_drawdown_pct",
            "aum_crore",
            "expense_ratio_pct",
            "morningstar_rating",
            "risk_grade"
        ]
    ].copy()

    # AUM Fact
    aum_fact = aum[
        [
            "date_id",
            "fund_house",
            "aum_lakh_crore",
            "aum_crore",
            "num_schemes"
        ]
    ].copy()

    datasets = {
        "dim_fund": fund_dim,
        "dim_date": date_dim,
        "fact_nav": nav_fact,
        "fact_transactions": transactions,
        "fact_performance": performance_fact,
        "fact_aum": aum_fact
    }

    return datasets


# --------------------------------------------------
# 5. LOAD DATA INTO SQLITE
# --------------------------------------------------

def load_into_database(datasets):
    """Clear old records and load new data in one transaction."""

    logger.info("Starting SQLite database loading.")

    # Child/fact tables are cleared before dimension tables.
    delete_order = [
        "fact_nav",
        "fact_transactions",
        "fact_performance",
        "fact_aum",
        "dim_date",
        "dim_fund"
    ]

    with engine.begin() as connection:

        # Clear previous records
        for table in delete_order:
            connection.exec_driver_sql(
                f"DELETE FROM {table}"
            )

        logger.info("Old database records cleared.")

        # Load dimension tables first
        load_order = [
            "dim_fund",
            "dim_date",
            "fact_nav",
            "fact_transactions",
            "fact_performance",
            "fact_aum"
        ]

        for table in load_order:

            df = datasets[table]

            df.to_sql(
                table,
                connection,
                if_exists="append",
                index=False
            )

            logger.info(
                "%s loaded successfully | Rows: %d",
                table,
                len(df)
            )

    logger.info(
        "All datasets loaded successfully into SQLite."
    )


# --------------------------------------------------
# 6. MAIN FUNCTION
# --------------------------------------------------

def main():
    """Execute the complete database loading process."""

    try:
        logger.info("=" * 60)
        logger.info("MUTUAL FUND DATABASE LOADING STARTED")
        logger.info("=" * 60)

        if not PROCESSED_DIR.exists():
            raise FileNotFoundError(
                f"Processed folder not found: {PROCESSED_DIR}"
            )

        datasets = prepare_datasets()

        load_into_database(datasets)

        logger.info("DATABASE LOADING COMPLETED SUCCESSFULLY.")

    except Exception:
        logger.exception("Database loading failed.")
        raise

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
