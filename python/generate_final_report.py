"""
Generate final project report as Word (.docx) and PDF.

Usage (from project root):
    python python/generate_final_report.py
"""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPORTS_DIR = PROJECT_ROOT / "docs" / "reports"
FIGURES_DIR = PROJECT_ROOT / "docs" / "figures"

DOCX_PATH = REPORTS_DIR / "E-Commerce_Sales_Forecasting_Report.docx"
PDF_PATH = REPORTS_DIR / "E-Commerce_Sales_Forecasting_Report.pdf"


def build_docx() -> Path:
    from docx import Document
    from docx.shared import Inches

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    doc = Document()

    def heading(text: str, level: int = 1) -> None:
        doc.add_heading(text, level=level)

    def para(text: str, bold: bool = False) -> None:
        p = doc.add_paragraph()
        run = p.add_run(text)
        run.bold = bold

    def bullets(items: list[str]) -> None:
        for item in items:
            doc.add_paragraph(item, style="List Bullet")

    def table(headers: list[str], rows: list[list[str]]) -> None:
        t = doc.add_table(rows=1, cols=len(headers))
        t.style = "Table Grid"
        for i, h in enumerate(headers):
            t.rows[0].cells[i].text = h
        for row in rows:
            cells = t.add_row().cells
            for i, val in enumerate(row):
                cells[i].text = str(val)

    def figure(path: Path, caption: str, width: float = 6.0) -> None:
        if path.exists():
            doc.add_picture(str(path), width=Inches(width))
            para(caption)
        else:
            para(f"[Figure not found: {path.name}]")

    # Title
    doc.add_heading("E-Commerce Sales Forecasting & Intelligent Reporting", 0)
    para("Brazilian Olist Marketplace Analytics Project")
    para(f"Report date: {date.today().strftime('%d %B %Y')}")
    para("End-to-end pipeline: SQL → Python → Forecasting → Power BI → Streamlit GenAI")
    doc.add_page_break()

    heading("1. Executive Summary")
    para(
        "This project builds a complete analytics and forecasting system using the public "
        "Olist Brazilian E-Commerce dataset (~100,000 orders, 2016–2018). Raw CSV files were "
        "transformed into a SQL analytical layer, explored in Python, forecast with classical "
        "and modern time-series models, prepared for Power BI dashboards, and exposed through "
        "a Streamlit application with intelligent weekly reporting and anomaly detection."
    )
    bullets([
        "Total delivered revenue analysed: R$ 13,221,498.11",
        "Analysis period: 15 September 2016 to 29 August 2018",
        "110,197 delivered order line items in sales_fact",
        "Best forecast model on test set: Baseline (MAPE 24.2%)",
        "Top category: health_beauty | Top state: SP (Sao Paulo)",
    ])

    heading("2. Project Objectives")
    bullets([
        "Process raw e-commerce data into a clean analytical model (SQL)",
        "Forecast future sales using time-series techniques (ARIMA, Prophet)",
        "Visualize trends and performance (Power BI + Python charts)",
        "Automatically generate business reports (Streamlit + GenAI engine)",
        "Detect anomalies and provide actionable recommendations",
    ])

    heading("3. System Architecture")
    para("Raw Dataset (Olist CSVs) → SQL (SQLite) → Python EDA → Forecasting → Power BI → Streamlit")
    heading("3.1 Data Sources", 2)
    table(
        ["Dataset", "Records", "Purpose"],
        [
            ["orders", "99,441", "Order dates, status, delivery"],
            ["order_items", "112,650", "Price, product, seller"],
            ["products", "32,951", "Category and attributes"],
            ["customers", "99,441", "Customer location"],
            ["payments", "103,886", "Payment type"],
            ["category_translation", "71", "English category names"],
        ],
    )

    doc.add_page_break()
    heading("4. Phase 1 — SQL Data Modelling")
    para(
        "Six core CSV files were imported into SQLite (olist_analytics.db). A unified "
        "sales_fact view joins orders, items, products, customers, payments, and categories. "
        "Only delivered orders are included."
    )
    heading("4.1 sales_fact Key Columns", 2)
    bullets([
        "order_id, order_date, customer_state, customer_city",
        "product_category, price, payment_type, delivery_time_days",
    ])
    heading("4.2 SQL Queries (12+)", 2)
    bullets([
        "Daily/monthly sales, revenue by category and state",
        "AOV, top products, repeat customers, payment mix",
        "MoM growth, weekend vs weekday analysis",
    ])

    heading("5. Phase 2 — Exploratory Data Analysis")
    bullets([
        "612 active sales days expanded to 714 calendar days (102 zero-fill days)",
        "Train: 654 days (before 1 Jul 2018) | Test: 60 days (Jul–Aug 2018)",
        "Weekday avg daily revenue R$ 20,023 vs weekend R$ 14,753",
    ])
    heading("5.1 Sales Trend Charts", 2)
    figure(FIGURES_DIR / "daily_trend.png", "Figure 1: Daily revenue over time (2016–2018)")
    figure(FIGURES_DIR / "monthly_revenue.png", "Figure 2: Monthly revenue aggregation")
    figure(FIGURES_DIR / "weekday_vs_weekend.png", "Figure 3: Weekday vs weekend revenue comparison")
    heading("5.2 Category & Regional Charts", 2)
    figure(FIGURES_DIR / "top_categories.png", "Figure 4: Top 10 product categories by revenue")
    figure(FIGURES_DIR / "top_states.png", "Figure 5: Top 10 Brazilian states by revenue")

    doc.add_page_break()
    heading("6. Phase 3 — Time-Series Forecasting")
    heading("6.1 Models", 2)
    table(
        ["Model", "Description"],
        [
            ["Baseline", "Previous day revenue as forecast"],
            ["ARIMA(1,1,1)", "Classical statistical time-series model"],
            ["Prophet", "Weekly + yearly seasonal model"],
        ],
    )
    heading("6.2 Test Performance (Jul–Aug 2018)", 2)
    table(
        ["Model", "MAE (R$)", "RMSE (R$)", "MAPE (%)"],
        [
            ["Baseline", "5,333", "6,474", "24.2"],
            ["ARIMA", "9,891", "12,033", "76.3"],
            ["Prophet", "8,708", "11,234", "88.6"],
        ],
    )
    para(
        "Baseline achieved lowest MAPE (24.2%), showing strong day-to-day persistence. "
        "ARIMA provides the primary 90-day future forecast; Prophet adds confidence intervals."
    )
    heading("6.3 Forecast Charts", 2)
    figure(FIGURES_DIR / "forecast_vs_actual.png", "Figure 6: Actual vs model forecasts (test period Jul–Aug 2018)")
    figure(FIGURES_DIR / "forecast_future_90d.png", "Figure 7: Historical revenue and 90-day future forecast")

    heading("7. Phase 4 — Power BI Dashboard")
    para("Exported 10 CSV files to powerbi/data/ for four dashboard pages:")
    table(
        ["Page", "Content"],
        [
            ["Executive Overview", "Revenue, orders, AOV, growth KPIs"],
            ["Sales Trends", "Actual vs forecast comparison"],
            ["Product Insights", "Category performance, drill-down"],
            ["Regional Analysis", "State and city sales"],
        ],
    )

    doc.add_page_break()
    heading("8. Phase 5 — Streamlit & GenAI Reporting")
    bullets([
        "Interactive web app: streamlit run streamlit/app.py",
        "Tabs: Sales Overview, Forecast, AI Weekly Report",
        "Z-score anomaly detection and business recommendations",
        "Optional OpenAI integration via OPENAI_API_KEY",
    ])

    heading("9. Business Recommendations")
    bullets([
        "Increase inventory for top categories (health_beauty, watches_gifts)",
        "Target marketing in SP, RJ, MG; improve logistics in low-volume states",
        "Align promotions with weekday demand peaks",
        "Monitor anomaly dates for promotional opportunities",
        "Re-run pipeline monthly when new order data arrives",
    ])

    heading("10. Conclusions")
    para(
        "The project delivered a full analytics pipeline from raw marketplace data to forecasts "
        "and intelligent reporting. SQL provides reusable analytics; Python enables rigorous "
        "model comparison; Power BI and Streamlit make insights accessible to stakeholders."
    )

    heading("11. Deliverables")
    table(
        ["Item", "Location"],
        [
            ["SQL scripts", "sql/"],
            ["Python code", "python/"],
            ["Database", "data/olist_analytics.db"],
            ["Forecasts", "data/forecast_*.csv"],
            ["Power BI data", "powerbi/data/"],
            ["Streamlit app", "streamlit/app.py"],
        ],
    )

    doc.add_page_break()
    heading("Appendix A — Chart Reference")
    para("All charts generated during Phases 2 and 3 of the project:")
    bullets([
        "Figure 1: Daily revenue trend — overall sales trajectory",
        "Figure 2: Monthly revenue — seasonality and growth by month",
        "Figure 3: Weekday vs weekend — demand pattern by day type",
        "Figure 4: Top categories — product mix concentration",
        "Figure 5: Top states — geographic revenue distribution",
        "Figure 6: Forecast vs actual — model accuracy on test set",
        "Figure 7: Future forecast — 90-day projected revenue",
    ])

    doc.save(DOCX_PATH)
    return DOCX_PATH


def build_pdf_from_docx(docx_path: Path) -> Path | None:
    try:
        from docx2pdf import convert

        convert(str(docx_path), str(PDF_PATH))
        if PDF_PATH.exists():
            return PDF_PATH
    except Exception as exc:
        print(f"  docx2pdf: {exc}")
    return None


def build_pdf_fallback() -> Path:
    from fpdf import FPDF

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, "E-Commerce Sales Forecasting Report", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, f"Date: {date.today().strftime('%d %B %Y')}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    content = [
        ("Executive Summary", [
            "Olist Brazilian E-Commerce analytics and forecasting project (2016-2018).",
            "Total revenue: R$ 13.2M | 110,197 delivered line items.",
            "Best model: Baseline MAPE 24.2%. Top category: health_beauty. Top state: SP.",
        ]),
        ("Architecture", ["CSV -> SQLite -> Python -> ARIMA/Prophet -> Power BI -> Streamlit"]),
        ("Phase 1 SQL", ["sales_fact view, 12+ queries, olist_analytics.db"]),
        ("Phase 2 EDA", ["714 days, train/test split, weekday revenue exceeds weekend"]),
        ("Phase 3 Forecast", ["Baseline 24.2% | ARIMA 76.3% | Prophet 88.6% MAPE"]),
        ("Phase 4 Power BI", ["10 CSV exports, 4 dashboard pages designed"]),
        ("Phase 5 Streamlit", ["Interactive app, GenAI reports, anomaly detection"]),
        ("Conclusions", ["Full pipeline delivered. See Word report for charts and full detail."]),
    ]
    width = pdf.epw
    for title, lines in content:
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, title, new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        for line in lines:
            pdf.multi_cell(width, 5, f"- {line}")
        pdf.ln(2)

    # Embed all project charts
    all_figures = [
        ("daily_trend.png", "Figure 1: Daily Revenue Trend"),
        ("monthly_revenue.png", "Figure 2: Monthly Revenue"),
        ("weekday_vs_weekend.png", "Figure 3: Weekday vs Weekend"),
        ("top_categories.png", "Figure 4: Top Categories"),
        ("top_states.png", "Figure 5: Top States"),
        ("forecast_vs_actual.png", "Figure 6: Forecast vs Actual"),
        ("forecast_future_90d.png", "Figure 7: 90-Day Future Forecast"),
    ]
    for fig_name, caption in all_figures:
        fig_path = FIGURES_DIR / fig_name
        if fig_path.exists():
            pdf.add_page()
            pdf.set_font("Helvetica", "B", 11)
            pdf.cell(0, 8, caption, new_x="LMARGIN", new_y="NEXT")
            pdf.image(str(fig_path), w=min(width, 180))

    pdf.output(str(PDF_PATH))
    return PDF_PATH


def main() -> int:
    print("=" * 60)
    print("Generating final project report (Word + PDF)")
    print("=" * 60)

    import subprocess

    subprocess.check_call(
        [sys.executable, "-m", "pip", "install", "python-docx", "docx2pdf", "fpdf2", "-q"]
    )

    print("\n[1/2] Word document...")
    docx = build_docx()
    print(f"  {docx}")

    print("\n[2/2] PDF...")
    pdf = build_pdf_from_docx(docx)
    if pdf:
        print(f"  {pdf} (converted from Word — includes figures)")
    else:
        pdf = build_pdf_fallback()
        print(f"  {pdf} (text summary — open Word file for full report with charts)")

    print(f"\nDone! Files in: {REPORTS_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
