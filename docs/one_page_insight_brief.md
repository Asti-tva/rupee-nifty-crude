# One-Page Investment Committee Insight Brief
**Crude Oil, USD/INR & Indian Equities: Stability, Regime Flips & Hedging Signals (Apr 2016 – Dec 2026)**

---

### 1. The Investment Question
How strongly and reliably do Brent crude oil, the USD/INR exchange rate, the Nifty 50, and the Nifty 500 move together—and is that relationship stable enough for an Investment Committee to hedge or rebalance equity exposure when crude or the rupee moves sharply?

### 2. Headline Finding
**USD/INR is Indian equities' only stable 10-year macro anchor (`r = -0.36` weekly, `R² = 12.7%`, `p < 0.0001`), whereas Brent crude's near-zero 10-year average (`r = +0.04` weekly) masks violent regime flips—from `+0.70` during the 2020 COVID demand collapse to `-0.58` (Nifty 500) in mid-2026 supply turmoil, with sharp weekly crude spikes (`>+5%`) turning crude-in-INR sharply negative (`r = -0.33`).**

---

### 3. Core Evidence (2,554 Aligned Common Trading Days, Apr 2016 – Dec 2026)

| Question | Key Empirical Evidence |
| :--- | :--- |
| **Returns vs. Price Levels** | Price levels produce a dangerous illusion: `Nifty 50 vs. USD/INR` level correlation is **`+0.914`**, making rupee depreciation appear bullish. On stationary log returns, the sign flips to **`-0.144` (daily)**, **`-0.356` (weekly)**, **`-0.520` (monthly)**, and **`-0.772` (annual)**. |
| **Stability & Anomalies** | Rolling 60d FX-Nifty correlation stayed negative **88.0%** of the decade. By contrast, Brent-Nifty 60d correlation swung from **`+0.699` (2020-03-18, global demand collapse)** to **`-0.545` (2026-06-30, supply-shock era)** (`-0.584` for Nifty 500). In **2020–2021**, weekly Brent corr was **`+0.324`** (`p=0.0007`); in **2024–2026**, it flipped to **`-0.369`** (`-0.394` in INR, `p<0.0001`). |
| **Sharp-Shock Asymmetry** | In calm Brent weeks (`\|ret\| <= 5%`, 406 wks), crude-Nifty corr is **`+0.013`** (`p=0.80`). During **`>+5%` spikes** (78 wks), `Brent_INR` corr drops to **`-0.334`** (`p=0.0028`) and FX corr deepens to **`-0.494` (`beta -1.79`)**. During **`<-5%` crashes** (74 wks), corr is **`+0.343`** (global recession sell-offs). |
| **Lead-Lag & Clock Timing** | Because Brent settles ~01:00 IST after NSE's 15:30 IST close, Brent shows both **Lag 0 (`+0.056`)** and **Lag +1 (`+0.053`; `Brent_INR` peaks at `+0.062`)**, confirmed by Granger causality (`Brent -> Nifty50`, `p=0.0051`; reverse `p=0.81`). Strong `k=-1` FX corr (`-0.197`) reflects Yahoo `INR=X`'s 05:30 IST snapshot capturing prior-day NSE flows. |
| **Nifty 500 vs. Nifty 50** | Long-run weekly FX betas are nearly identical (`-1.09` Nifty 50 vs. `-1.07` Nifty 500), **but** in 2026's daily 60d window Nifty 500 shows ~70% stronger negative oil sensitivity (`-0.237` latest vs. `-0.140` Nifty 50; `-0.596` vs. `-0.559` INR trough). |
| **Brent USD vs. Brent INR** | In a weekly multiple regression (`Nifty 50 ~ Brent_USD + USD/INR`), `R² = 13.3%` comes almost entirely from **USD/INR (`beta = -1.12, t = -7.84`)** while `Brent_USD` is insignificant (`p = 0.37`). Univariate `Brent_INR` has `R² = 0.00%` over 10 years because crude's ~7× higher volatility drowns out FX—**except** during `>+5%` spikes and 2024–2026 supply shocks, where `Brent_INR` (`-0.33` / `-0.39`) outperforms `Brent_USD`. |
| **Out-of-Sample AI Check** | Chronological 2016–2022 → 2023–2026 tests confirm **zero weekly directional alpha** (`RF AUC 0.517`, `LogReg 0.438`). However, an unsupervised macro GMM fit only on 2016–2022 shows next-week equity stress probability escalates monotonically out-of-sample from **14.3% (Calm)** to **22.6% (Elevated FX-Oil)** and **33.3% (High Macro Vol)**. |

---

### 4. Actionable Recommendation for the Investment Committee
1. **Hedge Currency Steadily, Not Crude Constantly:** Maintain systematic USD/INR hedging or exporter/USD-earner tilts as the core macro risk offset (`-1.09` weekly equity beta, negative 88% of the time).
2. **Use Brent as a Conditional Regime Trigger (`>+5%/wk` or `Brent_INR` Breakouts):** Ignore minor daily crude noise (`|weekly ret| <= 5%`). Trigger defensive rebalancing only when Brent spikes sharply on supply shocks (like 2022 & 2026) *and* drags INR weaker simultaneously.
3. **Rotate Up-Cap When Macro Volatility Leaves the Calm Regime:** When trailing macro vol transitions out of the Calm GMM regime (especially when `60d` Nifty 500 oil correlation turns deeply negative as in 2026), tilt marginal exposure from broad mid/small caps (`Nifty 500`) toward quality large caps (`Nifty 50`) and trim energy-importing margin-sensitive sectors.
4. **Never Market-Time Weekly Equity Direction from Lagged Oil:** Out-of-sample evidence (`2023–2026`) shows macro signals work for **risk sizing and hedging**, not short-term return forecasting.

### 5. Methodological Limits & Sources
- **Sources:** Yahoo Finance (`BZ=F`, `INR=X`, `^NSEI`, `^CRSLDX`), `2016-04-01` to `2026-12-11` (`2,554` common days; join sensitivity vs. NSE-calendar `ffill` $\le 0.0073$).
- **Price Return Basis:** `^NSEI` and `^CRSLDX` exclude dividends (~1.2–1.5% p.a.); valid for macro co-movement and betas, slightly understates 10-year total wealth return.
- **Correlation $\ne$ Causation:** Shared global risk-off shocks (e.g., March 2020) move oil and stocks together simultaneously; central-bank intervention (RBI smoothing in mid-2024) can temporarily mute FX correlations.
