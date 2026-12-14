# Crude, Rupee & Nifty Correlation Dashboard

Empirical analysis and interactive Investment Committee dashboard examining 10+ years (**Apr 2016 – Dec 2026**, `2,554` aligned common trading days) of co-movement, lead-lag dynamics, macro regimes, and out-of-sample risk signals across **Brent Crude (`BZ=F`)**, **USD/INR (`INR=X`)**, **Brent in INR (`BZ=F × INR=X`)**, **Nifty 50 (`^NSEI`)**, and **Nifty 500 (`^CRSLDX`)**.

---

## Project Structure

```text
├── app.py                                  # Interactive Streamlit + Plotly IC Dashboard
├── src/
│   ├── fetch_raw_data.py                   # Step 1a: Download raw public Yahoo Finance series
│   ├── clean_align.py                      # Step 1b: Audit quality, inner-join common days, derive Brent_INR
│   ├── build_returns.py                    # Step 2: Build daily/weekly/monthly/annual returns & Excel workbook
│   ├── analyze.py                          # Step 3: Correlations, rolling windows, lead-lag, Granger, betas, regimes
│   ├── ai_components.py                    # Step 4: Verified macro event timeline & OOS ML stress/regime models
│   └── export_deliverables.py              # Step 6: Generate 1-page PDF brief, AI note PDF & 9-slide PPTX deck
├── data/
│   ├── data_dictionary.csv                 # Complete field-level metadata & derivations
│   ├── raw/                                # Raw downloaded CSVs (BZ=F, INR=X, ^NSEI, ^CRSLDX)
│   └── processed/
│       ├── aligned_prices.csv              # 2,554 aligned daily rows (2016-04-01 to 2026-12-11)
│       ├── compiled_dataset.xlsx           # Submission multi-sheet Excel workbook
│       ├── cleaning_log.md                 # Exact dropped-date & outlier audit trail
│       ├── returns_{daily,weekly,monthly,annual}.csv
│       └── analysis/                       # Statistical outputs, events timeline & OOS ML results
└── docs/
    ├── One_Page_Insight_Brief.pdf          # Executive 1-page IC brief (PDF)
    ├── AI_Usage_Note.pdf                   # AI tools, approach & verification checks (PDF)
    └── Crude_Rupee_Nifty_Presentation.pptx # 9-slide 10-minute presentation with charts & speaker notes
```

## Reproducing & Running on Any PC (Windows / macOS / Linux)

Requires **Python 3.10+** (tested on Python 3.14).

### 1. Create a virtual environment & install dependencies

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Run the dashboard immediately (uses pre-compiled data in `data/`)
```bash
streamlit run app.py
```

### 3. (Optional) Rebuild everything from raw public sources
```bash
python src/fetch_raw_data.py     # Refresh raw CSVs from Yahoo Finance (requires internet)
python src/clean_align.py        # Clean, inner-join common days, derive Brent_INR
python src/build_returns.py      # Build daily/weekly/monthly/annual returns & Excel workbook
python src/analyze.py            # Run correlations, rolling windows, lead-lag, betas & regimes
python src/ai_components.py      # Verify timeline events & out-of-sample ML models
streamlit run app.py             # Launch dashboard
```
