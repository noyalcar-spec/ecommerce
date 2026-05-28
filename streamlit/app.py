"""
Olist E-Commerce — Streamlit dashboard + GenAI weekly reporting (Day 5).

Run from project root:
    streamlit run streamlit/app.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "python"))

from genai_report import build_weekly_report, compute_weekly_metrics, detect_anomalies  # noqa: E402

DATA_DIR = PROJECT_ROOT / "data"
POWERBI_DIR = PROJECT_ROOT / "powerbi" / "data"

st.set_page_config(
    page_title="Olist Sales Intelligence",
    page_icon="📊",
    layout="wide",
)


@st.cache_data
def load_daily() -> pd.DataFrame:
    path = DATA_DIR / "daily_sales_filled.csv"
    df = pd.read_csv(path, parse_dates=["sale_date"])
    df = df.rename(columns={"sale_date": "date", "daily_revenue": "revenue"})
    return df.sort_values("date")


@st.cache_data
def load_forecast_combined() -> pd.DataFrame:
    path = POWERBI_DIR / "forecast_combined.csv"
    if path.exists():
        return pd.read_csv(path, parse_dates=["date"])
    actual = load_daily()
    actual = actual.assign(record_type="Actual", model="Actual")
    future = pd.read_csv(DATA_DIR / "forecast_future.csv", parse_dates=["ds"])
    future = future.rename(columns={"ds": "date", "predicted_revenue": "revenue"})
    future = future.assign(record_type="Future Forecast", model="ARIMA")
    return pd.concat(
        [
            actual[["date", "revenue", "record_type", "model"]],
            future[["date", "revenue", "record_type", "model"]],
        ],
        ignore_index=True,
    )


@st.cache_data
def load_metrics() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "metrics_comparison.csv")


def main() -> None:
    daily = load_daily()
    min_date = daily["date"].min().date()
    max_date = daily["date"].max().date()

    st.title("Olist E-Commerce Sales Intelligence")
    st.caption("Forecasting & intelligent reporting — Project Day 5")

    with st.sidebar:
        st.header("Filters")
        date_range = st.date_input(
            "Date range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
        )
        if isinstance(date_range, tuple) and len(date_range) == 2:
            start_date, end_date = date_range
        else:
            start_date, end_date = min_date, max_date

        st.divider()
        st.markdown("**Forecast models**")
        show_arima = st.checkbox("ARIMA future", value=True)
        show_prophet = st.checkbox("Prophet future", value=True)
        show_test = st.checkbox("Test-period forecasts", value=False)

    mask = (daily["date"].dt.date >= start_date) & (daily["date"].dt.date <= end_date)
    filtered = daily.loc[mask]

    tab1, tab2, tab3 = st.tabs(["Sales overview", "Forecast", "AI weekly report"])

    with tab1:
        col1, col2, col3, col4 = st.columns(4)
        total_rev = filtered["revenue"].sum()
        total_ord = filtered["order_count"].sum() if "order_count" in filtered.columns else 0
        aov = total_rev / total_ord if total_ord else 0
        avg_daily = filtered["revenue"].mean()

        col1.metric("Total revenue", f"R$ {total_rev:,.0f}")
        col2.metric("Orders", f"{total_ord:,}")
        col3.metric("Avg order value", f"R$ {aov:,.0f}")
        col4.metric("Avg daily revenue", f"R$ {avg_daily:,.0f}")

        fig = px.line(
            filtered,
            x="date",
            y="revenue",
            title="Daily revenue",
            labels={"date": "Date", "revenue": "Revenue (R$)"},
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

        monthly = (
            filtered.assign(month=filtered["date"].dt.to_period("M").astype(str))
            .groupby("month", as_index=False)["revenue"]
            .sum()
        )
        fig2 = px.bar(monthly, x="month", y="revenue", title="Monthly revenue in selected range")
        st.plotly_chart(fig2, use_container_width=True)

    with tab2:
        combined = load_forecast_combined()
        types_to_show = ["Actual"]
        if show_test:
            types_to_show.append("Test Forecast")
        if show_arima or show_prophet:
            types_to_show.append("Future Forecast")

        fc = combined[combined["record_type"].isin(types_to_show)].copy()
        if not show_arima:
            fc = fc[fc["model"] != "ARIMA"]
        if not show_prophet:
            fc = fc[fc["model"] != "Prophet"]

        fig = px.line(
            fc,
            x="date",
            y="revenue",
            color="model",
            title="Actual vs forecast",
            labels={"date": "Date", "revenue": "Revenue (R$)"},
        )
        fig.update_layout(height=450)
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Model performance (test set)")
        metrics = load_metrics()
        st.dataframe(metrics, use_container_width=True, hide_index=True)

        st.caption("Lower MAE, RMSE, and MAPE indicate better test-period accuracy.")

    with tab3:
        st.subheader("Weekly sales summary")
        week_end = st.date_input(
            "Week ending on",
            value=max_date,
            min_value=min_date,
            max_value=max_date,
        )

        if st.button("Generate AI report", type="primary"):
            import os

            with st.spinner("Building report..."):
                report = build_weekly_report(
                    week_end=pd.Timestamp(week_end),
                    use_llm=bool(os.getenv("OPENAI_API_KEY")),
                )
            st.markdown(report)

        st.divider()
        st.subheader("Anomaly detection (Z-score)")
        anomalies = detect_anomalies(daily)
        if anomalies:
            for msg in anomalies:
                st.warning(msg)
        else:
            st.success("No significant anomalies in the recent window.")

        st.subheader("Quick metrics for selected week")
        data = compute_weekly_metrics(daily, pd.Timestamp(week_end))
        c1, c2, c3 = st.columns(3)
        c1.metric("Week revenue", f"R$ {data.total_revenue:,.0f}")
        c2.metric("WoW growth", f"{data.wow_growth_pct:+.1f}%")
        c3.metric("Weekend share", f"{data.weekend_share_pct:.0f}%")

        st.subheader("Recommendations")
        for rec in data.recommendations:
            st.info(rec)

        st.divider()
        st.markdown(
            "**Optional:** Set environment variable `OPENAI_API_KEY` to enhance reports with OpenAI. "
            "Without it, a full template report is generated automatically."
        )


if __name__ == "__main__":
    main()
