# AI Usage & Verification Note

## 1. Philosophy: AI for Analytical Value, Not Decoration
Per the assignment guidelines, AI was applied in two substantive, verifiable ways—**historical macro event tagging for correlation breaks** and **strictly out-of-sample ML regime/direction testing**—alongside AI-assisted synthesis of Investment Committee commentary. Every AI output was cross-checked programmatically against the compiled dataset before appearing on the dashboard or in the brief.

---

## 2. Where & How AI Was Used

### A. Macro Event Tagging & Timeline Explanation (`src/ai_components.py`)
- **Tooling & Approach:** Used LLM research/web-grounded verification to identify major OPEC+, geopolitical, pandemic, and RBI currency events corresponding to the extreme troughs and peaks detected by our rolling 60-day correlation anomaly finder (`src/analyze.py`).
- **Prompting / Structuring Pattern:** For each quantitative break window (e.g., `2020-03-18`, `2022-03-09`, `2024-07-24`, `2026-03-24`, `2026-06-30`), the AI mapped candidate macro shocks, categorized each (`Supply Shock`, `Demand Collapse`, `Policy / RBI`, `Supply Reversal`), and drafted a 1-sentence economic transmission mechanism.
- **How Outputs Were Checked (Programmatic Ground-Truthing):**
  1. **Web Verification:** Recent 2024–2026 macro episodes (e.g., US–Iran / Strait of Hormuz 2026 crude spike, RBI FX smoothing) were checked via web search rather than relying on model memory.
  2. **Dataset Audit (`build_verified_events`):** Every candidate date was snapped to the nearest actual trading day in `aligned_prices.csv` and programmatically verified against observed **1-month (21-trading-day) percentage moves** in Brent, USD/INR, and Nifty 50, plus exact **60-day rolling correlations** (`events_timeline.csv`).
  3. **Outcome:** Events whose directional moves contradicted the data or lacked clear rolling-correlation signatures were excluded/refined; only verified events with exact empirical 1M moves (e.g., `2020-03-18`: Brent `-55.8%`, Nifty `-30.4%`, `roll60 = +0.70`; `2026-03-24`: Brent `+45.6%`, Nifty `-10.4%`, FX `roll60 = -0.55`) appear on the dashboard.

### B. Strictly Out-of-Sample ML Direction & Stress Regime Models (`src/ai_components.py`)
- **Tooling & Approach:** Built three `scikit-learn` pipelines (`LogisticRegression`, `RandomForestClassifier`, `GaussianMixture`) to test whether macro variables provide genuine out-of-sample forecasting or regime-detection value.
- **Leakage & Bias Controls:**
  - **Chronological Split Only:** Trained on **`2016-07-01` to `2022-12-30` (340 weeks)** and evaluated strictly out-of-sample on **`2023-01-06` to `2026-12-11` (206 weeks)**.
  - **Causal Features (`<= t-1`):** All returns, trailing 4w/12w volatilities, and 12w rolling correlations were shifted by 1 week; scalers, stress thresholds (train 67th percentile = `15.3%` annualized vol), and GMM clusters were fit *exclusively* on the training window.
- **How Outputs Were Checked:**
  - Evaluated against naive and domain baselines (`Always Up` for direction; `Equity-Volatility-Only LogReg` for stress) using ROC-AUC, PR-AUC, Balanced Accuracy, and F1 (`oos_model_results.json`).
  - **Honest Verification Finding:**
    - *Test A (Next-Week Direction):* LogReg (`ROC-AUC 0.438`) and RF (`0.517`) showed **no directional edge** over the `57.3%` naive baseline—preventing false overconfidence.
    - *Test B (Stress Regime):* Equity-vol baseline achieved `AUC 0.732`; adding macro features via RF lifted Balanced Accuracy (`68.3%` vs `64.3%`) and F1 (`0.438` vs `0.395`) while linear LogReg slightly degraded (`AUC 0.708`), showing non-linear/interaction behavior.
    - *Test C (GMM Macro Regimes):* Out-of-sample stress rate scaled cleanly from **`14.3%` (Calm)** → **`22.6%` (Elevated FX-Oil)** → **`33.3%` (High Macro Vol)**, validating macro variables as a **regime risk indicator**.

### C. AI-Assisted Investment Committee Commentary & Coding Assistance
- **Coding & Synthesis:** AI assisted with Python pipeline boilerplate, Plotly chart formatting, and drafting executive takeaways.
- **Human/Code Verification:** Every statistic cited in `app.py`, `one_page_insight_brief.md`, and `presentation_10min.md` was cross-checked directly against terminal outputs from `clean_align.py`, `build_returns.py`, `analyze.py`, and `ai_components.py`, alongside a Streamlit `AppTest` smoke suite across all filter states (0 errors, 0 exceptions) and a join-method sensitivity check (`max diff 0.0073`).
