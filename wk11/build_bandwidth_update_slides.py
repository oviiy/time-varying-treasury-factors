"""Append a concise Week 11 addendum to a copy of the original Week 9 deck.

Run after both bandwidth Monte Carlo scripts. The Week 9 source is never modified.
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE / "inputs"))
from deck_style import CREAM, GREY, INK, MIST, NAVY, TEAL, WHITE, box, header, new_slide, text  # noqa: E402


def replace_one(slide, old: str, new: str) -> None:
    matches = [s for s in slide.shapes if s.has_text_frame and s.text == old]
    if len(matches) != 1:
        raise ValueError(f"Expected one text shape for {old!r}, found {len(matches)}")
    runs = matches[0].text_frame.paragraphs[0].runs
    if len(runs) != 1:
        raise ValueError(f"Unexpected rich text for {old!r}")
    runs[0].text = new


def tbl(slide, x, y, w, h, headings, rows, widths=None, sizes=None):
    shape = slide.shapes.add_table(len(rows) + 1, len(headings), Inches(x), Inches(y), Inches(w), Inches(h))
    t = shape.table
    if widths:
        for col, width in zip(t.columns, widths):
            col.width = Inches(width)
    for i, row in enumerate([headings] + rows):
        for j, value in enumerate(row):
            cell = t.cell(i, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor.from_string(NAVY if i == 0 else (WHITE if i % 2 else MIST))
            cell.text = str(value)
            cell.margin_left = cell.margin_right = Inches(.08)
            cell.margin_top = cell.margin_bottom = Inches(.035)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            for p in cell.text_frame.paragraphs:
                p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
                for run in p.runs:
                    run.font.name = "Arial"
                    run.font.size = Pt((sizes or [12] * len(headings))[j])
                    run.font.bold = i == 0 or (j == 0)
                    run.font.color.rgb = RGBColor.from_string(WHITE if i == 0 else INK)
    return shape


def takeaway(slide, statement):
    box(slide, .67, 6.43, 12, .5, fill=NAVY)
    text(slide, .9, 6.5, 11.55, .33, statement, size=15, color=WHITE, anchor="m")


def pct(df, dataset, scenario, scale):
    row = df[(df.dataset == dataset) & (df.scenario == scenario) & (df.scale == scale)]
    assert len(row) == 1, (dataset, scenario, scale)
    assert int(row.iloc[0].reps) == 200
    return f"{row.iloc[0].reject_rate * 100:.1f}"


def selected_pct(df, dataset, scenario):
    row = df[(df.dataset == dataset) & (df.scenario == scenario)]
    assert len(row) == 1 and int(row.iloc[0].reps) == 100
    return f"{row.iloc[0].reject_rate * 100:.0f}%"


def card(slide, x, y, w, h, heading, body):
    box(slide, x, y, w, h, fill=WHITE, line=MIST)
    text(slide, x + .17, y + .14, w - .34, .32, heading, size=14, color=TEAL, bold=True)
    text(slide, x + .17, y + .58, w - .34, h - .67, body, size=13, color=INK)


def equation(slide, name: str, latex: str, x: float, y: float, w: float, h: float,
             color: str = NAVY, fontsize: int = 25) -> None:
    """Render math as a transparent image, matching the equation art on slide 23."""
    target = HERE / "figures" / f"equation_{name}.png"
    target.parent.mkdir(exist_ok=True)
    fig = plt.figure(figsize=(12, .8), dpi=240)
    fig.patch.set_alpha(0)
    fig.text(.01, .5, f"${latex}$", ha="left", va="center", fontsize=fontsize,
             color=f"#{color}", fontfamily="STIXGeneral")
    fig.savefig(target, transparent=True, bbox_inches="tight", pad_inches=.01)
    plt.close(fig)
    with Image.open(target) as im:
        cropped = im.crop(im.getchannel("A").getbbox())
        cropped.save(target)
        ratio = cropped.width / cropped.height
    fitted_w = min(w, h * ratio)
    fitted_h = fitted_w / ratio
    slide.shapes.add_picture(str(target), Inches(x), Inches(y + (h - fitted_h) / 2),
                             width=Inches(fitted_w), height=Inches(fitted_h))


def label(slide, x: float, y: float, w: float, heading: str, body: str) -> None:
    text(slide, x, y, w, .25, heading, size=12.5, color=TEAL, bold=True)
    text(slide, x, y + .32, w, .55, body, size=12.5, color=INK)


def main():
    original = HERE / "inputs" / "Week9_source.pptx"
    iid = pd.read_csv(HERE / "results" / "bandwidth_test_summary.csv")
    ar = pd.read_csv(HERE / "results" / "bandwidth_ar_test_summary.csv")
    selected = pd.read_csv(HERE / "results" / "selected_bandwidth_summary.csv")
    prs = Presentation(original)
    assert len(prs.slides) == 24

    # Two Week 9 statements were provisional under iid errors; mark them as such
    # in this updated copy, keeping all original tables and findings visible.
    s = prs.slides[9]
    replace_one(s, "Bandwidth is fine; autocorrelated errors are not", "Bandwidth needs re-checking; AR errors remain")
    replace_one(s, "Narrower h: more power, size closer to nominal (11% at 10% for c = 0.5). The rule is valid; keep it.",
                "Under i.i.d. errors, narrower h raised power. Week 11 checks whether that conclusion survives persistent noise.")
    replace_one(s, "The main finding: with realistic errors the test always rejects, so real-data rejections are not yet evidence.",
                "Week 11 update: tuning bandwidth alone does not fix false rejections under persistent errors.")
    s = prs.slides[14]
    replace_one(s, "rule of thumb (c = 1)", "Week 9: rule of thumb")
    replace_one(s, "valid; narrower gains are small", "i.i.d. benchmark only; see update")
    replace_one(s, "One open decision blocks the rest: how the bootstrap should handle autocorrelated errors.",
                "Week 11 addendum: re-check bandwidth before inference; then validate the bootstrap under persistent errors.")

    # 25: establish the model, every symbol, and the actual null before results.
    s = new_slide(prs, bg=NAVY)
    text(s, .67, .4, 12, .3, "WEEK 11 · FROM LAST MEETING", size=14, bold=True, color="8ED1C7")
    text(s, .67, .92, 12, .75, "Start with the model and the question", size=30,
         bold=True, color=WHITE, font="Georgia")
    equation(s, "model", r"x_{it}=\lambda_i^{\top}f_t+e_{it}", .72, 1.85, 5.8, .54,
             color=WHITE, fontsize=31)
    text(s, 6.48, 1.89, 5.8, .5, "i = maturity;  t = month", size=17, color="D9E1F0")
    text(s, .72, 2.55, 11.8, .46,
         "x = standardized yield;  f = common factors;  λ = maturity loading;  e = fitted residual.",
         size=17, color=WHITE)
    for x, title, body in [
        (.67, "FIXED MODEL · H₀", "Each maturity has one loading over the sample. We fit either 3 or 4 factors by PCA."),
        (4.75, "CHANGING LOADINGS · H₁", "Su–Wang compares the fixed fit with a local fit whose loadings may vary over time."),
        (8.83, "WHAT THE TEST REPORTS", "The full-sample test says reject or do not reject. It does not estimate a break date."),
    ]:
        box(s, x, 3.35, 3.83, 2.15, fill="203465")
        text(s, x + .18, 3.59, 3.45, .38, title, size=14.5, bold=True, color="8ED1C7")
        text(s, x + .18, 4.12, 3.45, 1.15, body, size=15, color=WHITE)
    text(s, .67, 6.3, 11.5, .48, "Our 3→4 factor simulation is one chosen alternative; it is not Su–Wang's fixed-factor loading-change design.",
         size=15, color="D9E1F0")
    text(s, 12.08, 7.02, .58, .23, "25", size=14, color="D9E1F0", align="r")

    # 26: define serial correlation before showing the empirical measurements.
    s = new_slide(prs)
    header(s, "V · WHY AR ENTERS", "The fitted residual remains persistent in both data sets",
           "First define the diagnostic: does a maturity's residual this month resemble last month's?", "26")
    equation(s, "residual_rho", r"\rho_1(\widehat e_i)=\operatorname{Corr}(\widehat e_{it},\widehat e_{i,t-1})",
             .72, 1.88, 7.4, .48, fontsize=25)
    text(s, 8.2, 1.85, 4.42, .68, "Report the median across 8 matched maturities; larger positive values mean more persistence.",
         size=13, color=INK)
    text(s, .67, 2.7, 11.9, .32,
         "1990–2009, 240 monthly observations; standardize each maturity, then fit fixed-loading PCA.",
         size=12.5, color=TEAL, bold=True)
    tbl(s, .67, 3.11, 12, 1.4, ["Number of factors", "JKV zero-coupon", "Treasury par"],
        [("3 factors", "0.717", "0.694"), ("4 factors", "0.554", "0.513")],
        widths=[4, 4, 4], sizes=[13, 13, 13])
    text(s, .67, 4.83, 11.9, .56,
         "Literature: Diebold–Li motivates factor descriptions of yields; Dempster–Tang studies correlated measurement errors. Su–Wang's A.7(i) uses a martingale-difference idiosyncratic error; its bootstrap does not recreate monthly AR errors.",
         size=12.6, color=INK)
    text(s, .67, 5.59, 11.9, .36,
         "Sources: Diebold–Li (2006); Dempster–Tang (2011); Su–Wang (2017, Assumption A.7 and §4.6).",
         size=11, color=GREY)
    takeaway(s, "A fourth factor reduces persistence, but the remaining correlation does not reveal its cause.")

    # 27: give the prediction equation and both score definitions before the table.
    s = new_slide(prs)
    header(s, "V · RESIDUAL FIT", "AR(1) predicts residuals; higher orders add little",
           "Fixed 3-factor PCA; refit on past months, then evaluate three rolling 48-month holdouts.", "27")
    equation(s, "ar_model", r"\widehat e_{it}=\phi_i\widehat e_{i,t-1}+\nu_{it}",
             .72, 1.83, 5.8, .5, fontsize=26)
    text(s, 6.7, 1.83, 5.85, .55, "AR(1) shown; AR(2) and AR(3) add lags. ν is the prediction error.",
         size=13, color=INK)
    label(s, .72, 2.37, 5.78, "MSE / AR(0)",
          "Within each holdout: mean ν² / mean residual²; table reports median over 3 folds. Lower is better.")
    label(s, 6.7, 2.37, 5.78, "Innovation ρ₁", "Lag-1 correlation of ν; median across maturities and folds, nearer 0 is better.")
    tbl(s, .67, 3.36, 12, 2.58,
        ["Data / model", "MSE ratio", "Innovation ρ₁", "Interpretation"],
        [
            ("JKV · AR(0)", "1.000", "0.645", "reference: predict zero"),
            ("JKV · AR(1)", "0.366", "0.004", "63% lower forecast MSE"),
            ("JKV · AR(2)", "0.369", "0.047", "similar to AR(1)"),
            ("JKV · AR(3)", "0.347", "0.045", "slightly lower MSE"),
            ("Treasury · AR(0)", "1.000", "0.650", "reference: predict zero"),
            ("Treasury · AR(1)", "0.386", "0.050", "61% lower forecast MSE"),
            ("Treasury · AR(2)", "0.386", "0.092", "same MSE as AR(1)"),
            ("Treasury · AR(3)", "0.389", "0.063", "no MSE improvement"),
        ], widths=[3.4, 2.0, 2.3, 4.3], sizes=[12, 12, 12, 12])
    text(s, .67, 6.02, 11.9, .26,
         "Pooled AR(1) and ridge VAR(1) also tested; no consistent gain. Factor scores use the current yield curve: this is a residual diagnostic.",
         size=11.3, color=GREY)
    takeaway(s, "AR(1) describes residual persistence; predictive fit alone does not validate the loading test.")

    # 28: explain size and power, then compare methods under identical truth.
    s = new_slide(prs)
    header(s, "V · BOOTSTRAP EXPERIMENT", "Can an AR bootstrap restore a reliable test?",
           "Known-truth simulation: 240 months, 200 panels per case, 5% rejection threshold; error AR(1) coefficient = 0.3.", "28")
    label(s, .72, 1.86, 5.78, "SIZE · false positive rate", "Reject when fixed 3-factor loadings are truly unchanged; target ≈ 5%.")
    label(s, 6.7, 1.86, 5.78, "POWER · detection rate", "Reject when a half-strength fourth factor starts at month 120; higher is better at controlled size.")
    text(s, .72, 2.82, 11.8, .25, "Each cell below is size / power (%). The generating change is known; the test is over the full sample.",
         size=12.5, color=TEAL, bold=True)
    tbl(s, .67, 3.16, 12, 2.46,
        ["Bootstrap", "JKV · 17 maturities", "Treasury · 8 maturities"],
        [
            ("Original · independent months", "95.0 / 100.0", "62.5 / 89.0"),
            ("Global AR(1) · fixed-fit residual", "3.0 / 17.0", "4.5 / 13.0"),
            ("Local AR(1) · local-fit residual", "11.0 / 43.5", "9.0 / 28.5"),
            ("Pooled AR(1)", "3.0 / 17.0", "4.5 / 14.5"),
            ("Common-AR prewhitening", "2.5 / 23.0", "4.0 / 17.0"),
        ], widths=[5.6, 3.2, 3.2], sizes=[12, 12, 12])
    text(s, .67, 5.78, 11.9, .44,
         "Global and local each estimate one slope per maturity over all months; they differ in which fitted residual is used. Pooled shares one slope across maturities.",
         size=11.8, color=GREY)
    takeaway(s, "Original bootstrap severely over-rejects; AR versions trade size control against weak-change power.")

    # 29: separate a residual diagnostic from test calibration.
    s = new_slide(prs)
    header(s, "V · ADVISOR'S BANDWIDTH QUESTION", "Narrower h improves fit but does not repair rejection",
           "Advisor's hypothesis: if factors are fixed at 3 or 4, tune the local-fit bandwidth before testing.", "29")
    equation(s, "bandwidth", r"h=c\,h_{\mathrm{paper}}", .72, 1.86, 4.2, .43, fontsize=27)
    text(s, 4.72, 1.87, 7.7, .48,
         "h is the kernel half-window; c = 0.5 uses half the paper bandwidth, so the local loading fit uses nearer months.",
         size=13, color=INK)
    label(s, .72, 2.62, 5.78, "REAL DATA · residual persistence",
          "Median lag-1 correlation after local 3-factor fitting; lower means less persistence in that fit.")
    label(s, 6.7, 2.62, 5.78, "SIMULATION · false rejection",
          "No loading change, error AR(1) with coefficient 0.3, original bootstrap; closer to 5% means better test size.")
    tbl(s, .67, 3.55, 12, 1.42,
        ["Bandwidth", "JKV residual ρ₁", "CMT residual ρ₁", "JKV size", "Treasury size"],
        [("c = 1", "0.452", "0.619", "92.0%", "60.0%"),
         ("c = 0.5", "0.355", "0.517", "98.5%", "89.5%")],
        widths=[2.8, 2.3, 2.3, 2.3, 2.3], sizes=[12, 12, 12, 12, 12])
    text(s, .67, 5.24, 11.9, .77,
         "The two columns measure different things. h controls the local comparison, while the null model's fixed-loading fit and the bootstrap still need a valid serial-error treatment. Blocked CV tended to select wide h, including at its grid boundary in simulations.",
         size=12.5, color=GREY)
    takeaway(s, "A smaller local residual ρ₁ does not imply a correctly calibrated rejection threshold.")

    s = new_slide(prs)
    header(s, "V · WEEK 11 / COMPLETE PIPELINE", "Re-selecting h in every bootstrap draw is not the final fix",
           "Blocked CV chooses h on the data; we repeat that selection inside each AR-bootstrap draw.", "30")
    rows = [
        ("JKV · 17 tenors", selected_pct(selected, "JKV17", "null3_iid"),
         selected_pct(selected, "JKV17", "null3_ar03"),
         selected_pct(selected, "JKV17", "null4_ar03"),
         selected_pct(selected, "JKV17", "alt3to4_ar03")),
        ("Treasury · 8 tenors", selected_pct(selected, "Treasury8", "null3_iid"),
         selected_pct(selected, "Treasury8", "null3_ar03"),
         selected_pct(selected, "Treasury8", "null4_ar03"),
         selected_pct(selected, "Treasury8", "alt3to4_ar03")),
    ]
    label(s, .72, 1.87, 5.78, "BLOCKED CV · how h is chosen",
          "Hold out each 6-month block plus a 6-month buffer; minimize local reconstruction error over c = 0.5, 1, 2.")
    label(s, 6.7, 1.87, 5.78, "TABLE · what is measured",
          "Rejection frequency in 100 known-truth panels; size under no change, power under 3→4 at midpoint.")
    tbl(s, .67, 2.88, 12, 1.52,
        ["Data", "3 factors\niid size", "3 factors\nAR size", "4 factors\nAR size", "3→4\nAR power"],
        rows, widths=[3.25, 2.18, 2.18, 2.18, 2.21], sizes=[12, 12, 12, 12, 12])
    text(s, .67, 4.68, 11.9, .77,
         "T = 240, 5% test, 199 draws per panel; AR coefficient = 0.3. Every observed panel selected c = 2, the widest tested value. The low false-positive rates here come with only 12–13% detection of the weak fourth factor.",
         size=13, color=INK)
    text(s, .67, 5.7, 11.9, .34,
         "Next: compare fixed-loading models with serially correlated measurement error, then validate size and power before interpreting dates.",
         size=12.5, color=GREY)
    takeaway(s, "The current CV + AR procedure is promising for size in this DGP, but its power is weak and h hits the boundary.")

    out = HERE / "slides" / "Week11_Bandwidth_Update.pptx"
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(out)
    print(out)


if __name__ == "__main__":
    main()
