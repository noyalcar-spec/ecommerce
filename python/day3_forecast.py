"""
Day 3: Sales forecasting — baseline, ARIMA, Prophet.

Evaluates models on the test set (MAE, RMSE, MAPE), compares performance,
and exports a 90-day future forecast from the best model.

Usage (from project root):
    python python/day3_forecast.py
"""

from __future__ import annotations

import sys
import warnings
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from statsmodels.tsa.arima.model import ARIMA

warnings.filterwarnings("ignore")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
FIGURES_DIR = PROJECT_ROOT / "docs" / "figures"
FUTURE_DAYS = 90
ARIMA_ORDER = (1, 1, 1)


def load_series() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    train = pd.read_csv(DATA_DIR / "train.csv", parse_dates=["ds"])
    test = pd.read_csv(DATA_DIR / "test.csv", parse_dates=["ds"])
    full = pd.read_csv(DATA_DIR / "forecast_input.csv", parse_dates=["ds"])
    return train, test, full


def mae(actual: np.ndarray, predicted: np.ndarray) -> float:
    return float(np.mean(np.abs(actual - predicted)))


def rmse(actual: np.ndarray, predicted: np.ndarray) -> float:
    return float(np.sqrt(np.mean((actual - predicted) ** 2)))


def mape(actual: np.ndarray, predicted: np.ndarray) -> float:
    mask = actual != 0
    if not mask.any():
        return float("nan")
    return float(np.mean(np.abs((actual[mask] - predicted[mask]) / actual[mask])) * 100)


def evaluate(actual: np.ndarray, predicted: np.ndarray) -> dict[str, float]:
    return {"MAE": mae(actual, predicted), "RMSE": rmse(actual, predicted), "MAPE": mape(actual, predicted)}


def forecast_baseline(train: pd.DataFrame, test: pd.DataFrame) -> np.ndarray:
    """Naive: each day predicts previous day's revenue."""
    history = pd.concat([train, test]).sort_values("ds").reset_index(drop=True)
    lookup = history.set_index("ds")["y"]
    preds = []
    for date in test["ds"]:
        prev = date - pd.Timedelta(days=1)
        preds.append(float(lookup.get(prev, train["y"].iloc[-1])))
    return np.array(preds)


def forecast_arima(train: pd.DataFrame, steps: int) -> np.ndarray:
    model = ARIMA(train["y"].values, order=ARIMA_ORDER)
    fitted = model.fit()
    return np.array(fitted.forecast(steps=steps))


def forecast_prophet(train: pd.DataFrame, future_dates: pd.Series) -> np.ndarray:
    from prophet import Prophet

    prophet_train = train[["ds", "y"]].copy()
    model = Prophet(
        weekly_seasonality=True,
        yearly_seasonality=True,
        daily_seasonality=False,
    )
    model.fit(prophet_train)
    future = pd.DataFrame({"ds": future_dates})
    pred = model.predict(future)
    return pred["yhat"].values


def fit_prophet_future(full: pd.DataFrame, periods: int) -> pd.DataFrame:
    from prophet import Prophet

    model = Prophet(
        weekly_seasonality=True,
        yearly_seasonality=True,
        daily_seasonality=False,
    )
    model.fit(full[["ds", "y"]])
    future = model.make_future_dataframe(periods=periods, freq="D")
    forecast = model.predict(future)
    last_date = full["ds"].max()
    future_only = forecast[forecast["ds"] > last_date][["ds", "yhat", "yhat_lower", "yhat_upper"]]
    future_only = future_only.rename(
        columns={"yhat": "predicted_revenue", "yhat_lower": "lower_bound", "yhat_upper": "upper_bound"}
    )
    return future_only


def fit_arima_future(full: pd.DataFrame, periods: int) -> pd.DataFrame:
    model = ARIMA(full["y"].values, order=ARIMA_ORDER)
    fitted = model.fit()
    preds = fitted.forecast(steps=periods)
    last_date = full["ds"].max()
    dates = pd.date_range(last_date + pd.Timedelta(days=1), periods=periods, freq="D")
    return pd.DataFrame({"ds": dates, "predicted_revenue": preds})


def plot_test_comparison(
    test: pd.DataFrame,
    predictions: dict[str, np.ndarray],
    path: Path,
) -> None:
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(test["ds"], test["y"], label="Actual", color="#111827", linewidth=2)
    colors = {"Baseline": "#9ca3af", "ARIMA": "#2563eb", "Prophet": "#059669"}
    for name, preds in predictions.items():
        ax.plot(test["ds"], preds, label=name, linewidth=1.5, color=colors.get(name, None))
    ax.set_title("Test Period: Actual vs Forecast")
    ax.set_xlabel("Date")
    ax.set_ylabel("Daily Revenue (R$)")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def plot_future_forecast(full: pd.DataFrame, future: pd.DataFrame, path: Path, model_name: str) -> None:
    recent = full.tail(60)
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(recent["ds"], recent["y"], label="Historical", color="#111827", linewidth=1.5)
    ax.plot(future["ds"], future["predicted_revenue"], label=f"Forecast ({model_name})", color="#059669", linewidth=1.5)
    if "lower_bound" in future.columns:
        ax.fill_between(
            future["ds"],
            future["lower_bound"],
            future["upper_bound"],
            alpha=0.2,
            color="#059669",
            label="Confidence interval",
        )
    ax.set_title(f"90-Day Future Forecast ({model_name})")
    ax.set_xlabel("Date")
    ax.set_ylabel("Daily Revenue (R$)")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def write_model_comparison(metrics_df: pd.DataFrame, best_model: str) -> str:
    lines = ["## Model comparison (test set)", ""]
    lines.append("| Model | MAE | RMSE | MAPE (%) |")
    lines.append("|-------|-----|------|----------|")
    for _, row in metrics_df.iterrows():
        lines.append(
            f"| {row['model']} | {row['MAE']:,.0f} | {row['RMSE']:,.0f} | {row['MAPE']:.1f} |"
        )
    lines.append("")
    lines.append(f"**Best model (lowest MAPE): {best_model}**")
    lines.append("")
    lines.append("### Why this matters")
    lines.append("- **MAE**: average error in R$ (easy to interpret for business)")
    lines.append("- **RMSE**: penalizes large errors more than MAE")
    lines.append("- **MAPE**: error as % of actual sales — good for comparing scale")
    lines.append("")
    prophet_row = metrics_df[metrics_df["model"] == "Prophet"]
    arima_row = metrics_df[metrics_df["model"] == "ARIMA"]
    if not prophet_row.empty and not arima_row.empty:
        if best_model == "Prophet":
            lines.append(
                "Prophet often wins on daily e-commerce data because it models "
                "weekly and yearly seasonality explicitly."
            )
        else:
            lines.append(
                "ARIMA may win when the series is simpler or when Prophet overfits "
                "seasonality on a relatively short history."
            )
    return "\n".join(lines)


def main() -> int:
    print("=" * 60)
    print("Day 3: Forecasting (Baseline, ARIMA, Prophet)")
    print("=" * 60)

    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    print("\n[1/6] Loading train / test / full series...")
    train, test, full = load_series()
    actual = test["y"].values
    print(f"  Train: {len(train):,} days | Test: {len(test):,} days")

    print("\n[2/6] Running test forecasts...")
    baseline_pred = forecast_baseline(train, test)
    arima_pred = forecast_arima(train, len(test))
    print("  Baseline + ARIMA done")
    print("  Fitting Prophet (may take 1-2 min)...")
    prophet_pred = forecast_prophet(train, test["ds"])
    print("  Prophet done")

    predictions = {
        "Baseline": baseline_pred,
        "ARIMA": arima_pred,
        "Prophet": prophet_pred,
    }

    print("\n[3/6] Evaluating metrics...")
    rows = []
    for name, preds in predictions.items():
        metrics = evaluate(actual, preds)
        rows.append({"model": name, **metrics})
        print(f"  {name:10s}  MAE={metrics['MAE']:,.0f}  RMSE={metrics['RMSE']:,.0f}  MAPE={metrics['MAPE']:.1f}%")

    metrics_df = pd.DataFrame(rows)
    metrics_df.to_csv(DATA_DIR / "metrics_comparison.csv", index=False)

    comparison = test[["ds", "y"]].copy()
    comparison = comparison.rename(columns={"y": "actual"})
    for name, preds in predictions.items():
        comparison[name.lower()] = preds
    comparison.to_csv(DATA_DIR / "forecast_test_comparison.csv", index=False)

    best_model = metrics_df.loc[metrics_df["MAPE"].idxmin(), "model"]
    print(f"\n  Best model: {best_model}")

    print("\n[4/6] Saving charts...")
    plot_test_comparison(test, predictions, FIGURES_DIR / "forecast_vs_actual.png")
    print("  docs/figures/forecast_vs_actual.png")

    print("\n[5/6] Future forecast (90 days) on full history...")
    print("  Fitting Prophet for future...")
    prophet_future = fit_prophet_future(full, FUTURE_DAYS)
    print("  Fitting ARIMA for future...")
    arima_future = fit_arima_future(full, FUTURE_DAYS)

    prophet_future.to_csv(DATA_DIR / "forecast_prophet_future.csv", index=False)
    arima_future.to_csv(DATA_DIR / "forecast_arima_future.csv", index=False)

    # Use Prophet for future business forecast (seasonality + confidence bands)
    # even if naive baseline wins on short test window
    ml_best = "Prophet"
    if metrics_df.set_index("model").loc["ARIMA", "MAPE"] < metrics_df.set_index("model").loc["Prophet", "MAPE"]:
        ml_best = "ARIMA"
    future_df = prophet_future if ml_best == "Prophet" else arima_future
    future_df.to_csv(DATA_DIR / "forecast_future.csv", index=False)
    plot_future_forecast(full, future_df, FIGURES_DIR / "forecast_future_90d.png", ml_best)
    print(f"  data/forecast_future.csv ({ml_best}, {FUTURE_DAYS} days)")
    print(f"  Test-set best: {best_model} (see metrics_comparison.csv)")

    print("\n[6/6] Writing documentation...")
    comparison_md = write_model_comparison(metrics_df, best_model)
    (PROJECT_ROOT / "docs" / "DAY3_model_comparison.md").write_text(comparison_md, encoding="utf-8")

    day3_doc = f"""# Day 3 Complete — Forecasting

## Models run

| Model | Description |
|-------|-------------|
| **Baseline** | Naive: each day = previous day's revenue |
| **ARIMA{ARIMA_ORDER}** | Classical time-series (mandatory) |
| **Prophet** | Seasonal forecast with weekly + yearly patterns |

## Test period metrics

See `data/metrics_comparison.csv` and `docs/DAY3_model_comparison.md`.

**Best on test set (lowest MAPE):** {best_model}  
**Future 90-day forecast file:** {ml_best} (better for seasonality + confidence intervals)

## Output files

| File | Purpose |
|------|---------|
| `data/metrics_comparison.csv` | MAE, RMSE, MAPE for all models |
| `data/forecast_test_comparison.csv` | Actual vs predictions on test set |
| `data/forecast_future.csv` | **90-day ahead** forecast ({ml_best}) |
| `data/forecast_prophet_future.csv` | Prophet 90-day forecast |
| `data/forecast_arima_future.csv` | ARIMA 90-day forecast |
| `docs/figures/forecast_vs_actual.png` | Test period chart |
| `docs/figures/forecast_future_90d.png` | Future forecast chart |

## Re-run

```powershell
cd c:\\Users\\Lenovo\\ecommerce
python python/day3_forecast.py
```

## Next steps (Day 4+)

- Import `sales_fact` + `forecast_future.csv` into **Power BI**
- Build dashboard pages (Executive, Trends, Products, Regional)
- **Streamlit** + GenAI reporting
"""
    (PROJECT_ROOT / "docs" / "DAY3.md").write_text(day3_doc, encoding="utf-8")

    print("\nDone! See docs/DAY3.md and data/metrics_comparison.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
