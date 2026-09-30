"""Final deck stage: main story first, earlier GSW+FRED-based results moved to an appendix, pages renumbered.

Usage: python3 reorder_deck.py IN.pptx OUT.pptx   (IN = output of build_wk4_section.py)
"""
import sys

from pptx import Presentation

from deck_style import DARK_CARD, DARK_LINE, DARK_TEAL, DARK_TEXT, NAVY, WHITE, box, new_slide, notes, text

# Appendix: the MATLAB-code comparison, kept as a limitation (matched by text on the slide, in this order).
APPENDIX_KEYS = ["Aligning with the MATLAB code", "What the MATLAB formulas", "MATLAB alternatives"]
# Last week's slides built on the retired GSW + FRED panel: removed (superseded by the new-data slides).
DROP_KEYS = ["FOLLOW-UP ANALYSES", "Monthly Treasury panel", "Fixed three- and four-factor models reject",
             "Reading the decision", "ROBUSTNESS 01", "Historical-period sensitivity", "ROBUSTNESS 03",
             "Residual persistence"]

def slide_text(s):
    return " ".join(sh.text_frame.text for sh in s.shapes if sh.has_text_frame)


def page_box(s):
    return next((sh for sh in s.shapes if sh.has_text_frame and abs(sh.left / 914400 - 12.08) < 0.05
                 and abs(sh.top / 914400 - 7.02) < 0.05), None)


def set_label(shape, label):
    p = shape.text_frame.paragraphs[0]
    p.runs[0].text = label
    for r in p.runs[1:]:
        r._r.getparent().remove(r._r)


def appendix_divider(prs):
    s = new_slide(prs, bg=NAVY)
    text(s, 0.75, 0.75, 6, 0.25, "APPENDIX", size=8.25, bold=True, color=DARK_TEAL, anchor="m")
    text(s, 0.75, 1.48, 11.5, 0.67, "Limitation: the authors' MATLAB reference code", size=24.75, bold=True,
         color=WHITE, font="Georgia", anchor="m")
    text(s, 0.75, 2.29, 11.5, 0.37, "The supplied code differs from the published formulas and does not reproduce the paper's Table 3.",
         size=12.75, color=DARK_TEXT, anchor="m")
    cards = [("A1", "Size vs the paper", "Five MATLAB choices, alone or together, do not close the gap"),
             ("A2", "Where the formulas differ", "Bias and variance terms vs Theorem 4.1"),
             ("A3", "Decisions by formula", "Same decisions on last week's panel; on new data only Treasury d = 5 differs (SM1/SM2)")]
    for i, (num, head, sub) in enumerate(cards):
        x = 0.69 + i * 3.99
        box(s, x, 3.27, 3.71, 1.7, fill=DARK_CARD, line=DARK_LINE, rounded=True)
        text(s, x + 0.21, 3.46, 3.3, 0.3, num, size=12, bold=True, color=DARK_TEAL, anchor="m")
        text(s, x + 0.21, 3.86, 3.3, 0.4, head, size=12, bold=True, color=WHITE, anchor="m")
        text(s, x + 0.21, 4.3, 3.3, 0.55, sub, size=10.5, color=DARK_TEXT)
    box(s, 0.69, 5.35, 11.95, 0.7, fill="14203F", line=DARK_LINE, rounded=True, radius=0.08)
    text(s, 0.98, 5.35, 11.4, 0.7,
         "All main results use the paper's printed formulas. The MATLAB comparison is reported as a limitation of the reference "
         "implementation, not as an alternative test.", size=11, bold=True, color=DARK_TEXT, anchor="m")
    notes(s,
          "附录只保留和作者MATLAB代码的比较，作为局限：代码和论文公式不完全一致，也复现不了论文Table 3的size。主体结论全部用论文印刷的公式。"
          "上周基于GSW数据的其他结论已经删除，由用JKV和财政部数据重做的结果代替。",
          "The appendix keeps only the comparison with the authors' MATLAB code, as a limitation: the code differs from the published "
          "formulas and does not reproduce the paper's Table 3 size. All main results use the printed formulas. Last week's other "
          "GSW-based results were removed and replaced by the reruns on JKV and Treasury data.",
          "references/matlab code-revised/; wk4/WK4_TALKING_POINTS_ZH_EN.md")
    return s

def main(src, out):
    prs = Presentation(src)
    els = list(prs.slides._sldIdLst)
    texts = [slide_text(sl) for sl in prs.slides]
    appendix = []
    for key in APPENDIX_KEYS:
        hits = [i for i, t in enumerate(texts) if key in t]
        assert len(hits) == 1, f"'{key}' matched slides {hits}"
        appendix.append(hits[0])
    drop = []
    for key in DROP_KEYS:
        hits = [i for i, t in enumerate(texts) if key in t]
        assert len(hits) == 1, f"'{key}' matched slides {hits}"
        drop.append(hits[0])
    main_idx = [i for i in range(len(els)) if i not in appendix and i not in drop]
    appendix_divider(prs)
    ids = prs.slides._sldIdLst
    div_el = list(ids)[-1]
    for el in list(ids):
        ids.remove(el)
    for i in drop:
        prs.part.drop_rel(els[i].rId)
    for el in [els[i] for i in main_idx] + [div_el] + [els[i] for i in appendix]:
        ids.append(el)
    n_main = len(main_idx)
    for pos, sl in enumerate(prs.slides, 1):
        box_ = page_box(sl)
        if box_ is not None:
            set_label(box_, f"{pos:02d}" if pos <= n_main else f"A{pos - n_main - 1}")
    prs.save(out)
    print(f"saved {out}: {n_main} main + divider + {len(appendix)} appendix = {len(prs.slides)} slides")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
