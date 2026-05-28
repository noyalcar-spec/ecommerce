"""
Day 1 setup: import Olist CSVs into SQLite, create sales_fact, run queries,
export daily_sales.csv for Python forecasting (Day 2).

Usage (from project root):
    python python/setup_database.py
"""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
SQL_DIR = PROJECT_ROOT / "sql"
DB_PATH = DATA_DIR / "olist_analytics.db"

CSV_TABLES = {
    "olist_orders_dataset.csv": "orders",
    "olist_order_items_dataset.csv": "order_items",
    "olist_products_dataset.csv": "products",
    "olist_customers_dataset.csv": "customers",
    "olist_order_payments_dataset.csv": "payments",
    "product_category_name_translation.csv": "category_translation",
}


def import_csvs(conn: sqlite3.Connection) -> None:
    for filename, table_name in CSV_TABLES.items():
        csv_path = PROJECT_ROOT / filename
        if not csv_path.exists():
            raise FileNotFoundError(f"Missing CSV: {csv_path}")

        df = pd.read_csv(csv_path)
        df.to_sql(table_name, conn, if_exists="replace", index=False)
        print(f"  Imported {table_name}: {len(df):,} rows")


def create_sales_fact(conn: sqlite3.Connection) -> None:
    sql_path = SQL_DIR / "02_sales_fact.sql"
    script = sql_path.read_text(encoding="utf-8")
    conn.executescript(script)


def row_counts(conn: sqlite3.Connection) -> pd.DataFrame:
    tables = list(CSV_TABLES.values())
    parts = [
        f"SELECT '{name}' AS table_name, COUNT(*) AS row_count FROM {name}"
        for name in tables
    ]
    query = "\nUNION ALL\n".join(parts)
    return pd.read_sql_query(query, conn)


def export_daily_sales(conn: sqlite3.Connection) -> Path:
    query = """
    SELECT
        order_date AS sale_date,
        COUNT(DISTINCT order_id) AS order_count,
        SUM(price) AS daily_revenue,
        SUM(freight_value) AS daily_freight
    FROM sales_fact
    GROUP BY order_date
    ORDER BY order_date
    """
    df = pd.read_sql_query(query, conn)
    out_path = DATA_DIR / "daily_sales.csv"
    df.to_csv(out_path, index=False)
    return out_path


def export_query_snapshots(conn: sqlite3.Connection) -> None:
    exports_dir = DATA_DIR / "exports"
    exports_dir.mkdir(parents=True, exist_ok=True)

    snapshots = {
        "monthly_revenue.csv": """
            SELECT strftime('%Y-%m', order_date) AS year_month,
                   COUNT(DISTINCT order_id) AS order_count,
                   SUM(price) AS monthly_revenue
            FROM sales_fact
            GROUP BY 1 ORDER BY 1
        """,
        "revenue_by_category.csv": """
            SELECT product_category, SUM(price) AS revenue, COUNT(*) AS line_items
            FROM sales_fact GROUP BY 1 ORDER BY revenue DESC
        """,
        "revenue_by_state.csv": """
            SELECT customer_state, COUNT(DISTINCT order_id) AS orders, SUM(price) AS revenue
            FROM sales_fact GROUP BY 1 ORDER BY revenue DESC
        """,
    }

    for filename, query in snapshots.items():
        df = pd.read_sql_query(query, conn)
        path = exports_dir / filename
        df.to_csv(path, index=False)
        print(f"  Exported {path.relative_to(PROJECT_ROOT)}")


def main() -> int:
    print("=" * 60)
    print("Day 1: Olist SQL setup")
    print("=" * 60)

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if DB_PATH.exists():
        try:
            DB_PATH.unlink()
            print(f"Removed existing database: {DB_PATH.name}")
        except PermissionError:
            print("Warning: could not remove locked database; reusing existing file.")

    print("\n[1/4] Importing CSVs...")
    with sqlite3.connect(DB_PATH) as conn:
        import_csvs(conn)

        print("\n[2/4] Table row counts:")
        counts = row_counts(conn)
        print(counts.to_string(index=False))

        print("\n[3/4] Creating sales_fact view...")
        create_sales_fact(conn)
        fact_rows = conn.execute("SELECT COUNT(*) FROM sales_fact").fetchone()[0]
        print(f"  sales_fact rows: {fact_rows:,}")

        date_range = conn.execute(
            "SELECT MIN(order_date), MAX(order_date), SUM(price) FROM sales_fact"
        ).fetchone()
        print(f"  Date range: {date_range[0]} to {date_range[1]}")
        print(f"  Total revenue (delivered): R$ {date_range[2]:,.2f}")

        print("\n[4/4] Exporting analytics CSVs...")
        daily_path = export_daily_sales(conn)
        daily_rows = len(pd.read_csv(daily_path))
        print(f"  Exported {daily_path.relative_to(PROJECT_ROOT)} ({daily_rows:,} days)")
        export_query_snapshots(conn)

    print("\nDone! Next: Day 2 Python EDA using data/daily_sales.csv")
    print(f"Database: {DB_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
