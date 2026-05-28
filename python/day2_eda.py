"""
Day 2: Exploratory data analysis and forecast dataset preparation.

Loads daily_sales.csv, fills missing calendar days, creates EDA charts,
splits train/test (time-based), and exports files for Day 3 forecasting.

Usage (from project root):
    python python/day2_eda.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
EXPORTS_DIR = DATA_DIR / "exports"
FIGURES_DIR = PROJECT_ROOT / "docs" / "figures"

TRAIN_CUTOFF = "2018-07-01"  # train before this date; test from this date onward


def load_daily_sales() -> pd.DataFrame:
    path = DATA_DIR / "daily_sales.csv"
    df = pd.read_csv(path, parse_dates=["sale_date"])
    df = df.sort_values("sale_date").reset_index(drop=True)
    return df


def fill_missing_days(df: pd.DataFrame) -> pd.DataFrame:
    full_range = pd.date_range(df["sale_date"].min(), df["sale_date"].max(), freq="D")
    filled = (
        df.set_index("sale_date")
        .reindex(full_range)
        .rename_axis("sale_date")
        .reset_index()
    )
    filled["order_count"] = filled["order_count"].fillna(0).astype(int)
    filled["daily_revenue"] = filled["daily_revenue"].fillna(0.0)
    filled["daily_freight"] = filled["daily_freight"].fillna(0.0)
    return filled


def add_time_features(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["year_month"] = out["sale_date"].dt.to_period("M").astype(str)
    out["day_of_week"] = out["sale_date"].dt.day_name()
    out["is_weekend"] = out["sale_date"].dt.dayofweek >= 5
    return out


def print_summary(raw: pd.DataFrame, filled: pd.DataFrame) -> None:
    print("\n--- Data summary ---")
    print(f"  Raw days (with sales activity): {len(raw):,}")
    print(f"  Full calendar days (filled):    {len(filled):,}")
    print(f"  Missing days filled with 0:     {len(filled) - len(raw):,}")
    print(f"  Date range: {filled['sale_date'].min().date()} to {filled['sale_date'].max().date()}")
    print(f"  Total revenue: R$ {filled['daily_revenue'].sum():,.2f}")
    print(f"  Avg daily revenue: R$ {filled['daily_revenue'].mean():,.2f}")
    print(f"  Max daily revenue: R$ {filled['daily_revenue'].max():,.2f}")


def plot_daily_trend(df: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(12, 4))
    ax.plot(df["sale_date"], df["daily_revenue"], linewidth=0.8, color="#2563eb")
    ax.set_title("Daily Revenue Over Time")
    ax.set_xlabel("Date")
    ax.set_ylabel("Revenue (R$)")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def plot_monthly_revenue(df: pd.DataFrame, path: Path) -> None:
    monthly = (
        df.groupby("year_month", as_index=False)["daily_revenue"]
        .sum()
        .sort_values("year_month")
    )
    fig, ax = plt.subplots(figsize=(10, 4))
    sns.barplot(data=monthly, x="year_month", y="daily_revenue", color="#059669", ax=ax)
    ax.set_title("Monthly Revenue")
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue (R$)")
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def plot_weekday_vs_weekend(df: pd.DataFrame, path: Path) -> None:
    summary = (
        df.groupby("is_weekend")["daily_revenue"]
        .agg(["sum", "mean", "count"])
        .reset_index()
    )
    summary["label"] = summary["is_weekend"].map({False: "Weekday", True: "Weekend"})

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    sns.barplot(data=summary, x="label", y="sum", hue="label", palette="Set2", ax=axes[0], legend=False)
    axes[0].set_title("Total Revenue: Weekday vs Weekend")
    axes[0].set_ylabel("Total Revenue (R$)")

    sns.barplot(data=summary, x="label", y="mean", hue="label", palette="Set2", ax=axes[1], legend=False)
    axes[1].set_title("Average Daily Revenue")
    axes[1].set_ylabel("Avg Revenue (R$)")

    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def plot_top_categories(path: Path, top_n: int = 10) -> None:
    df = pd.read_csv(EXPORTS_DIR / "revenue_by_category.csv")
    top = df.nlargest(top_n, "revenue")
    fig, ax = plt.subplots(figsize=(10, 5))
    sns.barplot(data=top, y="product_category", x="revenue", hue="product_category", palette="viridis", ax=ax, legend=False)
    ax.set_title(f"Top {top_n} Categories by Revenue")
    ax.set_xlabel("Revenue (R$)")
    ax.set_ylabel("")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def plot_top_states(path: Path, top_n: int = 10) -> None:
    df = pd.read_csv(EXPORTS_DIR / "revenue_by_state.csv")
    top = df.nlargest(top_n, "revenue")
    fig, ax = plt.subplots(figsize=(10, 5))
    sns.barplot(data=top, y="customer_state", x="revenue", hue="customer_state", palette="mako", ax=ax, legend=False)
    ax.set_title(f"Top {top_n} States by Revenue")
    ax.set_xlabel("Revenue (R$)")
    ax.set_ylabel("State")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def split_train_test(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    cutoff = pd.Timestamp(TRAIN_CUTOFF)
    train = df[df["sale_date"] < cutoff].copy()
    test = df[df["sale_date"] >= cutoff].copy()
    return train, test


def export_forecast_files(filled: pd.DataFrame, train: pd.DataFrame, test: pd.DataFrame) -> None:
    forecast_input = filled[["sale_date", "daily_revenue"]].rename(
        columns={"sale_date": "ds", "daily_revenue": "y"}
    )
    forecast_input.to_csv(DATA_DIR / "forecast_input.csv", index=False)

    train_out = train[["sale_date", "daily_revenue", "order_count"]].rename(
        columns={"sale_date": "ds", "daily_revenue": "y", "order_count": "orders"}
    )
    test_out = test[["sale_date", "daily_revenue", "order_count"]].rename(
        columns={"sale_date": "ds", "daily_revenue": "y", "order_count": "orders"}
    )
    train_out.to_csv(DATA_DIR / "train.csv", index=False)
    test_out.to_csv(DATA_DIR / "test.csv", index=False)

    filled.to_csv(DATA_DIR / "daily_sales_filled.csv", index=False)


def write_insights(raw: pd.DataFrame, filled: pd.DataFrame, train: pd.DataFrame, test: pd.DataFrame) -> str:
    categories = pd.read_csv(EXPORTS_DIR / "revenue_by_category.csv")
    states = pd.read_csv(EXPORTS_DIR / "revenue_by_state.csv")
    top_cat = categories.iloc[0]
    top_state = states.iloc[0]

    weekday_avg = filled.loc[~filled["is_weekend"], "daily_revenue"].mean()
    weekend_avg = filled.loc[filled["is_weekend"], "daily_revenue"].mean()
    weekend_note = "higher" if weekend_avg > weekday_avg else "lower"

    lines = [
        "## Key insights (auto-generated)",
        "",
        f"- Date range: {filled['sale_date'].min().date()} to {filled['sale_date'].max().date()}",
        f"- {len(filled) - len(raw):,} days had no orders and were filled with R$ 0 revenue",
        f"- Top category: **{top_cat['product_category']}** (R$ {top_cat['revenue']:,.2f})",
        f"- Top state: **{top_state['customer_state']}** (R$ {top_state['revenue']:,.2f})",
        f"- Weekend average daily revenue is {weekend_note} than weekday "
        f"(R$ {weekend_avg:,.2f} vs R$ {weekday_avg:,.2f})",
        f"- Train set: {len(train):,} days (before {TRAIN_CUTOFF})",
        f"- Test set:  {len(test):,} days (from {TRAIN_CUTOFF} onward)",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    print("=" * 60)
    print("Day 2: EDA and forecast preparation")
    print("=" * 60)

    sns.set_theme(style="whitegrid")
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    print("\n[1/5] Loading daily_sales.csv...")
    raw = load_daily_sales()

    print("[2/5] Filling missing calendar days...")
    filled = fill_missing_days(raw)
    filled = add_time_features(filled)
    print_summary(raw, filled)

    print("\n[3/5] Creating EDA charts...")
    plot_daily_trend(filled, FIGURES_DIR / "daily_trend.png")
    plot_monthly_revenue(filled, FIGURES_DIR / "monthly_revenue.png")
    plot_weekday_vs_weekend(filled, FIGURES_DIR / "weekday_vs_weekend.png")
    plot_top_categories(FIGURES_DIR / "top_categories.png")
    plot_top_states(FIGURES_DIR / "top_states.png")
    print(f"  Saved 5 charts to {FIGURES_DIR.relative_to(PROJECT_ROOT)}/")

    print("\n[4/5] Train/test split (time-based)...")
    train, test = split_train_test(filled)
    print(f"  Train: {len(train):,} days | Test: {len(test):,} days")

    print("\n[5/5] Exporting forecast files...")
    export_forecast_files(filled, train, test)
    outputs = [
        "data/daily_sales_filled.csv",
        "data/forecast_input.csv",
        "data/train.csv",
        "data/test.csv",
    ]
    for name in outputs:
        print(f"  {name}")

    insights = write_insights(raw, filled, train, test)
    insights_path = PROJECT_ROOT / "docs" / "DAY2_insights.md"
    insights_path.write_text(insights, encoding="utf-8")
    print(f"  docs/DAY2_insights.md")

    print("\nDone! Next: Day 3 forecasting with data/train.csv and data/test.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
