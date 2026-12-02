
"""
SIP Continuity Analysis
Identifies investors with irregular SIP transaction gaps.
"""

import pandas as pd

# Load transaction dataset
df = pd.read_csv(
    "Data/Processed/investor_transactions_cleaned.csv"
)

# Convert date
df["transaction_date"] = pd.to_datetime(
    df["transaction_date"], errors="coerce"
)

# Filter SIP transactions only
sip = df[
    df["transaction_type"].str.upper() == "SIP"
].copy()

sip = sip.dropna(
    subset=["investor_id", "transaction_date"]
)

# Sort transactions
sip = sip.sort_values(
    ["investor_id", "transaction_date"]
)

# Calculate gap between consecutive SIP transactions
sip["gap_days"] = (
    sip.groupby("investor_id")["transaction_date"]
    .diff()
    .dt.days
)

# Analyze investors
results = []

for investor_id, group in sip.groupby("investor_id"):

    transaction_count = len(group)

    # Consider only investors with 6+ SIP transactions
    if transaction_count < 6:
        continue

    avg_gap = group["gap_days"].dropna().mean()
    max_gap = group["gap_days"].max()

    status = (
        "at-risk" if avg_gap > 35 else "regular"
    )

    results.append({
        "investor_id": investor_id,
        "sip_transactions": transaction_count,
        "avg_gap_days": round(avg_gap, 2),
        "max_gap_days": max_gap,
        "continuity_status": status
    })

# Create report
report = pd.DataFrame(results)

report.to_csv(
    "sip_continuity_report.csv",
    index=False
)

# Summary
print("SIP Continuity Analysis Completed!")
print("Eligible investors:", len(report))

if not report.empty:
    print("\nContinuity Summary:")
    print(report["continuity_status"].value_counts())

    print("\nSample Report:")
    print(report.head(10).to_string(index=False))

print("\nSaved: sip_continuity_report.csv")
