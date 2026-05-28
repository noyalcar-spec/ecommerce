# Day 4 — Power BI Dashboard

## What Day 4 does

Day 4 prepares **Power BI-ready CSV files** and a step-by-step guide to build the 4 dashboard pages required by your project.

> **Note:** `.pbix` files must be built in **Power BI Desktop** (free). This repo exports data + instructions; you create the visual `.pbix` on your PC.

## Step 0 — Run the export script

```powershell
cd c:\Users\Lenovo\ecommerce
python python/day4_powerbi_export.py
```

This creates/updates all files in `powerbi/data/`.

---

## Step 1 — Install Power BI Desktop

Download: https://powerbi.microsoft.com/desktop/

---

## Step 2 — Import data

1. Open **Power BI Desktop**
2. **Home → Get data → Text/CSV**
3. Select **all CSV files** in `c:\Users\Lenovo\ecommerce\powerbi\data\`
4. Click **Load** (or Transform Data if you want to fix types first)

### Recommended data types

| Table | Column | Type |
|-------|--------|------|
| `sales_fact` | `order_date` | Date |
| `sales_fact` | `price`, `total_revenue`, `freight_value` | Decimal |
| `daily_actual` | `date` | Date |
| `forecast_combined` | `date` | Date |
| `monthly_summary` | `month_start` | Date |
| `state_city_summary` | `revenue` | Decimal |

### Relationships (Model view)

**Important:** Do NOT link `sales_fact` directly to `forecast_combined` (causes Many-to-Many warning).

Use the new **`date_calendar.csv`** table instead:

| From | To | Cardinality |
|------|-----|-------------|
| `date_calendar[date]` | `sales_fact[order_date]` | One → Many |
| `date_calendar[date]` | `forecast_combined[date]` | One → Many |
| `date_calendar[date]` | `daily_actual[date]` | One → Many |

Steps in Power BI Model view:
1. Delete any direct relationship between `sales_fact` and `forecast_combined`.
2. Drag `date_calendar[date]` → `sales_fact[order_date]` (One-to-many).
3. Drag `date_calendar[date]` → `forecast_combined[date]` (One-to-many).
4. Mark `date_calendar` as date table: **Table tools → Mark as date table → date**.

`forecast_combined[forecast_row_id]` is a unique row key (one row per date + model).

---

## Step 3 — Add DAX measures

Open **Modeling → New measure** and paste measures from `powerbi/measures.dax`, or create these minimum KPIs:

```dax
Total Revenue = SUM(sales_fact[total_revenue])
Total Orders = DISTINCTCOUNT(sales_fact[order_id])
Average Order Value = DIVIDE([Total Revenue], [Total Orders])
```

---

## Step 4 — Build 4 dashboard pages

### Page 1: Executive Overview

| Visual | Field |
|--------|-------|
| **KPI card** | `Total Revenue` |
| **KPI card** | `Total Orders` |
| **KPI card** | `Average Order Value` |
| **KPI card** | `Latest MoM Growth %` (from `monthly_summary`) |
| **Line chart** | Axis: `monthly_summary[month_start]`, Values: `revenue` |

**Slicers:** `sales_fact[customer_state]`, `sales_fact[product_category]`, `sales_fact[order_date]` (date range)

---

### Page 2: Sales Trends

| Visual | Field |
|--------|-------|
| **Line chart** | `forecast_combined[date]` vs `revenue`, Legend: `model` |
| **Filter** | `record_type` = Actual + Test Forecast + Future Forecast |
| **Second chart** | `daily_actual[date]` vs `revenue` (actual only) |

**Shows:** Historical actuals, test-period model comparison, 90-day future forecast.

Optional: import `model_metrics.csv` as **table** for MAE/RMSE/MAPE cards.

---

### Page 3: Product Insights

| Visual | Field |
|--------|-------|
| **Bar chart (top 10)** | `category_summary[product_category]`, `revenue` |
| **Bar chart (bottom 10)** | Same, sort ascending |
| **Table** | category, orders, revenue, avg_line_price |

**Drill-down:** Enable drill on category → `sales_fact[product_id]` (top products)

**Slicers:** Date, state (from `sales_fact`)

---

### Page 4: Regional Analysis

| Visual | Field |
|--------|-------|
| **Map or bar** | `sales_fact[customer_state]`, `Total Revenue` |
| **Bar chart** | Top 10 cities: `customer_city`, `Total Revenue` |
| **Table** | `state_city_summary` — state, city, orders, revenue |

**Drill-down:** State → City (enable on map/bar)

**Slicers:** `product_category`, date range

---

## Step 5 — Must-have features checklist

- [ ] **Slicers:** Region (state), Category, Date range
- [ ] **KPI cards** on Executive page
- [ ] **Drill-down** on regional and product visuals
- [ ] **Forecast vs actual** on Trends page (`forecast_combined`)

---

## Step 6 — Save deliverable

**File → Save as** → `powerbi/Olist_Ecommerce_Dashboard.pbix`

Add to GitHub repo as project deliverable.

---

## Exported files reference

| File | Use in Power BI |
|------|-----------------|
| `date_calendar.csv` | **Date dimension** — link sales_fact & forecast_combined (fixes M:M) |
| `sales_fact.csv` | Main fact table — all KPIs, maps, slicers |
| `daily_actual.csv` | Daily revenue trend |
| `forecast_combined.csv` | Actual + test forecasts + future (`forecast_row_id` = unique key) |
| `monthly_summary.csv` | Monthly revenue, AOV, MoM growth |
| `category_summary.csv` | Product insights page |
| `state_city_summary.csv` | Regional drill-down |
| `model_metrics.csv` | Forecast model comparison |
| `forecast_test_comparison.csv` | Detailed test-period accuracy |
| `forecast_future_arima.csv` | ARIMA 90-day forecast |
| `forecast_future_prophet.csv` | Prophet 90-day + bounds |

---

## Re-run Day 4

```powershell
python python/day4_powerbi_export.py
```

Then refresh data in Power BI: **Home → Refresh**.

---

## Next: Day 5 — Streamlit + GenAI

Build `streamlit/app.py` with date filter, forecast chart, and AI report button.
