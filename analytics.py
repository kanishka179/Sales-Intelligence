import pandas as pd
import numpy as np


# KPI summary 

def get_kpis(df: pd.DataFrame) -> dict:
    """Top-level KPIs for the current month vs previous month."""
    now   = df["order_date"].max()
    cur_m = now.to_period("M")
    prv_m = cur_m - 1

    cur = df[df["order_date"].dt.to_period("M") == cur_m]
    prv = df[df["order_date"].dt.to_period("M") == prv_m]

    def safe_pct(a, b):
        return round((a - b) / b * 100, 1) if b else 0.0

    rev_cur   = cur["sales"].sum()
    rev_prv   = prv["sales"].sum()
    deals_cur = int(cur["is_won"].sum())
    deals_prv = int(prv["is_won"].sum())

    closed_cur = cur[cur["stage"].isin(["Closed Won", "Closed Lost"])]
    closed_prv = prv[prv["stage"].isin(["Closed Won", "Closed Lost"])]
    wr_cur = closed_cur["is_won"].mean() * 100 if len(closed_cur) else 0
    wr_prv = closed_prv["is_won"].mean() * 100 if len(closed_prv) else 0

    won_cur = cur[cur["is_won"]]
    won_prv = prv[prv["is_won"]]
    avg_cur = won_cur["sales"].mean() if len(won_cur) else 0
    avg_prv = won_prv["sales"].mean() if len(won_prv) else 0

    return {
        "revenue":      round(rev_cur, 2),
        "rev_delta":    safe_pct(rev_cur, rev_prv),
        "deals_closed": deals_cur,
        "deals_delta":  deals_cur - deals_prv,
        "win_rate":     round(wr_cur, 1),
        "wr_delta":     round(wr_cur - wr_prv, 1),
        "avg_deal":     round(avg_cur, 2),
        "deal_delta":   round(avg_cur - avg_prv, 2),
    }


# Revenue trend 

def get_monthly_revenue(df: pd.DataFrame) -> pd.DataFrame:
    trend = (
        df.groupby("month")["sales"]
        .sum()
        .reset_index()
        .rename(columns={"sales": "revenue"})
    )
    trend["revenue"] = trend["revenue"].round(2)
    return trend.sort_values("month")


# Rep leaderboard 

def get_leaderboard(df: pd.DataFrame, quota_per_rep: float = 50_000) -> pd.DataFrame:
    now   = df["order_date"].max()
    cur_m = now.to_period("M")
    cur   = df[df["order_date"].dt.to_period("M") == cur_m]

    board = (
        cur[cur["is_won"]]
        .groupby("rep_name")
        .agg(
            revenue=("sales", "sum"),
            deals=("order_id", "count"),
            avg_deal=("sales", "mean"),
        )
        .reset_index()
    )
    board["quota_pct"] = (board["revenue"] / quota_per_rep * 100).round(1)
    board["avg_deal"]  = board["avg_deal"].round(0)
    board["revenue"]   = board["revenue"].round(0)
    return board.sort_values("quota_pct", ascending=False).reset_index(drop=True)


# Pipeline funnel 

def get_pipeline_funnel(df: pd.DataFrame) -> pd.DataFrame:
    order = ["Prospecting", "Qualified", "Proposal", "Negotiation", "Closed Won"]
    funnel = (
        df[df["stage"].isin(order)]
        .groupby("stage")
        .agg(value=("sales", "sum"), count=("order_id", "count"))
        .reindex(order)
        .reset_index()
    )
    funnel["value"] = funnel["value"].round(0)
    return funnel


# ── Revenue by category ────────────────────────────────────────────────────────

def get_category_breakdown(df: pd.DataFrame) -> pd.DataFrame:
    now   = df["order_date"].max()
    cur_m = now.to_period("M")
    cur   = df[df["order_date"].dt.to_period("M") == cur_m]
    breakdown = (
        cur.groupby("category")["sales"]
        .sum()
        .reset_index()
        .rename(columns={"sales": "revenue"})
        .sort_values("revenue", ascending=False)
    )
    breakdown["revenue"] = breakdown["revenue"].round(0)
    return breakdown
