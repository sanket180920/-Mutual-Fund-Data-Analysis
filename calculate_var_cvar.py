
"""
Historical VaR and CVaR Analysis
Calculates 95% VaR and CVaR for all mutual fund schemes.
"""

import pandas as pd
import numpy as np

# Load NAV dataset
nav = pd.read_csv("Data/Processed/nav_history_cleaned.csv")

# Calculate daily returns for each scheme
nav["date"] = pd.to_datetime(nav["date"])
nav = nav.sort_values(["amfi_code", "date"])

nav["daily_return"] = (
    nav.groupby("amfi_code")["nav"].pct_change()
)

# Calculate VaR and CVaR
results = []

for code, group in nav.groupby("amfi_code"):

    returns = group["daily_return"].dropna()

    if len(returns) < 2:
        continue

    var_95 = returns.quantile(0.05)
    cvar_95 = returns[returns <= var_95].mean()

    results.append({
        "amfi_code": code,
        "observations": len(returns),
        "VaR_95_pct": var_95 * 100,
        "CVaR_95_pct": cvar_95 * 100
    })

# Create report
report = pd.DataFrame(results)

# Add scheme names
funds = pd.read_csv("Data/Processed/fund_master_cleaned.csv")

report = report.merge(
    funds[["amfi_code", "scheme_name"]],
    on="amfi_code",
    how="left"
)

report = report[
    ["amfi_code", "scheme_name", "observations",
     "VaR_95_pct", "CVaR_95_pct"]
]

report.to_csv("var_cvar_report.csv", index=False)

print("VaR and CVaR analysis completed!")
print("Total schemes:", len(report))
print(report.head(10).to_string(index=False))
