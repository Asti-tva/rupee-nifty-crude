# Step 1 Cleaning & Alignment Audit Log

- **Aligned Date Range:** 2016-04-01 to 2026-12-11
- **Aligned Trading Days (4-way inner join):** 2554
- **Price Basis:** Price Return indices (`^NSEI`, `^CRSLDX`) — dividends excluded; consistent across both equity benchmarks.
- **Timezone Note:** NSE closes at 15:30 IST (10:00 UTC); ICE Brent (`BZ=F`) settles later (~19:30 UTC). Tested via Lag 0 and Lag +1 in Step 3.

## 1. Per-Series Raw Quality Checks

| Series | Ticker | Raw Rows | Duplicates | Null/Non-Pos | Clean Rows | Max `|Close - Adj Close|` | Large Moves Flagged (Kept) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| `brent_usd` | `BZ=F` | 2692 | 0 | 0 | 2692 | 0.0 | 33 (>=8.0%): 2020-04-21 (24.4%), 2020-03-09 (24.1%), 2020-04-02 (21.02%) |
| `usdinr` | `INR=X` | 2783 | 0 | 0 | 2783 | 0.0 | 7 (>=2.0%): 2020-04-02 (2.98%), 2019-08-06 (2.67%), 2023-11-02 (2.3%) |
| `nifty50` | `^NSEI` | 2636 | 0 | 0 | 2636 | 0.0 | 3 (>=8.0%): 2020-03-23 (12.98%), 2020-04-07 (8.76%), 2020-03-12 (8.3%) |
| `nifty500` | `^CRSLDX` | 2632 | 0 | 0 | 2632 | 0.0205 | 2 (>=8.0%): 2020-03-23 (12.81%), 2020-03-12 (8.32%) |

## 2. Holiday & Calendar Mismatches (Why Rows Were Dropped in Inner Join)

- **Common NSE days (Nifty 50 ∩ Nifty 500):** 2629
- **Nifty 50 only (missing in Nifty 500):** 7 dates -> ['2021-01-01', '2022-12-26', '2024-01-01', '2024-02-19', '2025-01-01', '2025-02-01', '2026-01-01']
- **Nifty 500 only (missing in Nifty 50):** 3 dates -> ['2016-08-12', '2018-01-01', '2019-01-01']
- **NSE common days missing Brent (`BZ=F`, US/UK holidays):** 71 dates (sample: ['2016-05-30', '2016-07-04', '2016-10-10', '2016-11-11', '2016-11-24', '2016-12-26', '2017-01-02', '2017-01-16'])
- **NSE common days missing USD/INR (`INR=X`):** 4 dates -> ['2017-07-11', '2017-11-16', '2019-05-22', '2025-04-21']
- **Brent trading days missing NSE (Indian holidays):** 134 dates
- **Final 4-way Inner Join:** 2554 common trading days

## 3. Outlier Policy

All flagged single-day moves align with verified macro/geopolitical events (primarily March–April 2020 COVID-19 shock and OPEC+ price war). None are data corruption; all are retained.

## 4. Derived Series Check

- `brent_inr = brent_usd * usdinr` | Range: 1492.47 to 11193.73 INR/bbl | Latest: 7709.48 INR/bbl