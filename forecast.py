import pandas as pd
from prophet import Prophet
import warnings
warnings.filterwarnings("ignore")


def run_forecast(df: pd.DataFrame, periods: int = 8) -> pd.DataFrame:
    """
    Fit a Prophet model on weekly revenue and return
    a forecast DataFrame with columns: ds, yhat, yhat_lower, yhat_upper.
    """
    weekly = (
        df.groupby(df["order_date"].dt.to_period("W").apply(lambda p: p.start_time))["sales"]
        .sum()
        .reset_index()
    )
    weekly.columns = ["ds", "y"]
    weekly = weekly[weekly["y"] > 0].copy()

    if len(weekly) < 8:
        raise ValueError("Not enough data for forecasting (need ≥ 8 weekly points).")

    model = Prophet(
        weekly_seasonality=True,
        yearly_seasonality=True,
        changepoint_prior_scale=0.15,
        interval_width=0.80,
    )
    model.fit(weekly)

    future = model.make_future_dataframe(periods=periods, freq="W")
    forecast = model.predict(future)

    forecast["yhat"]       = forecast["yhat"].clip(lower=0).round(0)
    forecast["yhat_lower"] = forecast["yhat_lower"].clip(lower=0).round(0)
    forecast["yhat_upper"] = forecast["yhat_upper"].round(0)

    return forecast[["ds", "yhat", "yhat_lower", "yhat_upper"]]


def get_forecast_chart_data(df: pd.DataFrame) -> dict:
    """Returns actuals + forecast merged for Plotly charting."""
    weekly_actual = (
        df.groupby(df["order_date"].dt.to_period("W").apply(lambda p: p.start_time))["sales"]
        .sum()
        .reset_index()
    )
    weekly_actual.columns = ["ds", "actual"]
    weekly_actual["actual"] = weekly_actual["actual"].round(0)

    forecast = run_forecast(df, periods=8)
    merged = pd.merge(forecast, weekly_actual, on="ds", how="left")
    return merged
