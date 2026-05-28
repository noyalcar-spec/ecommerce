"""
Day 4: Export Power BI-ready datasets and build guide artifacts.

Exports sales_fact, daily actuals, forecasts, and dimension tables
into powerbi/data/ for import into Power BI Desktop.

Usage (from project root):
    python python/day4_powerbi_export.py
"""

from __future__ import annotations

import shutil
import sqlite3
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = DATA_DIR / "olist_analytics.db"
PBI_DIR = PROJECT_ROOT / "powerbi" / "data"


def export_sales_fact(conn: sqlite3.Connection) -> Path:
    df = pd.read_sql_query("SELECT * FROM sales_fact", conn)
    path = PBI_DIR / "sales_fact.csv"
    df.to_csv(path, index=False)
    return path


def export_daily_actual() -> Path:
    df = pd.read_csv(DATA_DIR / "daily_sales_filled.csv", parse_dates=["sale_date"])
    out = df.rename(columns={"sale_date": "date", "daily_revenue": "revenue"})
    out["series"] = "Actual"
    path = PBI_DIR / "daily_actual.csv"
    out[["date", "revenue", "order_count", "series"]].to_csv(path, index=False)
    return path


def export_forecast_combined() -> Path:
    """Single table for Trends page: actual history + test preds + future forecast."""
    actual = pd.read_csv(DATA_DIR / "daily_sales_filled.csv", parse_dates=["sale_date"])
    actual = actual.rename(columns={"sale_date": "date", "daily_revenue": "revenue"})
    actual["record_type"] = "Actual"
    actual["model"] = "Actual"
    actual["lower_bound"] = pd.NA
    actual["upper_bound"] = pd.NA

    test = pd.read_csv(DATA_DIR / "forecast_test_comparison.csv", parse_dates=["ds"])
    test = test.rename(columns={"ds": "date", "actual": "revenue"})

    def _test_frame(col: str, model_name: str) -> pd.DataFrame:
        frame = test[["date"]].copy()
        frame["revenue"] = test[col]
        frame["record_type"] = "Test Forecast"
        frame["model"] = model_name
        frame["lower_bound"] = pd.NA
        frame["upper_bound"] = pd.NA
        return frame

    future_arima = pd.read_csv(DATA_DIR / "forecast_future.csv", parse_dates=["ds"])
    future_arima = future_arima.rename(
        columns={"ds": "date", "predicted_revenue": "revenue"}
    )
    future_arima["record_type"] = "Future Forecast"
    future_arima["model"] = "ARIMA"
    future_arima["lower_bound"] = pd.NA
    future_arima["upper_bound"] = pd.NA

    future_prophet = pd.read_csv(DATA_DIR / "forecast_prophet_future.csv", parse_dates=["ds"])
    future_prophet = future_prophet.rename(columns={"ds": "date", "predicted_revenue": "revenue"})
    future_prophet["record_type"] = "Future Forecast"
    future_prophet["model"] = "Prophet"
    if "lower_bound" not in future_prophet.columns:
        future_prophet["lower_bound"] = pd.NA
        future_prophet["upper_bound"] = pd.NA

    frames = [
        actual[["date", "revenue", "record_type", "model", "lower_bound", "upper_bound"]],
        _test_frame("arima", "ARIMA"),
        _test_frame("baseline", "Baseline"),
        _test_frame("prophet", "Prophet"),
        future_arima[["date", "revenue", "record_type", "model", "lower_bound", "upper_bound"]],
        future_prophet[["date", "revenue", "record_type", "model", "lower_bound", "upper_bound"]],
    ]
    combined = pd.concat(frames, ignore_index=True)
    combined = combined.sort_values(["date", "model"]).reset_index(drop=True)
    combined.insert(0, "forecast_row_id", range(1, len(combined) + 1))
    path = PBI_DIR / "forecast_combined.csv"
    combined.to_csv(path, index=False)
    return path


def export_date_calendar() -> Path:
    """Unique date dimension for Power BI (fixes Many-to-Many warnings)."""
    daily = pd.read_csv(DATA_DIR / "daily_sales_filled.csv", parse_dates=["sale_date"])
    future = pd.read_csv(DATA_DIR / "forecast_prophet_future.csv", parse_dates=["ds"])

    min_date = min(daily["sale_date"].min(), future["ds"].min())
    max_date = max(daily["sale_date"].max(), future["ds"].max())
    dates = pd.date_range(min_date, max_date, freq="D")

    cal = pd.DataFrame({"date": dates})
    cal["year"] = cal["date"].dt.year
    cal["month"] = cal["date"].dt.month
    cal["year_month"] = cal["date"].dt.strftime("%Y-%m")
    cal["month_name"] = cal["date"].dt.strftime("%B")
    cal["day_of_week"] = cal["date"].dt.day_name()
    cal["is_weekend"] = cal["date"].dt.dayofweek >= 5

    path = PBI_DIR / "date_calendar.csv"
    cal.to_csv(path, index=False)
    return path


def export_monthly_summary(conn: sqlite3.Connection) -> Path:
    query = """
    SELECT
        strftime('%Y-%m', order_date) AS year_month,
        DATE(order_date, 'start of month') AS month_start,
        COUNT(DISTINCT order_id) AS order_count,
        SUM(price) AS revenue,
        SUM(price) * 1.0 / COUNT(DISTINCT order_id) AS avg_order_value
    FROM sales_fact
    GROUP BY strftime('%Y-%m', order_date)
    ORDER BY year_month
    """
    df = pd.read_sql_query(query, conn)
    df["month_start"] = pd.to_datetime(df["month_start"])
    df["mom_growth_pct"] = df["revenue"].pct_change() * 100
    path = PBI_DIR / "monthly_summary.csv"
    df.to_csv(path, index=False)
    return path


def export_category_summary(conn: sqlite3.Connection) -> Path:
    query = """
    SELECT
        product_category,
        COUNT(DISTINCT order_id) AS orders,
        COUNT(*) AS line_items,
        SUM(price) AS revenue,
        AVG(price) AS avg_line_price
    FROM sales_fact
    GROUP BY product_category
    ORDER BY revenue DESC
    """
    df = pd.read_sql_query(query, conn)
    path = PBI_DIR / "category_summary.csv"
    df.to_csv(path, index=False)
    return path


def export_state_summary(conn: sqlite3.Connection) -> Path:
    query = """
    SELECT
        customer_state,
        customer_city,
        COUNT(DISTINCT order_id) AS orders,
        SUM(price) AS revenue
    FROM sales_fact
    GROUP BY customer_state, customer_city
    ORDER BY revenue DESC
    """
    df = pd.read_sql_query(query, conn)
    path = PBI_DIR / "state_city_summary.csv"
    df.to_csv(path, index=False)
    return path


def copy_static_files() -> list[str]:
    copies = {
        DATA_DIR / "metrics_comparison.csv": PBI_DIR / "model_metrics.csv",
        DATA_DIR / "forecast_test_comparison.csv": PBI_DIR / "forecast_test_comparison.csv",
        DATA_DIR / "forecast_future.csv": PBI_DIR / "forecast_future_arima.csv",
        DATA_DIR / "forecast_prophet_future.csv": PBI_DIR / "forecast_future_prophet.csv",
    }
    copied = []
    for src, dst in copies.items():
        if src.exists():
            shutil.copy2(src, dst)
            copied.append(dst.name)
    return copied


def main() -> int:
    print("=" * 60)
    print("Day 4: Power BI data export")
    print("=" * 60)

    if not DB_PATH.exists():
        print(f"ERROR: Database not found at {DB_PATH}")
        print("Run: python python/setup_database.py")
        return 1

    PBI_DIR.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:
        print("\n[1/3] Exporting from SQLite...")
        sf = export_sales_fact(conn)
        print(f"  {sf.relative_to(PROJECT_ROOT)} ({pd.read_csv(sf).shape[0]:,} rows)")

        monthly = export_monthly_summary(conn)
        print(f"  {monthly.relative_to(PROJECT_ROOT)}")

        cat = export_category_summary(conn)
        print(f"  {cat.relative_to(PROJECT_ROOT)}")

        state = export_state_summary(conn)
        print(f"  {state.relative_to(PROJECT_ROOT)} ({pd.read_csv(state).shape[0]:,} rows)")

    print("\n[2/3] Building forecast + daily tables...")
    daily = export_daily_actual()
    print(f"  {daily.relative_to(PROJECT_ROOT)}")

    combined = export_forecast_combined()
    print(f"  {combined.relative_to(PROJECT_ROOT)} ({pd.read_csv(combined).shape[0]:,} rows)")

    calendar = export_date_calendar()
    print(f"  {calendar.relative_to(PROJECT_ROOT)} ({pd.read_csv(calendar).shape[0]:,} unique dates)")

    print("\n[3/3] Copying forecast/metrics files...")
    copied = copy_static_files()
    for name in copied:
        print(f"  powerbi/data/{name}")

    print("\nDone! Open Power BI Desktop and import all CSVs from:")
    print(f"  {PBI_DIR}")
    print("\nFollow: docs/DAY4.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
