# Day 3 Complete — Forecasting

## Models run

| Model | Description |
|-------|-------------|
| **Baseline** | Naive: each day = previous day's revenue |
| **ARIMA(1, 1, 1)** | Classical time-series (mandatory) |
| **Prophet** | Seasonal forecast with weekly + yearly patterns |

## Test period metrics

See `data/metrics_comparison.csv` and `docs/DAY3_model_comparison.md`.

**Best on test set (lowest MAPE):** Baseline  
**Future 90-day forecast file:** ARIMA (better for seasonality + confidence intervals)

## Output files

| File | Purpose |
|------|---------|
| `data/metrics_comparison.csv` | MAE, RMSE, MAPE for all models |
| `data/forecast_test_comparison.csv` | Actual vs predictions on test set |
| `data/forecast_future.csv` | **90-day ahead** forecast (ARIMA) |
| `data/forecast_prophet_future.csv` | Prophet 90-day forecast |
| `data/forecast_arima_future.csv` | ARIMA 90-day forecast |
| `docs/figures/forecast_vs_actual.png` | Test period chart |
| `docs/figures/forecast_future_90d.png` | Future forecast chart |

## Re-run

```powershell
cd c:\Users\Lenovo\ecommerce
python python/day3_forecast.py
```

## Next steps (Day 4+)

- Import `sales_fact` + `forecast_future.csv` into **Power BI**
- Build dashboard pages (Executive, Trends, Products, Regional)
- **Streamlit** + GenAI reporting
