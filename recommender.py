
"""
Simple Mutual Fund Recommender
Recommends top 3 funds based on risk appetite and Sharpe ratio.
"""

import pandas as pd

# Load performance dataset
df = pd.read_csv(
    "Data/Processed/scheme_performance_cleaned.csv"
)

df["sharpe_ratio"] = pd.to_numeric(
    df["sharpe_ratio"], errors="coerce"
)

# Map user risk appetite to dataset risk grades
risk_mapping = {
    "Low": ["Low"],
    "Moderate": ["Moderate"],
    "High": ["High", "Very High", "Moderately High"]
}

print("\n===== MUTUAL FUND RECOMMENDER =====")
print("Available Risk Appetite: Low / Moderate / High")

risk = input("\nEnter your risk appetite: ").strip().title()

if risk not in risk_mapping:
    print("Invalid risk appetite. Please enter Low, Moderate, or High.")

else:
    matching_grades = risk_mapping[risk]

    recommendations = df[
        df["risk_grade"].isin(matching_grades)
    ].dropna(subset=["sharpe_ratio"])

    recommendations = recommendations.sort_values(
        "sharpe_ratio", ascending=False
    ).head(3)

    print(f"\nTop 3 Recommendations for {risk} Risk Appetite")
    print("=" * 90)

    if recommendations.empty:
        print("No matching funds found.")

    else:
        display_columns = [
            "scheme_name",
            "fund_house",
            "risk_grade",
            "sharpe_ratio",
            "return_3yr_pct",
            "max_drawdown_pct"
        ]

        print(
            recommendations[display_columns]
            .to_string(index=False)
        )

    print("\nRecommendation analysis completed.")
