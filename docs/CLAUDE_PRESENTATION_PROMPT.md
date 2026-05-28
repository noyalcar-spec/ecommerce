# Claude Prompt — E-Commerce Sales Forecasting Presentation

Copy everything inside the block below and paste it into **Claude** (or ChatGPT). Attach your chart PNGs from `docs/figures/` if the tool supports file uploads.

---

## PROMPT (copy from here)

```
Create a professional PowerPoint presentation outline and slide content for an academic/industry project titled:

**"E-Commerce Sales Forecasting & Intelligent Reporting"**

Use the Olist Brazilian E-Commerce dataset. The presentation is for a 10–15 minute demo to instructors or stakeholders.

---

### PROJECT FACTS (use these numbers accurately)

**Dataset:**
- Olist Brazilian E-Commerce (Kaggle), Sep 2016 – Aug 2018
- ~99,441 orders, ~112,650 order line items, ~32,951 products
- Total delivered revenue: R$ 13,221,498.11
- 110,197 rows in sales_fact (delivered orders only)

**Architecture pipeline:**
Raw CSVs → SQLite (sales_fact) → Python EDA → Forecasting → Power BI → Streamlit GenAI

**Phase 1 — SQL:**
- 6 tables imported into olist_analytics.db
- sales_fact view joins orders, items, products, customers, payments, categories
- 12+ SQL queries: daily sales, monthly revenue, by category/state, AOV, repeat rate, MoM growth

**Phase 2 — EDA:**
- 612 days with sales → 714 calendar days (102 zero-filled)
- Train: 654 days (before 2018-07-01) | Test: 60 days (Jul–Aug 2018)
- Top category: health_beauty (R$ 1.23M)
- Top state: SP (R$ 5.07M)
- Weekday avg daily revenue R$ 20,023 vs weekend R$ 14,753

**Phase 3 — Forecasting models:**
| Model | MAE (R$) | RMSE (R$) | MAPE (%) |
| Baseline | 5,333 | 6,474 | 24.2 |
| ARIMA(1,1,1) | 9,891 | 12,033 | 76.3 |
| Prophet | 8,708 | 11,234 | 88.6 |

- Baseline (naive: yesterday = tomorrow) won on test set
- 90-day future forecast exported (ARIMA primary, Prophet with confidence bands)

**Phase 4 — Power BI:**
- 4 pages: Executive Overview, Sales Trends, Product Insights, Regional Analysis
- Slicers: region, category, date range; KPI cards; drill-down

**Phase 5 — Streamlit + GenAI:**
- 3 tabs: Sales Overview, Forecast, AI Weekly Report
- Z-score anomaly detection, WoW growth, business recommendations
- Optional OpenAI API integration

**Charts to reference (I will attach these images):**
1. daily_trend.png — daily revenue over time
2. monthly_revenue.png — monthly bars
3. weekday_vs_weekend.png — weekday vs weekend comparison
4. top_categories.png — top 10 categories
5. top_states.png — top 10 Brazilian states
6. forecast_vs_actual.png — test period model comparison
7. forecast_future_90d.png — 90-day future forecast

---

### WHAT I NEED FROM YOU

1. **Slide-by-slide content** for ~18–22 slides including:
   - Title slide
   - Agenda
   - Problem statement & objectives
   - Dataset overview
   - Architecture diagram (describe for a simple visual)
   - One slide per phase (1–5)
   - Model comparison table slide
   - 7 chart slides (title + 2 bullet insights each)
   - Business recommendations
   - Deliverables & conclusion
   - Thank you / Q&A

2. For each slide provide:
   - Slide title
   - Bullet points (max 5 per slide, short phrases)
   - Speaker notes (2–3 sentences what to say aloud)

3. Design suggestions:
   - Color scheme: professional blue/green, clean white background
   - Font: Arial or Calibri
   - One main idea per slide

4. Optional: output as **Markdown** I can paste into PowerPoint, OR provide **python-pptx code** to auto-generate the file.

5. Include a **30-second elevator pitch** opening and **3 likely Q&A answers** (why Baseline won, why Prophet still useful, how pipeline refreshes with new data).

Keep language clear for a beginner audience. Do not invent numbers — use only the facts above.
```

---

## END PROMPT

---

## Tips when using Claude

1. **Attach all 7 PNG files** from `docs/figures/` when Claude supports uploads.
2. Ask follow-up: *"Now convert this to python-pptx code"* if you want an auto-generated `.pptx`.
3. Ask follow-up: *"Make speaker notes longer for a 12-minute presentation."*
4. Your project already has a generated PPT at:
   `docs/reports/E-Commerce_Sales_Forecasting_Presentation.pptx`
   Run `python python/generate_presentation.py` to regenerate it.

---

## Regenerate PPT locally

```powershell
cd c:\Users\Lenovo\ecommerce
python python/generate_presentation.py
```
