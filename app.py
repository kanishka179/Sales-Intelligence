import streamlit as st # type: ignore
import plotly.graph_objects as go # type: ignore
import plotly.express as px # type: ignore
import pandas as pd

from data_loader import load_data, filter_data
from analytics import (
    get_kpis, get_monthly_revenue, get_leaderboard,
    get_pipeline_funnel, get_category_breakdown,
)
from forecast import get_forecast_chart_data

st.set_page_config(
    page_title="Sales Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;500;600&family=DM+Mono:wght@300;400&family=DM+Sans:wght@300;400;500&display=swap');

:root {
  --bg:        #0D0F14;
  --surface:   #13161D;
  --surface2:  #1A1E28;
  --surface3:  #222736;
  --border:    #2A2F3E;
  --border2:   #353B4F;
  --text:      #F0EEE8;
  --muted:     #8A8FA8;
  --hint:      #555B72;
  --teal:      #00D4A0;
  --coral:     #FF6B4A;
  --amber:     #F5A623;
  --blue:      #4A9EFF;
}

/* Hide Streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 2rem 2.5rem 2rem 2.5rem !important; max-width: 100% !important; }
[data-testid="stSidebar"] { display: none; }
section[data-testid="stMain"] > div { background: var(--bg); }

/* Global font */
html, body, [class*="css"] {
  font-family: 'DM Sans', sans-serif !important;
  background-color: var(--bg);
  color: var(--text);
}

/* Headings via Playfair */
.serif { font-family: 'Playfair Display', serif !important; }
.mono  { font-family: 'DM Mono', monospace !important; }

/* Plotly chart backgrounds */
.js-plotly-plot .plotly, .js-plotly-plot .plotly bg { background: transparent !important; }

/* KPI metric cards */
[data-testid="metric-container"] {
  background: var(--surface) !important;
  border: 1px solid var(--border) !important;
  border-radius: 12px !important;
  padding: 18px !important;
}
[data-testid="metric-container"] > div { gap: 4px !important; }
[data-testid="stMetricLabel"] > div {
  font-family: 'DM Mono', monospace !important;
  font-size: 11px !important;
  color: var(--muted) !important;
  text-transform: uppercase;
  letter-spacing: 0.06em;
}
[data-testid="stMetricValue"] > div {
  font-family: 'Playfair Display', serif !important;
  font-size: 26px !important;
  color: var(--text) !important;
}
[data-testid="stMetricDelta"] > div {
  font-size: 12px !important;
}

/* Selectbox & inputs */
[data-testid="stSelectbox"] > div > div {
  background: var(--surface2) !important;
  border: 1px solid var(--border2) !important;
  border-radius: 6px !important;
  color: var(--muted) !important;
  font-size: 12px !important;
}

/* Panel card helper */
.panel {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 20px 22px;
  margin-bottom: 0;
}
.panel-title {
  font-size: 13px;
  font-weight: 500;
  color: var(--text);
  margin-bottom: 14px;
  font-family: 'DM Sans', sans-serif;
}
.panel-title .badge {
  display: inline-block;
  font-size: 10px;
  padding: 2px 8px;
  border-radius: 4px;
  margin-left: 8px;
  font-family: 'DM Mono', monospace;
  vertical-align: middle;
}
.badge-teal  { background: rgba(0,212,160,0.10); color: #00D4A0; }
.badge-amber { background: rgba(245,166,35,0.10); color: #F5A623; }

/* Top-line accent strip on KPI cards */
.kpi-teal  { border-top: 2px solid var(--teal)  !important; }
.kpi-coral { border-top: 2px solid var(--coral) !important; }
.kpi-amber { border-top: 2px solid var(--amber) !important; }
.kpi-blue  { border-top: 2px solid var(--blue)  !important; }

/* Leaderboard rows */
.lb-row {
  display: flex; align-items: center; gap: 10px;
  padding: 9px 0; border-bottom: 1px solid var(--border);
}
.lb-row:last-child { border-bottom: none; }
.lb-rank { font-family: 'Playfair Display', serif; font-size: 17px; color: var(--hint); width: 20px; text-align: center; flex-shrink: 0; }
.lb-rank.top { color: var(--teal); }
.avatar {
  width: 28px; height: 28px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 10px; font-weight: 500; flex-shrink: 0;
  border: 1px solid var(--border2);
}
.av-teal  { background: rgba(0,212,160,0.10);  color: #00D4A0; }
.av-blue  { background: rgba(74,158,255,0.10);  color: #4A9EFF; }
.av-amber { background: rgba(245,166,35,0.10);  color: #F5A623; }
.av-coral { background: rgba(255,107,74,0.10);  color: #FF6B4A; }
.av-hint  { background: #222736; color: #8A8FA8; }
.lb-name   { font-size: 12px; color: var(--text); flex: 1; }
.lb-region { font-size: 10px; color: var(--hint); font-family: 'DM Mono', monospace; }
.lb-bar-track { width: 72px; height: 4px; background: var(--surface3); border-radius: 2px; flex-shrink: 0; overflow: hidden; }
.lb-bar-fill  { height: 100%; border-radius: 2px; }
.lb-pct { font-size: 11px; font-family: 'DM Mono', monospace; width: 34px; text-align: right; flex-shrink: 0; }

/* Pipeline stats row */
.pipe-stats { display: grid; grid-template-columns: repeat(3,1fr); gap: 8px; margin-bottom: 16px; }
.pipe-stat { background: var(--surface2); border-radius: 8px; padding: 10px; text-align: center; }
.pipe-stat-val   { font-family: 'Playfair Display', serif; font-size: 19px; color: var(--text); }
.pipe-stat-label { font-size: 10px; color: var(--hint); font-family: 'DM Mono', monospace; margin-top: 2px; letter-spacing: 0.04em; }

/* Activity feed */
.act-item { display: flex; gap: 10px; padding: 8px 0; border-bottom: 1px solid var(--border); }
.act-item:last-child { border-bottom: none; }
.act-dot  { width: 6px; height: 6px; border-radius: 50%; margin-top: 5px; flex-shrink: 0; }
.act-text { font-size: 11px; color: var(--text); line-height: 1.5; }
.act-text span { color: var(--teal); }
.act-time { font-size: 10px; color: var(--hint); margin-top: 1px; font-family: 'DM Mono', monospace; }

/* Quick stats */
.qstat { display: flex; justify-content: space-between; align-items: center; padding: 7px 0; border-bottom: 1px solid var(--border); }
.qstat:last-child { border-bottom: none; }
.qstat-label { font-size: 11px; color: var(--muted); }
.qstat-val   { font-size: 12px; font-family: 'DM Mono', monospace; color: var(--text); }

/* Sidebar panel */
.right-sidebar {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 20px;
  height: 100%;
}
.sidebar-section { margin-bottom: 22px; }
.sidebar-label {
  font-size: 10px; letter-spacing: 0.10em; text-transform: uppercase;
  color: var(--hint); margin-bottom: 10px; font-family: 'DM Mono', monospace;
}
.nav-link {
  display: flex; align-items: center; gap: 9px;
  padding: 8px 10px; font-size: 12px; color: var(--muted);
  border-radius: 6px; margin-bottom: 2px; cursor: pointer;
  transition: all 0.15s;
}
.nav-link:hover { color: var(--text); background: rgba(0,212,160,0.06); }
.nav-link.active { color: var(--teal); background: rgba(0,212,160,0.10); }

/* Status dot */
.status-row { display: flex; align-items: center; gap: 8px; margin-top: 16px; }
.status-dot {
  width: 6px; height: 6px; border-radius: 50%; background: var(--teal);
  box-shadow: 0 0 5px #00D4A0; display: inline-block; flex-shrink: 0;
}
.status-text { font-size: 11px; color: var(--muted); }

/* Category bars */
.cat-row { display: flex; align-items: center; gap: 10px; margin-bottom: 9px; }
.cat-name  { font-size: 12px; color: var(--text); flex: 1; }
.cat-track { width: 90px; height: 4px; background: var(--surface3); border-radius: 2px; flex-shrink: 0; overflow: hidden; }
.cat-fill  { height: 100%; border-radius: 2px; }
.cat-val   { font-size: 11px; color: var(--muted); width: 46px; text-align: right; font-family: 'DM Mono', monospace; flex-shrink: 0; }

/* Top product callout */
.top-product {
  background: rgba(0,212,160,0.08);
  border: 1px solid rgba(0,212,160,0.18);
  border-radius: 8px; padding: 12px; margin-top: 18px;
}
.top-product-name  { font-size: 11px; color: var(--teal); font-family: 'DM Mono', monospace; }
.top-product-val   { font-family: 'Playfair Display', serif; font-size: 20px; color: var(--text); margin-top: 3px; }
.top-product-sub   { font-size: 11px; color: var(--muted); margin-top: 2px; }

/* Forecast legend */
.fc-legend { display: flex; gap: 16px; margin-top: 10px; }
.fc-legend-item { display: flex; align-items: center; gap: 6px; font-size: 11px; color: var(--muted); font-family: 'DM Mono', monospace; }
.fc-legend-line { width: 18px; height: 2px; border-radius: 1px; display: inline-block; }
</style>
""", unsafe_allow_html=True)

# ── Load & filter data ─────────────────────────────────────────────────────────
@st.cache_data(ttl=300)
def cached_load():
    return load_data("data/sales_data.csv")

df_raw = cached_load()

# ── Layout: main content + right panel ────────────────────────────────────────
main_col, right_col = st.columns([4.2, 1], gap="medium")

# ════════════════════════════════════════════════════════════════════════════════
# RIGHT SIDEBAR
# ════════════════════════════════════════════════════════════════════════════════
with right_col:
    st.markdown('<div class="right-sidebar">', unsafe_allow_html=True)

    # Logo / title
    st.markdown("""
    <div style="margin-bottom:20px;padding-bottom:16px;border-bottom:1px solid var(--border)">
      <div style="font-family:'Playfair Display',serif;font-size:16px;font-weight:500;color:var(--text)">Sales Intelligence</div>
      <div style="font-size:10px;color:var(--muted);letter-spacing:0.08em;text-transform:uppercase;margin-top:3px;font-family:'DM Mono',monospace">Q2 · FY 2026</div>
    </div>
    """, unsafe_allow_html=True)

    # Filters
    st.markdown('<div class="sidebar-label">Filters</div>', unsafe_allow_html=True)
    regions    = ["All"] + sorted(df_raw["region"].dropna().unique().tolist())
    categories = ["All"] + sorted(df_raw["category"].dropna().unique().tolist())
    sel_region   = st.selectbox("Region",   regions,    label_visibility="collapsed")
    sel_category = st.selectbox("Category", categories, label_visibility="collapsed")
    quota = st.number_input("Quota / rep ($)", min_value=10_000, max_value=500_000,
                            value=50_000, step=5_000, label_visibility="collapsed")

    df = filter_data(df_raw, sel_region, sel_category)
    kpis = get_kpis(df)

    # Quick stats
    st.markdown('<div style="margin-top:18px;padding-top:16px;border-top:1px solid var(--border)">', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-label">Quick stats</div>', unsafe_allow_html=True)
    funnel_df = get_pipeline_funnel(df)
    pipeline_total = funnel_df["value"].sum()
    at_risk = int(df[df["is_open"] & (df["days_to_close"] > 60)].shape[0])
    new_leads = int(df[df["stage"] == "Prospecting"].shape[0])

    st.markdown(f"""
    <div class="qstat"><span class="qstat-label">Open pipeline</span><span class="qstat-val" style="color:var(--teal)">${pipeline_total/1e6:.1f}M</span></div>
    <div class="qstat"><span class="qstat-label">Quota attained</span><span class="qstat-val">{min(kpis['win_rate']*2.5,100):.0f}%</span></div>
    <div class="qstat"><span class="qstat-label">Deals at risk</span><span class="qstat-val" style="color:var(--coral)">{at_risk}</span></div>
    <div class="qstat"><span class="qstat-label">Avg cycle</span><span class="qstat-val">{int(df['days_to_close'].median())} days</span></div>
    <div class="qstat"><span class="qstat-label">New leads</span><span class="qstat-val" style="color:var(--blue)">+{new_leads} total</span></div>
    </div>
    """, unsafe_allow_html=True)

    # Activity feed
    st.markdown('<div style="margin-top:18px;padding-top:16px;border-top:1px solid var(--border)">', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-label">Recent activity</div>', unsafe_allow_html=True)
    recent = (df[df["is_won"]]
              .sort_values("order_date", ascending=False)
              .head(5))
    colors = ["var(--teal)", "var(--blue)", "var(--amber)", "var(--coral)", "var(--teal)"]
    acts_html = ""
    for i, (_, row) in enumerate(recent.iterrows()):
        c = colors[i % len(colors)]
        acts_html += f"""
        <div class="act-item">
          <div class="act-dot" style="background:{c}"></div>
          <div>
            <div class="act-text"><span>{row['rep_name']}</span> closed {row['sales']:,.0f}</div>
            <div class="act-time">{row['order_date'].strftime('%b %d')} · {row['region']}</div>
          </div>
        </div>"""
    st.markdown(acts_html + "</div>", unsafe_allow_html=True)

    # Status
    st.markdown("""
    <div class="status-row" style="margin-top:18px;padding-top:14px;border-top:1px solid var(--border)">
      <span class="status-dot"></span>
      <span class="status-text">Live · synced now</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════════════════════
# MAIN CONTENT
# ════════════════════════════════════════════════════════════════════════════════
with main_col:

    # ── Page header ───────────────────────────────────────────────────────────
    now = df["order_date"].max()
    st.markdown(f"""
    <div style="margin-bottom:24px">
      <div style="font-family:'Playfair Display',serif;font-size:26px;font-weight:500;color:var(--text)">Overview</div>
      <div style="font-size:12px;color:var(--muted);margin-top:4px;font-family:'DM Mono',monospace">
        Week of {now.strftime('%B %d, %Y')} &nbsp;·&nbsp; region: {sel_region} &nbsp;·&nbsp; category: {sel_category}
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── KPI cards ─────────────────────────────────────────────────────────────
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown('<div class="kpi-teal" style="background:var(--surface);border:1px solid var(--border);border-radius:12px;padding:18px">', unsafe_allow_html=True)
        st.metric("Revenue MTD", f"{kpis['revenue']/1e6:.2f}Cr", f"{kpis['rev_delta']:+.1f}% vs prev month")
        st.markdown('</div>', unsafe_allow_html=True)
    with k2:
        st.markdown('<div class="kpi-coral" style="background:var(--surface);border:1px solid var(--border);border-radius:12px;padding:18px">', unsafe_allow_html=True)
        st.metric("Deals closed", kpis["deals_closed"], f"{kpis['deals_delta']:+d} vs prev month")
        st.markdown('</div>', unsafe_allow_html=True)
    with k3:
        st.markdown('<div class="kpi-amber" style="background:var(--surface);border:1px solid var(--border);border-radius:12px;padding:18px">', unsafe_allow_html=True)
        st.metric("Win rate", f"{kpis['win_rate']:.1f}%", f"{kpis['wr_delta']:+.1f}pts vs prev month")
        st.markdown('</div>', unsafe_allow_html=True)
    with k4:
        st.markdown('<div class="kpi-blue" style="background:var(--surface);border:1px solid var(--border);border-radius:12px;padding:18px">', unsafe_allow_html=True)
        st.metric("Avg deal size", f"{kpis['avg_deal']:,.0f}", f"{kpis['deal_delta']:+,.0f} vs prev month")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("<div style='margin-top:18px'></div>", unsafe_allow_html=True)

    # ── Row: Revenue trend + Category breakdown ────────────────────────────────
    r1, r2 = st.columns([2.2, 1], gap="medium")

    with r1:
        st.markdown('<div class="panel"><div class="panel-title">Monthly revenue <span class="badge badge-teal">YTD</span></div>', unsafe_allow_html=True)
        trend = get_monthly_revenue(df).tail(12)
        colors_bars = ["#00D4A0" if i == len(trend)-1 else "rgba(0,212,160,0.4)"
                       for i in range(len(trend))]
        fig_trend = go.Figure(go.Bar(
            x=trend["month"], y=trend["revenue"],
            marker_color=colors_bars,
            marker_line_width=0,
            hovertemplate="<b>%{x}</b><br>$%{y:,.0f}<extra></extra>",
        ))
        fig_trend.update_layout(
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=0, b=0, l=0, r=0), height=220,
            xaxis=dict(tickfont=dict(family="DM Mono", size=10, color="#555B72"),
                       gridcolor="rgba(0,0,0,0)", showline=False, tickangle=-30),
            yaxis=dict(tickfont=dict(family="DM Mono", size=10, color="#555B72"),
                       gridcolor="#1A1E28", tickformat=".0f", showline=False),
            bargap=0.35,
        )
        st.plotly_chart(fig_trend, use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    with r2:
        st.markdown('<div class="panel"><div class="panel-title">By category</div>', unsafe_allow_html=True)
        cat_df = get_category_breakdown(df)
        max_cat = cat_df["revenue"].max() if len(cat_df) else 1
        cat_colors = ["var(--teal)", "var(--blue)", "var(--amber)", "var(--coral)"]
        bars_html = ""
        for i, row in cat_df.iterrows():
            pct = int(row["revenue"] / max_cat * 100)
            c = cat_colors[int(i) % len(cat_colors)]
            bars_html += f"""
            <div class="cat-row">
              <div class="cat-name">{row['category']}</div>
              <div class="cat-track"><div class="cat-fill" style="width:{pct}%;background:{c}"></div></div>
              <div class="cat-val">{row['revenue']/1e3:.0f}K</div>
            </div>"""

        # Top product
        top_prod = (df[df["is_won"]].groupby("product_name")["sales"]
                    .agg(["sum","count"]).reset_index()
                    .sort_values("sum", ascending=False).iloc[0])
        avg_p = top_prod["sum"] / top_prod["count"]
        st.markdown(f"""
        {bars_html}
        <div class="top-product">
          <div class="top-product-name">{top_prod['product_name']}</div>
          <div class="top-product-val">{top_prod['sum']/1e3:.0f}</div>
          <div class="top-product-sub">{int(top_prod['count'])} deals · {avg_p:,.0f} avg</div>
        </div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<div style='margin-top:18px'></div>", unsafe_allow_html=True)

    # ── Row: Leaderboard + Pipeline ────────────────────────────────────────────
    l1, l2 = st.columns(2, gap="medium")

    with l1:
        st.markdown('<div class="panel"><div class="panel-title">Leaderboard <span class="badge badge-teal">current month</span></div>', unsafe_allow_html=True)
        board = get_leaderboard(df, quota_per_rep=quota)
        av_classes = ["av-teal", "av-blue", "av-amber", "av-hint", "av-coral"]
        bar_colors = ["var(--teal)", "var(--blue)", "var(--amber)", "var(--hint)", "var(--coral)"]
        lb_html = ""
        for i, (_, row) in enumerate(board.head(5).iterrows()):
            initials = "".join([n[0] for n in row["rep_name"].split(".")[-1].strip().split() if n])[:2].upper()
            pct = min(row["quota_pct"], 120)
            bar_w = int(pct / 120 * 100)
            rank_cls = "top" if i < 2 else ""
            col = bar_colors[i % len(bar_colors)]
            lb_html += f"""
            <div class="lb-row">
              <div class="lb-rank {rank_cls}">{i+1}</div>
              <div class="avatar {av_classes[i % len(av_classes)]}">{initials}</div>
              <div style="flex:1">
                <div class="lb-name">{row['rep_name']}</div>
              </div>
              <div class="lb-bar-track"><div class="lb-bar-fill" style="width:{bar_w}%;background:{col}"></div></div>
              <div class="lb-pct" style="color:{col}">{row['quota_pct']:.0f}%</div>
            </div>"""
        st.markdown(lb_html + "</div>", unsafe_allow_html=True)

    with l2:
        st.markdown('<div class="panel"><div class="panel-title">Pipeline funnel <span class="badge badge-amber">${:.1f}Cr total</span></div>'.format(pipeline_total/1e6), unsafe_allow_html=True)
        pipeline_open = int(df[df["is_open"]].shape[0])
        avg_cycle     = int(df["days_to_close"].median())
        st.markdown(f"""
        <div class="pipe-stats">
          <div class="pipe-stat"><div class="pipe-stat-val">{pipeline_open}</div><div class="pipe-stat-label">open deals</div></div>
          <div class="pipe-stat"><div class="pipe-stat-val">{kpis['win_rate']:.0f}%</div><div class="pipe-stat-label">win rate</div></div>
          <div class="pipe-stat"><div class="pipe-stat-val">{avg_cycle}d</div><div class="pipe-stat-label">avg cycle</div></div>
        </div>""", unsafe_allow_html=True)

        order  = ["Prospecting","Qualified","Proposal","Negotiation","Closed Won"]
        alphas = [0.15, 0.25, 0.42, 0.62, 1.0]
        funnel_df2 = get_pipeline_funnel(df)
        max_val = funnel_df2["value"].max() if len(funnel_df2) else 1
        fn_html = ""
        for idx, stage in enumerate(order):
            row2 = funnel_df2[funnel_df2["stage"] == stage]
            if row2.empty: continue
            val   = row2["value"].values[0]
            count = int(row2["count"].values[0])
            pct   = int(val / max_val * 100)
            a     = alphas[idx]
            tc    = "#00D4A0" if a < 0.5 else "#003028"
            fn_html += f"""
            <div style="display:flex;align-items:center;gap:10px;margin-bottom:7px">
              <div style="font-size:10px;color:var(--muted);width:74px;flex-shrink:0;font-family:'DM Mono',monospace">{stage}</div>
              <div style="flex:1;height:20px;background:var(--surface3);border-radius:3px;overflow:hidden">
                <div style="width:{pct}%;height:100%;background:rgba(0,212,160,{a});border-radius:3px;display:flex;align-items:center;padding-left:8px">
                  <span style="font-size:10px;font-weight:500;color:{tc};white-space:nowrap;font-family:'DM Mono',monospace">{val/1e3:.0f}K</span>
                </div>
              </div>
              <div style="font-size:10px;color:var(--hint);width:26px;text-align:right;font-family:'DM Mono',monospace">{count}</div>
            </div>"""
        st.markdown(fn_html + "</div>", unsafe_allow_html=True)

    st.markdown("<div style='margin-top:18px'></div>", unsafe_allow_html=True)

    # ── Forecast ───────────────────────────────────────────────────────────────
    st.markdown('<div class="panel"><div class="panel-title">8-week revenue forecast <span class="badge badge-teal">Prophet · 80% CI</span></div>', unsafe_allow_html=True)
    with st.spinner(""):
        try:
            fcast  = get_forecast_chart_data(df)
            cutoff = df["order_date"].max()
            actual = fcast[fcast["actual"].notna()]
            future = fcast[fcast["ds"] > cutoff]

            fig_fc = go.Figure()
            # CI band
            fig_fc.add_trace(go.Scatter(
                x=pd.concat([future["ds"], future["ds"].iloc[::-1]]),
                y=pd.concat([future["yhat_upper"], future["yhat_lower"].iloc[::-1]]),
                fill="toself", fillcolor="rgba(245,166,35,0.10)",
                line=dict(color="rgba(0,0,0,0)"), name="80% CI", hoverinfo="skip",
            ))
            # Actual
            fig_fc.add_trace(go.Scatter( # type: ignore
                x=actual["ds"], y=actual["actual"],
                name="Actual", line=dict(color="#00D4A0", width=2),
                hovertemplate="<b>%{x|%b %d}</b><br>$%{y:,.0f}<extra></extra>",
            ))
            # Forecast
            fig_fc.add_trace(go.Scatter(
                x=fcast["ds"], y=fcast["yhat"],
                name="Forecast", line=dict(color="#F5A623", width=2, dash="dash"),
                hovertemplate="<b>%{x|%b %d}</b><br>$%{y:,.0f}<extra></extra>",
            ))
            fig_fc.add_vline(x=cutoff, line_dash="dot", line_color="#2A2F3E",
                             annotation_text="today",
                             annotation_font=dict(color="#555B72", size=10))
            fig_fc.update_layout(
                plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                margin=dict(t=0, b=0, l=0, r=0), height=240,
                xaxis=dict(tickfont=dict(family="DM Mono", size=10, color="#555B72"),
                           gridcolor="rgba(0,0,0,0)", showline=False),
                yaxis=dict(tickfont=dict(family="DM Mono", size=10, color="#555B72"),
                           gridcolor="#1A1E28", tickformat="$,.0f", showline=False),
                legend=dict(orientation="h", y=1.12, font=dict(family="DM Mono", size=10, color="#8A8FA8")),
                hovermode="x unified",
            )
            st.plotly_chart(fig_fc, use_container_width=True, config={"displayModeBar": False})

            next4 = future.head(4)
            lo, hi = int(next4["yhat_lower"].sum()), int(next4["yhat_upper"].sum())
            st.markdown(f"""
            <div style="font-size:11px;color:var(--muted);font-family:'DM Mono',monospace;margin-top:-6px">
              4-week projection &nbsp;·&nbsp;
              <span style="color:var(--amber)">${lo:,} – ${hi:,}</span>
            </div>""", unsafe_allow_html=True)
        except Exception as e:
            st.warning(f"Forecast unavailable: {e}")

    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown("""
    <div style="margin-top:24px;font-size:11px;color:var(--hint);font-family:'DM Mono',monospace;text-align:center">
      Sales Intelligence · Streamlit + Prophet + Plotly
    </div>""", unsafe_allow_html=True)
