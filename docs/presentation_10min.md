# 10-Minute Investment Committee Presentation Guide
**Title:** Crude Oil, USD/INR & Indian Equities: Stability, Regimes & Hedging Signals  
**Target Duration:** 10 minutes (9 slides × ~1 min each + buffer)

---

### Slide 1 — Executive Headline (0:00 – 1:00)
- **Visual:** Hero Headline Banner + 2026 YTD KPI Strip (`Brent USD $83.51 / +37.2%`, `USD/INR ₹92.32 / +2.8%`, `Brent INR ₹7,709 / +41.1%`, `Nifty 50 25,922 / -0.8%`, `Nifty 500 24,227 / +1.5%`).
- **Speaker Script:** *"Our Investment Committee asked whether crude oil and USD/INR move reliably enough with Indian equities to guide hedging or rebalancing. The headline answer: **USD/INR is our only consistent 10-year macro anchor (`r = -0.36` weekly, `R² = 12.7%`)**, while **Brent crude's near-zero 10-year average (`+0.04`) hides massive regime swings**—from `+0.70` during the 2020 demand collapse to `-0.58` in mid-2026 supply turmoil."*

### Slide 2 — Data Hygiene, Calendar Alignment & Clock Timing (1:00 – 2:10)
- **Visual:** Cleaning Funnel (`2,629` common NSE days → minus `71` US/UK Brent holidays & `4` FX gaps = `2,554` common trading days, `2016-04-01` to `2026-12-11`) + Join sensitivity table (`max diff <= 0.0073`).
- **Speaker Script:** *"We avoided forward-filling US holidays so artificial `0%` returns wouldn't dilute correlations or create fake 1-day lags—and verified that NSE-calendar forward-filling changes correlations by less than `0.007`. We used Price Return indices (`^NSEI`, `^CRSLDX`) consistently, noting dividends are excluded. Crucially, we accounted for exchange clocks: NSE closes at 15:30 IST while Brent settles around 01:00 IST next day."*

### Slide 3 — The Spurious Correlation Trap: Price Levels vs. Returns (2:10 – 3:10)
- **Visual:** Side-by-side comparison bar: `Nifty 50 vs USD/INR`: Price Levels (`r = +0.914`) vs. Daily (`-0.144`), Weekly (`-0.356`), Monthly (`-0.520`), Annual (`-0.772`) log returns.
- **Speaker Script:** *"Testing price levels makes a weaker rupee look strongly bullish (`+0.914`) simply because both trended upward over 10 years. Moving to stationary log returns immediately flips the sign to `-0.356` weekly—proving rupee depreciation consistently pressures Indian equities."*

### Slide 4 — Multi-Horizon Heatmap & Why Static Averages Mislead (3:10 – 4:15)
- **Visual:** Dashboard Heatmap (Weekly & Monthly) alongside 10-year average Brent correlation (`+0.04` weekly) vs. Era breakdown (`2020–21: +0.32` vs. `2024–26: -0.37`).
- **Speaker Script:** *"Across horizons, USD/INR strengthens monotonically from `-0.14` daily to `-0.77` annual. Brent looks dead on average (`+0.04` weekly), not because oil doesn't matter, but because demand-driven positive correlation in 2020–21 (`+0.32`) and supply-driven negative correlation in 2024–26 (`-0.37`) canceled each other out."*

### Slide 5 — 10-Year Rolling Correlation Timeline & Verified Shocks (4:15 – 5:30)
- **Visual:** Live Dashboard 60d & 180d Rolling Correlation Chart with event diamonds (`2020-03-18`, `2022-03-09`, `2024-07-24`, `2026-03-24`, `2026-06-30`).
- **Speaker Script:** *"Looking at our 60-day rolling chart with verified macro events: USD/INR stayed negative 88% of the time—only briefly turning positive in mid-2024 when heavy RBI FX intervention smoothed the rupee during India's post-election rally. Brent swung wildly from `+0.70` in March 2020 (COVID/OPEC+ collapse) to `-0.58` in June 2026 during the Middle East/Hormuz supply shock."*

### Slide 6 — Lead-Lag & Granger Causality: Who Moves First? (5:30 – 6:35)
- **Visual:** Lead-Lag Bar Chart (`k = -20` to `+20`) + Granger Lag-1 table.
- **Speaker Script:** *"Does oil lead Nifty? Yes, cleanly by one trading session due to clock sequence: Brent's 01:00 IST close precedes NSE's 15:30 IST close, giving significant `Lag 0` (`+0.056`) and `Lag +1` (`+0.053`; `Brent_INR +0.062`) spillover, with Granger `p = 0.005` and zero reverse causality (`p = 0.81`). Meanwhile, `USD/INR`'s strong `k = -1` peak (`-0.197`) reflects Yahoo `INR=X`'s 05:30 IST snapshot absorbing prior-day FII equity flows."*

### Slide 7 — Sharp-Shock Asymmetry, Brent USD vs. INR & Nifty 500 vs. 50 (6:35 – 7:50)
- **Visual:** Sharp Crude Regime Chart (`>+5%` spikes, `<-5%` drops, `<=5%` calm) + Weekly Multiple Regression table (`Nifty ~ Brent_USD + USD/INR`).
- **Speaker Script:** *"In calm weeks (`<=5%`), crude has zero correlation (`+0.013`). In `>+5%` spikes, `Brent_INR` correlation turns `-0.334` and FX deepens to `-0.494` (`beta -1.79`). Why isn't `Brent_INR` better on average? Our multiple regression shows `USD/INR` drives almost all of the `13.3%` weekly `R²`, whereas `Brent_INR` mixes 7× noisier oil volatility on top of FX—except during supply spikes! Also watch Nifty 500: in 2026's 60d window its negative oil sensitivity (`-0.237` latest, `-0.596` trough) runs ~70% stronger than Nifty 50 (`-0.140`)."*

### Slide 8 — Strictly Out-of-Sample AI Validation (7:50 – 8:55)
- **Visual:** Train (`2016–22`) → Test (`2023–26`) scorecard + GMM OOS Regime Table (`14.3% → 22.6% → 33.3%` stress rate).
- **Speaker Script:** *"To avoid overfitting or data leakage, we tested lagged macro features strictly out-of-sample on 2023–2026. Honest finding: crude and FX give zero directional alpha for next-week Nifty (`AUC 0.44–0.52`). However, an unsupervised GMM regime model fit only on 2016–2022 shows next-week equity stress escalates from `14.3%` in Calm macro regimes to `22.6%` in Elevated FX-Oil and `33.3%` in High Macro Vol—proving macro signals are a risk-sizing tool, not a return predictor."*

### Slide 9 — IC Playbook & Limitations (8:55 – 10:00)
- **Visual:** 4 Actionable IC Rules + Limitations Checklist.
- **Speaker Script:** *"Our recommendation: (1) hedge USD/INR systematically (`-1.09` weekly beta); (2) treat Brent as a `>+5%/wk` supply-shock trigger rather than a static hedge; (3) rotate up-cap from Nifty 500 to Nifty 50 when our causal GMM exits the Calm regime; and (4) never trade weekly direction off oil headlines."*

---

### Q&A Defense Cheat Sheet (Likely Committee Questions)
1. **Q: Why use log returns instead of percentage returns?**  
   *A:* Log returns are time-additive across daily→weekly horizons (`max discrepancy 4.7e-16`), symmetric, and make `log(Brent_INR) = log(Brent_USD) + log(USD/INR)` exact (`3.4e-8` CSV rounding). Simple % returns are used for YTD KPIs and checked for consistency.
2. **Q: Why did 2020–21 have positive oil-equity correlation while 2024–26 turned negative?**  
   *A:* **Demand vs. supply shocks.** In 2020–21, global lockdown & reopening moved global growth expectations, oil, and equities in the same direction (`+0.32`). In 2024–26 (and sharp `>+5%` spikes), supply-driven oil surges acted as an imported inflation and margin tax on India (`-0.37` / `-0.39`).
3. **Q: Why didn't your ML model predict next-week Nifty direction better than 57%?**  
   *A:* Equity index returns at weekly horizons are close to a random walk; any model claiming high directional accuracy from lagged oil alone is likely leaking future data or overfitting. Our value comes from **volatility/stress regime detection (`14.3% → 33.3%`)**, tested cleanly on unseen 2023–2026 data.
4. **Q: Why did Granger causality say `Nifty -> USD/INR` (`F = 143`)?**  
   *A:* Timestamp convention! Yahoo `INR=X` logs the `05:30 IST` daily snapshot, so NSE's `09:15–15:30 IST` trading session on day `t` gets reflected in `INR=X` on day `t+1` (`lag = -1`). Checking quote timestamps prevented misreading a clock offset as equity-driving-FX over 24 hours.
