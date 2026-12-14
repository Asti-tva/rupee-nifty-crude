"""
Fetch the 4 raw series from April 2016 to the latest available date:
1. Brent Crude (USD/bbl) -> BZ=F
2. USD/INR -> INR=X
3. Nifty 50 -> ^NSEI
4. Nifty 500 -> ^CRSLDX
"""

from pathlib import Path
import pandas as pd
import yfinance as yf

START_DATE = "2016-04-01"
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

TARGETS = [
    ("BZ=F", "brent_usd"),
    ("INR=X", "usdinr"),
    ("^NSEI", "nifty50"),
    ("^CRSLDX", "nifty500"),
]


def main() -> None:
    for ticker, name in TARGETS:
        print(f"Fetching {name} ({ticker}) from {START_DATE}...")
        try:
            df = yf.download(ticker, start=START_DATE, progress=False, auto_adjust=False)
            if df is None or df.empty:
                print(f"  FAILED: Empty data returned for {ticker}")
                continue
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = [c[0] for c in df.columns]
            df.index = pd.to_datetime(df.index).tz_localize(None)
            df.index.name = "Date"
            out_path = RAW_DIR / f"{name}.csv"
            df.to_csv(out_path)
            print(
                f"  OK: {len(df)} rows | {df.index.min().date()} to {df.index.max().date()} | "
                f"Null Close: {df['Close'].isna().sum()} -> {out_path}"
            )
        except Exception as exc:
            print(f"  ERROR for {ticker}: {exc}")


if __name__ == "__main__":
    main()
