
"""
Investor Cohort Analysis
Groups investors by their first transaction year.
"""

import pandas as pd

# Load datasets
transactions = pd.read_csv(
    "Data/Processed/investor_transactions_cleaned.csv"
)

funds = pd.read_csv(
    "Data/Processed/fund_master_cleaned.csv"
)

# Convert columns
transactions["transaction_date"] = pd.to_datetime(
    transactions["transaction_date"], errors="coerce"
)

transactions["amount_inr"] = pd.to_numeric(
    transactions["amount_inr"], errors="coerce"
)

# Remove invalid records
transactions = transactions.dropna(
    subset=["investor_id", "transaction_date", "amount_inr"]
)

# Find first transaction year for each investor
first_transactions = (
    transactions.groupby("investor_id")["transaction_date"]
    .min()
    .reset_index()
)

first_transactions["cohort_year"] = (
    first_transactions["transaction_date"].dt.year
)

# Attach cohort year to all transactions
transactions = transactions.merge(
    first_transactions[["investor_id", "cohort_year"]],
    on="investor_id",
    how="left"
)

# SIP transactions
sip = transactions[
    transactions["transaction_type"].str.contains(
        "SIP", case=False, na=False
    )
].copy()

# Calculate average SIP amount by cohort
avg_sip = (
    sip.groupby("cohort_year")["amount_inr"]
    .mean()
    .rename("avg_sip_amount_inr")
)

# Calculate total invested amount by cohort
total_invested = (
    transactions.groupby("cohort_year")["amount_inr"]
    .sum()
    .rename("total_invested_inr")
)

# Count investors in each cohort
investor_count = (
    first_transactions.groupby("cohort_year")["investor_id"]
    .nunique()
    .rename("total_investors")
)

# Find top preferred fund in each cohort
cohort_funds = transactions.merge(
    funds[["amfi_code", "scheme_name"]],
    on="amfi_code",
    how="left"
)

top_funds = (
    cohort_funds.groupby(
        ["cohort_year", "scheme_name"]
    )["investor_id"]
    .nunique()
    .reset_index(name="investor_count")
    .sort_values(
        ["cohort_year", "investor_count"],
        ascending=[True, False]
    )
    .drop_duplicates("cohort_year")
    .set_index("cohort_year")["scheme_name"]
    .rename("top_preferred_fund")
)

# Combine results
cohort_report = pd.concat(
    [investor_count, avg_sip, total_invested, top_funds],
    axis=1
).reset_index()

cohort_report["avg_sip_amount_inr"] = (
    cohort_report["avg_sip_amount_inr"].fillna(0)
)

cohort_report.to_csv(
    "investor_cohort_report.csv",
    index=False
)

print("Investor Cohort Analysis Completed!")
print(cohort_report.to_string(index=False))
print("\nSaved: investor_cohort_report.csv")
