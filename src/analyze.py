"""
Step 3: Comprehensive Statistical, Lead-Lag, Beta, and Regime Analysis.
Reads aligned prices and multi-frequency returns from data/processed/,
answers all 5 Investment Committee questions, performs join-sensitivity and
Granger causality checks, and saves structured outputs to data/processed/analysis/.
"""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.api as sm
from statsmodels.tsa.stattools import grangercausalitytests

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
OUT_DIR = PROCESSED_DIR / "analysis"
OUT_DIR.mkdir(parents=True, exist_ok=True)

ASSETS = ["brent_usd", "usdinr", "brent_inr", "nifty50", "nifty500"]
MACROS = ["brent_usd", "usdinr", "brent_inr"]
EQUITIES = ["nifty50", "nifty500"]


def corr_with_pvals(df: pd.DataFrame, cols: list[str], method: str = "pearson") -> tuple[pd.DataFrame, pd.DataFrame]:
    corr_mat = pd.DataFrame(np.eye(len(cols)), index=cols, columns=cols)
    pval_mat = pd.DataFrame(np.zeros((len(cols), len(cols))), index=cols, columns=cols)
    for i, c1 in enumerate(cols):
        for j, c2 in enumerate(cols):
            if i >= j:
                continue
            valid = df[[c1, c2]].dropna()
            if method == "pearson":
                r, p = stats.pearsonr(valid[c1], valid[c2])
            else:
                r, p = stats.spearmanr(valid[c1], valid[c2])
            corr_mat.loc[c1, c2] = corr_mat.loc[c2, c1] = r
            pval_mat.loc[c1, c2] = pval_mat.loc[c2, c1] = p
    return corr_mat, pval_mat


def compute_rolling_correlations(daily: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    roll = pd.DataFrame(index=daily.index)
    summary_rows = []

    for eq in EQUITIES:
        for mac in MACROS:
            c_eq, c_mac = f"log_{eq}", f"log_{mac}"
            full_r = daily[c_eq].corr(daily[c_mac])
            for win in (60, 180):
                col_name = f"roll{win}_{eq}_vs_{mac}"
                # Strictly trailing window (center=False)
                s = daily[c_eq].rolling(win, min_periods=win).corr(daily[c_mac])
                roll[col_name] = s
                valid = s.dropna()
                summary_rows.append(
                    {
                        "equity": eq,
                        "macro": mac,
                        "window_days": win,
                        "full_sample_corr": round(float(full_r), 4),
                        "roll_mean": round(float(valid.mean()), 4),
                        "roll_std": round(float(valid.std()), 4),
                        "roll_min": round(float(valid.min()), 4),
                        "roll_min_date": str(valid.idxmin().date()),
                        "roll_max": round(float(valid.max()), 4),
                        "roll_max_date": str(valid.idxmax().date()),
                        "pct_negative_days": round(float((valid < 0).mean() * 100), 1),
                        "latest_corr": round(float(valid.iloc[-1]), 4),
                    }
                )
    return roll, pd.DataFrame(summary_rows)


def detect_rolling_anomalies(roll: pd.DataFrame, min_gap_days: int = 90, top_n: int = 4) -> pd.DataFrame:
    """Extract distinct positive & negative peaks in 60-day rolling correlations."""
    anomalies = []
    for col in [c for c in roll.columns if c.startswith("roll60_nifty50_vs_")]:
        macro = col.replace("roll60_nifty50_vs_", "")
        s = roll[col].dropna()
        for kind, ascending in [("negative_trough", True), ("positive_peak", False)]:
            ordered = s.sort_values(ascending=ascending)
            picked: list[pd.Timestamp] = []
            for dt, val in ordered.items():
                if all(abs((dt - p).days) >= min_gap_days for p in picked):
                    picked.append(dt)
                    anomalies.append(
                        {
                            "macro": macro,
                            "type": kind,
                            "window_end_date": str(dt.date()),
                            "window_start_approx": str((dt - pd.Timedelta(days=85)).date()),
                            "roll60_corr_nifty50": round(float(val), 4),
                            "roll60_corr_nifty500": round(float(roll.loc[dt, f"roll60_nifty500_vs_{macro}"]), 4),
                        }
                    )
                if len(picked) >= top_n:
                    break
    return pd.DataFrame(anomalies)


def compute_lead_lag(daily: pd.DataFrame, max_lag: int = 20) -> pd.DataFrame:
    """
    lag = k means corr(Macro[t - k], Equity[t]).
      k > 0: Macro moves BEFORE Equity (k=+1 is Brent[t-1] -> Nifty[t]).
      k = 0: Same calendar date.
      k < 0: Equity moves BEFORE Macro.
    """
    rows = []
    n_base = len(daily)
    ci_95 = 1.96 / np.sqrt(n_base)
    for eq in EQUITIES:
        for mac in MACROS:
            y = daily[f"log_{eq}"]
            x = daily[f"log_{mac}"]
            for k in range(-max_lag, max_lag + 1):
                shifted_x = x.shift(k)
                valid = pd.concat([shifted_x, y], axis=1).dropna()
                r, p = stats.pearsonr(valid.iloc[:, 0], valid.iloc[:, 1])
                rows.append(
                    {
                        "equity": eq,
                        "macro": mac,
                        "lag_days": k,
                        "n_obs": len(valid),
                        "corr": round(float(r), 4),
                        "p_value": float(p),
                        "significant_95": bool(abs(r) > ci_95),
                    }
                )
    return pd.DataFrame(rows)


def compute_granger(daily: pd.DataFrame, max_lag: int = 5) -> pd.DataFrame:
    rows = []
    for eq in EQUITIES:
        for mac in MACROS:
            for direction, pair in [
                (f"{mac} -> {eq}", [f"log_{eq}", f"log_{mac}"]),
                (f"{eq} -> {mac}", [f"log_{mac}", f"log_{eq}"]),
            ]:
                sub = daily[pair].dropna()
                res = grangercausalitytests(sub, maxlag=max_lag)
                for lag in range(1, max_lag + 1):
                    f_stat, p_val, _, _ = res[lag][0]["ssr_ftest"]
                    rows.append(
                        {
                            "direction": direction,
                            "lag": lag,
                            "f_stat": round(float(f_stat), 4),
                            "p_value": round(float(p_val), 6),
                            "significant_5pct": bool(p_val < 0.05),
                        }
                    )
    return pd.DataFrame(rows)


def run_beta_regressions(daily: pd.DataFrame, weekly: pd.DataFrame, monthly: pd.DataFrame) -> pd.DataFrame:
    rows = []
    datasets = [("daily", daily), ("weekly", weekly), ("monthly", monthly)]

    for freq, df in datasets:
        hac_lags = 5 if freq == "daily" else (2 if freq == "weekly" else 1)
        for eq in EQUITIES:
            y = df[f"log_{eq}"]
            # Univariate regressions
            for mac in MACROS:
                X = sm.add_constant(df[f"log_{mac}"])
                model = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": hac_lags})
                rows.append(
                    {
                        "frequency": freq,
                        "spec": f"{eq} ~ {mac}",
                        "equity": eq,
                        "regressor": mac,
                        "beta": round(float(model.params.iloc[1]), 4),
                        "hac_se": round(float(model.bse.iloc[1]), 4),
                        "t_stat": round(float(model.tvalues.iloc[1]), 3),
                        "p_value": round(float(model.pvalues.iloc[1]), 6),
                        "r2": round(float(model.rsquared), 4),
                        "n_obs": int(model.nobs),
                    }
                )
            # Multiple regression: decompose Brent_USD vs USD/INR
            X_multi = sm.add_constant(df[["log_brent_usd", "log_usdinr"]])
            m_multi = sm.OLS(y, X_multi).fit(cov_type="HAC", cov_kwds={"maxlags": hac_lags})
            for idx_name, reg_name in [("log_brent_usd", "brent_usd (multi)"), ("log_usdinr", "usdinr (multi)")]:
                rows.append(
                    {
                        "frequency": freq,
                        "spec": f"{eq} ~ brent_usd + usdinr",
                        "equity": eq,
                        "regressor": reg_name,
                        "beta": round(float(m_multi.params[idx_name]), 4),
                        "hac_se": round(float(m_multi.bse[idx_name]), 4),
                        "t_stat": round(float(m_multi.tvalues[idx_name]), 3),
                        "p_value": round(float(m_multi.pvalues[idx_name]), 6),
                        "r2": round(float(m_multi.rsquared), 4),
                        "n_obs": int(m_multi.nobs),
                    }
                )

    # Also test causal Lag +1 daily: Equity[t] ~ Macro[t-1]
    for eq in EQUITIES:
        for mac in MACROS:
            sub = pd.concat([daily[f"log_{eq}"], daily[f"log_{mac}"].shift(1)], axis=1).dropna()
            X = sm.add_constant(sub.iloc[:, 1])
            model = sm.OLS(sub.iloc[:, 0], X).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
            rows.append(
                {
                    "frequency": "daily_lag1",
                    "spec": f"{eq}[t] ~ {mac}[t-1]",
                    "equity": eq,
                    "regressor": f"{mac}_lag1",
                    "beta": round(float(model.params.iloc[1]), 4),
                    "hac_se": round(float(model.bse.iloc[1]), 4),
                    "t_stat": round(float(model.tvalues.iloc[1]), 3),
                    "p_value": round(float(model.pvalues.iloc[1]), 6),
                    "r2": round(float(model.rsquared), 4),
                    "n_obs": int(model.nobs),
                }
            )

    return pd.DataFrame(rows)


def compute_regimes(daily: pd.DataFrame, weekly: pd.DataFrame) -> pd.DataFrame:
    rows = []

    def eval_subset(freq_label: str, group: str, label: str, sub: pd.DataFrame) -> None:
        if len(sub) < 15:
            return
        for eq in EQUITIES:
            for mac in MACROS:
                r, p = stats.pearsonr(sub[f"log_{eq}"], sub[f"log_{mac}"])
                var_x = sub[f"log_{mac}"].var()
                beta = sub[f"log_{eq}"].cov(sub[f"log_{mac}"]) / var_x if var_x > 0 else np.nan
                rows.append(
                    {
                        "frequency": freq_label,
                        "regime_group": group,
                        "regime": label,
                        "n_obs": len(sub),
                        "equity": eq,
                        "macro": mac,
                        "corr": round(float(r), 4),
                        "p_value": round(float(p), 6),
                        "beta": round(float(beta), 4),
                        "mean_eq_ret_pct": round(float(sub[f"pct_{eq}"].mean() * 100), 3),
                        "mean_mac_ret_pct": round(float(sub[f"pct_{mac}"].mean() * 100), 3),
                    }
                )

    # 1. Weekly macro regimes
    eval_subset("weekly", "Crude Direction", "Rising Brent USD (>0)", weekly[weekly["log_brent_usd"] > 0])
    eval_subset("weekly", "Crude Direction", "Falling Brent USD (<0)", weekly[weekly["log_brent_usd"] < 0])
    eval_subset("weekly", "Crude Shock", "Sharp Brent Spike (>+5%)", weekly[weekly["pct_brent_usd"] > 0.05])
    eval_subset("weekly", "Crude Shock", "Sharp Brent Drop (<-5%)", weekly[weekly["pct_brent_usd"] < -0.05])
    eval_subset("weekly", "Crude Shock", "Calm Brent (|ret|<=5%)", weekly[weekly["pct_brent_usd"].abs() <= 0.05])

    eval_subset("weekly", "Rupee Direction", "Weakening INR (USD/INR >0)", weekly[weekly["log_usdinr"] > 0])
    eval_subset("weekly", "Rupee Direction", "Strengthening INR (USD/INR <0)", weekly[weekly["log_usdinr"] < 0])

    # Strictly causal trailing 12-week equity volatility shifted by 1 week
    w_vol = weekly["log_nifty50"].rolling(12).std().shift(1) * np.sqrt(52)
    w_exp_med = w_vol.expanding(min_periods=26).median()
    eval_subset("weekly", "Volatility (Causal Expanding)", "High Vol (> expanding median)", weekly[w_vol > w_exp_med])
    eval_subset("weekly", "Volatility (Causal Expanding)", "Low Vol (<= expanding median)", weekly[w_vol <= w_exp_med])

    # Top vs bottom full-sample 12w vol terciles (descriptive stress check)
    q33, q67 = w_vol.quantile(0.333), w_vol.quantile(0.667)
    eval_subset("weekly", "Volatility (Terciles)", "Top Tercile Vol (Stress)", weekly[w_vol >= q67])
    eval_subset("weekly", "Volatility (Terciles)", "Bottom Tercile Vol (Calm)", weekly[w_vol <= q33])

    # Era / Sub-period split
    eras = [
        ("2016-2019 (Pre-COVID)", "2016-04-01", "2019-12-31"),
        ("2020-2021 (COVID & Rebound)", "2020-01-01", "2021-12-31"),
        ("2022-2023 (Ukraine & Tightening)", "2022-01-01", "2023-12-31"),
        ("2024-2026 (Recent Era)", "2024-01-01", "2026-12-31"),
    ]
    for label, start, end in eras:
        eval_subset("weekly", "Macro Era", label, weekly.loc[start:end])
        eval_subset("daily", "Macro Era", label, daily.loc[start:end])

    # Daily causal trailing 60-day volatility split
    d_vol = daily["log_nifty50"].rolling(60).std().shift(1) * np.sqrt(252)
    d_exp_med = d_vol.expanding(min_periods=120).median()
    eval_subset("daily", "Volatility (Causal Expanding)", "High Vol (> expanding median)", daily[d_vol > d_exp_med])
    eval_subset("daily", "Volatility (Causal Expanding)", "Low Vol (<= expanding median)", daily[d_vol <= d_exp_med])

    return pd.DataFrame(rows)


def join_sensitivity_check(daily_inner: pd.DataFrame) -> dict:
    """Compare inner-join daily correlations vs NSE-calendar + ffill(1-2d) sensitivity."""
    raw = {
        k: pd.read_csv(RAW_DIR / f"{k}.csv", parse_dates=["Date"]).set_index("Date").sort_index()["Close"]
        for k in ["brent_usd", "usdinr", "nifty50", "nifty500"]
    }
    nse_idx = raw["nifty50"].index.intersection(raw["nifty500"].index)
    df = pd.DataFrame(index=nse_idx)
    df["nifty50"] = raw["nifty50"].loc[nse_idx]
    df["nifty500"] = raw["nifty500"].loc[nse_idx]
    df["brent_usd"] = raw["brent_usd"].reindex(nse_idx).ffill()
    df["usdinr"] = raw["usdinr"].reindex(nse_idx).ffill()
    df["brent_inr"] = df["brent_usd"] * df["usdinr"]
    rets_ffill = np.log(df / df.shift(1)).dropna()

    comp = {}
    for eq in EQUITIES:
        for mac in MACROS:
            r_in = float(daily_inner[f"log_{eq}"].corr(daily_inner[f"log_{mac}"]))
            r_ff = float(rets_ffill[eq].corr(rets_ffill[mac]))
            comp[f"{eq}_vs_{mac}"] = {
                "inner_join_r": round(r_in, 4),
                "nse_ffill_r": round(r_ff, 4),
                "diff": round(r_in - r_ff, 4),
            }
    return comp


def main() -> None:
    daily = pd.read_csv(PROCESSED_DIR / "returns_daily.csv", parse_dates=["Date"]).set_index("Date")
    weekly = pd.read_csv(PROCESSED_DIR / "returns_weekly.csv", parse_dates=["Period_End"]).set_index("Period_End")
    monthly = pd.read_csv(PROCESSED_DIR / "returns_monthly.csv", parse_dates=["Period_End"]).set_index("Period_End")
    annual = pd.read_csv(PROCESSED_DIR / "returns_annual.csv", parse_dates=["Period_End"]).set_index("Period_End")

    log_cols = [f"log_{a}" for a in ASSETS]

    # 1. Correlation Matrices (Pearson & Spearman across all 4 frequencies)
    corr_summary = {}
    for freq_name, df in [("daily", daily), ("weekly", weekly), ("monthly", monthly), ("annual", annual)]:
        p_corr, p_pval = corr_with_pvals(df, log_cols, method="pearson")
        s_corr, s_pval = corr_with_pvals(df, log_cols, method="spearman")
        p_corr.to_csv(OUT_DIR / f"corr_pearson_{freq_name}.csv", float_format="%.4f")
        p_pval.to_csv(OUT_DIR / f"pval_pearson_{freq_name}.csv", float_format="%.6f")
        s_corr.to_csv(OUT_DIR / f"corr_spearman_{freq_name}.csv", float_format="%.4f")
        corr_summary[freq_name] = p_corr.round(4).to_dict()

    # 2. Rolling Correlations & Anomalies
    roll_df, roll_summary = compute_rolling_correlations(daily)
    roll_df.to_csv(OUT_DIR / "rolling_correlations.csv", float_format="%.6f")
    roll_summary.to_csv(OUT_DIR / "rolling_summary.csv", index=False)
    anomalies_df = detect_rolling_anomalies(roll_df)
    anomalies_df.to_csv(OUT_DIR / "rolling_anomalies.csv", index=False)

    # 3. Lead-Lag & Granger Causality
    lead_lag_df = compute_lead_lag(daily, max_lag=20)
    lead_lag_df.to_csv(OUT_DIR / "lead_lag_daily.csv", index=False)
    granger_df = compute_granger(daily, max_lag=5)
    granger_df.to_csv(OUT_DIR / "granger_causality.csv", index=False)

    # 4. Betas & Multiple Regression (USD vs INR)
    betas_df = run_beta_regressions(daily, weekly, monthly)
    betas_df.to_csv(OUT_DIR / "betas_regressions.csv", index=False)

    # 5. Regimes
    regimes_df = compute_regimes(daily, weekly)
    regimes_df.to_csv(OUT_DIR / "regime_analysis.csv", index=False)

    # 6. Join Sensitivity
    sens = join_sensitivity_check(daily)
    with open(OUT_DIR / "join_sensitivity.json", "w", encoding="utf-8") as f:
        json.dump(sens, f, indent=2)

    # Print clear analytical summary
    print("=== 1. CORRELATION WITH NIFTY 50 & NIFTY 500 (PEARSON LOG RETURNS) ===")
    for freq_name in ["daily", "weekly", "monthly", "annual"]:
        pc = pd.read_csv(OUT_DIR / f"corr_pearson_{freq_name}.csv", index_col=0)
        pv = pd.read_csv(OUT_DIR / f"pval_pearson_{freq_name}.csv", index_col=0)
        print(f"\n[{freq_name.upper()}]")
        for mac in MACROS:
            r50, p50 = pc.loc["log_nifty50", f"log_{mac}"], pv.loc["log_nifty50", f"log_{mac}"]
            r500, p500 = pc.loc["log_nifty500", f"log_{mac}"], pv.loc["log_nifty500", f"log_{mac}"]
            print(
                f"  {mac:<10s} | Nifty50 r={r50:+.4f} (p={p50:.4f}) | Nifty500 r={r500:+.4f} (p={p500:.4f})"
            )

    print("\n=== 2. ROLLING CORRELATION STABILITY (60D & 180D) ===")
    print(roll_summary.to_string(index=False))

    print("\n=== 3. DETECTED ROLLING 60D ANOMALIES ===")
    print(anomalies_df.to_string(index=False))

    print("\n=== 4. LEAD-LAG HIGHLIGHTS (DAILY: k=-1, 0, +1, +2, +3, +5) ===")
    ll_sub = lead_lag_df[lead_lag_df["lag_days"].isin([-2, -1, 0, 1, 2, 3, 5])]
    piv = ll_sub.pivot(index=["equity", "macro"], columns="lag_days", values="corr")
    print(piv.to_string())

    print("\n=== 5. GRANGER CAUSALITY (LAG 1 & LAG 2, p < 0.05) ===")
    print(granger_df[granger_df["lag"].isin([1, 2])].to_string(index=False))

    print("\n=== 6. BETAS & USD vs INR DECOMPOSITION (HAC ROBUST) ===")
    print(betas_df[betas_df["frequency"].isin(["daily", "daily_lag1", "weekly"])].to_string(index=False))

    print("\n=== 7. REGIME COMPARISON (WEEKLY) ===")
    w_reg = regimes_df[(regimes_df["frequency"] == "weekly") & (regimes_df["equity"] == "nifty50")]
    print(w_reg[["regime_group", "regime", "n_obs", "macro", "corr", "p_value", "beta"]].to_string(index=False))

    print("\n=== 8. JOIN SENSITIVITY (INNER JOIN vs NSE FFILL) ===")
    print(json.dumps(sens, indent=2))


if __name__ == "__main__":
    main()
