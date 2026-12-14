"""
Crude, Rupee & Nifty Correlation Dashboard
Investment Committee Decision Support Tool (Apr 2016 – Dec 2026)
"""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# Page Config & Styling
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Crude, Rupee & Nifty Correlation Dashboard",
    page_icon="🛢️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .headline-box {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        color: #f8fafc;
        padding: 1.25rem 1.5rem;
        border-radius: 10px;
        border-left: 6px solid #38bdf8;
        margin-bottom: 1rem;
    }
    .headline-tag {
        color: #38bdf8;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        margin-bottom: 0.3rem;
    }
    .headline-text {
        font-size: 1.12rem;
        line-height: 1.48;
        font-weight: 500;
        margin: 0;
    }
    .sub-caption {
        color: #cbd5e1;
        font-size: 0.88rem;
        margin-top: 0.45rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

BASE_DIR = Path(__file__).resolve().parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
ANALYSIS_DIR = PROCESSED_DIR / "analysis"

ASSET_LABELS = {
    "brent_usd": "Brent (USD)",
    "usdinr": "USD/INR",
    "brent_inr": "Brent (INR)",
    "nifty50": "Nifty 50",
    "nifty500": "Nifty 500",
}
ASSETS = ["brent_usd", "usdinr", "brent_inr", "nifty50", "nifty500"]


# ---------------------------------------------------------------------------
# Data Loaders (Cached)
# ---------------------------------------------------------------------------
@st.cache_data
def load_all_data() -> dict:
    prices = pd.read_csv(PROCESSED_DIR / "aligned_prices.csv", parse_dates=["Date"]).set_index("Date")
    daily = pd.read_csv(PROCESSED_DIR / "returns_daily.csv", parse_dates=["Date"]).set_index("Date")
    weekly = pd.read_csv(PROCESSED_DIR / "returns_weekly.csv", parse_dates=["Period_End"]).set_index("Period_End")
    monthly = pd.read_csv(PROCESSED_DIR / "returns_monthly.csv", parse_dates=["Period_End"]).set_index("Period_End")
    annual = pd.read_csv(PROCESSED_DIR / "returns_annual.csv", parse_dates=["Period_End"]).set_index("Period_End")

    roll = pd.read_csv(ANALYSIS_DIR / "rolling_correlations.csv", parse_dates=["Date"]).set_index("Date")
    roll_summary = pd.read_csv(ANALYSIS_DIR / "rolling_summary.csv")
    lead_lag = pd.read_csv(ANALYSIS_DIR / "lead_lag_daily.csv")
    granger = pd.read_csv(ANALYSIS_DIR / "granger_causality.csv")
    betas = pd.read_csv(ANALYSIS_DIR / "betas_regressions.csv")
    regimes = pd.read_csv(ANALYSIS_DIR / "regime_analysis.csv")
    events = pd.read_csv(ANALYSIS_DIR / "events_timeline.csv", parse_dates=["event_date"])
    oos_preds = pd.read_csv(ANALYSIS_DIR / "oos_predictions.csv", parse_dates=["Period_End"]).set_index("Period_End")

    with open(ANALYSIS_DIR / "oos_model_results.json", "r", encoding="utf-8") as f:
        oos_summary = json.load(f)
    with open(ANALYSIS_DIR / "join_sensitivity.json", "r", encoding="utf-8") as f:
        join_sens = json.load(f)

    return {
        "prices": prices,
        "daily": daily,
        "weekly": weekly,
        "monthly": monthly,
        "annual": annual,
        "roll": roll,
        "roll_summary": roll_summary,
        "lead_lag": lead_lag,
        "granger": granger,
        "betas": betas,
        "regimes": regimes,
        "events": events,
        "oos_preds": oos_preds,
        "oos_summary": oos_summary,
        "join_sens": join_sens,
    }


data = load_all_data()
prices = data["prices"]
min_date = prices.index.min().date()
max_date = prices.index.max().date()

# ---------------------------------------------------------------------------
# Sidebar Drill-Down Filters
# ---------------------------------------------------------------------------
st.sidebar.title("Dashboard Controls")
st.sidebar.caption("Filter horizon, date window, crude currency basis, and equity index.")

date_range = st.sidebar.date_input(
    "Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_dt, end_dt = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
else:
    start_dt, end_dt = pd.Timestamp(min_date), pd.Timestamp(max_date)

freq = st.sidebar.selectbox("Return Frequency (Heatmap & Scatter)", ["Weekly", "Daily", "Monthly", "Annual"], index=0)
corr_method = st.sidebar.radio("Correlation Method", ["pearson", "spearman"], format_func=str.title, horizontal=True)
crude_choice = st.sidebar.radio(
    "Crude Basis",
    ["brent_usd", "brent_inr"],
    format_func=lambda x: "Brent in USD (BZ=F)" if x == "brent_usd" else "Brent in INR (BZ=F × INR=X)",
)
equity_choice = st.sidebar.radio(
    "Primary Equity Index",
    ["nifty50", "nifty500"],
    format_func=lambda x: "Nifty 50 (Large Cap)" if x == "nifty50" else "Nifty 500 (Broad Market)",
)
roll_window = st.sidebar.radio("Rolling Correlation Window", [60, 180], format_func=lambda w: f"{w}-Day Trailing", horizontal=True)
show_events = st.sidebar.checkbox("Show Macro Event Markers on Timeline", value=True)

st.sidebar.divider()
st.sidebar.markdown(
    f"**Data Coverage:** {min_date} to {max_date}  \n"
    f"**Aligned Trading Days:** {len(prices):,}  \n"
    "**Basis:** Price Return Indices (`^NSEI`, `^CRSLDX`)"
)

# ---------------------------------------------------------------------------
# Top Title & Headline Insight Banner
# ---------------------------------------------------------------------------
st.title("Crude Oil, USD/INR & Indian Equities: Stability, Regimes & Hedging Signals")

st.markdown(
    """
    <div class="headline-box">
      <div class="headline-tag">Headline Investment Committee Finding</div>
      <p class="headline-text">
        <strong>USD/INR is Indian equities' only stable 10-year macro anchor</strong> (weekly <code>r = -0.36</code>, <code>R² = 12.7%</code>, <code>p &lt; 0.0001</code>),
        while Brent crude's near-zero 10-year average (<code>r = +0.04</code>) hides violent regime flips—from <strong><code>+0.70</code></strong> in the 2020 COVID demand shock
        to <strong><code>-0.58</code></strong> (Nifty 500) in mid-2026 supply turmoil, when sharp crude spikes (<code>&gt;+5%/wk</code>) drive crude-in-INR correlation to <strong><code>-0.33</code></strong>.
      </p>
      <div class="sub-caption">
        Actionable implication: Hedge currency exposure systematically via USD/INR; treat Brent as a <em>non-linear regime trigger</em> rather than a static equity beta, and monitor Nifty 500 breadth where recent negative oil sensitivity is ~70% stronger than Nifty 50.
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Key Metrics Strip (Latest Levels, YTD %, Rolling vs 10Y Avg, Betas)
# ---------------------------------------------------------------------------
latest_row = prices.iloc[-1]
end_2025_row = prices.loc[: "2025-12-31"].iloc[-1]

st.subheader("1. Key Market Metrics & Macro Sensitivities")
c1, c2, c3, c4, c5 = st.columns(5)
kpi_specs = [
    (c1, "Brent Crude (USD)", latest_row["brent_usd"], end_2025_row["brent_usd"], "${:,.2f}/bbl"),
    (c2, "USD / INR", latest_row["usdinr"], end_2025_row["usdinr"], "₹{:,.2f}"),
    (c3, "Brent Crude (INR)", latest_row["brent_inr"], end_2025_row["brent_inr"], "₹{:,.0f}/bbl"),
    (c4, "Nifty 50", latest_row["nifty50"], end_2025_row["nifty50"], "{:,.0f}"),
    (c5, "Nifty 500", latest_row["nifty500"], end_2025_row["nifty500"], "{:,.0f}"),
]
for col_obj, title, cur, prev, fmt in kpi_specs:
    ytd_pct = (cur / prev - 1) * 100
    col_obj.metric(
        label=f"{title} ({max_date})",
        value=fmt.format(cur),
        delta=f"{ytd_pct:+.2f}% YTD (2026)",
        delta_color="inverse" if "USD / INR" in title or "Brent" in title else "normal",
    )

# Second KPI row: Current 60d vs 10Y Avg & Weekly Betas
rs = data["roll_summary"]
rs_crude = rs[(rs["equity"] == equity_choice) & (rs["macro"] == crude_choice) & (rs["window_days"] == 60)].iloc[0]
rs_fx = rs[(rs["equity"] == equity_choice) & (rs["macro"] == "usdinr") & (rs["window_days"] == 60)].iloc[0]
betas_w = data["betas"][(data["betas"]["frequency"] == "weekly") & (data["betas"]["equity"] == equity_choice)]
beta_fx = betas_w[betas_w["regressor"] == "usdinr"].iloc[0]
beta_crude = betas_w[betas_w["regressor"] == crude_choice].iloc[0]

k1, k2, k3, k4 = st.columns(4)
k1.metric(
    label=f"60d Corr ({ASSET_LABELS[equity_choice]} vs {ASSET_LABELS[crude_choice]})",
    value=f"{rs_crude['latest_corr']:+.3f}",
    delta=f"10Y daily avg: {rs_crude['full_sample_corr']:+.3f}",
    delta_color="off",
)
k2.metric(
    label=f"60d Corr ({ASSET_LABELS[equity_choice]} vs USD/INR)",
    value=f"{rs_fx['latest_corr']:+.3f}",
    delta=f"10Y daily avg: {rs_fx['full_sample_corr']:+.3f} (neg {rs_fx['pct_negative_days']:.0f}% of days)",
    delta_color="off",
)
k3.metric(
    label=f"Weekly Beta to USD/INR ({ASSET_LABELS[equity_choice]})",
    value=f"{beta_fx['beta']:+.2f}",
    delta=f"R² = {beta_fx['r2']*100:.1f}% | p = {beta_fx['p_value']:.4f}",
    delta_color="off",
)
k4.metric(
    label=f"Weekly Beta to {ASSET_LABELS[crude_choice]} ({ASSET_LABELS[equity_choice]})",
    value=f"{beta_crude['beta']:+.3f}",
    delta=f"R² = {beta_crude['r2']*100:.2f}% (10Y avg masks regime flips)",
    delta_color="off",
)

st.divider()

# ---------------------------------------------------------------------------
# Section 2: Correlation Heatmap + Lead-Lag Chart
# ---------------------------------------------------------------------------
freq_map = {"Daily": data["daily"], "Weekly": data["weekly"], "Monthly": data["monthly"], "Annual": data["annual"]}
ret_df = freq_map[freq].loc[start_dt:end_dt]

col_left, col_right = st.columns([1, 1.15])

with col_left:
    st.subheader(f"2. {freq} Return Correlation Matrix ({corr_method.title()})")
    log_cols = [f"log_{a}" for a in ASSETS]
    if len(ret_df) < 3:
        st.warning("Select a wider date range with at least 3 observations for this frequency.")
    else:
        cmat = ret_df[log_cols].corr(method=corr_method)
        labels = [ASSET_LABELS[a] for a in ASSETS]
        cmat.index = labels
        cmat.columns = labels
        fig_hm = px.imshow(
            cmat,
            text_auto=".2f",
            zmin=-1,
            zmax=1,
            color_continuous_scale="RdBu",
            aspect="auto",
        )
        fig_hm.update_layout(
            height=420,
            margin=dict(l=10, r=10, t=30, b=10),
            coloraxis_colorbar=dict(title="r"),
        )
        st.plotly_chart(fig_hm, width="stretch")
        st.caption(
            f"Computed on {len(ret_df):,} {freq.lower()} log-return observations "
            f"({ret_df.index.min().date()} to {ret_df.index.max().date()}). "
            "Notice how price levels falsely inflate USD/INR correlation to +0.91, whereas returns reveal the true inverse link."
        )

with col_right:
    st.subheader(f"3. Daily Lead-Lag Cross-Correlation ({ASSET_LABELS[equity_choice]})")
    ll = data["lead_lag"]
    ll_sub = ll[(ll["equity"] == equity_choice) & (ll["macro"].isin([crude_choice, "usdinr"]))]
    ci_95 = 1.96 / np.sqrt(len(data["daily"]))

    fig_ll = go.Figure()
    for mac, color in [(crude_choice, "#0284c7"), ("usdinr", "#dc2626")]:
        sub = ll_sub[ll_sub["macro"] == mac]
        fig_ll.add_trace(
            go.Bar(
                x=sub["lag_days"],
                y=sub["corr"],
                name=f"{ASSET_LABELS[mac]}[t-k] vs {ASSET_LABELS[equity_choice]}[t]",
                marker_color=color,
                opacity=0.85,
            )
        )
    fig_ll.add_hline(y=ci_95, line_dash="dash", line_color="#64748b", annotation_text="+95% CI")
    fig_ll.add_hline(y=-ci_95, line_dash="dash", line_color="#64748b", annotation_text="-95% CI")
    fig_ll.add_vline(x=0, line_dash="dot", line_color="#0f172a")
    fig_ll.update_layout(
        barmode="group",
        height=420,
        margin=dict(l=10, r=10, t=30, b=10),
        xaxis_title="Lag k (days) | k > 0: Macro leads Equity (k=+1 is Brent[t-1] → Nifty[t]) | k < 0: Equity leads Macro",
        yaxis_title="Daily Log-Return Correlation",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
    )
    st.plotly_chart(fig_ll, width="stretch")

    g_sub = data["granger"][
        (data["granger"]["lag"] == 1)
        & (data["granger"]["direction"].isin([f"{crude_choice} -> {equity_choice}", f"{equity_choice} -> {crude_choice}", f"usdinr -> {equity_choice}", f"{equity_choice} -> usdinr"]))
    ]
    g_text = " | ".join(f"{r['direction']}: p={r['p_value']:.4f}" for _, r in g_sub.iterrows())
    st.caption(
        f"**Lag +1 Clock Sequence:** Brent settles ~01:00 IST before NSE opens, creating a significant Lag +1 spillover "
        f"(`Granger lag-1`: {g_text}). Strong `k=-1` (`Nifty[t] → FX[t+1]`) reflects Yahoo `INR=X`'s 05:30 IST daily snapshot."
    )

st.divider()

# ---------------------------------------------------------------------------
# Section 3: 10-Year Rolling Correlation Timeline with Verified Events
# ---------------------------------------------------------------------------
st.subheader(f"4. {roll_window}-Day Rolling Correlation Over Time (With Verified Macro Events)")

roll_filtered = data["roll"].loc[start_dt:end_dt]
events_filtered = data["events"][
    (data["events"]["event_date"] >= start_dt) & (data["events"]["event_date"] <= end_dt)
]

fig_roll = go.Figure()
col_n50_crude = f"roll{roll_window}_nifty50_vs_{crude_choice}"
col_n500_crude = f"roll{roll_window}_nifty500_vs_{crude_choice}"
col_eq_fx = f"roll{roll_window}_{equity_choice}_vs_usdinr"

fig_roll.add_trace(
    go.Scatter(
        x=roll_filtered.index,
        y=roll_filtered[col_n50_crude],
        name=f"Nifty 50 vs {ASSET_LABELS[crude_choice]} ({roll_window}d)",
        line=dict(color="#0284c7", width=2),
    )
)
fig_roll.add_trace(
    go.Scatter(
        x=roll_filtered.index,
        y=roll_filtered[col_n500_crude],
        name=f"Nifty 500 vs {ASSET_LABELS[crude_choice]} ({roll_window}d)",
        line=dict(color="#7c3aed", width=1.6, dash="dot"),
    )
)
fig_roll.add_trace(
    go.Scatter(
        x=roll_filtered.index,
        y=roll_filtered[col_eq_fx],
        name=f"{ASSET_LABELS[equity_choice]} vs USD/INR ({roll_window}d)",
        line=dict(color="#dc2626", width=1.8),
    )
)
fig_roll.add_hline(y=0, line_color="#475569", line_width=1)

if show_events and not events_filtered.empty:
    for idx_ev, ev in events_filtered.iterrows():
        ev_dt = ev["event_date"]
        if ev_dt in roll_filtered.index:
            y_val = roll_filtered.loc[ev_dt, col_n50_crude]
        else:
            y_val = 0.0
        fig_roll.add_vline(x=ev_dt, line_dash="dash", line_color="rgba(100,116,139,0.45)")
        # Stagger label positions slightly for readability
        y_pos = 0.78 if idx_ev % 2 == 0 else -0.72
        fig_roll.add_annotation(
            x=ev_dt,
            y=y_pos,
            text=ev["event"].split(" & ")[0][:24],
            showarrow=False,
            textangle=-35,
            font=dict(size=10, color="#334155"),
            bgcolor="rgba(255,255,255,0.75)",
        )
    fig_roll.add_trace(
        go.Scatter(
            x=events_filtered["event_date"],
            y=[
                roll_filtered.loc[d, col_n50_crude] if d in roll_filtered.index else 0.0
                for d in events_filtered["event_date"]
            ],
            mode="markers",
            name="Verified Macro Event",
            marker=dict(size=9, color="#f59e0b", symbol="diamond", line=dict(color="#0f172a", width=1)),
            customdata=events_filtered[["event", "category", "brent_1m_chg_pct", "usdinr_1m_chg_pct", "nifty50_1m_chg_pct", "mechanism"]],
            hovertemplate=(
                "<b>%{customdata[0]}</b> (%{x|%Y-%m-%d})<br>"
                "Category: %{customdata[1]}<br>"
                "1M Moves → Brent: %{customdata[2]:+.1f}% | FX: %{customdata[3]:+.1f}% | Nifty50: %{customdata[4]:+.1f}%<br>"
                "<i>%{customdata[5]}</i><extra></extra>"
            ),
        )
    )

fig_roll.update_layout(
    height=460,
    margin=dict(l=10, r=10, t=30, b=10),
    yaxis=dict(range=[-0.88, 0.92], title=f"{roll_window}-Day Trailing Correlation"),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
)
st.plotly_chart(fig_roll, width="stretch")

with st.expander("View Verified Macro Event Audit Table (AI-Assisted & Checked Against Data)"):
    st.dataframe(
        events_filtered[
            [
                "event_date",
                "event",
                "category",
                "brent_1m_chg_pct",
                "usdinr_1m_chg_pct",
                "nifty50_1m_chg_pct",
                "roll60_brent_usd_n50",
                "roll60_brent_usd_n500",
                "roll60_usdinr_n50",
                "mechanism",
            ]
        ],
        width="stretch",
        hide_index=True,
    )

st.divider()

# ---------------------------------------------------------------------------
# Section 4: Drill-Down Tabs (Regimes | USD vs INR & Nifty 50 vs 500 | OOS AI)
# ---------------------------------------------------------------------------
st.subheader("5. Deep-Dive Diagnostics: Regimes, Nifty 50 vs. 500 & Out-of-Sample AI Check")
tab_reg, tab_decomp, tab_ai = st.tabs(
    ["Macro & Shock Regimes", "USD vs. INR & Nifty 50 vs. 500", "Out-of-Sample AI Stress & Regime Check"]
)

with tab_reg:
    reg_w = data["regimes"][(data["regimes"]["frequency"] == "weekly") & (data["regimes"]["equity"] == equity_choice)]
    c_r1, c_r2 = st.columns(2)
    with c_r1:
        shock_df = reg_w[reg_w["regime_group"] == "Crude Shock"]
        fig_shock = px.bar(
            shock_df,
            x="regime",
            y="corr",
            color="macro",
            barmode="group",
            title=f"Weekly Correlation During Sharp Crude Moves ({ASSET_LABELS[equity_choice]})",
            labels={"corr": "Weekly Correlation", "regime": "Weekly Brent Regime"},
            color_discrete_map={"brent_usd": "#0284c7", "usdinr": "#dc2626", "brent_inr": "#0f766e"},
        )
        fig_shock.add_hline(y=0, line_color="#475569")
        fig_shock.update_layout(height=380)
        st.plotly_chart(fig_shock, width="stretch")
    with c_r2:
        era_df = reg_w[reg_w["regime_group"] == "Macro Era"]
        fig_era = px.bar(
            era_df,
            x="regime",
            y="corr",
            color="macro",
            barmode="group",
            title=f"Structural Shift Across Macro Eras ({ASSET_LABELS[equity_choice]})",
            labels={"corr": "Weekly Correlation", "regime": "Era"},
            color_discrete_map={"brent_usd": "#0284c7", "usdinr": "#dc2626", "brent_inr": "#0f766e"},
        )
        fig_era.add_hline(y=0, line_color="#475569")
        fig_era.update_layout(height=380)
        st.plotly_chart(fig_era, width="stretch")

    st.dataframe(
        reg_w[["regime_group", "regime", "n_obs", "macro", "corr", "p_value", "beta", "mean_eq_ret_pct", "mean_mac_ret_pct"]],
        width="stretch",
        hide_index=True,
    )

with tab_decomp:
    st.markdown(
        """
        **Why does `Brent_INR` look worse than `USD/INR` over the full 10 years, yet outperform `Brent_USD` during oil spikes?**
        - In log returns, `log(Brent_INR) = log(Brent_USD) + log(USD/INR)` forces equal 1:1 weight on crude (~35% annual vol) and FX (~5% annual vol).
        - In normal markets, crude's 7× larger daily noise swamps the steady `-1.09` rupee beta inside `Brent_INR`.
        - During `>+5%/wk` supply shocks and the **2024–2026** era, oil spikes and rupee weakness reinforce each other—making `Brent_INR` (`r = -0.394` in 2024–26) sharper than `Brent_USD` (`r = -0.369`), with **Nifty 500** showing ~70% higher current 60d sensitivity (`-0.237` vs `-0.140`).
        """
    )
    b_sub = data["betas"][data["betas"]["frequency"].isin(["weekly", "daily", "daily_lag1"])]
    st.dataframe(b_sub, width="stretch", hide_index=True)

with tab_ai:
    oos = data["oos_summary"]
    sp = oos["split"]
    st.markdown(
        f"**Strictly Chronological Out-of-Sample Evaluation (Zero Data Leakage):** "
        f"Models trained on `{sp['train_start']} → {sp['train_end']}` ({sp['train_weeks']} weeks) and tested unseen on "
        f"`{sp['test_start']} → {sp['test_end']}` ({sp['test_weeks']} weeks) using strictly lagged features (`<= t-1`)."
    )
    m1, m2, m3 = st.columns(3)
    m1.metric(
        "Test A: Next-Week Direction (RF ROC-AUC)",
        f"{oos['test_a_direction']['rf_macro_eq']['roc_auc']:.3f}",
        delta=f"Accuracy {oos['test_a_direction']['rf_macro_eq']['accuracy']*100:.1f}% vs Naive {oos['test_a_direction']['naive_always_up_acc']*100:.1f}% (No alpha)",
        delta_color="off",
    )
    m2.metric(
        "Test B: Stress Regime (Equity-Vol Baseline AUC)",
        f"{oos['test_b_stress_regime']['baseline_equity_vol_only_logreg']['roc_auc']:.3f}",
        delta="Volatility clusters strongly; linear macro adds noise",
        delta_color="off",
    )
    m3.metric(
        "Test B: Stress Regime (Macro+Eq RF Bal. Acc)",
        f"{oos['test_b_stress_regime']['macro_plus_equity_rf']['balanced_accuracy']*100:.1f}%",
        delta=f"F1 = {oos['test_b_stress_regime']['macro_plus_equity_rf']['f1']:.3f} (vs Baseline {oos['test_b_stress_regime']['baseline_equity_vol_only_logreg']['f1']:.3f})",
        delta_color="off",
    )

    st.markdown("**Test C — Unsupervised Macro Regime Detection (GMM Fit on 2016–2022 Only → Applied Unseen to 2023–2026)**")
    st.dataframe(pd.DataFrame(oos["test_c_gmm_oos_regimes"]), width="stretch", hide_index=True)

    oos_p = data["oos_preds"]
    fig_oos = go.Figure()
    fig_oos.add_trace(
        go.Scatter(
            x=oos_p.index,
            y=oos_p["pred_stress_prob_rf"],
            name="Predicted Next-Week Equity Stress Probability (RF, OOS)",
            line=dict(color="#ea580c", width=2),
        )
    )
    fig_oos.add_trace(
        go.Scatter(
            x=oos_p.index,
            y=oos_p["target_n50_vol"],
            name="Actual Next-Week Realized Annualized Vol",
            line=dict(color="#334155", width=1.4),
            yaxis="y2",
        )
    )
    fig_oos.update_layout(
        height=350,
        margin=dict(l=10, r=10, t=30, b=10),
        yaxis=dict(title="Predicted Stress Prob", range=[0, 1]),
        yaxis2=dict(title="Realized Vol (Ann.)", overlaying="y", side="right"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
    )
    st.plotly_chart(fig_oos, width="stretch")

st.divider()

# ---------------------------------------------------------------------------
# Section 5: IC Commentary & Data Notes
# ---------------------------------------------------------------------------
col_ic, col_notes = st.columns(2)

with col_ic:
    st.subheader("6. Investment Committee Commentary & Playbook")
    st.markdown(
        """
        *(AI-assisted synthesis, line-checked against computed outputs)*

        1. **Anchor Currency Risk First:** USD/INR has a persistent negative weekly beta (`-1.09` for Nifty 50, `R² = 12.7%`, negative in 88% of 60d windows). Managing FX or exporter/importer sector tilts offers far steadier protection than reacting to day-to-day oil headlines.
        2. **Treat Crude as a Non-Linear Regime Signal, Not a Constant Beta:** In calm weeks (`|ret| <= 5%`), crude's correlation with Nifty is ~`0.01`. Only act when crude enters a **supply-shock regime** (`>+5%/wk` spikes or `>20%` quarterly surges like 2022 & 2026), where `Brent_INR` correlation flips to `-0.33` to `-0.39`.
        3. **Tilt Up-Cap During Oil/FX Stress:** In the recent 2024–2026 negative-oil regime, **Nifty 500** shows ~70% stronger negative 60d correlation to crude (`-0.237`) than **Nifty 50** (`-0.140`). When our causal GMM shifts out of the *Calm Macro Regime* (stress probability jumps from `14.3%` to `22.6%–33.3%`), rotate toward large-cap quality or trim domestic energy-sensitive mid-caps.
        4. **Do Not Market-Time Weekly Direction:** Strictly out-of-sample tests (`2023–2026`) show lagged oil/FX gives **no weekly directional edge (`AUC 0.44–0.52`)**—use macro regimes for **risk sizing and hedging**, not short-term return forecasting.
        """
    )

with col_notes:
    st.subheader("7. Data Notes, Methodology & Known Limits")
    st.markdown(
        f"""
        - **Sources:** Public Yahoo Finance historical series — Brent Futures (`BZ=F`), USD/INR (`INR=X`), Nifty 50 (`^NSEI`), Nifty 500 (`^CRSLDX`). Derived series: `Brent_INR = BZ=F × INR=X`.
        - **Sample & Refresh:** `2016-04-01` to `{max_date}` (`2,554` aligned common trading days after 4-way inner join across `2,629` common NSE days, dropping `71` US/UK Brent holidays and `4` FX gaps).
        - **Join Sensitivity Verified:** Comparing inner join vs. NSE-calendar + forward-fill shifts daily correlations by at most `0.0073`, confirming results are not calendar artifacts.
        - **Price Return vs. TRI:** `^NSEI` and `^CRSLDX` are Price Return indices (excluding ~1.2–1.5% annual dividends). Appropriate for short/medium-horizon macro sensitivity; slightly understates 10-year cumulative total equity return.
        - **Clock & Snapshot Caveat:** NSE closes at 15:30 IST while Brent settles ~01:00 IST next calendar day (captured by `Lag +1`); Yahoo `INR=X` logs a 05:30 IST daily snapshot (`Lag -1` captures NSE daytime equity flows hitting next-morning FX).
        - **Correlation ≠ Causation:** Shared global risk-off shocks (e.g., March 2020 COVID) drive oil and equities simultaneously without crude causing equity moves.
        """
    )
