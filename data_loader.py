import pandas as pd
from pathlib import Path


def load_data(filepath: str = "data/sales_data.csv") -> pd.DataFrame:
    """Load and clean sales CSV. Swap this function body for a DB query
    if you connect to Postgres / Salesforce later."""
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Data file not found: {filepath}")

    df = pd.read_csv(path, parse_dates=["order_date"])
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

    # Normalise types
    df["sales"]   = pd.to_numeric(df["sales"],   errors="coerce").fillna(0)
    df["profit"]  = pd.to_numeric(df["profit"],  errors="coerce").fillna(0)
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce").fillna(1).astype(int)

    # Derived columns
    df["month"]   = df["order_date"].dt.to_period("M").astype(str)
    df["week"]    = df["order_date"].dt.to_period("W").astype(str)
    df["year"]    = df["order_date"].dt.year
    df["margin"]  = (df["profit"] / df["sales"].replace(0, 1) * 100).round(1)
    df["is_won"]  = df["stage"] == "Closed Won"
    df["is_lost"] = df["stage"] == "Closed Lost"
    df["is_open"] = ~df["stage"].isin(["Closed Won", "Closed Lost"])

    return df


def filter_data(df: pd.DataFrame, region: str = "All", category: str = "All") -> pd.DataFrame:
    if region != "All":
        df = df[df["region"] == region]
    if category != "All":
        df = df[df["category"] == category]
    return df
