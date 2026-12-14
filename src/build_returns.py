"""
Step 2: Engineer Multi-Frequency Return Series & Validate Return Properties.
Reads data/processed/aligned_prices.csv, constructs daily, weekly (W-FRI),
monthly (ME), and annual (YE) log and simple percentage returns, verifies
mathematical identities (INR decomposition & log additivity), demonstrates
why returns are required over price levels (spurious correlation check),
and exports CSVs + compiled_dataset.xlsx.
"""

from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
PROCESSED_DIR = DATA_DIR / "processed"
ASSETS = ["brent_usd", "usdinr", "brent_inr", "nifty50", "nifty500"]


def compute_returns_from_prices(prices: pd.DataFrame) -> pd.DataFrame:
    out = pd.DataFrame(index=prices.index)
    for col in ASSETS:
        out[f"log_{col}"] = np.log(prices[col] / prices[col].shift(1))
    for col in ASSETS:
        out[f"pct_{col}"] = prices[col].pct_change()
    return out.iloc[1:].copy()


def build_resampled_returns(daily_prices: pd.DataFrame, rule: str) -> pd.DataFrame:
    # Period-end close (never average, to avoid smoothing/autocorrelation distortion)
    period_close = daily_prices[ASSETS].resample(rule).last().dropna(how="all")
    rets = compute_returns_from_prices(period_close)

    # Track actual first/last trading date and observation count inside each period
    meta = (
        daily_prices.assign(trade_date=daily_prices.index)
        .resample(rule)["trade_date"]
        .agg(period_start="min", period_end="max", trading_days="count")
    )
    rets = meta.join(rets, how="inner")
    rets["period_start"] = rets["period_start"].dt.strftime("%Y-%m-%d")
    rets["period_end"] = rets["period_end"].dt.strftime("%Y-%m-%d")
    rets.index.name = "Period_End"
    return rets


def update_full_data_dictionary(daily_rets: pd.DataFrame) -> pd.DataFrame:
    base_dd = pd.read_csv(DATA_DIR / "data_dictionary.csv")
    if "dataset" not in base_dd.columns:
        base_dd.insert(0, "dataset", "aligned_prices")

    start_s = str(daily_rets.index.min().date())
    end_s = str(daily_rets.index.max().date())

    extra_rows = []
    for col in ASSETS:
        extra_rows.append(
            {
                "dataset": "returns_{daily,weekly,monthly,annual}",
                "field": f"log_{col}",
                "type": "float64",
                "source": "Derived from aligned_prices",
                "ticker_or_id": col,
                "unit": "Log return (dimensionless; approx. decimal change)",
                "frequency": "Daily / Weekly (W-FRI) / Monthly (ME) / Annual (YE)",
                "price_basis": "Period-end close to period-end close",
                "derivation": f"ln({col}[t] / {col}[t-1])",
                "coverage": f"{start_s} to {end_s}",
            }
        )
        extra_rows.append(
            {
                "dataset": "returns_{daily,weekly,monthly,annual}",
                "field": f"pct_{col}",
                "type": "float64",
                "source": "Derived from aligned_prices",
                "ticker_or_id": col,
                "unit": "Simple percentage return (decimal, e.g. 0.01 = +1%)",
                "frequency": "Daily / Weekly (W-FRI) / Monthly (ME) / Annual (YE)",
                "price_basis": "Period-end close to period-end close",
                "derivation": f"({col}[t] / {col}[t-1]) - 1",
                "coverage": f"{start_s} to {end_s}",
            }
        )

    extra_rows.extend(
        [
            {
                "dataset": "returns_{weekly,monthly,annual}",
                "field": "period_start / period_end",
                "type": "date (YYYY-MM-DD)",
                "source": "Derived from aligned_prices",
                "ticker_or_id": "N/A",
                "unit": "Calendar date",
                "frequency": "Weekly / Monthly / Annual",
                "price_basis": "N/A",
                "derivation": "First and last actual common trading day inside each resampled period",
                "coverage": f"{start_s} to {end_s}",
            },
            {
                "dataset": "returns_{weekly,monthly,annual}",
                "field": "trading_days",
                "type": "int64",
                "source": "Derived from aligned_prices",
                "ticker_or_id": "N/A",
                "unit": "Count of common trading days",
                "frequency": "Weekly / Monthly / Annual",
                "price_basis": "N/A",
                "derivation": "Number of common trading days within the period (flags partial edge periods)",
                "coverage": f"{start_s} to {end_s}",
            },
        ]
    )

    # Keep only aligned_prices rows before appending fresh return rows (idempotent reruns)
    base_clean = base_dd[base_dd["dataset"] == "aligned_prices"]
    full_dd = pd.concat([base_clean, pd.DataFrame(extra_rows)], ignore_index=True)
    full_dd.to_csv(DATA_DIR / "data_dictionary.csv", index=False)
    return full_dd


def main() -> None:
    prices = pd.read_csv(
        PROCESSED_DIR / "aligned_prices.csv", parse_dates=["Date"]
    ).set_index("Date")

    daily_rets = compute_returns_from_prices(prices)
    daily_rets.index.name = "Date"
    weekly_rets = build_resampled_returns(prices, "W-FRI")
    monthly_rets = build_resampled_returns(prices, "ME")
    annual_rets = build_resampled_returns(prices, "YE")

    # Save CSVs
    daily_rets.to_csv(PROCESSED_DIR / "returns_daily.csv", float_format="%.8f")
    weekly_rets.to_csv(PROCESSED_DIR / "returns_weekly.csv", float_format="%.8f")
    monthly_rets.to_csv(PROCESSED_DIR / "returns_monthly.csv", float_format="%.8f")
    annual_rets.to_csv(PROCESSED_DIR / "returns_annual.csv", float_format="%.8f")

    full_dd = update_full_data_dictionary(daily_rets)

    # Export compiled multi-sheet Excel workbook
    xlsx_path = PROCESSED_DIR / "compiled_dataset.xlsx"
    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        prices.to_excel(writer, sheet_name="Aligned_Prices")
        daily_rets.to_excel(writer, sheet_name="Daily_Returns")
        weekly_rets.to_excel(writer, sheet_name="Weekly_Returns")
        monthly_rets.to_excel(writer, sheet_name="Monthly_Returns")
        annual_rets.to_excel(writer, sheet_name="Annual_Returns")
        full_dd.to_excel(writer, sheet_name="Data_Dictionary", index=False)

    # --- Mathematical & Econometric Validation Checks ---
    # 1. Exact log-return INR decomposition: log(brent_inr) == log(brent_usd) + log(usdinr)
    decomp_err = (
        daily_rets["log_brent_inr"]
        - (daily_rets["log_brent_usd"] + daily_rets["log_usdinr"])
    ).abs().max()
    assert decomp_err < 1e-6, f"INR decomposition mismatch: {decomp_err}"

    # 2. Time-additivity: sum of daily log returns in each week == weekly log return
    weekly_sum_from_daily = daily_rets["log_nifty50"].resample("W-FRI").sum()
    common_weeks = weekly_rets.index.intersection(weekly_sum_from_daily.index)
    additivity_err = (
        weekly_rets.loc[common_weeks, "log_nifty50"]
        - weekly_sum_from_daily.loc[common_weeks]
    ).abs().max()
    assert additivity_err < 1e-10, f"Log additivity mismatch: {additivity_err}"

    # 3. Spurious correlation check: Price levels vs. Daily/Weekly log returns
    level_corr = prices[ASSETS].corr()
    daily_corr = daily_rets[[f"log_{a}" for a in ASSETS]].corr()
    weekly_corr = weekly_rets[[f"log_{a}" for a in ASSETS]].corr()

    print("=== Step 2 Return Series Built ===")
    print(f"Daily returns  : {len(daily_rets)} obs ({daily_rets.index.min().date()} to {daily_rets.index.max().date()})")
    print(f"Weekly returns : {len(weekly_rets)} obs ({weekly_rets.index.min().date()} to {weekly_rets.index.max().date()})")
    print(f"Monthly returns: {len(monthly_rets)} obs ({monthly_rets.index.min().date()} to {monthly_rets.index.max().date()})")
    print(f"Annual returns : {len(annual_rets)} obs ({annual_rets.index.min().date()} to {annual_rets.index.max().date()})")
    print(f"Excel workbook : {xlsx_path}")

    print("\n=== Validation Checks ===")
    print(f"Max |log(Brent_INR) - (log(Brent_USD) + log(USD/INR))| = {decomp_err:.2e}")
    print(f"Max |Weekly log_nifty50 - Sum(Daily log_nifty50)|      = {additivity_err:.2e}")

    print("\n=== Spurious Correlation Proof: Price Levels vs. Returns (with Nifty 50) ===")
    for asset in ["brent_usd", "usdinr", "brent_inr"]:
        c_lvl = level_corr.loc["nifty50", asset]
        c_day = daily_corr.loc["log_nifty50", f"log_{asset}"]
        c_wk = weekly_corr.loc["log_nifty50", f"log_{asset}"]
        print(
            f"  nifty50 vs {asset:<10s} | Level r = {c_lvl:+.3f} | "
            f"Daily log r = {c_day:+.3f} | Weekly log r = {c_wk:+.3f}"
        )

    print("\n=== Lag-1 Autocorrelation (Non-Stationary Levels vs. Stationary Returns) ===")
    for asset in ASSETS:
        ac_lvl = prices[asset].autocorr(lag=1)
        ac_ret = daily_rets[f"log_{asset}"].autocorr(lag=1)
        print(f"  {asset:<10s} | Level AC(1) = {ac_lvl:.4f} | Daily Log-Return AC(1) = {ac_ret:+.4f}")

    print("\n=== Annual Simple Returns (%) Overview ===")
    ann_pct = annual_rets[[f"pct_{a}" for a in ASSETS]].copy() * 100
    ann_pct.columns = ASSETS
    ann_pct["trading_days"] = annual_rets["trading_days"]
    ann_pct.index = annual_rets.index.year
    print(ann_pct.round(2).to_string())


if __name__ == "__main__":
    main()
