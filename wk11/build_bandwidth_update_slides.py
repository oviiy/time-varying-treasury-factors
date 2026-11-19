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

    # 25: section / simple causal map.
    s = new_slide(prs, bg=NAVY)
    text(s, .67, .4, 12, .3, "WEEK 11 · FOLLOW-UP TO LAST MEETING", size=14, bold=True, color="8ED1C7")
    text(s, .67, 1.05, 12, 1.13, "Can we trust the full-sample rejection?", size=31, bold=True,
         color=WHITE, font="Georgia")
    text(s, .67, 2.19, 12, .55, "Last meeting: pause break dating; examine predictable residuals. New advice: fix rank and tune bandwidth.",
         size=17, color="D9E1F0")
    for x, title, body in [
        (.67, "1 · FROM THE MEETING", "First establish size and power; check whether the model or its error process is misspecified."),
        (4.75, "2 · WHAT WE DID", "Compare data and ranks; tune h; test known no-change and 3-to-4-change simulations."),
        (8.83, "3 · WHAT WE FOUND", "Bandwidth helps fit. AR bootstrap reduces false rejection but weak-change power stays low."),
    ]:
        box(s, x, 3.21, 3.83, 2.17, fill="203465")
        text(s, x + .18, 3.46, 3.5, .38, title, size=16, bold=True, color="8ED1C7")
        text(s, x + .18, 3.98, 3.46, 1.1, body, size=17, color=WHITE)
    text(s, .67, 6.74, 11, .35, "Week 9 results remain; slides 26–30 show the new evidence.", size=13, color="D9E1F0")
    text(s, 12.08, 7.02, .58, .23, "25", size=14, color="D9E1F0", align="r")

    # 26: observational fit diagnostic.
    s = new_slide(prs)
    header(s, "V · WEEK 11 / REAL DATA", "Narrower h reduces residual persistence — but may overfit",
           "h = c × Su–Wang rule; rank held at 3 or 4. Six-month blocked reconstruction chooses h by held-out fit.", "26")
    rows = [
        ("JKV · 17 tenors · r=3", ".452", ".355", ".5", ".355"),
        ("JKV · 17 tenors · r=4", ".331", ".259", "3", ".441"),
        ("CMT · 8 tenors · r=3", ".619", ".517", "1", ".619"),
        ("CMT · 8 tenors · r=4", ".474", ".315", "1.5", ".508"),
        ("GSW · modern · r=3", ".636", ".509", "3", ".764"),
        ("Treasury · modern · r=3", ".651", ".567", "1.5", ".694"),
    ]
    tbl(s, .67, 1.94, 12, 3.26, ["Panel", "Residual ρ₁\nc=1", "Residual ρ₁\nc=.5", "CV chooses c", "ρ₁ at CV c"], rows,
        widths=[4.5, 1.65, 1.65, 2.1, 2.1], sizes=[12.5, 12, 12, 12, 12])
    text(s, .7, 5.37, 11.7, .77,
         "Example: JKV r=4 becomes less persistent at c=.5, but blocked CV picks c=3. A very narrow window can fit noise that does not repeat in held-out months.",
         size=14, color=GREY)
    takeaway(s, "Bandwidth matters for fit, but making in-sample residuals look white is not a selection rule.")

    # 27: controlled mechanisms.
    s = new_slide(prs)
    header(s, "V · WEEK 11 / KNOWN TRUTH", "Three explanations can produce persistent residuals",
           "No structural change in any row. Mean median residual lag-1 correlation across 60 panels, T = 240.", "27")
    tbl(s, .67, 1.94, 12, 2.45,
        ["Known truth / fitted rank", "JKV c=.25", "JKV c=1", "Treasury c=.25", "Treasury c=1"],
        [
            ("3 factors, iid error / fit 3", "−.165", "−.057", "−.153", "−.049"),
            ("3 factors, AR(.3) error / fit 3", ".050", ".223", ".075", ".231"),
            ("4 factors, iid error / fit 3", "−.097", ".070", ".051", ".322"),
            ("4 factors, AR(.3) error / fit 4", "−.035", ".200", "≈0", ".207"),
        ], widths=[4.5, 1.65, 1.65, 2.1, 2.1], sizes=[12, 12, 12, 12, 12])
    card(s, .67, 4.65, 5.82, 1.42, "Missing factor", "Yes: fitting 3 when truth is 4 can leave persistent residuals.")
    card(s, 6.77, 4.65, 5.9, 1.42, "Correct rank, truly AR error", "Also yes: residual persistence remains even when rank is right.")
    takeaway(s, "A narrow h can hide real AR errors; residual whiteness alone cannot identify the cause.")

    # 28: fixed-bandwidth size in the original bootstrap.
    s = new_slide(prs)
    header(s, "V · WEEK 11 / SIZE TEST", "Does tuning h fix the original bootstrap? No.",
           "Full-sample 5% test; 200 panels per cell, B=199. Null: fixed loadings, error AR(.3).", "28")
    rows = []
    for ds, label in [("JKV17", "JKV · r=3"), ("Treasury8", "Treasury · r=3"),
                      ("JKV17", "JKV · r=4"), ("Treasury8", "Treasury · r=4")]:
        scen = "null3_ar03" if "r=3" in label else "null4_ar03"
        rows.append((label, *[pct(iid, ds, scen, c) + "%" for c in (.5, 1., 2.)]))
    tbl(s, .67, 1.91, 12, 2.35, ["False rejection / size", "c=.5", "c=1", "c=2"], rows,
        widths=[4.8, 2.4, 2.4, 2.4], sizes=[14, 14, 14, 14])
    card(s, .67, 4.58, 5.82, 1.5, "Why this is decisive", "The fitted rank is correct and there is no break. Nominal size should be about 5%.")
    card(s, 6.77, 4.58, 5.9, 1.5, "The mismatch", "Smaller h lowers residual ρ₁, yet raises false rejections under AR errors.")
    takeaway(s, "A fit diagnostic cannot stand in for a size check of the entire test and bootstrap.")

    # 29: candidate AR bootstrap, matched null/alternative, then decision.
    s = new_slide(prs)
    header(s, "V · WEEK 11 / DECISION", "AR bootstrap helps size; the power cost remains",
           "Per-maturity AR(1) bootstrap crossed with h; same 200-panel AR(.3) DGP and 5% test.", "29")
    rows = []
    for ds, label in [("JKV17", "JKV"), ("Treasury8", "Treasury")]:
        for c in (.5, 1., 2.):
            rows.append((label, str(c).rstrip("0").rstrip("."), pct(ar, ds, "null3_ar03", c) + "%",
                         pct(ar, ds, "alt3to4_ar03", c) + "%"))
    tbl(s, .67, 1.86, 7.1, 3.9, ["Panel", "c", "size", "3→4 power"], rows,
        widths=[2.3, 1.2, 1.7, 1.9], sizes=[12.5, 12, 12, 12])
    card(s, 8.06, 1.86, 4.6, 1.66, "What we can keep", "The meeting's size/power logic: compare a known no-change case with the same error process plus a change.")
    card(s, 8.06, 3.73, 4.6, 2.03, "What is still open", "Re-selecting h inside every bootstrap still leaves weak-change power low. See the final check next.")
    takeaway(s, "AR bootstrap is promising for size, but is not yet a reliable final test of weak changes.")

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
