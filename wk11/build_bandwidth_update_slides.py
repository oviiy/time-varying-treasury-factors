"""Append a concise Week 11 addendum to a copy of the original Week 9 deck.

Run after both bandwidth Monte Carlo scripts. The Week 9 source is never modified.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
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

    # 25: define the estimand and distinguish fixed fit, residual, and local test.
    s = new_slide(prs, bg=NAVY)
    text(s, .67, .4, 12, .3, "WEEK 11 · FROM LAST MEETING", size=14, bold=True, color="8ED1C7")
    text(s, .67, .96, 12, .75, "What are we fitting — and what are we testing?", size=30,
         bold=True, color=WHITE, font="Georgia")
    text(s, .67, 1.92, 12, .58, "yₜ(m) = λ(m)′Fₜ + uₜ(m)     |     Fixed loadings under H₀; 3 or 4 factors",
         size=23, color=WHITE)
    for x, title, body in [
        (.67, "FIXED FACTOR FIT", "Global PCA estimates fixed loadings. Choosing 3 or 4 factors changes what the model can explain."),
        (4.75, "WHAT IS LEFT OVER?", "A persistent fitted residual may reflect an omitted factor, changing loadings, or truly persistent error."),
        (8.83, "THE FULL-SAMPLE TEST", "Su–Wang compares fixed and local fits. Bandwidth h controls the local fit; bootstrap supplies the rejection threshold."),
    ]:
        box(s, x, 3.04, 3.83, 2.52, fill="203465")
        text(s, x + .18, 3.3, 3.45, .38, title, size=15, bold=True, color="8ED1C7")
        text(s, x + .18, 3.82, 3.45, 1.46, body, size=15.5, color=WHITE)
    text(s, .67, 6.48, 11.5, .38, "Meeting decision: validate the full-sample test before interpreting real-data rejections or break dates.",
         size=15, color="D9E1F0")
    text(s, 12.08, 7.02, .58, .23, "25", size=14, color="D9E1F0", align="r")

    # 26: literature and empirical observations together.
    s = new_slide(prs)
    header(s, "V · LITERATURE + TREASURY DATA", "Persistent pricing errors are a known yield-curve issue",
           "Three papers frame the question; our matched-data check shows the symptom in both JKV and Treasury.", "26")
    card(s, .67, 1.83, 3.83, 1.67, "Diebold–Li · 2006", "Three-factor Nelson–Siegel fits leave persistent pricing errors.")
    card(s, 4.75, 1.83, 3.83, 1.67, "Dempster–Tang · 2011", "Measurement errors can be correlated across maturity and time, changing model estimates.")
    card(s, 8.83, 1.83, 3.83, 1.67, "Su–Wang · 2017", "Their test needs a martingale-difference error; its bootstrap does not preserve AR over months.")
    text(s, .67, 3.69, 11.9, .33, "Same 1990–2009 months and eight maturities: median lag-1 correlation of fixed-PCA residuals",
         size=13, color=TEAL, bold=True)
    tbl(s, .67, 4.1, 12, 1.35, ["Fixed fit", "JKV zero-coupon", "Treasury par"],
        [("3 factors", ".717", ".694"), ("4 factors", ".554", ".513")],
        widths=[4.0, 4.0, 4.0], sizes=[13, 13, 13])
    text(s, .67, 5.62, 12, .42,
         "Sources: Diebold–Li, J. Econometrics 130 (2006); Dempster–Tang, J. Banking & Finance 35 (2011); Su–Wang, J. Econometrics 198 (2017).",
         size=10.5, color=GREY)
    takeaway(s, "The symptom is real across data; it does not identify whether the model or true error process causes it.")

    # 27: distinguish predictive AR fitting from structural test validity.
    s = new_slide(prs)
    header(s, "V · RESIDUAL FIT", "AR(1) predicts the fitted residual; higher orders do not clearly help",
           "Three rolling 48-month holdouts, fixed 3-factor PCA; lower MSE ratio and innovation ρ₁ nearer zero are better.", "27")
    tbl(s, .67, 1.86, 12, 3.43,
        ["Panel / residual model", "MSE / AR(0)", "Innovation ρ₁", "What changes"],
        [
            ("JKV · AR(0)", "1.000", ".645", "baseline"),
            ("JKV · AR(1)", ".366", ".004", "strong predictive gain"),
            ("JKV · AR(2)", ".369", ".047", "no clear gain"),
            ("JKV · AR(3)", ".347", ".045", "MSE lower; innovation less white"),
            ("Treasury · AR(0)", "1.000", ".650", "baseline"),
            ("Treasury · AR(1)", ".386", ".050", "strong predictive gain"),
            ("Treasury · AR(2)", ".386", ".092", "no clear gain"),
            ("Treasury · AR(3)", ".389", ".063", "no clear gain"),
        ], widths=[3.3, 2.05, 2.05, 4.6], sizes=[11.5, 11.5, 11.5, 11.5])
    text(s, .67, 5.51, 11.9, .59,
         "Pooled AR(1) and ridge VAR(1) were also tried; neither wins consistently. This predicts a fitted residual, using the current yield curve to estimate its factor score — not a joint factor + AR model.",
         size=12.5, color=GREY)
    takeaway(s, "Predictable residuals justify model review; AR forecast fit alone cannot validate a loading test.")

    # 28: matched size/power across bootstrap methods.
    s = new_slide(prs)
    header(s, "V · BOOTSTRAP EXPERIMENT", "What happens if the error really is AR(0.3)?",
           "Known truth, T=240, 200 panels per cell; each pair is no-change size / half-strength 3→4 power (%).", "28")
    tbl(s, .67, 1.89, 12, 3.12,
        ["Bootstrap method", "JKV · 17 tenors", "Treasury · 8 tenors"],
        [
            ("Original iid months", "95.0 / 100.0", "62.5 / 89.0"),
            ("Global per-tenor AR(1)", "3.0 / 17.0", "4.5 / 13.0"),
            ("Local per-tenor AR(1)", "11.0 / 43.5", "9.0 / 28.5"),
            ("Pooled AR(1)", "3.0 / 17.0", "4.5 / 14.5"),
            ("Common-AR prewhitening", "2.5 / 23.0", "4.0 / 17.0"),
        ], widths=[5.0, 3.5, 3.5], sizes=[12.5, 12.5, 12.5])
    text(s, .67, 5.2, 11.9, .78,
         "Read size first: a method that rejects with no change cannot claim useful power. Global AR controls these nulls but detects fewer weak changes; local AR detects more and over-rejects.",
         size=13, color=GREY)
    takeaway(s, "AR(1) can improve calibration in a specified DGP; no tested version solves size and weak power together.")

    # 29: the advisor's bandwidth hypothesis, with fit and test on separate axes.
    s = new_slide(prs)
    header(s, "V · ADVISOR'S BANDWIDTH QUESTION", "Narrower h improves fit but does not repair rejection",
           "h = c × paper rule; a local-fit diagnostic and a full-sample size check answer different questions.", "29")
    card(s, .67, 1.89, 5.82, 1.76, "Observed local residuals · 3 factors",
         "JKV: ρ₁ .452 → .355; CMT: .619 → .517 when c moves from 1 to .5.")
    card(s, 6.77, 1.89, 5.9, 1.76, "Known no-change AR(.3) · original bootstrap",
         "The same narrower h raises false rejection: JKV 92% → 98.5%; Treasury 60% → 89.5%.")
    card(s, .67, 3.92, 5.82, 1.73, "Why the distinction matters",
         "h tunes the local comparison, not the fixed-loading PCA baseline. A white-looking local residual can hide true AR error.")
    card(s, 6.77, 3.92, 5.9, 1.73, "What the selection check found",
         "Blocked CV often picks a wide h; on simulated panels it reached the widest candidate even under weak change.")
    takeaway(s, "The advisor's check was necessary. Bandwidth choice alone is not an AR-error solution.")

    s = new_slide(prs)
    header(s, "V · WEEK 11 / COMPLETE PIPELINE", "Re-selecting h in every bootstrap draw is not the final fix",
           "Blocked CV + per-maturity AR bootstrap; 100 panels per cell, B=199, T=240, 5% test.", "30")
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
    tbl(s, .67, 1.88, 12, 1.76,
        ["Panel", "r=3 iid\nsize", "r=3 AR(.3)\nsize", "r=4 AR(.3)\nsize", "3→4 AR(.3)\npower"],
        rows, widths=[3.45, 2.1, 2.18, 2.18, 2.09], sizes=[12, 11, 11, 11, 11])
    card(s, .67, 4.02, 5.82, 1.66, "What the CV actually did",
         "Every observed simulation chose the widest candidate c=2. It rarely varied inside bootstrap draws.")
    card(s, 6.77, 4.02, 5.9, 1.66, "Research decision",
         "Decide whether the paper models persistent measurement errors or changes the dynamic factor specification; validate the test before dating.")
    takeaway(s, "Size is not visibly inflated here, but 12–13% power is low and CV sits at its boundary.")

    out = HERE / "slides" / "Week11_Bandwidth_Update.pptx"
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(out)
    print(out)


if __name__ == "__main__":
    main()
