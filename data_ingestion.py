
"""
Data Ingestion and Validation
Project: Mutual Fund Data Analysis
Company: Bluestock Fintech Pvt Ltd

This script:
1. Finds and loads all raw CSV files.
2. Displays dataset information.
3. Analyzes the Fund Master dataset.
4. Validates AMFI codes between Fund Master and NAV History.
"""

import logging
from pathlib import Path

import pandas as pd


# --------------------------------------------------
# 1. PROJECT PATH CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"


# --------------------------------------------------
# 2. LOGGING CONFIGURATION
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# 3. CSV FILE READING
# --------------------------------------------------

def read_csv_file(file_path):
    """Read a CSV file and return a pandas DataFrame."""

    if not file_path.exists():
        logger.error("File not found: %s", file_path.name)
        return None

    try:
        df = pd.read_csv(file_path, low_memory=False)
        logger.info("Successfully loaded: %s", file_path.name)
        return df

    except Exception as error:
        logger.error(
            "Error reading %s: %s",
            file_path.name,
            error
        )
        return None


# --------------------------------------------------
# 4. RAW DATASET INSPECTION
# --------------------------------------------------

def inspect_raw_datasets():
    """Load and inspect all CSV files in the raw folder."""

    logger.info("Starting raw dataset inspection.")

    if not RAW_DIR.exists():
        logger.error("Raw data folder not found: %s", RAW_DIR)
        return

    csv_files = sorted(RAW_DIR.glob("*.csv"))

    logger.info("Total CSV files found: %d", len(csv_files))

    if not csv_files:
        logger.warning("No CSV files found in the raw folder.")
        return

    for file_path in csv_files:

        logger.info("=" * 60)
        logger.info("File Name: %s", file_path.name)

        df = read_csv_file(file_path)

        if df is None:
            continue

        logger.info("Dataset Shape: %s", df.shape)
        logger.info("Data Types:\n%s", df.dtypes)
        logger.info("First 5 Rows:\n%s", df.head())
        logger.info("Missing Values:\n%s", df.isnull().sum())


# --------------------------------------------------
# 5. FUND MASTER ANALYSIS
# --------------------------------------------------

def analyze_fund_master():
    """Analyze unique values in the Fund Master dataset."""

    logger.info("Starting Fund Master analysis.")

    fund_files = list(RAW_DIR.glob("*fund_master.csv"))

    if not fund_files:
        logger.error("Fund Master CSV file not found.")
        return

    fund_df = read_csv_file(fund_files[0])

    if fund_df is None:
        return

    required_columns = [
        "fund_house",
        "category",
        "sub_category",
        "risk_category",
        "amfi_code"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in fund_df.columns
    ]

    if missing_columns:
        logger.error(
            "Missing Fund Master columns: %s",
            missing_columns
        )
        return

    logger.info(
        "Unique Fund Houses:\n%s",
        fund_df["fund_house"].dropna().unique()
    )

    logger.info(
        "Unique Categories:\n%s",
        fund_df["category"].dropna().unique()
    )

    logger.info(
        "Unique Sub Categories:\n%s",
        fund_df["sub_category"].dropna().unique()
    )

    logger.info(
        "Unique Risk Categories:\n%s",
        fund_df["risk_category"].dropna().unique()
    )

    total_codes = fund_df["amfi_code"].nunique()

    logger.info("Total Unique AMFI Codes: %d", total_codes)


# --------------------------------------------------
# 6. AMFI CODE VALIDATION
# --------------------------------------------------

def validate_amfi_codes():
    """Validate AMFI codes between Fund Master and NAV History."""

    logger.info("Starting AMFI Code validation.")

    fund_files = list(RAW_DIR.glob("*fund_master.csv"))
    nav_files = list(RAW_DIR.glob("*nav_history.csv"))

    if not fund_files:
        logger.error("Fund Master CSV file not found.")
        return

    if not nav_files:
        logger.error("NAV History CSV file not found.")
        return

    fund_df = read_csv_file(fund_files[0])
    nav_df = read_csv_file(nav_files[0])

    if fund_df is None or nav_df is None:
        return

    if "amfi_code" not in fund_df.columns:
        logger.error("amfi_code column missing in Fund Master.")
        return

    if "amfi_code" not in nav_df.columns:
        logger.error("amfi_code column missing in NAV History.")
        return

    fund_codes = set(
        fund_df["amfi_code"]
        .dropna()
        .astype("string")
        .str.strip()
    )

    nav_codes = set(
        nav_df["amfi_code"]
        .dropna()
        .astype("string")
        .str.strip()
    )

    missing_codes = fund_codes - nav_codes

    logger.info("Total Fund Master Codes: %d", len(fund_codes))
    logger.info("Total NAV History Codes: %d", len(nav_codes))
    logger.info("Missing AMFI Codes: %d", len(missing_codes))

    if not missing_codes:
        logger.info(
            "SUCCESS: All Fund Master AMFI Codes "
            "are available in NAV History."
        )
    else:
        logger.warning("Missing AMFI Codes: %s", sorted(missing_codes))


# --------------------------------------------------
# 7. MAIN FUNCTION
# --------------------------------------------------

def main():
    """Execute all data ingestion and validation tasks."""

    logger.info("MUTUAL FUND DATA INGESTION STARTED")

    inspect_raw_datasets()

    analyze_fund_master()

    validate_amfi_codes()

    logger.info("DATA INGESTION PROCESS COMPLETED")


if __name__ == "__main__":
    main()
