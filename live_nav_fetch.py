
"""
Live NAV Data Fetching Script
Project: Mutual Fund Data Analysis
Company: Bluestock Fintech Pvt Ltd

Fetches live NAV history from MFAPI for selected mutual funds.
Also generates a basic data quality summary.
"""

import logging
from pathlib import Path

import pandas as pd
import requests


# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "data" / "live_nav"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. SCHEME CONFIGURATION
# --------------------------------------------------

SCHEMES = {
    "HDFC_Top_100_Direct": "125497",
    "SBI_Bluechip": "119551",
    "ICICI_Bluechip": "120503",
    "Nippon_Large_Cap": "118632",
    "Axis_Bluechip": "119092",
    "Kotak_Bluechip": "120841"
}

API_URL = "https://api.mfapi.in/mf/{}"


# --------------------------------------------------
# 3. LOGGING CONFIGURATION
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# 4. FETCH LIVE NAV DATA
# --------------------------------------------------

def fetch_live_nav():
    """Fetch NAV history for all configured mutual fund schemes."""

    logger.info("Starting live NAV data fetching.")

    total_records = 0
    successful = 0
    failed = 0

    with requests.Session() as session:

        for scheme_name, scheme_code in SCHEMES.items():

            url = API_URL.format(scheme_code)

            try:
                response = session.get(
                    url,
                    timeout=30
                )

                response.raise_for_status()

                payload = response.json()

                if not isinstance(payload, dict):
                    raise ValueError("Invalid API response format.")

                records = payload.get("data", [])

                if not records:
                    raise ValueError(
                        "No NAV records returned by API."
                    )

                df = pd.DataFrame(records)

                required_columns = ["date", "nav"]

                missing_columns = [
                    col for col in required_columns
                    if col not in df.columns
                ]

                if missing_columns:
                    raise ValueError(
                        f"Missing API columns: {missing_columns}"
                    )

                df["date"] = pd.to_datetime(
                    df["date"],
                    format="%d-%m-%Y",
                    errors="coerce"
                )

                df["nav"] = pd.to_numeric(
                    df["nav"],
                    errors="coerce"
                )

                df = df.dropna(
                    subset=["date", "nav"]
                )

                df = df[df["nav"] > 0]

                df["scheme_code"] = scheme_code
                df["scheme_name"] = scheme_name

                df = df.sort_values("date")

                file_path = (
                    OUTPUT_DIR /
                    f"{scheme_name}_live_nav.csv"
                )

                df.to_csv(
                    file_path,
                    index=False
                )

                record_count = len(df)

                total_records += record_count
                successful += 1

                logger.info(
                    "SUCCESS: %s | %d records saved",
                    scheme_name,
                    record_count
                )

            except (requests.RequestException, ValueError,
                    KeyError, OSError) as error:

                failed += 1

                logger.error(
                    "FAILED: %s | %s",
                    scheme_name,
                    error
                )

            except Exception:
                failed += 1

                logger.exception(
                    "Unexpected error for %s",
                    scheme_name
                )

    logger.info("=" * 50)
    logger.info("LIVE NAV FETCH SUMMARY")
    logger.info("Successful Schemes: %d", successful)
    logger.info("Failed Schemes: %d", failed)
    logger.info("Total NAV Records Saved: %d", total_records)
    logger.info("Output Folder: %s", OUTPUT_DIR)


# --------------------------------------------------
# 5. DATA QUALITY SUMMARY
# --------------------------------------------------

def data_quality_summary():
    """Generate a basic quality summary from project datasets."""

    logger.info("=" * 50)
    logger.info("DATA QUALITY SUMMARY")
    logger.info("=" * 50)

    fund_file = RAW_DIR / "fund_master.csv"
    nav_file = RAW_DIR / "nav_history.csv"

    if not fund_file.exists():
        matches = list(RAW_DIR.glob("*fund_master.csv"))
        fund_file = matches[0] if matches else None

    if not nav_file.exists():
        matches = list(RAW_DIR.glob("*nav_history.csv"))
        nav_file = matches[0] if matches else None

    if fund_file is None or nav_file is None:
        logger.warning(
            "Fund Master or NAV History file not found. "
            "Skipping related quality checks."
        )
    else:
        fund_df = pd.read_csv(fund_file, low_memory=False)
        nav_df = pd.read_csv(nav_file, low_memory=False)

        if "amfi_code" in fund_df.columns and "amfi_code" in nav_df.columns:

            fund_codes = set(
                fund_df["amfi_code"].dropna().astype("string").str.strip()
            )

            nav_codes = set(
                nav_df["amfi_code"].dropna().astype("string").str.strip()
            )

            missing_codes = fund_codes - nav_codes

            logger.info(
                "Total Fund Master Schemes: %d",
                len(fund_df)
            )

            logger.info(
                "Unique AMFI Codes: %d",
                len(fund_codes)
            )

            logger.info(
                "NAV History Records: %d",
                len(nav_df)
            )

            logger.info(
                "Missing AMFI Codes: %d",
                len(missing_codes)
            )

            logger.info(
                "Missing Values in Fund Master: %d",
                fund_df.isnull().sum().sum()
            )

            logger.info(
                "Missing Values in NAV History: %d",
                nav_df.isnull().sum().sum()
            )

        else:
            logger.warning(
                "amfi_code column missing. "
                "AMFI validation skipped."
            )

    # Check missing SIP growth values if processed file exists.
    sip_file = PROCESSED_DIR / "monthly_sip_inflows_cleaned.csv"

    if sip_file.exists():

        sip_df = pd.read_csv(sip_file, low_memory=False)

        if "yoy_growth_pct" in sip_df.columns:

            missing_sip = sip_df["yoy_growth_pct"].isna().sum()

            logger.info(
                "Missing values in SIP yoy_growth_pct: %d",
                missing_sip
            )

    logger.info("DATA QUALITY SUMMARY COMPLETED.")


# --------------------------------------------------
# 6. MAIN FUNCTION
# --------------------------------------------------

def main():
    """Run live NAV fetching and data quality checks."""

    logger.info("=" * 50)
    logger.info("MUTUAL FUND LIVE NAV PROCESS STARTED")
    logger.info("=" * 50)

    try:
        fetch_live_nav()
        data_quality_summary()

        logger.info("PROCESS COMPLETED.")

    except Exception:
        logger.exception("Live NAV process failed.")
        raise


if __name__ == "__main__":
    main()
