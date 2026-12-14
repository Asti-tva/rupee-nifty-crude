"""
Generate polished submission exports from verified analysis outputs:
  1. docs/One_Page_Insight_Brief.pdf   (strictly 1 page, verified)
  2. docs/AI_Usage_Note.pdf
  3. docs/Crude_Rupee_Nifty_Presentation.pptx (9 slides + embedded charts + speaker notes)
"""

from __future__ import annotations

import json
from pathlib import Path
import tempfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pypdf import PdfReader
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt
from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
ANALYSIS_DIR = PROCESSED_DIR / "analysis"
DOCS_DIR = BASE_DIR / "docs"
DOCS_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# 1. One-Page Insight Brief PDF (Strictly 1 Page)
# ---------------------------------------------------------------------------
def build_one_page_brief_pdf() -> Path:
    out_pdf = DOCS_DIR / "One_Page_Insight_Brief.pdf"
    doc = SimpleDocTemplate(
        str(out_pdf),
        pagesize=LETTER,
        leftMargin=0.48 * inch,
        rightMargin=0.48 * inch,
        topMargin=0.40 * inch,
        bottomMargin=0.38 * inch,
    )

    styles = getSampleStyleSheet()
    navy = colors.HexColor("#0F172A")
    sky = colors.HexColor("#0284C7")
    slate = colors.HexColor("#334155")
    light_bg = colors.HexColor("#F1F5F9")
    hero_bg = colors.HexColor("#E0F2FE")

    s_title = ParagraphStyle("TitleCustom", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=14.5, leading=17, textColor=colors.white)
    s_sub = ParagraphStyle("SubCustom", parent=styles["Normal"], fontName="Helvetica", fontSize=8.5, leading=11, textColor=colors.HexColor("#CBD5E1"))
    s_h = ParagraphStyle("SecH", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=9.5, leading=12, textColor=navy, spaceBefore=5, spaceAfter=2)
    s_body = ParagraphStyle("BodyCustom", parent=styles["Normal"], fontName="Helvetica", fontSize=8.3, leading=11.0, textColor=slate)
    s_hero = ParagraphStyle("HeroCustom", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8.6, leading=11.5, textColor=navy)
    s_tbl = ParagraphStyle("TblCustom", parent=styles["Normal"], fontName="Helvetica", fontSize=7.5, leading=9.6, textColor=slate)
    s_tbl_h = ParagraphStyle("TblH", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=7.7, leading=9.8, textColor=colors.white)

    story = []

    # Header Banner
    hdr_tbl = Table(
        [[
            Paragraph("INVESTMENT COMMITTEE INSIGHT BRIEF: CRUDE, RUPEE & INDIAN EQUITIES", s_title),
        ], [
            Paragraph("Sample: Apr 2016 – Dec 2026 (2,554 Common Trading Days) | Sources: Yahoo Finance (BZ=F, INR=X, ^NSEI, ^CRSLDX)", s_sub),
        ]],
        colWidths=[7.54 * inch],
    )
    hdr_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), navy),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (0, 0), 8),
        ("BOTTOMPADDING", (0, 0), (0, 0), 2),
        ("TOPPADDING", (0, 1), (0, 1), 0),
        ("BOTTOMPADDING", (0, 1), (0, 1), 8),
    ]))
    story.append(hdr_tbl)
    story.append(Spacer(1, 6))

    # Question
    story.append(Paragraph("1. THE INVESTMENT QUESTION", s_h))
    story.append(Paragraph(
        "How strongly do Brent crude oil, USD/INR, Nifty 50, and Nifty 500 move together—and is that relationship reliable enough for an Investment Committee to hedge or rebalance equity exposure when crude or the rupee moves sharply?",
        s_body,
    ))

    # Headline Finding Box
    story.append(Paragraph("2. HEADLINE FINDING", s_h))
    hero_tbl = Table(
        [[Paragraph(
            "USD/INR is Indian equities' only consistent 10-year macro anchor (weekly r = -0.36, R² = 12.7%, p < 0.0001), whereas Brent crude's near-zero 10-year average (r = +0.04 weekly) masks violent regime flips—from +0.70 during the 2020 COVID demand shock to -0.58 (Nifty 500) in mid-2026 supply turmoil, when sharp weekly crude spikes (>+5%) turn crude-in-INR sharply negative (r = -0.33).",
            s_hero,
        )]],
        colWidths=[7.54 * inch],
    )
    hero_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), hero_bg),
        ("LINEBEFORE", (0, 0), (0, -1), 3.5, sky),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(hero_tbl)

    # Core Evidence Table
    story.append(Paragraph("3. KEY EMPIRICAL EVIDENCE", s_h))
    ev_rows = [
        [Paragraph("Analytical Dimension", s_tbl_h), Paragraph("Verified Quantitative Finding", s_tbl_h)],
        [Paragraph("<b>Returns vs. Levels</b>", s_tbl), Paragraph("Price levels create a false +0.914 correlation between Nifty 50 and USD/INR. Stationary log returns flip the link to <b>-0.144 (daily)</b>, <b>-0.356 (weekly)</b>, <b>-0.520 (monthly)</b>, and <b>-0.772 (annual)</b>.", s_tbl)],
        [Paragraph("<b>Rolling Stability & Eras</b>", s_tbl), Paragraph("60d FX-Nifty correlation stayed negative <b>88.0%</b> of the decade. Brent 60d corr swung from <b>+0.699</b> (2020-03-18 demand crash) to <b>-0.545</b> (2026-06-30 supply shock; -0.584 Nifty 500). Weekly Brent corr flipped from <b>+0.324</b> (2020–21) to <b>-0.369</b> (2024–26; -0.394 INR).", s_tbl)],
        [Paragraph("<b>Sharp-Shock Asymmetry</b>", s_tbl), Paragraph("In calm Brent weeks (|ret|<=5%, 406 wks), corr is <b>+0.013</b> (p=0.80). In <b>>+5% spikes</b> (78 wks), Brent_INR corr is <b>-0.334</b> and FX deepens to <b>-0.494 (beta -1.79)</b>. In <b><-5% drops</b> (74 wks), corr is <b>+0.343</b> (risk-off recessions).", s_tbl)],
        [Paragraph("<b>Lead-Lag & Clock</b>", s_tbl), Paragraph("Brent settles ~01:00 IST after NSE's 15:30 IST close, giving significant <b>Lag 0 (+0.056)</b> and <b>Lag +1 (+0.053; Brent_INR +0.062)</b> spillover (Granger p=0.0051; reverse p=0.81). FX Lag -1 (-0.197) reflects Yahoo INR=X's 05:30 IST snapshot.", s_tbl)],
        [Paragraph("<b>Nifty 500 vs. Nifty 50</b>", s_tbl), Paragraph("Long-run weekly FX betas match (-1.09 vs -1.07), but in 2026's daily 60d window <b>Nifty 500</b> shows ~70% stronger negative oil sensitivity (<b>-0.237</b> latest vs <b>-0.140</b> Nifty 50; -0.596 vs -0.559 INR trough).", s_tbl)],
        [Paragraph("<b>Brent USD vs. Brent INR</b>", s_tbl), Paragraph("In weekly <i>Nifty50 ~ Brent_USD + USD/INR</i>, USD/INR explains almost all 13.3% R² (beta -1.12, t=-7.84). Univariate Brent_INR has R²=0.00% in normal markets due to 7x oil vol—<b>except</b> in >+5% spikes & 2024–26 (-0.394).", s_tbl)],
        [Paragraph("<b>Out-of-Sample AI (2023–26)</b>", s_tbl), Paragraph("Lagged crude/FX gives <b>zero weekly return alpha</b> (RF AUC 0.517 vs 57.3% naive). An OOS macro GMM fit on 2016–22 shows equity stress escalates monotonically: <b>14.3% (Calm) -> 22.6% (Elevated) -> 33.3% (High Vol)</b>.", s_tbl)],
    ]
    ev_tbl = Table(ev_rows, colWidths=[1.54 * inch, 6.00 * inch])
    ev_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), navy),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, light_bg]),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CBD5E1")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
    ]))
    story.append(ev_tbl)

    # Recommendation
    story.append(Paragraph("4. INVESTMENT COMMITTEE RECOMMENDATION", s_h))
    recs = [
        "<b>1. Hedge FX Steadily, Not Crude Constantly:</b> Maintain systematic USD/INR hedging or USD-earner tilts (-1.09 weekly beta, negative 88% of the time) rather than reacting to routine daily oil fluctuations.",
        "<b>2. Use Brent as a >+5%/wk Supply-Shock Trigger:</b> Ignore calm crude weeks (r ~ 0.01). Trigger defensive rebalancing only when supply shocks drive >+5% weekly oil spikes alongside rupee weakness (Brent_INR regime).",
        "<b>3. Tilt Up-Cap When Macro Volatility Exits Calm:</b> When the causal GMM exits Calm (stress prob jumps 14.3% -> 22.6–33.3%) and 60d Nifty 500 oil corr deepens, rotate marginal exposure from Nifty 500 mid/small caps toward Nifty 50 quality.",
        "<b>4. Do Not Market-Time Weekly Direction:</b> Out-of-sample tests prove lagged oil/FX signals are a <i>risk-sizing and hedging</i> input, not a directional trading signal.",
    ]
    for r in recs:
        story.append(Paragraph(r, s_body))
        story.append(Spacer(1, 1.5))

    # Limits
    story.append(Paragraph("5. KEY LIMITATIONS & METHODOLOGY NOTES", s_h))
    story.append(Paragraph(
        "<b>Price Return Basis:</b> ^NSEI and ^CRSLDX exclude dividends (~1.2–1.5% p.a.). <b>Calendar Alignment:</b> Strict 4-way inner join (2,554 days; sensitivity vs. NSE forward-fill <= 0.0073). <b>Correlation != Causation:</b> Shared risk-off shocks (Mar 2020) move oil and equities simultaneously, while RBI FX intervention (mid-2024) can temporarily mute FX correlations.",
        s_body,
    ))

    doc.build(story)
    pages = len(PdfReader(str(out_pdf)).pages)
    assert pages == 1, f"Expected 1 page for Insight Brief, got {pages}"
    return out_pdf


# ---------------------------------------------------------------------------
# 2. AI Usage Note PDF
# ---------------------------------------------------------------------------
def build_ai_note_pdf() -> Path:
    out_pdf = DOCS_DIR / "AI_Usage_Note.pdf"
    doc = SimpleDocTemplate(
        str(out_pdf),
        pagesize=LETTER,
        leftMargin=0.65 * inch,
        rightMargin=0.65 * inch,
        topMargin=0.55 * inch,
        bottomMargin=0.55 * inch,
    )
    styles = getSampleStyleSheet()
    navy = colors.HexColor("#0F172A")
    slate = colors.HexColor("#334155")

    s_title = ParagraphStyle("T2", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=15, leading=19, textColor=colors.white)
    s_sub = ParagraphStyle("S2", parent=styles["Normal"], fontName="Helvetica", fontSize=9, leading=12, textColor=colors.HexColor("#CBD5E1"))
    s_h = ParagraphStyle("H2", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=11, leading=14, textColor=navy, spaceBefore=10, spaceAfter=4)
    s_b = ParagraphStyle("B2", parent=styles["Normal"], fontName="Helvetica", fontSize=9.3, leading=13.2, textColor=slate, spaceAfter=4)
    s_th = ParagraphStyle("TH2", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8.5, leading=11, textColor=colors.white)
    s_td = ParagraphStyle("TD2", parent=styles["Normal"], fontName="Helvetica", fontSize=8.3, leading=11, textColor=slate)

    story = []
    hdr = Table(
        [[Paragraph("AI USAGE & VERIFICATION NOTE", s_title)],
         [Paragraph("Crude, Rupee & Nifty Correlation Dashboard | Substance Over Decoration", s_sub)]],
        colWidths=[7.2 * inch],
    )
    hdr.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), navy),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (0, 0), 10),
        ("BOTTOMPADDING", (0, 1), (0, 1), 10),
    ]))
    story.append(hdr)
    story.append(Spacer(1, 8))

    story.append(Paragraph("1. Philosophy: AI Where It Adds Measurable Value", s_h))
    story.append(Paragraph(
        "AI was applied in two substantive analytical tasks—(A) macro event tagging for rolling correlation breaks and (B) strictly out-of-sample ML regime/direction testing—plus AI-assisted drafting of Investment Committee commentary. Every AI output was programmatically checked against observed dataset values before inclusion.",
        s_b,
    ))

    story.append(Paragraph("2. Macro Event Tagging & Ground-Truth Verification (src/ai_components.py)", s_h))
    story.append(Paragraph(
        "<b>Approach:</b> After detecting extreme 60-day rolling correlation peaks and troughs programmatically in <i>src/analyze.py</i> (e.g., 2020-03-18, 2022-03-09, 2024-07-24, 2026-03-24, 2026-06-30), LLM synthesis + live web search identified the corresponding geopolitical, OPEC+, COVID-19, and RBI FX shocks.",
        s_b,
    ))
    story.append(Paragraph(
        "<b>Verification Check:</b> <i>build_verified_events()</i> snapped each event to its nearest common trading date and computed observed 21-trading-day (1M) price returns and exact 60d correlations in <i>aligned_prices.csv</i> and <i>rolling_correlations.csv</i>. For example, 2020-03-18 verified Brent -55.8%, Nifty -30.4%, roll60 +0.699; 2026-03-24 verified Brent +45.6%, Nifty -10.4%, FX roll60 -0.552.",
        s_b,
    ))

    story.append(Paragraph("3. Out-of-Sample ML Regime & Direction Models (Zero Data Leakage)", s_h))
    story.append(Paragraph(
        "<b>Design & Leakage Controls:</b> Chronological split only—trained on <b>2016-07-01 to 2022-12-30 (340 weeks)</b> and evaluated strictly unseen on <b>2023-01-06 to 2026-12-11 (206 weeks)</b>. All predictors (lagged returns, 4w/12w volatilities, 12w rolling correlations) were shifted by 1 week (<= t-1). StandardScalers, the 67th-percentile stress volatility threshold (15.3% ann.), and GMM clusters were fit exclusively on the training split.",
        s_b,
    ))

    with open(ANALYSIS_DIR / "oos_model_results.json", "r", encoding="utf-8") as f:
        oos = json.load(f)

    ml_rows = [
        [Paragraph("Test", s_th), Paragraph("Model & Baseline", s_th), Paragraph("Unseen 2023–2026 Result", s_th), Paragraph("Verification Takeaway", s_th)],
        [Paragraph("Test A: Next-Week Direction", s_td),
         Paragraph("LogReg & Random Forest vs. Always-Up Baseline", s_td),
         Paragraph(f"Naive: {oos['test_a_direction']['naive_always_up_acc']*100:.1f}% | LogReg AUC: {oos['test_a_direction']['logreg_macro_eq']['roc_auc']:.3f} | RF AUC: {oos['test_a_direction']['rf_macro_eq']['roc_auc']:.3f}", s_td),
         Paragraph("Zero weekly directional alpha from lagged oil/FX; prevents false timing claims.", s_td)],
        [Paragraph("Test B: Equity Stress Regime", s_td),
         Paragraph("Macro+Equity RF vs. Equity-Vol-Only LogReg", s_td),
         Paragraph(f"Eq-Vol AUC: {oos['test_b_stress_regime']['baseline_equity_vol_only_logreg']['roc_auc']:.3f} (F1 {oos['test_b_stress_regime']['baseline_equity_vol_only_logreg']['f1']:.3f}) | RF AUC: {oos['test_b_stress_regime']['macro_plus_equity_rf']['roc_auc']:.3f} (F1 {oos['test_b_stress_regime']['macro_plus_equity_rf']['f1']:.3f})", s_td),
         Paragraph("Vol clusters strongly; RF improves F1/Balanced Acc (68.3% vs 64.3%).", s_td)],
        [Paragraph("Test C: Unsupervised Macro GMM", s_td),
         Paragraph("3-State GMM fit on 2016–2022 macro state only", s_td),
         Paragraph("OOS Stress Rate: 14.3% (Calm, 147w) -> 22.6% (Elevated, 53w) -> 33.3% (High Vol, 6w)", s_td),
         Paragraph("Validates macro variables as a monotonic risk-sizing / regime indicator.", s_td)],
    ]
    ml_tbl = Table(ml_rows, colWidths=[1.35 * inch, 1.55 * inch, 2.25 * inch, 2.05 * inch])
    ml_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), navy),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(ml_tbl)
    story.append(Spacer(1, 6))

    story.append(Paragraph("4. IC Commentary & Code Verification", s_h))
    story.append(Paragraph(
        "Every number in the dashboard, Insight Brief, and presentation was verified directly against script outputs from <i>clean_align.py</i>, <i>build_returns.py</i>, <i>analyze.py</i>, and <i>ai_components.py</i>, plus a Streamlit <i>AppTest</i> suite checking all sidebar filter combinations (0 errors, 0 exceptions) and a join-sensitivity audit (max correlation diff <= 0.0073).",
        s_b,
    ))

    doc.build(story)
    return out_pdf


# ---------------------------------------------------------------------------
# 3. Charts & 9-Slide PowerPoint Deck (.pptx)
# ---------------------------------------------------------------------------
def generate_slide_charts(tmp_dir: Path) -> dict[str, Path]:
    plt.rcParams.update({"font.sans-serif": "DejaVu Sans", "axes.edgecolor": "#CBD5E1", "axes.linewidth": 0.8})
    paths: dict[str, Path] = {}

    prices = pd.read_csv(PROCESSED_DIR / "aligned_prices.csv", parse_dates=["Date"]).set_index("Date")
    daily = pd.read_csv(PROCESSED_DIR / "returns_daily.csv", parse_dates=["Date"]).set_index("Date")
    weekly = pd.read_csv(PROCESSED_DIR / "returns_weekly.csv", parse_dates=["Period_End"]).set_index("Period_End")
    monthly = pd.read_csv(PROCESSED_DIR / "returns_monthly.csv", parse_dates=["Period_End"]).set_index("Period_End")
    annual = pd.read_csv(PROCESSED_DIR / "returns_annual.csv", parse_dates=["Period_End"]).set_index("Period_End")
    roll = pd.read_csv(ANALYSIS_DIR / "rolling_correlations.csv", parse_dates=["Date"]).set_index("Date")
    events = pd.read_csv(ANALYSIS_DIR / "events_timeline.csv", parse_dates=["event_date"])
    ll = pd.read_csv(ANALYSIS_DIR / "lead_lag_daily.csv")
    reg = pd.read_csv(ANALYSIS_DIR / "regime_analysis.csv")
    with open(ANALYSIS_DIR / "oos_model_results.json", "r", encoding="utf-8") as f:
        oos = json.load(f)

    # Chart 1: Spurious Correlation Trap (USD/INR vs Nifty 50)
    fig, ax = plt.subplots(figsize=(6.2, 3.8), dpi=220)
    horizons = ["Price Levels\n(SPURIOUS)", "Daily\nReturns", "Weekly\nReturns", "Monthly\nReturns", "Annual\nReturns"]
    vals = [
        prices["nifty50"].corr(prices["usdinr"]),
        daily["log_nifty50"].corr(daily["log_usdinr"]),
        weekly["log_nifty50"].corr(weekly["log_usdinr"]),
        monthly["log_nifty50"].corr(monthly["log_usdinr"]),
        annual["log_nifty50"].corr(annual["log_usdinr"]),
    ]
    bar_colors = ["#F59E0B" if v > 0 else "#DC2626" for v in vals]
    bars = ax.bar(horizons, vals, color=bar_colors, width=0.55)
    ax.axhline(0, color="#0F172A", linewidth=1)
    ax.set_ylim(-0.95, 1.1)
    ax.set_ylabel("Pearson Correlation (r)")
    ax.set_title("Nifty 50 vs. USD/INR: Price Levels Invert Reality", fontweight="bold", pad=10)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + (0.04 if v >= 0 else -0.09), f"{v:+.3f}", ha="center", fontweight="bold", fontsize=9)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    p1 = tmp_dir / "chart_spurious.png"
    fig.tight_layout()
    fig.savefig(p1)
    plt.close(fig)
    paths["spurious"] = p1

    # Chart 2: Weekly Heatmap
    fig, ax = plt.subplots(figsize=(5.6, 4.0), dpi=220)
    cols = ["log_brent_usd", "log_usdinr", "log_brent_inr", "log_nifty50", "log_nifty500"]
    labels = ["Brent\nUSD", "USD/\nINR", "Brent\nINR", "Nifty\n50", "Nifty\n500"]
    cmat = weekly[cols].corr().values
    im = ax.imshow(cmat, cmap="RdBu", vmin=-1, vmax=1)
    ax.set_xticks(range(len(labels)), labels=labels, fontsize=9)
    ax.set_yticks(range(len(labels)), labels=labels, fontsize=9)
    for i in range(len(labels)):
        for j in range(len(labels)):
            txt_col = "white" if abs(cmat[i, j]) > 0.55 else "#0F172A"
            ax.text(j, i, f"{cmat[i, j]:.2f}", ha="center", va="center", color=txt_col, fontweight="bold", fontsize=9)
    ax.set_title("Weekly Log-Return Correlation Matrix (n=558)", fontweight="bold", pad=10)
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    p2 = tmp_dir / "chart_heatmap.png"
    fig.tight_layout()
    fig.savefig(p2)
    plt.close(fig)
    paths["heatmap"] = p2

    # Chart 3: 60-Day Rolling Correlation with Event Markers
    fig, ax = plt.subplots(figsize=(9.5, 4.1), dpi=220)
    ax.plot(roll.index, roll["roll60_nifty50_vs_brent_usd"], label="Nifty 50 vs Brent (USD)", color="#0284C7", lw=1.6)
    ax.plot(roll.index, roll["roll60_nifty500_vs_brent_usd"], label="Nifty 500 vs Brent (USD)", color="#7C3AED", lw=1.2, ls=":")
    ax.plot(roll.index, roll["roll60_nifty50_vs_usdinr"], label="Nifty 50 vs USD/INR", color="#DC2626", lw=1.5)
    ax.axhline(0, color="#334155", lw=0.9)
    key_dates = ["2020-03-18", "2022-03-09", "2024-07-24", "2026-03-24", "2026-06-30"]
    sub_ev = events[events["event_date"].dt.strftime("%Y-%m-%d").isin(key_dates)]
    for _, ev in sub_ev.iterrows():
        dt = ev["event_date"]
        ax.axvline(dt, color="#64748B", ls="--", lw=0.8, alpha=0.7)
        y_val = roll.loc[dt, "roll60_nifty50_vs_brent_usd"]
        ax.scatter([dt], [y_val], color="#F59E0B", edgecolor="#0F172A", s=45, zorder=5)
        ax.annotate(ev["event"][:22], (dt, y_val), xytext=(4, 8 if y_val >= 0 else -14), textcoords="offset points", fontsize=7.5, fontweight="bold", color="#0F172A", bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#CBD5E1", alpha=0.85))
    ax.set_ylim(-0.78, 0.85)
    ax.set_ylabel("60-Day Trailing Correlation")
    ax.set_title("10-Year Rolling 60-Day Correlations & Verified Macro Breaks", fontweight="bold")
    ax.legend(loc="upper right", fontsize=8.5, ncol=3)
    ax.grid(alpha=0.3)
    p3 = tmp_dir / "chart_rolling.png"
    fig.tight_layout()
    fig.savefig(p3)
    plt.close(fig)
    paths["rolling"] = p3

    # Chart 4: Lead-Lag (-10 to +10 for visual clarity in slide)
    fig, ax = plt.subplots(figsize=(6.4, 3.9), dpi=220)
    sub_ll = ll[(ll["equity"] == "nifty50") & (ll["lag_days"].between(-10, 10))]
    b_ll = sub_ll[sub_ll["macro"] == "brent_usd"]
    fx_ll = sub_ll[sub_ll["macro"] == "usdinr"]
    x = b_ll["lag_days"].values
    w = 0.38
    ax.bar(x - w / 2, b_ll["corr"], width=w, label="Brent USD[t-k] -> Nifty50[t]", color="#0284C7")
    ax.bar(x + w / 2, fx_ll["corr"], width=w, label="USD/INR[t-k] -> Nifty50[t]", color="#DC2626")
    ci = 1.96 / np.sqrt(len(daily))
    ax.axhline(ci, color="#64748B", ls="--", lw=0.9, label="95% CI")
    ax.axhline(-ci, color="#64748B", ls="--", lw=0.9)
    ax.axhline(0, color="#0F172A", lw=0.8)
    ax.axvline(0, color="#0F172A", ls=":", lw=0.8)
    ax.set_xticks(range(-10, 11, 2))
    ax.set_xlabel("Lag k (k=+1: Brent[t-1] 01:00 IST -> Nifty[t] 15:30 IST)")
    ax.set_ylabel("Daily Correlation")
    ax.set_title("Daily Lead-Lag Cross-Correlation (k = -10 to +10)", fontweight="bold")
    ax.legend(fontsize=8, loc="lower right")
    ax.grid(axis="y", alpha=0.3)
    p4 = tmp_dir / "chart_leadlag.png"
    fig.tight_layout()
    fig.savefig(p4)
    plt.close(fig)
    paths["leadlag"] = p4

    # Chart 5: Sharp Crude Shocks & Eras
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 3.7), dpi=220)
    sh = reg[(reg["frequency"] == "weekly") & (reg["equity"] == "nifty50") & (reg["regime_group"] == "Crude Shock")]
    reg_names = ["Sharp Brent Spike (>+5%)", "Calm Brent (|ret|<=5%)", "Sharp Brent Drop (<-5%)"]
    short_names = ["Spike >+5%", "Calm <=5%", "Drop <-5%"]
    x1 = np.arange(len(reg_names))
    for offset, mac, lbl, col in [(-0.25, "brent_usd", "Brent USD", "#0284C7"), (0.0, "brent_inr", "Brent INR", "#0F766E"), (0.25, "usdinr", "USD/INR", "#DC2626")]:
        vals_s = [sh[(sh["regime"] == rn) & (sh["macro"] == mac)]["corr"].iloc[0] for rn in reg_names]
        ax1.bar(x1 + offset, vals_s, width=0.24, label=lbl, color=col)
    ax1.axhline(0, color="#0F172A", lw=0.8)
    ax1.set_xticks(x1, short_names, fontsize=8.5)
    ax1.set_ylabel("Weekly Correlation")
    ax1.set_title("Sharp Crude Shock Asymmetry", fontweight="bold", fontsize=10)
    ax1.legend(fontsize=7.5)
    ax1.grid(axis="y", alpha=0.3)

    er = reg[(reg["frequency"] == "weekly") & (reg["equity"] == "nifty50") & (reg["regime_group"] == "Macro Era")]
    era_names = ["2016-2019 (Pre-COVID)", "2020-2021 (COVID & Rebound)", "2022-2023 (Ukraine & Tightening)", "2024-2026 (Recent Era)"]
    era_short = ["2016-19", "2020-21", "2022-23", "2024-26"]
    x2 = np.arange(len(era_names))
    for offset, mac, lbl, col in [(-0.25, "brent_usd", "Brent USD", "#0284C7"), (0.0, "brent_inr", "Brent INR", "#0F766E"), (0.25, "usdinr", "USD/INR", "#DC2626")]:
        vals_e = [er[(er["regime"] == rn) & (er["macro"] == mac)]["corr"].iloc[0] for rn in era_names]
        ax2.bar(x2 + offset, vals_e, width=0.24, label=lbl, color=col)
    ax2.axhline(0, color="#0F172A", lw=0.8)
    ax2.set_xticks(x2, era_short, fontsize=8.5)
    ax2.set_title("Structural Flip Across Macro Eras", fontweight="bold", fontsize=10)
    ax2.grid(axis="y", alpha=0.3)
    p5 = tmp_dir / "chart_regimes.png"
    fig.tight_layout()
    fig.savefig(p5)
    plt.close(fig)
    paths["regimes"] = p5

    # Chart 6: OOS GMM Stress Escalation
    fig, ax = plt.subplots(figsize=(5.8, 3.6), dpi=220)
    gmm = oos["test_c_gmm_oos_regimes"]
    g_labels = [f"{g['regime'].replace(' Regime', '')}\n(n={g['oos_weeks']}w)" for g in gmm]
    g_stress = [g["actual_stress_rate_pct"] for g in gmm]
    bars = ax.bar(g_labels, g_stress, color=["#0EA5E9", "#F59E0B", "#DC2626"], width=0.52)
    for b, v in zip(bars, g_stress):
        ax.text(b.get_x() + b.get_width() / 2, v + 1.0, f"{v:.1f}%", ha="center", fontweight="bold", fontsize=10)
    ax.set_ylim(0, 42)
    ax.set_ylabel("Next-Week High-Stress Rate (%)")
    ax.set_title("Out-of-Sample Equity Stress by GMM Macro Regime (2023–26)", fontweight="bold", fontsize=10)
    ax.grid(axis="y", alpha=0.3)
    p6 = tmp_dir / "chart_gmm.png"
    fig.tight_layout()
    fig.savefig(p6)
    plt.close(fig)
    paths["gmm"] = p6

    return paths


def build_presentation_pptx() -> Path:
    out_pptx = DOCS_DIR / "Crude_Rupee_Nifty_Presentation.pptx"
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    NAVY = RGBColor(15, 23, 42)
    SKY = RGBColor(2, 132, 199)
    SLATE = RGBColor(51, 65, 85)
    LIGHT_BG = RGBColor(241, 245, 249)
    HERO_BG = RGBColor(224, 242, 254)
    WHITE = RGBColor(255, 255, 255)
    RED = RGBColor(220, 38, 38)

    def add_header(slide, title: str, subtitle: str, slide_num: int):
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.05))
        bar.fill.solid()
        bar.fill.fore_color.rgb = NAVY
        bar.line.fill.background()

        tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.14), Inches(11.5), Inches(0.8))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = title
        p1.font.size = Pt(22)
        p1.font.bold = True
        p1.font.color.rgb = WHITE
        p2 = tf.add_paragraph()
        p2.text = subtitle
        p2.font.size = Pt(11.5)
        p2.font.color.rgb = RGBColor(203, 213, 225)

        num_box = slide.shapes.add_textbox(Inches(12.2), Inches(0.32), Inches(0.8), Inches(0.4))
        np_p = num_box.text_frame.paragraphs[0]
        np_p.text = f"{slide_num}/9"
        np_p.alignment = PP_ALIGN.RIGHT
        np_p.font.size = Pt(12)
        np_p.font.bold = True
        np_p.font.color.rgb = RGBColor(56, 189, 248)

    def add_card(slide, left, top, width, height, title, bullets, bg=LIGHT_BG, accent=SKY):
        rect = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
        rect.fill.solid()
        rect.fill.fore_color.rgb = bg
        rect.line.color.rgb = RGBColor(203, 213, 225)
        tb = slide.shapes.add_textbox(Inches(left + 0.2), Inches(top + 0.14), Inches(width - 0.4), Inches(height - 0.25))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = accent
        for b in bullets:
            bp = tf.add_paragraph()
            bp.text = f"• {b}"
            bp.font.size = Pt(12)
            bp.font.color.rgb = SLATE
            bp.space_before = Pt(6)

    def set_notes(slide, text: str):
        slide.notes_slide.notes_text_frame.text = text

    with tempfile.TemporaryDirectory() as td:
        charts = generate_slide_charts(Path(td))

        # --- Slide 1: Title & Headline ---
        s1 = prs.slides.add_slide(blank)
        bg = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
        bg.fill.solid()
        bg.fill.fore_color.rgb = NAVY
        bg.line.fill.background()

        tb = s1.shapes.add_textbox(Inches(0.8), Inches(0.9), Inches(11.7), Inches(2.0))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = "Crude Oil, USD/INR & Indian Equities"
        p.font.size = Pt(36)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p2 = tf.add_paragraph()
        p2.text = "10-Year Co-Movement, Regime Flips & Investment Committee Hedging Signals (Apr 2016 – Dec 2026)"
        p2.font.size = Pt(16)
        p2.font.color.rgb = RGBColor(148, 163, 184)
        p2.space_before = Pt(8)

        hbox = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(2.85), Inches(11.7), Inches(2.15))
        hbox.fill.solid()
        hbox.fill.fore_color.rgb = RGBColor(30, 41, 59)
        hbox.line.color.rgb = RGBColor(56, 189, 248)
        htf = hbox.text_frame
        htf.word_wrap = True
        htf.margin_left = Inches(0.3)
        htf.margin_right = Inches(0.3)
        htf.margin_top = Inches(0.25)
        hp0 = htf.paragraphs[0]
        hp0.text = "HEADLINE FINDING"
        hp0.font.size = Pt(12)
        hp0.font.bold = True
        hp0.font.color.rgb = RGBColor(56, 189, 248)
        hp1 = htf.add_paragraph()
        hp1.text = (
            "USD/INR is Indian equities' only stable 10-year macro anchor (weekly r = -0.36, R² = 12.7%, p < 0.0001), "
            "whereas Brent crude's near-zero 10-year average (r = +0.04) masks violent regime flips—from +0.70 during the 2020 COVID demand shock "
            "to -0.58 (Nifty 500) in mid-2026 supply turmoil, when >+5% weekly crude spikes flip crude-in-INR to -0.33."
        )
        hp1.font.size = Pt(16)
        hp1.font.color.rgb = WHITE
        hp1.space_before = Pt(8)

        kpis = [
            ("Brent USD", "$83.51", "+37.2% YTD"),
            ("USD / INR", "₹92.32", "+2.8% YTD"),
            ("Brent INR", "₹7,709", "+41.1% YTD"),
            ("Nifty 50", "25,922", "-0.8% YTD"),
            ("Nifty 500", "24,227", "+1.5% YTD"),
        ]
        for idx, (k, v, d) in enumerate(kpis):
            add_card(s1, 0.8 + idx * 2.38, 5.4, 2.2, 1.35, k, [v, d], bg=RGBColor(30, 41, 59), accent=RGBColor(56, 189, 248))
            # brighten bullet text for dark slide
            for p_b in s1.shapes[-1].text_frame.paragraphs[1:]:
                p_b.font.color.rgb = WHITE
        set_notes(s1, "0:00–1:00 | Lead directly with the headline: USD/INR is the reliable anchor (-0.36 weekly), while Brent's near-zero average hides violent +0.70 to -0.58 regime swings.")

        # --- Slide 2: Data Hygiene & Alignment ---
        s2 = prs.slides.add_slide(blank)
        add_header(s2, "Data Compilation, Holiday Alignment & Clock Timing", "All 4 Yahoo Finance series traced cleanly from 2016-04-01 to 2026-12-11", 2)
        add_card(s2, 0.6, 1.4, 5.9, 2.7, "Calendar Alignment Funnel", [
            "Raw rows: Brent 2,692 | USD/INR 2,783 | Nifty50 2,636 | Nifty500 2,632",
            "Common NSE days (Nifty 50 ∩ Nifty 500): 2,629 days",
            "Dropped 71 US/UK Brent holidays + 4 FX gaps = 2,554 common days",
            "Sensitivity check: NSE forward-fill changes daily r by <= 0.0073",
        ])
        add_card(s2, 6.8, 1.4, 5.9, 2.7, "Price Basis, Derived Series & Outliers", [
            "Nifty 50 (^NSEI) & Nifty 500 (^CRSLDX) are Price Return indices (consistent across both; ~1.2–1.5% dividends excluded)",
            "Derived Brent_INR = Brent_USD × USD/INR (₹1,492 to ₹11,194/bbl)",
            "Zero duplicates, zero nulls; COVID oil/equity crashes kept intact",
        ])
        add_card(s2, 0.6, 4.35, 12.1, 2.55, "Critical Market-Clock Nuance (Why Lag 0 & Lag +1 Both Matter)", [
            "NSE trades 09:15–15:30 IST (10:00 UTC); ICE Brent (BZ=F) settles at 14:30 EST (~01:00 IST next calendar day).",
            "So Brent[t-1] settles at 01:00 IST BEFORE NSE opens on day t -> clean causal sequence tested at Lag +1!",
            "Yahoo INR=X logs a 05:30 IST daily snapshot -> NSE day-t flows appear in next-morning INR=X[t+1] (Lag -1).",
        ], bg=HERO_BG)
        set_notes(s2, "1:00–2:10 | Explain why we inner-joined 2,554 common days instead of forward-filling 71 US holidays (avoiding artificial 0% returns) and verified <=0.0073 sensitivity.")

        # --- Slide 3: Spurious Correlation Proof ---
        s3 = prs.slides.add_slide(blank)
        add_header(s3, "Why Returns Are Mandatory: The Spurious Correlation Trap", "Trending price levels falsely flip USD/INR's equity link from negative to +0.914", 3)
        s3.shapes.add_picture(str(charts["spurious"]), Inches(0.55), Inches(1.35), width=Inches(7.3))
        add_card(s3, 8.1, 1.4, 4.65, 5.3, "Econometric Explanation", [
            "Both Nifty 50 (7,713 -> 25,922) and USD/INR (66.25 -> 92.32) drifted upward over 10 years (Level AC(1) = 0.9994–0.9996).",
            "Correlating levels yields +0.914—suggesting currency weakness helps equities!",
            "Stationary log returns reveal the true inverse link: -0.144 daily, -0.356 weekly, -0.520 monthly, -0.772 annual.",
            "Log additivity verified to 4.7e-16; INR decomposition verified to 3.4e-8.",
        ], bg=HERO_BG)
        set_notes(s3, "2:10–3:10 | Point to the orange vs red bars: level correlation +0.914 is pure trend illusion; returns reveal the consistent negative rupee relationship.")

        # --- Slide 4: Multi-Horizon Heatmap ---
        s4 = prs.slides.add_slide(blank)
        add_header(s4, "Multi-Horizon Correlations: USD/INR Anchors While Crude Cancels Out", "Weekly and monthly returns remove daily clock noise and isolate macro linkages", 4)
        s4.shapes.add_picture(str(charts["heatmap"]), Inches(0.55), Inches(1.35), width=Inches(6.6))
        add_card(s4, 7.45, 1.4, 5.3, 5.4, "What Each Horizon Tells the Committee", [
            "USD/INR strengthens monotonically with horizon: -0.144 (daily) -> -0.356 (weekly) -> -0.520 (monthly) -> -0.772 (annual; Nifty 500 -0.810).",
            "Brent USD weekly correlation is just +0.041 (p=0.33)—not because oil is irrelevant, but because positive (2020–21: +0.324) and negative (2024–26: -0.369) regimes canceled out.",
            "Monthly Brent USD (+0.255, p=0.004) reflects multi-month global reflation cycles (like 2020–21 recovery).",
            "Static 10-year averages miss the regime story completely.",
        ])
        set_notes(s4, "3:10–4:15 | Contrast USD/INR (-0.36 weekly, -0.52 monthly, -0.77 annual) with Brent's misleadingly flat +0.04 weekly average.")

        # --- Slide 5: Rolling Correlations & Events ---
        s5 = prs.slides.add_slide(blank)
        add_header(s5, "10-Year Rolling Correlations: Violent Crude Swings vs. Persistent FX", "60-day trailing windows mapped against verified geopolitical, COVID & RBI shocks", 5)
        s5.shapes.add_picture(str(charts["rolling"]), Inches(0.45), Inches(1.25), width=Inches(12.4))
        add_card(s5, 0.55, 5.75, 12.2, 1.4, "Key Verified Breakpoints", [
            "2020-03-18 (COVID & OPEC+ War): Brent -55.8% (1m), Nifty -30.4%, 60d corr spiked to +0.699 | 2022-03-09 (Ukraine): Brent +19.2%, corr flipped to -0.282",
            "2024-07-24 (RBI FX Smoothing): INR steady (+0.1%), FX corr briefly inverted (+0.480) | 2026-03/06 (Hormuz Shock): FX corr hit -0.552; Brent corr hit -0.545 (-0.584 Nifty 500)",
        ], bg=HERO_BG)
        set_notes(s5, "4:15–5:30 | Walk left-to-right across 2020 (+0.70 demand collapse), 2022 (-0.28 supply flip), mid-2024 RBI smoothing, and 2026 Middle East crude shock (-0.58).")

        # --- Slide 6: Lead-Lag & Granger ---
        s6 = prs.slides.add_slide(blank)
        add_header(s6, "Lead-Lag & Granger Causality: Who Moves First?", "Daily cross-correlations (k = -20 to +20) isolate overnight oil spillover vs. FX snapshots", 6)
        s6.shapes.add_picture(str(charts["leadlag"]), Inches(0.5), Inches(1.4), width=Inches(7.4))
        add_card(s6, 8.15, 1.45, 4.6, 5.3, "Clock & Causality Takeaways", [
            "Brent -> Nifty (Lag 0 & Lag +1): Significant at both k=0 (+0.056) and k=+1 (+0.053 USD; Brent_INR peaks at +0.062) because Brent settles at 01:00 IST before NSE opens.",
            "Granger Causality: Brent -> Nifty50 p=0.0051 (lag 1); reverse Nifty50 -> Brent p=0.81 (zero reverse effect).",
            "FX Snapshot Artifact (k=-1): Strongest FX corr at k=-1 (-0.197, Granger F=143.2) reflects Yahoo INR=X's 05:30 IST morning snap capturing prior-day NSE flows.",
            "Beyond Lag +1, multi-day lags (k=2..20) fade into noise.",
        ], bg=HERO_BG)
        set_notes(s6, "5:30–6:35 | Highlight Lag +1 (01:00 IST Brent -> 15:30 IST Nifty) and explain why k=-1 FX (-0.197) is a timestamp snapshot effect, not 24h equity causality.")

        # --- Slide 7: Regimes, USD vs INR, Nifty 50 vs 500 ---
        s7 = prs.slides.add_slide(blank)
        add_header(s7, "Sharp-Shock Asymmetry, Brent USD vs. INR & Nifty 500 Sensitivity", "Why Brent_INR only beats Brent_USD during >+5% spikes & 2024–26 supply shocks", 7)
        s7.shapes.add_picture(str(charts["regimes"]), Inches(0.45), Inches(1.2), width=Inches(12.4))
        add_card(s7, 0.55, 5.25, 6.0, 1.9, "Brent USD vs. Brent INR (Multiple Regression)", [
            "In Nifty50 ~ Brent_USD + USD/INR, FX drives the 13.3% weekly R² (beta -1.12, t=-7.84); Brent_USD p=0.37.",
            "Crude's 7x volatility swamps FX inside Brent_INR normally—except during >+5% spikes (r=-0.334) & 2024–26 (-0.394).",
        ])
        add_card(s7, 6.8, 5.25, 5.95, 1.9, "Nifty 500 vs. Nifty 50", [
            "Long-run weekly FX betas match (-1.09 vs -1.07) due to ~60%+ overlap.",
            "In 2026's daily 60d window, Nifty 500 negative oil sensitivity (-0.237 latest, -0.596 trough) is ~70% stronger than Nifty 50 (-0.140).",
        ], bg=HERO_BG)
        set_notes(s7, "6:35–7:50 | Emphasize calm weeks (+0.013) vs >+5% spikes (-0.334 INR) vs <-5% recession crashes (+0.343), plus multiple regression proving USD/INR drives the 13.3% R².")

        # --- Slide 8: Out-of-Sample AI ---
        s8 = prs.slides.add_slide(blank)
        add_header(s8, "Strictly Out-of-Sample AI Check (2016–2022 Train -> 2023–2026 Unseen)", "Zero data leakage: lagged features (<= t-1) separate regime value from directional hype", 8)
        s8.shapes.add_picture(str(charts["gmm"]), Inches(0.55), Inches(1.45), width=Inches(6.9))
        add_card(s8, 7.75, 1.45, 5.0, 2.55, "Test A & B: Direction vs. Stress", [
            "Next-Week Direction: LogReg AUC 0.438, RF AUC 0.517 vs 57.3% naive -> NO directional return alpha.",
            "Next-Week Stress (Vol >= 15.3%): Eq-Vol baseline AUC 0.732; Macro+Eq RF improves Balanced Acc (68.3% vs 64.3%) & F1 (0.438 vs 0.395).",
        ])
        add_card(s8, 7.75, 4.2, 5.0, 2.6, "Test C: Unsupervised GMM Macro Regimes", [
            "GMM fit strictly on 2016–2022 macro state (no future leakage).",
            "Out-of-sample (2023–26) equity stress rate jumps 2.3x: 14.3% (Calm) -> 22.6% (Elevated) -> 33.3% (High Vol).",
            "Mean Nifty return drops +0.23%/wk -> +0.12% -> -0.76%/wk.",
        ], bg=HERO_BG)
        set_notes(s8, "7:50–8:55 | Be candid about Test A failing (AUC ~0.50)—IC respects honesty. Then show Test C: macro regimes cleanly stratify stress risk out-of-sample.")

        # --- Slide 9: IC Playbook & Limits ---
        s9 = prs.slides.add_slide(blank)
        add_header(s9, "Investment Committee Playbook & Methodological Limits", "Actionable portfolio rules backed by transparent caveats", 9)
        add_card(s9, 0.6, 1.4, 6.2, 5.4, "4 Actionable IC Rules", [
            "1. Hedge USD/INR Systematically: FX is the reliable anchor (-1.09 weekly beta, negative 88% of 60d windows); maintain exporter/USD-earner offsets.",
            "2. Treat Brent as a >+5%/wk Supply-Shock Trigger: Ignore calm-week noise (r=0.01); act when oil surges sharply and weakens INR simultaneously (Brent_INR -0.33 to -0.39).",
            "3. Rotate Up-Cap on Macro Stress Transitions: When causal GMM exits Calm (stress jumps 14.3% -> 22.6–33.3%) and 60d Nifty 500 oil corr deepens, favor Nifty 50 over Nifty 500.",
            "4. Never Trade Weekly Direction Off Oil Headlines: Out-of-sample AUC (~0.50) confirms macro signals are for risk sizing, not market timing.",
        ], bg=HERO_BG)
        add_card(s9, 7.1, 1.4, 5.65, 5.4, "Known Limits & Q&A Readiness", [
            "Price Return vs. TRI: ^NSEI and ^CRSLDX exclude ~1.2–1.5% annual dividends (consistent for betas; slightly understates 10Y total wealth).",
            "Calendar Alignment: 2,554 common days (4-way inner join); verified <=0.0073 difference vs NSE forward-fill.",
            "Clock Offsets: Brent 01:00 IST settlement creates Lag +1; Yahoo INR=X 05:30 IST snap creates Lag -1.",
            "Correlation != Causation: Global demand shocks (Mar 2020) move oil and equities together; RBI FX intervention (mid-2024) can temporarily mute FX links.",
        ], accent=RED)
        set_notes(s9, "8:55–10:00 | Close with the 4 crisp IC rules and proactively state limits (Price vs TRI, clock offsets, correlation != causation) to pre-empt Q&A.")

    prs.save(out_pptx)
    return out_pptx


def main() -> None:
    p1 = build_one_page_brief_pdf()
    p2 = build_ai_note_pdf()
    p3 = build_presentation_pptx()
    print(f"Generated 1-Page Insight Brief PDF (1 page verified): {p1}")
    print(f"Generated AI Usage Note PDF ({len(PdfReader(str(p2)).pages)} pages): {p2}")
    print(f"Generated 9-Slide Presentation PPTX ({len(Presentation(str(p3)).slides)} slides): {p3}")


if __name__ == "__main__":
    main()
