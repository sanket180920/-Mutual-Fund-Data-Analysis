
"""
Rolling 90-Day Sharpe Ratio Analysis
Analyzes the top 5 funds by Sharpe ratio.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Load datasets
nav = pd.read_csv("Data/Processed/nav_history_cleaned.csv")
performance = pd.read_csv(
    "Data/Processed/scheme_performance_cleaned.csv"
)

# Select top 5 funds based on available Sharpe ratios
performance["sharpe_ratio"] = pd.to_numeric(
    performance["sharpe_ratio"], errors="coerce"
)

top_funds = (
    performance.dropna(subset=["sharpe_ratio"])
    .sort_values("sharpe_ratio", ascending=False)
    .drop_duplicates("amfi_code")
    .head(5)
)

nav["date"] = pd.to_datetime(nav["date"])
nav["nav"] = pd.to_numeric(nav["nav"], errors="coerce")

plt.figure(figsize=(14, 7))

for _, fund in top_funds.iterrows():

    code = fund["amfi_code"]
    name = fund["scheme_name"]

    data = nav[nav["amfi_code"] == code].copy()
    data = data.sort_values("date")

    data["daily_return"] = data["nav"].pct_change()

    # Rolling 90-day Sharpe ratio
    rolling_mean = data["daily_return"].rolling(90).mean()
    rolling_std = data["daily_return"].rolling(90).std()

    data["rolling_sharpe"] = (
        rolling_mean / rolling_std.replace(0, np.nan)
    ) * np.sqrt(252)

    plt.plot(
        data["date"],
        data["rolling_sharpe"],
        label=name
    )

plt.title("Rolling 90-Day Sharpe Ratio – Top 5 Mutual Funds")
plt.xlabel("Date")
plt.ylabel("Annualized Rolling Sharpe Ratio")
plt.legend(fontsize=8)
plt.grid(True, alpha=0.3)
plt.tight_layout()

plt.savefig("rolling_sharpe_chart.png", dpi=300)
plt.show()

print("Rolling Sharpe analysis completed!")
print("\nSelected Top 5 Funds:")
print(top_funds[["scheme_name", "sharpe_ratio"]].to_string(index=False))
print("\nChart saved: rolling_sharpe_chart.png")
