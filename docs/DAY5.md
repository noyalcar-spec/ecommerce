# Day 5 — Streamlit + GenAI Intelligent Reporting

## What Day 5 delivers

1. **Streamlit web app** — interactive sales dashboard
2. **GenAI report engine** — weekly summary, anomalies, recommendations
3. **Optional OpenAI** integration when `OPENAI_API_KEY` is set

## Run the app

```powershell
cd c:\Users\Lenovo\ecommerce
python -m pip install -r requirements.txt
streamlit run streamlit/app.py
```

Browser opens at `http://localhost:8501`

## App features (3 tabs)

| Tab | Features |
|-----|----------|
| **Sales overview** | Date range filter, KPI cards, daily & monthly charts |
| **Forecast** | Actual vs ARIMA/Prophet future, model metrics table |
| **AI weekly report** | Generate report button, Z-score anomalies, recommendations |

## GenAI report (without API key)

`python/genai_report.py` generates a full **template report** with:

- WoW revenue growth %
- Top category & regional insights
- Weekend vs weekday behavior
- Z-score anomaly flags
- Business recommendations ("what should the business do?")

## Enable OpenAI (optional)

1. Copy `.env.example` → `.env`
2. Add your `OPENAI_API_KEY`
3. Load before running (PowerShell):

```powershell
$env:OPENAI_API_KEY = "sk-..."
streamlit run streamlit/app.py
```

Or run report only:

```powershell
python python/genai_report.py
```

## Files created on Day 5

| File | Purpose |
|------|---------|
| `streamlit/app.py` | Streamlit UI |
| `python/genai_report.py` | Report logic + anomaly detection |
| `.env.example` | API key template |
| `docs/DAY5.md` | This guide |

## Project complete checklist

- [x] Day 1 — SQL + sales_fact
- [x] Day 2 — EDA + train/test
- [x] Day 3 — ARIMA + Prophet + metrics
- [x] Day 4 — Power BI data export
- [x] Day 5 — Streamlit + GenAI
- [ ] Power BI `.pbix` (build in Desktop using Day 4 data)
- [ ] GitHub repo + demo video (optional)

## Example report output

Click **Generate AI report** in the app to produce a markdown summary like:

> Total sales increased by X% this week…  
> health_beauty category leads…  
> SP strongest region…  
> Weekend spike observed…
