## Model comparison (test set)

| Model | MAE | RMSE | MAPE (%) |
|-------|-----|------|----------|
| Baseline | 5,333 | 6,474 | 24.2 |
| ARIMA | 9,891 | 12,033 | 76.3 |
| Prophet | 8,708 | 11,234 | 88.6 |

**Best model (lowest MAPE): Baseline**

### Why this matters
- **MAE**: average error in R$ (easy to interpret for business)
- **RMSE**: penalizes large errors more than MAE
- **MAPE**: error as % of actual sales — good for comparing scale

ARIMA may win when the series is simpler or when Prophet overfits seasonality on a relatively short history.