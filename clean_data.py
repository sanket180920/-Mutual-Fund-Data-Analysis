
"""
Bluestock Mutual Fund Data Analysis
-----------------------------------
This module cleans the raw mutual fund datasets and saves
the processed CSV files in the data/processed directory.
"""

import logging
from pathlib import Path

import pandas as pd


# --------------------------------------------------
# 1. PROJECT PATHS AND LOGGING
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# 2. COMMON HELPER FUNCTIONS
# --------------------------------------------------

def read_dataset(filename):
    """Read a CSV dataset from the raw data directory."""
    file_path = RAW_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(f"Dataset not found: {file_path}")

    dataframe = pd.read_csv(file_path)
    logger.info("Loaded %s | Shape: %s", filename, dataframe.shape)

    return dataframe


def save_dataset(dataframe, filename):
    """Save a cleaned DataFrame to the processed directory."""
    output_path = PROCESSED_DIR / filename
    dataframe.to_csv(output_path, index=False)

    logger.info(
        "Saved %s | Shape: %s",
        output_path.name,
        dataframe.shape
    )


def validate_columns(dataframe, required_columns, dataset_name):
    """Check whether all required columns exist in a dataset."""
    missing_columns = set(required_columns) - set(dataframe.columns)

    if missing_columns:
        raise ValueError(
            f"{dataset_name} is missing columns: "
            f"{sorted(missing_columns)}"
        )


def convert_numeric(dataframe, columns):
    """Convert specified columns into numeric data types."""
    for column in columns:
        if column in dataframe.columns:
            dataframe[column] = pd.to_numeric(
                dataframe[column],
                errors="coerce"
            )

    return dataframe


# --------------------------------------------------
# 3. CLEAN NAV HISTORY
# --------------------------------------------------

def clean_nav_history():
    """Clean NAV dates, values, duplicates and missing records."""
    df = read_dataset("nav_history.csv")

    validate_columns(
        df,
        ["amfi_code", "date", "nav"],
        "NAV History"
    )

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")

    df = df.dropna(subset=["date"])

    df = df.sort_values(
        by=["amfi_code", "date"]
    ).reset_index(drop=True)

    df = df.drop_duplicates(
        subset=["amfi_code", "date"],
        keep="last"
    )

    df["nav"] = df.groupby("amfi_code")["nav"].ffill()

    df = df.dropna(subset=["nav"])
    df = df[df["nav"] > 0]

    save_dataset(df, "nav_history_cleaned.csv")

    return df


# --------------------------------------------------
# 4. CLEAN INVESTOR TRANSACTIONS
# --------------------------------------------------

def clean_investor_transactions():
    """Clean investor transaction dates, amounts and categories."""
    transactions = read_dataset("investor_transactions.csv")

    transactions.columns = (
        transactions.columns
        .str.replace("*", "", regex=False)
        .str.replace("&#x61;", "a", regex=False)
        .str.strip()
    )

    transactions.columns = transactions.columns.str.replace(
        r"[^a-zA-Z0-9_]",
        "",
        regex=True
    )

    required = [
        "transaction_date",
        "amount_inr",
        "transaction_type",
        "kyc_status"
    ]

    validate_columns(transactions, required, "Investor Transactions")

    for column in transactions.select_dtypes(include="object").columns:
        transactions[column] = (
            transactions[column]
            .astype("string")
            .str.replace(r"^[*]+", "", regex=True)
            .str.strip()
        )

    transactions["transaction_date"] = pd.to_datetime(
        transactions["transaction_date"],
        errors="coerce"
    )

    transactions["amount_inr"] = pd.to_numeric(
        transactions["amount_inr"],
        errors="coerce"
    )

    transactions["transaction_type"] = (
        transactions["transaction_type"]
        .str.strip()
        .str.upper()
    )

    valid_types = ["SIP", "LUMPSUM", "REDEMPTION"]

    transactions = transactions[
        transactions["transaction_type"].isin(valid_types)
    ].copy()

    transactions["transaction_type"] = (
        transactions["transaction_type"].map({
            "SIP": "SIP",
            "LUMPSUM": "Lumpsum",
            "REDEMPTION": "Redemption"
        })
    )

    transactions["kyc_status"] = (
        transactions["kyc_status"]
        .str.strip()
        .str.title()
    )

    valid_kyc = ["Verified", "Pending", "Rejected"]

    transactions = transactions[
        transactions["kyc_status"].isin(valid_kyc)
    ]

    transactions = transactions.dropna(
        subset=["transaction_date", "amount_inr"]
    )

    transactions = transactions[
        transactions["amount_inr"] > 0
    ]

    transactions = transactions.drop_duplicates()

    save_dataset(
        transactions,
        "investor_transactions_cleaned.csv"
    )

    return transactions


# --------------------------------------------------
# 5. CLEAN SCHEME PERFORMANCE
# --------------------------------------------------

def clean_scheme_performance():
    """Clean scheme returns, risk metrics and expense ratios."""
    performance = read_dataset("scheme_performance.csv")

    numeric_columns = [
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
        "morningstar_rating"
    ]

    validate_columns(
        performance,
        ["amfi_code", "scheme_name", "expense_ratio_pct"],
        "Scheme Performance"
    )

    performance = convert_numeric(performance, numeric_columns)

    performance = performance.drop_duplicates(
        subset=["amfi_code"]
    )

    performance = performance.dropna(
        subset=["amfi_code", "scheme_name", "expense_ratio_pct"]
    )

    performance = performance[
        performance["expense_ratio_pct"].between(0, 5)
    ]

    performance = performance[
        performance["aum_crore"].isna() |
        (performance["aum_crore"] >= 0)
    ]

    save_dataset(
        performance,
        "scheme_performance_cleaned.csv"
    )

    return performance


# --------------------------------------------------
# 6. CLEAN FUND MASTER
# --------------------------------------------------

def clean_fund_master():
    """Clean scheme details, launch dates and expense ratios."""
    fund_master = read_dataset("fund_master.csv")

    validate_columns(
        fund_master,
        [
            "amfi_code",
            "scheme_name",
            "launch_date",
            "expense_ratio_pct",
            "exit_load_pct"
        ],
        "Fund Master"
    )

    fund_master["launch_date"] = pd.to_datetime(
        fund_master["launch_date"],
        errors="coerce"
    )

    fund_master = convert_numeric(
        fund_master,
        ["expense_ratio_pct", "exit_load_pct"]
    )

    fund_master = fund_master.drop_duplicates(
        subset=["amfi_code"],
        keep="last"
    )

    fund_master = fund_master.dropna(
        subset=["amfi_code", "scheme_name", "launch_date"]
    )

    fund_master = fund_master[
        fund_master["expense_ratio_pct"].between(0, 5)
    ]

    fund_master = fund_master[
        fund_master["exit_load_pct"].between(0, 5)
    ]

    save_dataset(fund_master, "fund_master_cleaned.csv")

    return fund_master


# --------------------------------------------------
# 7. CLEAN PORTFOLIO HOLDINGS
# --------------------------------------------------

def clean_portfolio_holdings():
    """Clean portfolio dates, stock details and holding values."""
    holdings = read_dataset("portfolio_holdings.csv")

    validate_columns(
        holdings,
        [
            "amfi_code",
            "stock_symbol",
            "portfolio_date",
            "weight_pct",
            "market_value_cr",
            "current_price_inr"
        ],
        "Portfolio Holdings"
    )

    holdings["portfolio_date"] = pd.to_datetime(
        holdings["portfolio_date"],
        errors="coerce"
    )

    holdings = convert_numeric(
        holdings,
        ["weight_pct", "market_value_cr", "current_price_inr"]
    )

    holdings = holdings.drop_duplicates(
        subset=["amfi_code", "stock_symbol", "portfolio_date"]
    )

    holdings = holdings.dropna(
        subset=["amfi_code", "stock_symbol", "portfolio_date"]
    )

    holdings = holdings[
        (holdings["weight_pct"] >= 0) &
        (holdings["market_value_cr"] >= 0) &
        (holdings["current_price_inr"] > 0)
    ]

    save_dataset(holdings, "portfolio_holdings_cleaned.csv")

    return holdings


# --------------------------------------------------
# 8. CLEAN BENCHMARK INDICES
# --------------------------------------------------

def clean_benchmark_indices():
    """Clean benchmark index dates and closing values."""
    benchmark = read_dataset("benchmark_indices.csv")

    validate_columns(
        benchmark,
        ["date", "index_name", "close_value"],
        "Benchmark Indices"
    )

    benchmark["date"] = pd.to_datetime(
        benchmark["date"],
        errors="coerce"
    )

    benchmark["close_value"] = pd.to_numeric(
        benchmark["close_value"],
        errors="coerce"
    )

    benchmark = benchmark.drop_duplicates(
        subset=["date", "index_name"]
    )

    benchmark = benchmark.dropna(
        subset=["date", "index_name", "close_value"]
    )

    benchmark = benchmark[
        benchmark["close_value"] > 0
    ]

    benchmark = benchmark.sort_values(
        by=["index_name", "date"]
    ).reset_index(drop=True)

    save_dataset(benchmark, "benchmark_indices_cleaned.csv")

    return benchmark


# --------------------------------------------------
# 9. CLEAN AUM BY FUND HOUSE
# --------------------------------------------------

def clean_aum_by_fund_house():
    """Clean fund house assets under management data."""
    aum = read_dataset("aum_by_fund_house.csv")

    numeric_columns = [
        "aum_lakh_crore",
        "aum_crore",
        "num_schemes"
    ]

    validate_columns(
        aum,
        ["date", "fund_house"] + numeric_columns,
        "AUM by Fund House"
    )

    aum["date"] = pd.to_datetime(
        aum["date"],
        errors="coerce"
    )

    aum = convert_numeric(aum, numeric_columns)

    aum = aum.drop_duplicates(
        subset=["date", "fund_house"]
    )

    aum = aum.dropna(
        subset=["date", "fund_house", "aum_crore", "num_schemes"]
    )

    aum = aum[
        (aum["aum_lakh_crore"] >= 0) &
        (aum["aum_crore"] >= 0) &
        (aum["num_schemes"] >= 0)
    ]

    aum = aum.sort_values(
        by=["fund_house", "date"]
    ).reset_index(drop=True)

    save_dataset(aum, "aum_by_fund_house_cleaned.csv")

    return aum


# --------------------------------------------------
# 10. CLEAN MONTHLY SIP INFLOWS
# --------------------------------------------------

def clean_monthly_sip_inflows():
    """Clean monthly SIP inflow and account statistics."""
    sip = read_dataset("monthly_sip_inflows.csv")

    numeric_columns = [
        "sip_inflow_crore",
        "active_sip_accounts_crore",
        "new_sip_accounts_lakh",
        "sip_aum_lakh_crore",
        "yoy_growth_pct"
    ]

    validate_columns(
        sip,
        ["month"] + numeric_columns,
        "Monthly SIP Inflows"
    )

    sip["month"] = pd.to_datetime(
        sip["month"],
        format="%Y-%m",
        errors="coerce"
    )

    sip = convert_numeric(sip, numeric_columns)

    sip = sip.drop_duplicates(subset=["month"])

    sip = sip.dropna(
        subset=["month", "sip_inflow_crore"]
    )

    sip = sip[
        (sip["sip_inflow_crore"] >= 0) &
        (sip["active_sip_accounts_crore"] >= 0) &
        (sip["new_sip_accounts_lakh"] >= 0) &
        (sip["sip_aum_lakh_crore"] >= 0)
    ]

    sip = sip.sort_values(
        "month"
    ).reset_index(drop=True)

    save_dataset(sip, "monthly_sip_inflows_cleaned.csv")

    return sip


# --------------------------------------------------
# 11. CLEAN CATEGORY INFLOWS
# --------------------------------------------------

def clean_category_inflows():
    """Clean category-wise monthly mutual fund inflows."""
    category = read_dataset("category_inflows.csv")

    validate_columns(
        category,
        ["month", "category", "net_inflow_crore"],
        "Category Inflows"
    )

    category["month"] = pd.to_datetime(
        category["month"],
        format="%Y-%m",
        errors="coerce"
    )

    category["net_inflow_crore"] = pd.to_numeric(
        category["net_inflow_crore"],
        errors="coerce"
    )

    category = category.drop_duplicates(
        subset=["month", "category"]
    )

    category = category.dropna(
        subset=["month", "category", "net_inflow_crore"]
    )

    category = category.sort_values(
        by=["month", "category"]
    ).reset_index(drop=True)

    save_dataset(category, "category_inflows_cleaned.csv")

    return category


# --------------------------------------------------
# 12. CLEAN INDUSTRY FOLIO COUNT
# --------------------------------------------------

def clean_industry_folio_count():
    """Clean monthly mutual fund industry folio statistics."""
    industry = read_dataset("industry_folio_count.csv")

    numeric_columns = [
        "total_folios_crore",
        "equity_folios_crore",
        "debt_folios_crore",
        "hybrid_folios_crore",
        "others_folios_crore"
    ]

    validate_columns(
        industry,
        ["month"] + numeric_columns,
        "Industry Folio Count"
    )

    industry["month"] = pd.to_datetime(
        industry["month"],
        format="%Y-%m",
        errors="coerce"
    )

    industry = convert_numeric(industry, numeric_columns)

    industry = industry.drop_duplicates(
        subset=["month"]
    )

    industry = industry.dropna()

    industry = industry[
        (industry[numeric_columns] >= 0).all(axis=1)
    ]

    industry = industry.sort_values(
        "month"
    ).reset_index(drop=True)

    save_dataset(industry, "industry_folio_count_cleaned.csv")

    return industry


# --------------------------------------------------
# 13. MASTER CLEANING EXECUTION
# --------------------------------------------------

def main():
    """Execute all dataset cleaning functions in sequence."""
    logger.info("Starting Mutual Fund Data Cleaning Pipeline")

    cleaning_tasks = [
        clean_nav_history,
        clean_investor_transactions,
        clean_scheme_performance,
        clean_fund_master,
        clean_portfolio_holdings,
        clean_benchmark_indices,
        clean_aum_by_fund_house,
        clean_monthly_sip_inflows,
        clean_category_inflows,
        clean_industry_folio_count
    ]

    for task in cleaning_tasks:
        logger.info("Running: %s", task.__name__)
        task()

    logger.info("All 10 datasets cleaned successfully.")


if __name__ == "__main__":
    main()
