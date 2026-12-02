
"""
Mutual Fund Data Analysis - Chart Generation

Reads cleaned datasets from Data/Processed and generates
21 visualizations inside the charts directory.
"""

import logging
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


# --------------------------------------------------
# PATHS AND CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "Data" / "Processed"
CHART_DIR = BASE_DIR / "charts"

CHART_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)

logger = logging.getLogger(__name__)

plt.rcParams["figure.figsize"] = (10, 6)
plt.rcParams["axes.grid"] = True
plt.rcParams["grid.alpha"] = 0.3


# --------------------------------------------------
# DATA LOADING
# --------------------------------------------------

def load_dataset(filename):
    """Load a cleaned CSV dataset from the Processed folder."""
    file_path = DATA_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(f"Dataset not found: {file_path}")

    return pd.read_csv(file_path)


def save_chart(filename):
    """Save the current Matplotlib chart and close the figure."""
    output_path = CHART_DIR / filename
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()
    logger.info("Chart saved: %s", filename)


def run_chart(chart_name, chart_function):
    """Run one chart function and log any errors."""
    try:
        chart_function()
    except Exception:
        logger.exception("Failed to generate chart: %s", chart_name)
        plt.close("all")


def prepare_data():
    """Load all cleaned datasets and convert relevant data types."""
    datasets = {
        "aum": load_dataset("aum_by_fund_house_cleaned.csv"),
        "benchmark": load_dataset("benchmark_indices_cleaned.csv"),
        "category_inflows": load_dataset("category_inflows_cleaned.csv"),
        "funds": load_dataset("fund_master_cleaned.csv"),
        "folios": load_dataset("industry_folio_count_cleaned.csv"),
        "transactions": load_dataset("investor_transactions_cleaned.csv"),
        "sip": load_dataset("monthly_sip_inflows_cleaned.csv"),
        "nav": load_dataset("nav_history_cleaned.csv"),
        "holdings": load_dataset("portfolio_holdings_cleaned.csv"),
        "performance": load_dataset("scheme_performance_cleaned.csv"),
    }

    date_columns = {
        "aum": ["date"],
        "benchmark": ["date"],
        "category_inflows": ["month"],
        "folios": ["month"],
        "transactions": ["transaction_date"],
        "sip": ["month"],
        "nav": ["date"],
        "holdings": ["portfolio_date"],
    }

    for dataset_name, columns in date_columns.items():
        for column in columns:
            datasets[dataset_name][column] = pd.to_datetime(
                datasets[dataset_name][column],
                errors="coerce"
            )

    numeric_columns = {
        "transactions": ["amount_inr"],
        "aum": ["aum_crore"],
        "folios": [
            "total_folios_crore",
            "equity_folios_crore",
            "debt_folios_crore",
            "hybrid_folios_crore",
            "others_folios_crore",
        ],
        "sip": ["sip_inflow_crore"],
        "nav": ["nav"],
        "holdings": ["market_value_cr", "weight_pct"],
        "performance": [
            "return_1yr_pct",
            "return_3yr_pct",
            "return_5yr_pct",
            "sharpe_ratio",
        ],
    }

    for dataset_name, columns in numeric_columns.items():
        for column in columns:
            datasets[dataset_name][column] = pd.to_numeric(
                datasets[dataset_name][column],
                errors="coerce"
            )

    return datasets


# --------------------------------------------------
# INVESTOR ANALYSIS CHARTS
# --------------------------------------------------

def chart_age_group_distribution(data):
    """Generate investor age group distribution."""
    counts = data["transactions"]["age_group"].value_counts()

    counts.plot(kind="bar", title="Investor Age Group Distribution")
    plt.xlabel("Age Group")
    plt.ylabel("Number of Transactions")
    plt.xticks(rotation=30)
    save_chart("age_group_distribution.png")


def chart_age_group_boxplot(data):
    """Compare investment amounts across age groups."""
    df = data["transactions"].dropna(
        subset=["age_group", "amount_inr"]
    )

    df.boxplot(
        column="amount_inr",
        by="age_group",
        rot=30
    )

    plt.title("Investment Amount by Age Group")
    plt.suptitle("")
    plt.xlabel("Age Group")
    plt.ylabel("Investment Amount (INR)")
    save_chart("age_group_investment_boxplot.png")


def chart_gender_distribution(data):
    """Generate investor gender distribution pie chart."""
    counts = data["transactions"]["gender"].value_counts()

    counts.plot(
        kind="pie",
        autopct="%1.1f%%",
        startangle=90
    )

    plt.title("Investor Gender Distribution")
    plt.ylabel("")
    save_chart("gender_distribution.png")


def chart_investment_by_age(data):
    """Show total investment amount for each age group."""
    df = data["transactions"].dropna(
        subset=["age_group", "amount_inr"]
    )

    result = df.groupby("age_group")["amount_inr"].sum().sort_values(
        ascending=False
    )

    result.plot(kind="bar", title="Investment by Age Group")
    plt.xlabel("Age Group")
    plt.ylabel("Total Investment (INR)")
    plt.xticks(rotation=30)
    save_chart("investment_by_age_group.png")


def chart_investor_age(data):
    """Generate investor age group count chart."""
    counts = data["transactions"]["age_group"].value_counts()

    counts.plot(kind="bar", title="Investor Age Distribution")
    plt.xlabel("Age Group")
    plt.ylabel("Investor Transactions")
    plt.xticks(rotation=30)
    save_chart("investor_age_distribution.png")


def chart_investor_gender(data):
    """Generate investor gender count chart."""
    counts = data["transactions"]["gender"].value_counts()

    counts.plot(kind="bar", title="Investor Gender Distribution")
    plt.xlabel("Gender")
    plt.ylabel("Number of Transactions")
    save_chart("investor_gender_distribution.png")


def chart_state_wise_investment(data):
    """Show the top 10 states by investment amount."""
    df = data["transactions"].dropna(
        subset=["state", "amount_inr"]
    )

    result = (
        df.groupby("state")["amount_inr"]
        .sum()
        .nlargest(10)
        .sort_values()
    )

    result.plot(kind="barh", title="Top 10 States by Investment")
    plt.xlabel("Total Investment (INR)")
    plt.ylabel("State")
    save_chart("state_wise_investment.png")


def chart_t30_b30_investment(data):
    """Compare total investment across T30 and B30 cities."""
    df = data["transactions"].copy()

    df["city_tier"] = df["city_tier"].astype(str).str.upper().str.strip()
    df = df[df["city_tier"].isin(["T30", "B30"])]

    result = df.groupby("city_tier")["amount_inr"].sum()

    result.plot(kind="bar", title="T30 vs B30 Investment")
    plt.xlabel("City Category")
    plt.ylabel("Total Investment (INR)")
    save_chart("t30_b30_investment.png")


def chart_t30_b30_distribution(data):
    """Show the transaction distribution between T30 and B30."""
    df = data["transactions"].copy()

    df["city_tier"] = df["city_tier"].astype(str).str.upper().str.strip()
    df = df[df["city_tier"].isin(["T30", "B30"])]

    counts = df["city_tier"].value_counts()

    counts.plot(
        kind="pie",
        autopct="%1.1f%%",
        startangle=90
    )

    plt.title("T30 vs B30 Transaction Distribution")
    plt.ylabel("")
    save_chart("t30_vs_b30_distribution.png")


# --------------------------------------------------
# FUND AND MARKET ANALYSIS CHARTS
# --------------------------------------------------

def chart_fund_category(data):
    """Show the distribution of mutual funds by category."""
    counts = data["funds"]["category"].value_counts()

    counts.plot(
        kind="pie",
        autopct="%1.1f%%",
        startangle=90
    )

    plt.title("Fund Category Distribution")
    plt.ylabel("")
    save_chart("fund_category_distribution.png")


def chart_risk_category(data):
    """Show the distribution of mutual funds by risk category."""
    counts = data["funds"]["risk_category"].value_counts()

    counts.plot(kind="bar", title="Risk Category Distribution")
    plt.xlabel("Risk Category")
    plt.ylabel("Number of Schemes")
    plt.xticks(rotation=30)
    save_chart("risk_category_distribution.png")


def chart_aum_growth(data):
    """Show total AUM growth over time across fund houses."""
    df = data["aum"].dropna(subset=["date", "aum_crore"])

    result = df.groupby("date")["aum_crore"].sum().sort_index()

    result.plot(title="Total Mutual Fund AUM Growth")
    plt.xlabel("Date")
    plt.ylabel("AUM (Crore)")
    save_chart("aum_growth.png")


def chart_sbi_aum_growth(data):
    """Show SBI Mutual Fund AUM growth over time."""
    df = data["aum"].copy()

    df = df[
        df["fund_house"].astype(str).str.contains(
            "SBI", case=False, na=False
        )
    ]

    result = df.groupby("date")["aum_crore"].sum().sort_index()

    result.plot(title="SBI Mutual Fund AUM Growth")
    plt.xlabel("Date")
    plt.ylabel("AUM (Crore)")
    save_chart("sbi_aum_growth.png")


def chart_category_inflow_heatmap(data):
    """Generate a category-wise monthly net inflow heatmap."""
    df = data["category_inflows"].dropna(
        subset=["month", "category", "net_inflow_crore"]
    ).copy()

    df["month_label"] = df["month"].dt.strftime("%Y-%m")

    pivot = df.pivot_table(
        index="category",
        columns="month_label",
        values="net_inflow_crore",
        aggfunc="sum"
    )

    plt.figure(figsize=(14, 6))
    plt.imshow(pivot, aspect="auto", cmap="YlGnBu")
    plt.colorbar(label="Net Inflow (Crore)")
    plt.yticks(range(len(pivot.index)), pivot.index)
    plt.xticks(
        range(len(pivot.columns)),
        pivot.columns,
        rotation=90
    )
    plt.title("Category-wise Monthly Inflow Heatmap")
    plt.xlabel("Month")
    plt.ylabel("Category")
    save_chart("category_inflow_heatmap.png")


def chart_category_wise_folio_growth(data):
    """Compare equity, debt, hybrid and other folio trends."""
    df = data["folios"].sort_values("month")

    columns = [
        "equity_folios_crore",
        "debt_folios_crore",
        "hybrid_folios_crore",
        "others_folios_crore",
    ]

    df = df.dropna(subset=["month"])

    for column in columns:
        if column in df.columns:
            plt.plot(
                df["month"],
                df[column],
                label=column.replace("_folios_crore", "").title()
            )

    plt.title("Category-wise Folio Growth")
    plt.xlabel("Month")
    plt.ylabel("Folios (Crore)")
    plt.legend()
    save_chart("category_wise_folio_growth.png")


def chart_folio_count_growth(data):
    """Show percentage growth in total folio count."""
    df = data["folios"].sort_values("month").copy()

    df["growth_pct"] = (
        df["total_folios_crore"].pct_change() * 100
    )

    df = df.dropna(subset=["growth_pct"])

    plt.plot(df["month"], df["growth_pct"])
    plt.title("Monthly Folio Count Growth")
    plt.xlabel("Month")
    plt.ylabel("Growth (%)")
    save_chart("folio_count_growth.png")


def chart_folio_count_trend(data):
    """Show the total folio count trend over time."""
    df = data["folios"].sort_values("month")

    plt.plot(
        df["month"],
        df["total_folios_crore"],
        label="Total Folios"
    )

    plt.title("Total Folio Count Trend")
    plt.xlabel("Month")
    plt.ylabel("Folios (Crore)")
    plt.legend()
    save_chart("folio_count_trend.png")


def chart_sip_inflow(data):
    """Show monthly SIP inflow trend."""
    df = data["sip"].sort_values("month")

    plt.plot(
        df["month"],
        df["sip_inflow_crore"],
        marker="o"
    )

    plt.title("Monthly SIP Inflow Trend")
    plt.xlabel("Month")
    plt.ylabel("SIP Inflow (Crore)")
    save_chart("sip_inflow.png")


# --------------------------------------------------
# NAV AND PORTFOLIO CHARTS
# --------------------------------------------------

def chart_nav_trend(data):
    """Show normalized NAV trends for selected schemes."""
    df = data["nav"].dropna(
        subset=["amfi_code", "date", "nav"]
    ).copy()

    top_codes = df["amfi_code"].value_counts().head(5).index

    fund_names = data["funds"].drop_duplicates("amfi_code")
    name_map = fund_names.set_index("amfi_code")["scheme_name"].to_dict()

    for code in top_codes:
        scheme = df[df["amfi_code"] == code].sort_values("date")

        if scheme.empty or scheme["nav"].iloc[0] == 0:
            continue

        normalized_nav = (
            scheme["nav"] / scheme["nav"].iloc[0]
        ) * 100

        label = name_map.get(code, str(code))
        plt.plot(scheme["date"], normalized_nav, label=label)

    plt.title("Normalized NAV Trend (Base = 100)")
    plt.xlabel("Date")
    plt.ylabel("Normalized NAV")
    plt.legend(fontsize=8)
    save_chart("nav_trend.png")


def chart_nav_return_correlation(data):
    """Compare NAV-derived one-year returns with reported one-year returns."""
    nav = data["nav"].dropna(
        subset=["amfi_code", "date", "nav"]
    ).copy()

    nav_returns = []

    for code, group in nav.groupby("amfi_code"):
        group = group.sort_values("date")

        if len(group) < 2:
            continue

        latest = group.iloc[-1]
        target_date = latest["date"] - pd.Timedelta(days=365)

        previous = group[group["date"] <= target_date]

        if previous.empty or previous.iloc[-1]["nav"] == 0:
            continue

        calculated_return = (
            latest["nav"] / previous.iloc[-1]["nav"] - 1
        ) * 100

        nav_returns.append({
            "amfi_code": code,
            "nav_return_1yr": calculated_return
        })

    nav_return_df = pd.DataFrame(nav_returns)

    performance = data["performance"]

    merged = nav_return_df.merge(
        performance[["amfi_code", "return_1yr_pct"]],
        on="amfi_code",
        how="inner"
    ).dropna()

    if len(merged) < 2:
        raise ValueError("Not enough matching schemes for correlation chart.")

    plt.scatter(
        merged["nav_return_1yr"],
        merged["return_1yr_pct"],
        alpha=0.7
    )

    plt.title("NAV-derived vs Reported 1-Year Returns")
    plt.xlabel("NAV-derived 1-Year Return (%)")
    plt.ylabel("Reported 1-Year Return (%)")

    correlation = merged[
        ["nav_return_1yr", "return_1yr_pct"]
    ].corr().iloc[0, 1]

    plt.text(
        0.05,
        0.95,
        f"Correlation: {correlation:.3f}",
        transform=plt.gca().transAxes,
        verticalalignment="top"
    )

    save_chart("nav_return_correlation.png")


def chart_sector_portfolio(data):
    """Show portfolio market value allocation by sector."""
    df = data["holdings"].dropna(
        subset=["sector", "market_value_cr"]
    )

    result = (
        df.groupby("sector")["market_value_cr"]
        .sum()
        .nlargest(10)
        .sort_values()
    )

    result.plot(kind="barh", title="Top 10 Sector Portfolio Allocation")
    plt.xlabel("Market Value (Crore)")
    plt.ylabel("Sector")
    save_chart("sector_portfolio_allocation.png")


# --------------------------------------------------
# MAIN EXECUTION
# --------------------------------------------------

def main():
    """Load datasets and generate all project charts."""
    logger.info("Starting chart generation...")

    data = prepare_data()

    charts = [
        ("Age Group Distribution", chart_age_group_distribution),
        ("Age Group Investment Boxplot", chart_age_group_boxplot),
        ("AUM Growth", chart_aum_growth),
        ("Category Inflow Heatmap", chart_category_inflow_heatmap),
        ("Category-wise Folio Growth", chart_category_wise_folio_growth),
        ("Folio Count Growth", chart_folio_count_growth),
        ("Folio Count Trend", chart_folio_count_trend),
        ("Fund Category Distribution", chart_fund_category),
        ("Gender Distribution", chart_gender_distribution),
        ("Investment by Age Group", chart_investment_by_age),
        ("Investor Age Distribution", chart_investor_age),
        ("Investor Gender Distribution", chart_investor_gender),
        ("NAV Return Correlation", chart_nav_return_correlation),
        ("NAV Trend", chart_nav_trend),
        ("Risk Category Distribution", chart_risk_category),
        ("SBI AUM Growth", chart_sbi_aum_growth),
        ("Sector Portfolio Allocation", chart_sector_portfolio),
        ("SIP Inflow", chart_sip_inflow),
        ("State-wise Investment", chart_state_wise_investment),
        ("T30 B30 Investment", chart_t30_b30_investment),
        ("T30 vs B30 Distribution", chart_t30_b30_distribution),
    ]

    successful = 0

    for chart_name, chart_function in charts:
        run_chart(chart_name, lambda fn=chart_function: fn(data))
        output_files = list(CHART_DIR.glob("*.png"))

        if any(
            path.stat().st_mtime >= BASE_DIR.stat().st_mtime
            for path in output_files
        ):
            successful += 1

    logger.info("Chart generation process completed.")
    logger.info("Charts directory: %s", CHART_DIR)
    logger.info("PNG files currently available: %d", len(list(CHART_DIR.glob("*.png"))))


if __name__ == "__main__":
    main()
