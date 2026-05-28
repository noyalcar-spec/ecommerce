# Day 2 Complete — EDA & Forecast Preparation

## What was done

1. Loaded `data/daily_sales.csv` from Day 1
2. Filled **missing calendar days** with zero revenue (required for time-series models)
3. Created **5 EDA charts** in `docs/figures/`
4. **Time-based train/test split** at `2018-07-01`
5. Exported forecast-ready CSV files for Day 3

## How to re-run Day 2

```powershell
cd c:\Users\Lenovo\ecommerce
python -m pip install -r requirements.txt
python python/day2_eda.py
```

## Charts (`docs/figures/`)

| File | Shows |
|------|--------|
| `daily_trend.png` | Revenue every day over time |
| `monthly_revenue.png` | Total revenue per month |
| `weekday_vs_weekend.png` | Weekday vs weekend comparison |
| `top_categories.png` | Top 10 product categories |
| `top_states.png` | Top 10 Brazilian states |

## New data files (`data/`)

| File | Purpose |
|------|---------|
| `daily_sales_filled.csv` | Full calendar series (no missing days) |
| `forecast_input.csv` | Prophet format: `ds`, `y` (full series) |
| `train.csv` | Training data (before 2018-07-01) |
| `test.csv` | Test data (July–Aug 2018) for model evaluation |

## Train/test split

| Set | Rule | Used for |
|-----|------|----------|
| **Train** | Dates **before** 2018-07-01 | Fit ARIMA & Prophet |
| **Test** | Dates **from** 2018-07-01 | Measure MAE, RMSE, MAPE |

## Insights

See auto-generated bullets in `docs/DAY2_insights.md`.

## Next: Day 3

Run forecasting on `data/train.csv` and evaluate on `data/test.csv`:

- Baseline (naive)
- ARIMA (mandatory)
- Prophet (recommended)
- Compare MAE, RMSE, MAPE
