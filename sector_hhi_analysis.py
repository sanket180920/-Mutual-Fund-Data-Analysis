
"""
Sector HHI Concentration Analysis
Calculates portfolio concentration for all equity mutual funds.
"""

import pandas as pd

# Load datasets
holdings = pd.read_csv(
    "Data/Processed/portfolio_holdings_cleaned.csv"
)

funds = pd.read_csv(
    "Data/Processed/fund_master_cleaned.csv"
)

# Select equity funds
equity_funds = funds[
    funds["category"].str.strip().str.lower() == "equity"
].copy()

# Convert portfolio weights to numeric
holdings["weight_pct"] = pd.to_numeric(
    holdings["weight_pct"], errors="coerce"
)

holdings = holdings.dropna(
    subset=["amfi_code", "sector", "weight_pct"]
)

# Keep only equity fund holdings
equity_holdings = holdings[
    holdings["amfi_code"].isin(equity_funds["amfi_code"])
].copy()

# Calculate sector weights per fund
sector_weights = (
    equity_holdings.groupby(
        ["amfi_code", "sector"]
    )["weight_pct"]
    .sum()
    .reset_index()
)

# Calculate HHI using sector percentage weights
sector_weights["weight_squared"] = (
    sector_weights["weight_pct"] ** 2
)

hhi_report = (
    sector_weights.groupby("amfi_code")
    .agg(
        HHI=("weight_squared", "sum"),
        total_sector_weight_pct=("weight_pct", "sum"),
        number_of_sectors=("sector", "nunique")
    )
    .reset_index()
)

# Merge fund names
hhi_report = hhi_report.merge(
    equity_funds[["amfi_code", "scheme_name", "fund_house"]],
    on="amfi_code",
    how="left"
)

# Classify concentration based on normalized HHI
hhi_report["normalized_HHI"] = (
    hhi_report["HHI"] / 10000
)

hhi_report["concentration_level"] = pd.cut(
    hhi_report["normalized_HHI"],
    bins=[-0.001, 0.15, 0.25, 1.0],
    labels=["Low", "Moderate", "High"]
)

# Sort highest concentration first
hhi_report = hhi_report.sort_values(
    "HHI", ascending=False
)

# Save report
hhi_report.to_csv(
    "sector_hhi_report.csv",
    index=False
)

print("Sector HHI Analysis Completed!")
print("Equity funds in master:", len(equity_funds))
print("Funds with holdings:", len(hhi_report))

print("\nTop 10 Most Concentrated Equity Funds:")
print(hhi_report.head(10).to_string(index=False))

print("\nConcentration Summary:")
print(
    hhi_report["concentration_level"]
    .value_counts()
    .to_string()
)

print("\nSaved: sector_hhi_report.csv")
