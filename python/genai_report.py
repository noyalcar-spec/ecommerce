"""
GenAI intelligent reporting engine for Olist e-commerce project.

Builds weekly summaries, anomaly flags, and business recommendations.
Uses OpenAI when OPENAI_API_KEY is set; otherwise returns a rich template report.

Usage:
    from genai_report import build_weekly_report
    print(build_weekly_report())
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import timedelta
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
POWERBI_DIR = PROJECT_ROOT / "powerbi" / "data"


@dataclass
class WeeklyReportData:
    week_start: pd.Timestamp
    week_end: pd.Timestamp
    total_revenue: float
    total_orders: int
    prior_revenue: float
    wow_growth_pct: float
    top_category: str
    top_category_revenue: float
    weakest_state: str
    weakest_state_revenue: float
    strongest_state: str
    strongest_state_revenue: float
    weekend_revenue: float
    weekday_revenue: float
    weekend_share_pct: float
    anomalies: list[str]
    recommendations: list[str]
    model_best: str
    model_mape: float


def _load_daily() -> pd.DataFrame:
    path = DATA_DIR / "daily_sales_filled.csv"
    if not path.exists():
        path = DATA_DIR / "daily_sales.csv"
    df = pd.read_csv(path, parse_dates=["sale_date" if "sale_date" in pd.read_csv(path, nrows=0).columns else "date"])
    if "sale_date" in df.columns:
        df = df.rename(columns={"sale_date": "date"})
    if "daily_revenue" in df.columns:
        df = df.rename(columns={"daily_revenue": "revenue"})
    return df.sort_values("date")


def _load_categories() -> pd.DataFrame:
    for path in [POWERBI_DIR / "category_summary.csv", DATA_DIR / "exports" / "revenue_by_category.csv"]:
        if path.exists():
            df = pd.read_csv(path)
            if "product_category" in df.columns:
                return df
            return df.rename(columns={df.columns[0]: "product_category"})
    return pd.DataFrame(columns=["product_category", "revenue"])


def _load_states() -> pd.DataFrame:
    for path in [POWERBI_DIR / "state_city_summary.csv", DATA_DIR / "exports" / "revenue_by_state.csv"]:
        if path.exists():
            df = pd.read_csv(path)
            if "customer_state" in df.columns and "customer_city" not in df.columns:
                return df.groupby("customer_state", as_index=False)["revenue"].sum()
            if "customer_state" in df.columns:
                return df.groupby("customer_state", as_index=False)["revenue"].sum()
    return pd.DataFrame(columns=["customer_state", "revenue"])


def _load_model_metrics() -> pd.DataFrame:
    path = DATA_DIR / "metrics_comparison.csv"
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame(columns=["model", "MAE", "RMSE", "MAPE"])


def detect_anomalies(daily: pd.DataFrame, z_threshold: float = 2.5) -> list[str]:
    """Z-score anomaly detection on daily revenue."""
    series = daily["revenue"].astype(float)
    rolling_mean = series.rolling(window=14, min_periods=7).mean()
    rolling_std = series.rolling(window=14, min_periods=7).std().replace(0, np.nan)
    z = (series - rolling_mean) / rolling_std

    flags = daily[z.abs() >= z_threshold].copy()
    flags = flags.assign(z_score=z[z.abs() >= z_threshold].values)

    messages = []
    for _, row in flags.tail(5).iterrows():
        direction = "spike" if row["z_score"] > 0 else "drop"
        messages.append(
            f"{row['date'].date()}: unusual {direction} (R$ {row['revenue']:,.0f}, z={row['z_score']:.1f})"
        )
    return messages


def compute_weekly_metrics(
    daily: pd.DataFrame,
    week_end: pd.Timestamp | None = None,
) -> WeeklyReportData:
    daily = daily.copy()
    daily["date"] = pd.to_datetime(daily["date"])

    if week_end is None:
        week_end = daily["date"].max()
    week_end = pd.Timestamp(week_end).normalize()
    week_start = week_end - timedelta(days=6)

    week = daily[(daily["date"] >= week_start) & (daily["date"] <= week_end)]
    prior_start = week_start - timedelta(days=7)
    prior_end = week_start - timedelta(days=1)
    prior = daily[(daily["date"] >= prior_start) & (daily["date"] <= prior_end)]

    total_revenue = float(week["revenue"].sum())
    total_orders = int(week["order_count"].sum()) if "order_count" in week.columns else 0
    prior_revenue = float(prior["revenue"].sum())
    wow = ((total_revenue - prior_revenue) / prior_revenue * 100) if prior_revenue else 0.0

    categories = _load_categories()
    top_cat = categories.iloc[0] if len(categories) else {"product_category": "N/A", "revenue": 0}
    cat_col = "product_category" if "product_category" in top_cat.index else categories.columns[0]

    states = _load_states()
    if len(states):
        strongest = states.loc[states["revenue"].idxmax()]
        weakest = states.loc[states["revenue"].idxmin()]
    else:
        strongest = pd.Series({"customer_state": "N/A", "revenue": 0})
        weakest = strongest

    week = week.assign(is_weekend=week["date"].dt.dayofweek >= 5)
    weekend_revenue = float(week.loc[week["is_weekend"], "revenue"].sum())
    weekday_revenue = float(week.loc[~week["is_weekend"], "revenue"].sum())
    weekend_share = (weekend_revenue / total_revenue * 100) if total_revenue else 0

    metrics = _load_model_metrics()
    if len(metrics):
        best = metrics.loc[metrics["MAPE"].idxmin()]
        model_best = str(best["model"])
        model_mape = float(best["MAPE"])
    else:
        model_best = "N/A"
        model_mape = 0.0

    anomalies = detect_anomalies(daily[daily["date"] <= week_end])
    recommendations = _build_recommendations(
        wow=wow,
        top_category=str(top_cat[cat_col]),
        weakest_state=str(weakest.get("customer_state", "N/A")),
        weekend_share=weekend_share,
        anomalies=anomalies,
    )

    return WeeklyReportData(
        week_start=week_start,
        week_end=week_end,
        total_revenue=total_revenue,
        total_orders=total_orders,
        prior_revenue=prior_revenue,
        wow_growth_pct=wow,
        top_category=str(top_cat[cat_col]),
        top_category_revenue=float(top_cat["revenue"]),
        weakest_state=str(weakest.get("customer_state", "N/A")),
        weakest_state_revenue=float(weakest.get("revenue", 0)),
        strongest_state=str(strongest.get("customer_state", "N/A")),
        strongest_state_revenue=float(strongest.get("revenue", 0)),
        weekend_revenue=weekend_revenue,
        weekday_revenue=weekday_revenue,
        weekend_share_pct=weekend_share,
        anomalies=anomalies,
        recommendations=recommendations,
        model_best=model_best,
        model_mape=model_mape,
    )


def _build_recommendations(
    wow: float,
    top_category: str,
    weakest_state: str,
    weekend_share: float,
    anomalies: list[str],
) -> list[str]:
    recs = []
    if wow > 5:
        recs.append(
            f"Revenue momentum is positive (+{wow:.1f}% WoW). Consider increasing inventory for "
            f"'{top_category}', the top-performing category."
        )
    elif wow < -5:
        recs.append(
            f"Revenue declined {abs(wow):.1f}% WoW. Review pricing/promotions and investigate "
            f"underperformance in region {weakest_state}."
        )
    else:
        recs.append(
            f"Sales are stable week-over-week ({wow:+.1f}%). Maintain stock levels for '{top_category}'."
        )

    recs.append(
        f"Region {weakest_state} is the lowest-revenue state overall — explore targeted marketing "
        f"or faster delivery partnerships there."
    )

    if weekend_share > 35:
        recs.append(
            f"Weekends drive {weekend_share:.0f}% of weekly revenue — schedule campaigns and "
            f"staffing for Fri–Sun peaks."
        )
    else:
        recs.append(
            f"Weekday sales dominate ({100 - weekend_share:.0f}% of week). Focus B2B/weekday promotions."
        )

    if anomalies:
        recs.append(
            "Recent daily revenue anomalies detected — validate data quality and check for "
            "one-off events (promotions, stockouts, holidays)."
        )

    return recs


def format_template_report(data: WeeklyReportData) -> str:
    growth_word = "increased" if data.wow_growth_pct >= 0 else "decreased"
    lines = [
        "# Weekly Sales Summary",
        "",
        f"**Period:** {data.week_start.date()} to {data.week_end.date()}",
        "",
        "## Executive summary",
        "",
        f"- Total sales **{growth_word} by {abs(data.wow_growth_pct):.1f}%** this week "
        f"(R$ {data.total_revenue:,.0f} vs R$ {data.prior_revenue:,.0f} prior week).",
        f"- **{data.total_orders:,}** orders processed.",
        f"- **{data.top_category}** was the leading category historically "
        f"(R$ {data.top_category_revenue:,.0f} lifetime revenue).",
        f"- **{data.strongest_state}** leads regional revenue; **{data.weakest_state}** "
        f"remains the weakest market (R$ {data.weakest_state_revenue:,.0f}).",
        f"- Weekends accounted for **{data.weekend_share_pct:.0f}%** of this week's revenue.",
        "",
        "## Forecast model note",
        "",
        f"- Best test-set model: **{data.model_best}** (MAPE {data.model_mape:.1f}%).",
        "",
        "## Anomalies (Z-score)",
        "",
    ]
    if data.anomalies:
        lines.extend(f"- {a}" for a in data.anomalies)
    else:
        lines.append("- No significant anomalies in the latest rolling window.")

    lines.extend(["", "## Recommendations", ""])
    lines.extend(f"- {r}" for r in data.recommendations)
    lines.append("")
    return "\n".join(lines)


def generate_llm_report(data: WeeklyReportData, template: str) -> str:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return template

    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        prompt = (
            "You are a business analyst. Rewrite the following weekly e-commerce report "
            "in clear, professional language for a manager. Keep bullet structure, "
            "keep all numbers accurate, add 1-2 actionable insights.\n\n"
            + template
        )
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": "You write concise business analytics summaries."},
                {"role": "user", "content": prompt},
            ],
            max_tokens=800,
            temperature=0.4,
        )
        return response.choices[0].message.content or template
    except Exception as exc:
        return template + f"\n\n*(LLM unavailable: {exc}. Showing template report.)*"


def build_weekly_report(week_end: pd.Timestamp | None = None, use_llm: bool = True) -> str:
    daily = _load_daily()
    data = compute_weekly_metrics(daily, week_end)
    template = format_template_report(data)
    if use_llm:
        return generate_llm_report(data, template)
    return template


if __name__ == "__main__":
    print(build_weekly_report(use_llm=bool(os.getenv("OPENAI_API_KEY"))))
