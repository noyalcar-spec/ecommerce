"""
Generate PowerPoint presentation for the Olist E-Commerce project.

Usage (from project root):
    python python/generate_presentation.py
"""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FIGURES_DIR = PROJECT_ROOT / "docs" / "figures"
OUTPUT_PATH = PROJECT_ROOT / "docs" / "reports" / "E-Commerce_Sales_Forecasting_Presentation.pptx"

# Slide dimensions helper
SLIDE_W = 13.333
SLIDE_H = 7.5


def _add_title_slide(prs, title: str, subtitle: str) -> None:
    layout = prs.slide_layouts[0]
    slide = prs.slides.add_slide(layout)
    slide.shapes.title.text = title
    slide.placeholders[1].text = subtitle


def _add_bullet_slide(prs, title: str, bullets: list[str]) -> None:
    layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(layout)
    slide.shapes.title.text = title
    body = slide.placeholders[1].text_frame
    body.clear()
    for i, bullet in enumerate(bullets):
        p = body.paragraphs[0] if i == 0 else body.add_paragraph()
        p.text = bullet
        p.level = 0


def _add_image_slide(prs, title: str, image_path: Path, caption: str = "") -> None:
    from pptx.util import Inches

    layout = prs.slide_layouts[5]  # Title only
    slide = prs.slides.add_slide(layout)
    slide.shapes.title.text = title

    if image_path.exists():
        slide.shapes.add_picture(
            str(image_path),
            Inches(0.8),
            Inches(1.3),
            width=Inches(11.5),
        )
    if caption:
        tx = slide.shapes.add_textbox(Inches(0.8), Inches(6.85), Inches(11.5), Inches(0.5))
        tx.text_frame.text = caption


def _add_table_slide(prs, title: str, headers: list[str], rows: list[list[str]]) -> None:
    from pptx.util import Inches

    layout = prs.slide_layouts[5]
    slide = prs.slides.add_slide(layout)
    slide.shapes.title.text = title

    n_rows = len(rows) + 1
    n_cols = len(headers)
    table = slide.shapes.add_table(n_rows, n_cols, Inches(1.5), Inches(1.8), Inches(10), Inches(0.4 * n_rows)).table

    for c, h in enumerate(headers):
        cell = table.cell(0, c)
        cell.text = h
    for r, row in enumerate(rows, start=1):
        for c, val in enumerate(row):
            table.cell(r, c).text = str(val)


def build_presentation() -> Path:
    from pptx import Presentation

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    prs = Presentation()

    _add_title_slide(
        prs,
        "E-Commerce Sales Forecasting\n& Intelligent Reporting",
        f"Olist Brazilian Marketplace Analytics\n{date.today().strftime('%B %Y')}",
    )

    _add_bullet_slide(
        prs,
        "Agenda",
        [
            "Project overview & objectives",
            "Data & architecture",
            "Phase 1: SQL data modelling",
            "Phase 2: Exploratory data analysis",
            "Phase 3: Forecasting models & results",
            "Phase 4: Power BI dashboard",
            "Phase 5: Streamlit + GenAI reporting",
            "Key insights & recommendations",
        ],
    )

    _add_bullet_slide(
        prs,
        "Project Objectives",
        [
            "Transform raw Olist e-commerce CSVs into a clean analytical model",
            "Forecast daily sales using Baseline, ARIMA, and Prophet",
            "Visualize trends in Power BI and Python",
            "Generate intelligent weekly business reports (GenAI)",
            "Detect anomalies and provide actionable recommendations",
        ],
    )

    _add_bullet_slide(
        prs,
        "Dataset Overview",
        [
            "Source: Olist Brazilian E-Commerce (public Kaggle dataset)",
            "Period: September 2016 – August 2018",
            "~99,000 orders | ~112,000 order line items | ~3,000 sellers",
            "Total delivered revenue: R$ 13.2 million",
            "Tables: orders, items, products, customers, payments, categories",
        ],
    )

    _add_bullet_slide(
        prs,
        "System Architecture",
        [
            "Raw CSV files",
            "→ SQLite + sales_fact view (SQL analytical layer)",
            "→ Python EDA & train/test split",
            "→ ARIMA + Prophet forecasting",
            "→ Power BI dashboard (CSV exports)",
            "→ Streamlit app + GenAI weekly reports",
        ],
    )

    _add_bullet_slide(
        prs,
        "Phase 1: SQL Data Modelling",
        [
            "Imported 6 core CSVs into olist_analytics.db",
            "Built sales_fact view (110,197 delivered line items)",
            "Columns: order date, category, state, price, payment, delivery time",
            "Created 12+ SQL queries: daily sales, MoM growth, repeat rate, etc.",
            "Exported daily_sales.csv for Python pipeline",
        ],
    )

    _add_bullet_slide(
        prs,
        "Phase 2: Exploratory Data Analysis",
        [
            "Filled 102 missing calendar days with zero revenue (714 total days)",
            "Train set: 654 days (before Jul 2018) | Test: 60 days",
            "Top category: health_beauty | Top state: SP (São Paulo)",
            "Weekday revenue > weekend revenue on average",
            "Generated 5 EDA charts (see following slides)",
        ],
    )

    chart_slides = [
        ("Daily Revenue Trend", "daily_trend.png", "Daily revenue from Sep 2016 to Aug 2018"),
        ("Monthly Revenue", "monthly_revenue.png", "Monthly aggregation shows growth and seasonality"),
        ("Weekday vs Weekend", "weekday_vs_weekend.png", "Weekday sales outperform weekends"),
        ("Top Categories", "top_categories.png", "health_beauty leads category revenue"),
        ("Top States", "top_states.png", "SP, RJ, MG dominate regional sales"),
    ]
    for title, fname, cap in chart_slides:
        _add_image_slide(prs, title, FIGURES_DIR / fname, cap)

    _add_bullet_slide(
        prs,
        "Phase 3: Forecasting Models",
        [
            "Baseline (naive): predict tomorrow = yesterday's revenue",
            "ARIMA(1,1,1): classical statistical time-series (mandatory)",
            "Prophet: weekly + yearly seasonality (recommended)",
            "Evaluation: MAE, RMSE, MAPE on Jul–Aug 2018 test set",
            "Future horizon: 90-day forecast exported",
        ],
    )

    _add_table_slide(
        prs,
        "Model Performance (Test Set)",
        ["Model", "MAE (R$)", "RMSE (R$)", "MAPE (%)"],
        [
            ["Baseline", "5,333", "6,474", "24.2"],
            ["ARIMA", "9,891", "12,033", "76.3"],
            ["Prophet", "8,708", "11,234", "88.6"],
        ],
    )

    _add_bullet_slide(
        prs,
        "Forecasting Insights",
        [
            "Baseline won on test set — day-to-day revenue is highly persistent",
            "ARIMA selected for primary 90-day future forecast file",
            "Prophet provides confidence intervals for scenario planning",
            "Models can be retuned (SARIMA, holidays) for improved accuracy",
        ],
    )

    _add_image_slide(
        prs,
        "Forecast vs Actual (Test Period)",
        FIGURES_DIR / "forecast_vs_actual.png",
        "Comparison of actual sales vs Baseline, ARIMA, and Prophet (Jul–Aug 2018)",
    )
    _add_image_slide(
        prs,
        "90-Day Future Forecast",
        FIGURES_DIR / "forecast_future_90d.png",
        "Historical revenue + projected next 90 days",
    )

    _add_bullet_slide(
        prs,
        "Phase 4: Power BI Dashboard",
        [
            "Exported 10 CSV files to powerbi/data/",
            "Page 1: Executive Overview — revenue, orders, AOV, growth %",
            "Page 2: Sales Trends — actual vs forecast",
            "Page 3: Product Insights — top/low categories",
            "Page 4: Regional Analysis — state/city drill-down",
            "Slicers: region, category, date range",
        ],
    )

    _add_bullet_slide(
        prs,
        "Phase 5: Streamlit + GenAI",
        [
            "Interactive web app: streamlit run streamlit/app.py",
            "Tab 1: Sales overview with date filter & KPI cards",
            "Tab 2: Forecast charts + model metrics",
            "Tab 3: AI weekly report + Z-score anomaly detection",
            "Business recommendations: inventory, marketing, logistics",
            "Optional OpenAI API for enhanced narrative reports",
        ],
    )

    _add_bullet_slide(
        prs,
        "Business Recommendations",
        [
            "Stock up on top categories (health_beauty, watches_gifts)",
            "Invest in marketing & logistics in SP, RJ, MG",
            "Improve delivery and promotions in low-volume states",
            "Run campaigns aligned with weekday demand peaks",
            "Refresh forecasts monthly as new order data arrives",
        ],
    )

    _add_bullet_slide(
        prs,
        "Deliverables",
        [
            "SQL scripts (sql/) + SQLite database",
            "Python pipeline (Days 1–5 scripts)",
            "Forecast CSVs + 7 analytical charts",
            "Power BI data exports + DAX measures",
            "Streamlit app + GenAI report engine",
            "Word/PDF report + this PowerPoint presentation",
        ],
    )

    _add_title_slide(
        prs,
        "Thank You",
        "Questions?\n\nGitHub repo | Demo | Documentation in docs/",
    )

    prs.save(OUTPUT_PATH)
    return OUTPUT_PATH


def main() -> int:
    print("Generating PowerPoint presentation...")
    path = build_presentation()
    print(f"Saved: {path}")
    print(f"Slides: open in Microsoft PowerPoint or Google Slides")
    return 0


if __name__ == "__main__":
    sys.exit(main())
