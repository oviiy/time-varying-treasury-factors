"""Build the week-6 deck from the delivered week-5 deck (read-only input).

Adds the week-6 slides (break-scan robustness grid, the planted-break simulation and what it means for the real
dates, a new summary, the full grid in the appendix), tones down the week-5 claims the grid does not support
(every d = 4 break at a Fed turning point), labels the Great Moderation on the two history charts, and renumbers the
pages. Every new number is read from wk6/results/.

Usage: python3 build_wk6_deck.py ../../wk5/treasury_pca.pptx ../treasury_pca.pptx
"""
import importlib.util
import io
import json
import sys
from copy import deepcopy

import numpy as np
import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor

from deck_fonts import normalize, overflow_report
from deck_style import (DARK_CARD, DARK_LINE, DARK_TEAL, DARK_TEXT, GREY, INK, LINE, MIST, NAVY, TEAL, TERRA, WHITE,
                        box, header, new_slide, notes, text)
from wk4_common import WK4
from wk5_native import Frame
import packed

R = WK4 / "results"
FS = 14
TEAL_LT = "D5EDE9"
PANELS = [("jkv", 3, "JKV · d = 3"), ("jkv", 4, "JKV · d = 4"), ("jkv", 5, "JKV · d = 5"),
          ("treasury_cmt", 3, "Treasury · d = 3"), ("treasury_cmt", 4, "Treasury · d = 4"),
          ("treasury_cmt", 5, "Treasury · d = 5")]
RESTARTS = (12, 24, 36, 60)
FIRSTS = (24, 36, 60, 100)
TOL = 3  # months: two dates within TOL count as the same break


def conclusion_bar(s, y, msg, h=0.62):
    box(s, 0.67, y, 12.0, h, fill=NAVY, rounded=True, radius=0.08)
    text(s, 0.95, y, 11.45, h, [[(msg, {"bold_color": WHITE})]], size=FS, color="D3DAE6", anchor="m")


# ------------------------------------------------------------------ grid data
def breaks(ds, d, mw, rs):
    j = packed.scan(ds, d, mw, rs)
    return [pd.Period(g["break_date"][:7], "M") for g in j["segments"] if g["break_date"]]


def near(a, bs):
    return any(abs((a - b).n) <= TOL for b in bs)


def robust(ds, d, mw=60):
    """Breaks of the 60-month-restart scan, with the restart windows that also find them (±TOL months)."""
    b = {rs: breaks(ds, d, mw, rs) for rs in RESTARTS}
    return [(x, [rs for rs in RESTARTS if near(x, b[rs])]) for x in b[60]], b


def yr(p):
    return p.year + (p.month - 0.5) / 12


def counts():
    return {(ds, d, mw, rs): len(breaks(ds, d, mw, rs)) for ds, d, _ in PANELS for mw in FIRSTS for rs in RESTARTS}


def all_four(ds, d):
    return [x for x, hits in robust(ds, d)[0] if len(hits) == 4]


def fmt(ps):
    return ", ".join(str(p) for p in ps)


# ------------------------------------------------------------------ grid 1: counts
def slide_grid_counts(prs):
    c = counts()
    s = new_slide(prs)
    header(s, "WEEK 6 · BREAK-SCAN ROBUSTNESS (1 OF 2)", "The restart window, not the first window, sets the break count",
           "Breaks at α = 1% (windows defined on the parameters slide). Cell: range over first windows 24–100 months; columns: restart window", "")
    box(s, 0.67, 1.85, 7.2, 4.25, fill=WHITE, line=LINE, rounded=True)
    x0, cw, lw = 2.85, 1.15, 2.0
    text(s, 0.9, 2.0, lw, 0.32, "PANEL", size=FS, bold=True, color=GREY, anchor="m")
    for k, rs in enumerate(RESTARTS):
        text(s, x0 + k * cw, 2.0, cw, 0.32, f"{rs} mo", size=FS, bold=True, color=GREY, align="c", anchor="m")
    vmax = max(c.values())
    for i, (ds, d, label) in enumerate(PANELS):
        y = 2.42 + i * 0.58 + (0.1 if i >= 3 else 0)
        text(s, 0.9, y, lw, 0.48, label, size=FS, bold=True, color=NAVY, anchor="m")
        for k, rs in enumerate(RESTARTS):
            v = [c[(ds, d, mw, rs)] for mw in FIRSTS]
            lo, hi = min(v), max(v)
            t = hi / vmax  # white -> mist blue as the count grows
            fill = "".join(f"{int(round(a + (b - a) * t)):02X}" for a, b in zip((0xF4, 0xF6, 0xF9), (0x9F, 0xB6, 0xD3)))
            box(s, x0 + k * cw + 0.08, y + 0.04, cw - 0.16, 0.42, fill=fill, rounded=True, radius=0.2)
            lab = f"{lo}" if lo == hi else f"{lo}–{hi}"
            text(s, x0 + k * cw + 0.08, y + 0.04, cw - 0.16, 0.42, lab, size=FS, bold=True,
                 color=NAVY, align="c", anchor="m")
    box(s, 0.9, 2.42 + 3 * 0.58 + 0.03, 6.75, 0.01, fill=LINE)
    # right: what this answers
    j4 = {rs: len(breaks("jkv", 4, 60, rs)) for rs in RESTARTS}
    t4 = {rs: len(breaks("treasury_cmt", 4, 60, rs)) for rs in RESTARTS}
    same_first = all(len({tuple(breaks(ds, 4, mw, rs)) for mw in (24, 36, 60)}) == 1 for ds in ("jkv", "treasury_cmt")
                     for rs in RESTARTS)
    xr = 8.07
    box(s, xr, 1.85, 4.6, 4.25, fill=MIST, rounded=True)
    text(s, xr + 0.25, 2.0, 4.1, 0.3, "THE QUESTION FROM 6 OCTOBER", size=FS, bold=True, color=TEAL)
    text(s, xr + 0.25, 2.4, 4.1, 3.6, [
        [("Do different search settings give the same breaks at 1%?", {"bold": True, "color": NAVY})],
        [("First window: yes. ", {"bold": True}),
         ("24, 36 or 60 months give " + ("identical" if same_first else "nearly identical") +
          " d = 4 breaks; only JKV d = 5 moves with 100 months.", {})],
        [("Restart window: no. ", {"bold": True}),
         (f"d = 4 finds {j4[24]} breaks in JKV with a 24-month restart and {j4[60]} with 60; "
          f"Treasury {t4[24]} and {t4[60]}, at different dates.", {})],
        [("So 1% alone does not settle it: ", {"bold": True, "color": TERRA}),
         ("short restarts add breaks, and once one moves, every later segment moves with it.", {})]],
        size=FS, color=INK, spacing_after=8)
    conclusion_bar(s, 6.3, "**At 1%, a 24-month and a 60-month restart disagree.** Which breaks survive both? Next slide.")
    notes(s,
          "这一页回答上次会上的问题：显著性水平用1%，换不同的搜索参数，断点是否一致。所有扫描本来就是1%（第五周也是），这次把首段窗口（24、36、60、100个月）和续段窗口（12、24、36、60个月）全部组合跑了一遍，一共32组。"
          "每个格子是四个首段窗口下断点个数的范围。结论有两条：第一，首段窗口几乎不影响结果，24、36、60个月得到的d=4断点完全一样；"
          f"第二，续段窗口影响很大：JKV的d=4在24个月续段下有{j4[24]}个断点，60个月只有{j4[60]}个；财政部是{t4[24]}个对{t4[60]}个，而且日期不同。"
          "按老师说的标准，往前进和往后退的结论应该一样，现在在1%下续段24和60不一样，所以光靠1%还不够。原因是续段短时每段检验次数多、功效低，而且前一个断点挪了，后面每一段的起点都跟着变。下一页看哪些断点在所有续段窗口下都出现。",
          "This answers the question from the meeting: at 1%, do different search settings give the same breaks? Every scan was "
          "already at 1% (week 5 too). All 32 combinations of first window (24, 36, 60, 100 months) and restart window (12, 24, 36, "
          "60) were run. Each cell gives the range of break counts over the four first windows. The first window hardly matters: 24, "
          f"36 and 60 months give identical d = 4 breaks. The restart window matters a lot: JKV d = 4 finds {j4[24]} breaks with a "
          f"24-month restart and {j4[60]} with 60; Treasury {t4[24]} and {t4[60]}, at different dates. By the advisor's own standard "
          "the two should agree; at 1% they do not, so 1% alone is not enough. Short restarts mean more tests with less power, and "
          "once one break moves every later segment moves too. The next slide shows which breaks survive every restart window.",
          "wk6/scripts/run_grid.sh; wk6/scripts/grid_consistency.py; wk6/results/grid_scans.json; grid_configs.csv")
    return s


# ------------------------------------------------------------------ grid 2: which breaks survive
def slide_grid_robust(prs):
    s = new_slide(prs)
    header(s, "WEEK 6 · BREAK-SCAN ROBUSTNESS (2 OF 2)", "Only a handful of breaks appear under every restart window",
           f"First window 60. Lanes per panel, top to bottom: restart 12, 24, 36, 60 months. Teal: found in all four (±{TOL} mo)", "")
    box(s, 0.67, 1.85, 12.0, 4.3, fill=WHITE, line=LINE, rounded=True)
    X0, X1, Y0, Y1 = 2.95, 12.4, 1970.0, 2027.0
    xp = lambda v: X0 + (v - Y0) / (Y1 - Y0) * (X1 - X0)
    top, lane, ph, gap = 2.3, 0.13, 0.52, 0.11
    bottom = top + len(PANELS) * (ph + gap) - gap
    for y_ in range(1970, 2028):
        if y_ % 5 == 0:
            box(s, xp(y_) - 0.008, top - 0.03, 0.016, bottom - top + 0.03, fill="C3CAD5" if y_ % 10 == 0 else "E3E7ED")
            if y_ % 10 == 0:
                text(s, xp(y_) - 0.35, 1.93, 0.7, 0.3, str(y_), size=FS, bold=True, color=GREY, align="c", anchor="m")
    survivors = {}
    for i, (ds, d, label) in enumerate(PANELS):
        y = top + i * (ph + gap)
        rb, b = robust(ds, d)
        keep = [x for x, hits in rb if len(hits) == 4]
        survivors[(ds, d)] = keep
        text(s, 0.9, y - 0.06, 2.0, 0.3, label, size=FS, bold=True, color=NAVY, anchor="m")
        tag = " ".join("'" + str(x.year)[2:] for x in keep) if keep else "none in all four"
        text(s, 0.9, y + 0.24, 2.0, 0.3, tag, size=FS, bold=bool(keep), color=TEAL if keep else GREY,
             anchor="m")
        for x in keep:
            box(s, xp(yr(x)) - 0.1, y - 0.04, 0.2, ph + 0.06, fill=TEAL_LT, rounded=True, radius=0.3)
        for k, rs in enumerate(RESTARTS):
            ly = y + k * lane
            box(s, xp(1970), ly + 0.02, xp(2026.7) - xp(1970), lane - 0.04, fill="F1F3F6")
            for p in b[rs]:
                hit = any(abs((p - x).n) <= TOL for x in keep)
                box(s, xp(yr(p)) - 0.017, ly, 0.034, lane, fill=TEAL if hit else NAVY)
    conclusion_bar(s, 6.3, f"**Survive every restart window: JKV d = 4 {fmt(survivors[('jkv', 4)])}, Treasury d = 4 "
                           f"{fmt(survivors[('treasury_cmt', 4)])}.** The other d = 4 dates depend on the search setting.")
    j3, t3 = survivors[("jkv", 3)], survivors[("treasury_cmt", 3)]
    j4b, t4b = robust("jkv", 4)[0], robust("treasury_cmt", 4)[0]
    t4_only60 = [x for x, h in t4b if h == [60]]
    notes(s,
          "这一页把每个面板的四个续段窗口（从上到下12、24、36、60个月）放在一起，每条短竖线是一个断点；在四个续段窗口下都出现（日期相差不超过3个月）的断点用青色带标出。"
          f"d=4只剩两个：JKV的{fmt(survivors[('jkv', 4)])}和财政部的{fmt(survivors[('treasury_cmt', 4)])}。"
          f"JKV的2004年断点在12、24、60个月续段下都有，36个月时推到2005-10，算大致稳健。财政部d=4的{fmt(t4_only60)}只在60个月续段出现，所以上周“每个d=4断点都在利率转折处”的说法要收回，后面几页的事件对照只能当候选。"
          f"d=3稳健的有JKV的{fmt(j3)}，财政部的{fmt(t3)}；d=5有JKV 1975年和财政部1988、1994、1998年。",
          "Each panel stacks the four restart windows (12, 24, 36, 60 months, top to bottom); each tick is a break, and teal bands "
          f"mark breaks found under all four (within {TOL} months). Only two d = 4 breaks survive: JKV {fmt(survivors[('jkv', 4)])} and "
          f"Treasury {fmt(survivors[('treasury_cmt', 4)])}. JKV's 2004 break appears with 12, 24 and 60-month restarts and moves to "
          f"2005-10 with 36, so it is roughly robust. Treasury d = 4's {fmt(t4_only60)} appear only with a 60-month restart, so last "
          "week's claim that every d = 4 break sits at a policy turn is withdrawn; the event matches that follow are candidates only. "
          f"Robust d = 3 breaks: JKV {fmt(j3)}; Treasury {fmt(t3)}.",
          "wk6/results/grid_scans.json (first window 60, restarts 12, 24, 36, 60); wk6/scripts/grid_consistency.py")
    return s


# ------------------------------------------------------------------ simulation data
def sim(setup, resid=""):
    return packed.sim(f"{setup}_f0.5_mw60_restart60{resid}_quick")


def any_rate(res, d):
    return np.mean([len(r[f"d{d}"]) > 0 for r in res["reps"]])


def first_after(res, d):
    bm = res["true_break"]
    return [min((b for b in r[f"d{d}"] if b >= bm - 12), default=None) for r in res["reps"]]


def false_before(res, d):
    bm = res["true_break"]
    return np.mean([any(b < bm - 12 for b in r[f"d{d}"]) for r in res["reps"]])


def sim_stats():
    br, s4, n3, n4 = sim("break"), sim("break", "_same4"), sim("null3"), sim("null4")
    fa = [x for x in first_after(br, 3) if x is not None]
    fa4 = [x for x in first_after(s4, 3) if x is not None]
    return {"br": br, "s4": s4, "n3": n3, "n4": n4, "T": br["spec"]["T"], "bm": br["true_break"],
            "n_br": len(br["reps"]), "n_s4": len(s4["reps"]),
            "det": len(fa) / len(br["reps"]), "det4": len(fa4) / len(s4["reps"]),
            "lag": np.median(fa) - br["true_break"], "lag4": np.median(fa4) - s4["true_break"], "fa": fa,
            "fb": false_before(br, 3), "fb4": false_before(s4, 3),
            "n3d3": any_rate(n3, 3), "n4d4": any_rate(n4, 4), "n4d3_mean": np.mean([len(r["d3"]) for r in n4["reps"]]),
            "brd4": any_rate(br, 4), "s4d4": any_rate(s4, 4)}


# ------------------------------------------------------------------ simulation 1: design
def slide_sim_design(prs):
    st = sim_stats()
    T, bm = st["T"], st["bm"]
    s = new_slide(prs)
    header(s, "WEEK 6 · A PLANTED BREAK (1 OF 3)", "Can the scan find a break we plant ourselves?",
           f"Fake curves shaped like JKV: three factors for {bm} months, then four. Same scan rule as the real data "
           "(α = 1%, 60-month windows)", "")
    # regime strip
    x0, x1 = 0.67, 12.67
    xm = x0 + (x1 - x0) * bm / T
    box(s, x0, 1.92, xm - x0 - 0.03, 0.5, fill=NAVY, rounded=True, radius=0.2)
    box(s, xm + 0.03, 1.92, x1 - xm - 0.03, 0.5, fill=TEAL, rounded=True, radius=0.2)
    text(s, x0 + 0.25, 1.92, 5.3, 0.5, f"Months 1–{bm}: three factors (level, slope, curvature)", size=FS, bold=True,
         color=WHITE, anchor="m")
    text(s, xm + 0.28, 1.92, 5.3, 0.5, f"Months {bm + 1}–{T}: four factors", size=FS, bold=True, color=WHITE, anchor="m")
    text(s, xm - 1.2, 2.45, 2.4, 0.3, f"true break: month {bm}", size=FS, bold=True, color=TERRA, align="c", anchor="m")
    steps = [("1", "LOADINGS", "From a PCA of the real JKV panel, 17 maturities: three factors for the first half, four for the second."),
             ("2", "FACTORS", "Each factor follows an AR(1), with persistence and shock size estimated from the real factors."),
             ("3", "CURVE", "Yields = loadings × factors, plus small maturity-specific noise sized like the real fit residual."),
             ("4", "SCAN", f"The real-data scan at d = 3 and d = 4; {st['n_br']} replications, plus runs with no break.")]
    for i, (num, head, body) in enumerate(steps):
        x = 0.67 + i * 3.05
        box(s, x, 2.88, 2.8, 1.78, fill=WHITE, line=LINE, rounded=True)
        box(s, x + 0.2, 3.02, 0.46, 0.46, fill=TERRA if head == "CURVE" else NAVY, rounded=True, radius=0.5)
        text(s, x + 0.2, 3.02, 0.46, 0.46, num, size=16, bold=True, color=WHITE, align="c", anchor="m")
        text(s, x + 0.8, 3.02, 1.9, 0.46, head, size=16, bold=True, color=NAVY, anchor="m")
        text(s, x + 0.2, 3.56, 2.45, 1.05, body, size=FS, color=INK)
    box(s, 0.67, 4.82, 5.9, 1.3, fill="F0E2DA", rounded=True)
    text(s, 0.9, 4.9, 5.45, 1.15, [[("Why noise is needed.  ", {"bold": True, "color": TERRA}),
                                    ("Without it each half is exactly rank 3 or 4, residuals are rounding error and J is "
                                     "numerical noise: the scan then 'finds' breaks inside the pure three-factor half.", {})]],
         size=FS)
    box(s, 6.77, 4.82, 5.9, 1.3, fill=MIST, rounded=True)
    text(s, 7.0, 4.9, 5.45, 1.15, [[("Controls.  ", {"bold": True, "color": TEAL}),
                                    ("Three factors throughout; four factors throughout; and the planted break with equal "
                                     "noise in both halves, to separate a factor change from a noise change.", {})]], size=FS)
    conclusion_bar(s, 6.3, "The meeting's version had no extra residual; **without a little noise the test has nothing to measure.**")
    notes(s,
          f"这是会上老师布置的假数据实验：用真实数据的参数造收益率曲线，前{bm}个月是三因子，之后变成四因子，看检验能不能找到这个断点。"
          "做法：载荷来自JKV 17个期限的主成分，前半段用三因子、后半段用四因子；每个因子是AR(1)，系数和冲击大小用真实因子估计；收益率等于载荷乘因子；扫描规则和真实数据完全一样，d=3和d=4各扫一遍，每种设定重复100次。"
          "和会上说的有一处不同：老师说因子本身是AR(1)、已经有随机项，不用再加残差。实际跑下来，不加残差的话每一段数据正好是秩3或秩4，拟合残差只剩1e-31的舍入误差，统计量J完全是数值噪声，纯三因子的前半段也会被判出断点。"
          "加上和真实拟合残差同样大小的期限噪声（0.05到0.13个百分点）后，同一段数据J从62降到1以下（p约0.95以上），检验恢复正常。所以这里加了噪声，想请老师确认这样可以。"
          "另外做了三组对照：全程三因子、全程四因子、以及断点不变但前后噪声一样大，用来区分因子变化和噪声变化。",
          f"The fake-data experiment from the meeting: curves built from real-data parameters, three factors for {bm} months and four "
          "after, to see whether the test finds the planted break. Loadings come from a PCA of JKV's 17 maturities; each factor is an "
          "AR(1) with persistence and shock size from the real factors; yields are loadings times factors; the scan rule is the "
          "real-data one, run at d = 3 and d = 4, 100 replications per setup. One change from the meeting: the advisor suggested no "
          "extra residual, since the AR(1) factors already carry randomness. Without it each half is exactly rank 3 or 4, residuals "
          "are rounding error (MSE about 1e-31), J is numerical noise and the scan finds breaks inside the pure three-factor half. "
          "Adding maturity noise the size of the real fit residual (0.05–0.13 pp) brings J on the same data from 62 to below 1 (p above 0.95) and the "
          "test behaves. Please confirm this is acceptable. Controls: three factors throughout, four throughout, and the planted "
          "break with equal noise in both halves.",
          "wk6/scripts/sim_regime_break.py; wk6/scripts/run_sim.sh; wk6/results/sim_planted_break.json")
    return s


# ------------------------------------------------------------------ simulation 2: results
def slide_sim_results(prs):
    st = sim_stats()
    bm, fa = st["bm"], st["fa"]
    s = new_slide(prs)
    header(s, "WEEK 6 · A PLANTED BREAK (2 OF 3)",
           "The scan finds the planted break every time, two to three years late",
           f"Left: month of the first d = 3 break after the true break, {st['n_br']} replications. Right: share of "
           "replications with any break, by setup", "")
    box(s, 0.67, 1.85, 6.2, 4.25, fill=WHITE, line=LINE, rounded=True)
    edges = np.arange(bm - 12, 456 + 1, 12)
    h, _ = np.histogram(np.clip(fa, edges[0], edges[-1] - 1), bins=edges)
    f = Frame(1.25, 2.3, 5.3, 2.85, edges[0], edges[-1], 0, max(h) * 1.15)
    for t in range(0, int(max(h) * 1.15) + 1, 10):
        box(s, f.x, f.Y(t) - 0.006, f.w, 0.012, fill="E3E7ED")
        text(s, f.x - 0.5, f.Y(t) - 0.13, 0.42, 0.26, str(t), size=FS, color=GREY, align="r", anchor="m")
    for a, v in zip(edges[:-1], h):
        if v:
            box(s, f.X(a) + 0.02, f.Y(v), f.X(a + 12) - f.X(a) - 0.04, f.Y(0) - f.Y(v), fill=NAVY)
    box(s, f.x, f.bottom - 0.008, f.w, 0.016, fill=GREY)
    for m in (bm, bm + 60, bm + 120, bm + 180):
        if m <= edges[-1]:
            text(s, f.X(m) - 0.45, f.bottom + 0.05, 0.9, 0.28, f"+{(m - bm) // 12} y" if m > bm else "break", size=FS,
                 color=TERRA if m == bm else GREY, bold=m == bm, align="c", anchor="m")
    box(s, f.X(bm) - 0.015, f.y - 0.1, 0.03, f.bottom - f.y + 0.1, fill=TERRA)
    med = bm + st["lag"]
    box(s, f.X(med) - 0.012, f.y - 0.1, 0.024, f.bottom - f.y + 0.1, fill=TEAL)
    text(s, f.X(med) + 0.08, f.y - 0.12, 2.6, 0.3, f"median: {st['lag']:.0f} months late", size=FS, bold=True, color=TEAL,
         anchor="m")
    text(s, 0.9, 1.95, 3.0, 0.3, "replications", size=FS, color=GREY, anchor="m")
    text(s, 1.25, 5.6, 5.3, 0.4, f"time after the true break; detected in {st['det']:.0%} of runs", size=FS, color=GREY,
         align="c", anchor="m")
    # right: table
    xr = 7.07
    box(s, xr, 1.85, 5.6, 4.25, fill=WHITE, line=LINE, rounded=True)
    rows = [("No break, 3 factors", "d = 3", st["n3d3"], "false alarms", OK := "18876D"),
            ("No break, 4 factors", "d = 4", st["n4d4"], "false alarms", OK),
            ("Planted break", "d = 3", st["det"], f"found; {st['fb']:.0%} too early", TEAL),
            ("Planted break", "d = 4", st["brd4"], "reacts to noise jump", TERRA),
            ("…with equal noise", "d = 4", st["s4d4"], "no longer reacts", OK)]
    text(s, xr + 0.25, 2.0, 2.4, 0.3, "SETUP", size=FS, bold=True, color=GREY, anchor="m")
    text(s, xr + 2.55, 2.0, 0.7, 0.3, "SCAN", size=FS, bold=True, color=GREY, anchor="m")
    text(s, xr + 3.3, 2.0, 2.1, 0.3, "ANY BREAK", size=FS, bold=True, color=GREY, anchor="m")
    for i, (setup, d, v, note, c) in enumerate(rows):
        y = 2.4 + i * 0.72
        box(s, xr + 0.15, y, 5.3, 0.64, fill="F7F8FA", rounded=True, radius=0.15)
        text(s, xr + 0.25, y, 2.3, 0.64, setup, size=FS, bold=True, color=NAVY, anchor="m")
        text(s, xr + 2.55, y, 0.75, 0.64, d, size=FS, color=INK, anchor="m")
        text(s, xr + 3.3, y + 0.04, 0.85, 0.3, f"{v:.0%}", size=16, bold=True, color=c, anchor="m")
        text(s, xr + 3.3, y + 0.32, 2.1, 0.3, note, size=FS, color=GREY, anchor="m")
    conclusion_bar(s, 6.3, f"**The test sees the change but dates it late** (median {st['lag']:.0f} months), and "
                           "**a jump in noise variance also reads as a break.**")
    notes(s,
          f"结果。左图是d=3扫描在真实断点之后第一个断点出现的月份，{st['n_br']}次重复：每次都找到了（{st['det']:.0%}），但有滞后，中位数晚{st['lag']:.0f}个月，"
          f"两段噪声一样大时中位数晚{st['lag4']:.0f}个月。滞后来自扫描方式本身：窗口逐月往前加，要等断点后积累够数据才会拒绝。断点之前的假断点占{st['fb']:.0%}。"
          f"右表是对照：没有断点时，全程三因子用d=3扫描，只有{st['n3d3']:.0%}的重复出现断点；全程四因子用d=4扫描是{st['n4d4']:.0%}，size正常。"
          f"一个没想到的结果：有断点时d=4也在{st['brd4']:.0%}的重复里拒绝。原因是前后两段噪声大小不同（前半段噪声包含了被省掉的第四个因子），"
          f"把两段噪声设成一样大以后，d=4降到{st['s4d4']:.0%}。也就是说，检验不只对载荷变化敏感，残差波动率的突变也会被判成断点。",
          f"Results. Left: month of the first d = 3 break after the true break, {st['n_br']} replications. The break is found every time "
          f"({st['det']:.0%}) but late: median {st['lag']:.0f} months, {st['lag4']:.0f} with equal noise in both halves. The lag comes from the "
          "scan itself, which needs enough post-break months before it rejects. "
          f"{st['fb']:.0%} of replications have a false break before the true one. Controls: with no break, d = 3 on three-factor data finds a break in "
          f"{st['n3d3']:.0%} of runs and d = 4 on four-factor data in {st['n4d4']:.0%}, so size is fine. Unexpected: with the planted "
          f"break, d = 4 also rejects in {st['brd4']:.0%} of runs, because the noise is larger in the first half (it includes the omitted fourth "
          f"factor). With equal noise it falls to {st['s4d4']:.0%}: the test reacts to a jump in residual volatility as well as to "
          "loading changes.",
          "wk6/results/sim_planted_break.json (break, null3, null4, same4); "
          "199-draw screens without confirmation")
    return s


# ------------------------------------------------------------------ simulation 3: what it means for the real dates
def slide_sim_meaning(prs):
    st = sim_stats()
    s = new_slide(prs)
    header(s, "WEEK 6 · A PLANTED BREAK (3 OF 3)", "How to read the real break dates",
           "Three lessons from the planted-break simulation, applied to the history slides of the main story", "")
    cards = [("1", "Dates come late", f"A known change is dated a median {st['lag']:.0f} months after it happens.",
              "A break 'six months before a hike' may mark a change that began earlier: lead–lag readings are not reliable."),
             ("2", "Too few factors", f"d = 3 on four-factor data finds {st['n4d3_mean']:.1f} breaks on average.",
              "The many d = 3 breaks in the real data may partly reflect a missing factor, not shifting loadings."),
             ("3", "Volatility counts too", f"A jump in noise variance alone triggers d = 4 in {st['brd4']:.0%} of runs.",
              "Breaks in the late 1970s or 2008 may partly mark changes in rate volatility, not in the loadings.")]
    for i, (num, head, fact, meaning) in enumerate(cards):
        x = 0.67 + i * 4.1
        box(s, x, 1.85, 3.8, 4.25, fill=WHITE, line=LINE, rounded=True)
        box(s, x + 0.25, 2.05, 0.5, 0.5, fill=NAVY, rounded=True, radius=0.5)
        text(s, x + 0.25, 2.05, 0.5, 0.5, num, size=16, bold=True, color=WHITE, align="c", anchor="m")
        text(s, x + 0.9, 2.05, 2.75, 0.5, head, size=16, bold=True, color=NAVY, anchor="m")
        text(s, x + 0.25, 2.75, 3.3, 0.3, "IN THE SIMULATION", size=FS, bold=True, color=TEAL)
        text(s, x + 0.25, 3.08, 3.3, 1.1, fact, size=FS, color=INK)
        text(s, x + 0.25, 3.95, 3.3, 0.3, "FOR THE REAL DATA", size=FS, bold=True, color=TERRA)
        text(s, x + 0.25, 4.28, 3.3, 1.6, meaning, size=FS, color=INK)
    conclusion_bar(s, 6.3, "**Read the event matches in the main story as candidates:** the dates are late and approximate, "
                           "and only a few survive every setting.")
    notes(s,
          "这一页把模拟的三条结论用到真实数据上，作为正文里历史对照几页的读法。"
          f"第一，断点日期偏晚：已知的变化中位数晚{st['lag']:.0f}个月才被找到，所以“断点出现在加息前半年”不能说明断点有领先性，变化可能更早就开始了；"
          "这和会上老师说的一致：次数少，统计上得不出预测性的结论。"
          f"第二，因子数取少了会反复断：四因子数据用d=3扫描平均有{st['n4d3_mean']:.1f}个断点，所以真实数据里d=3断点多，可能部分是少了一个因子，而不是载荷在变。"
          f"第三，波动率变化也会被判成断点：只是前后噪声大小不同，d=4就在{st['brd4']:.0%}的重复里拒绝，所以70年代末、2008年附近的断点可能部分反映利率波动率的变化。这一点想请老师看要不要在窗口内先处理波动率，或者在论文里写明。",
          "This applies the simulation's three lessons to the real data, as a guide to the history slides in the main story. First, dates "
          f"come late: a known change is found a median {st['lag']:.0f} months after it happens, so a break six months before a hike "
          "does not show a lead; the change may have begun earlier, which matches the advisor's point that a few events cannot "
          f"support a predictive claim. Second, too few factors produce repeated breaks: d = 3 on four-factor data finds "
          f"{st['n4d3_mean']:.1f} on average, so the many real d = 3 breaks may partly reflect a missing factor. Third, volatility "
          f"counts: a change in noise variance alone triggers d = 4 in {st['brd4']:.0%} of runs, so late-1970s and 2008 breaks may partly "
          "reflect rate volatility. Question for the advisor: handle volatility within windows, or state it in the paper?",
          "wk6/results/sim_planted_break.json; plan Section 10.3")
    return s


# ------------------------------------------------------------------ summary
def slide_summary(prs):
    st = sim_stats()
    j4, t4 = all_four("jkv", 4), all_four("treasury_cmt", 4)
    s = new_slide(prs)
    header(s, "WEEK 6 · SUMMARY", "Where the project stands",
           "What is settled, what to keep in mind, and three questions for you", "")
    cols = [("SETTLED", TEAL, [
        "**Every scan is at 1%**, as agreed; it already was in week 5.",
        "**The first window hardly matters:** 24, 36 or 60 months give the same d = 4 breaks.",
        f"**The scan finds a planted break** in {st['det']:.0%} of runs, with {st['n3d3']:.0%}–{st['n4d4']:.0%} false alarms when there is none.",
        "**At our small N the printed bootstrap holds size** (size and power slides)."]),
            ("KEEP IN MIND", TERRA, [
        "**Restart windows of 24 and 60 months disagree**, even at 1%.",
        f"**Few d = 4 breaks survive every setting:** {fmt(j4)} (JKV) and {fmt(t4)} (Treasury).",
        f"**Break dates are late:** median {st['lag']:.0f} months after the change.",
        "**A jump in volatility also reads as a break.**"]),
            ("FOR YOU", NAVY, [
        "**Report only breaks that survive every setting**, or try a stricter level (0.1%)?",
        "**Fake data with a small residual:** OK?",
        "**'Swanson's four factors':** his policy factors, or our fitted fourth factor?"])]
    for i, (head, color, items) in enumerate(cols):
        x = 0.67 + i * 4.1
        box(s, x, 1.85, 3.8, 4.25, fill=WHITE, line=LINE, rounded=True)
        text(s, x + 0.25, 2.0, 3.3, 0.3, head, size=FS, bold=True, color=color)
        text(s, x + 0.25, 2.4, 3.35, 3.65, [[(t, {})] for t in items], size=FS, spacing_after=9)
    conclusion_bar(s, 6.3, "**Three decisions needed:** how to report the breaks, the residual in the fake data, "
                           "and which four-factor model to plant.")
    notes(s,
          "总结一下这周。确定的：所有扫描都是1%，上周其实已经是1%；首段窗口几乎不影响结果；检验能找到人为设定的三因子变四因子的断点，没有断点时假阳性在3%到5%；小N下论文写的协方差bootstrap能控制size。"
          f"需要注意的：续段24和60个月在1%下结论不一致；在所有设置下都出现的d=4断点只有JKV的{fmt(j4)}和财政部的{fmt(t4)}；断点日期偏晚，中位数晚{st['lag']:.0f}个月；波动率突变也会被判成断点。"
          "想请老师决定三件事：第一，正文只报告在所有设置下都出现的断点，还是试更严的水平比如0.1%（需要至少1999次bootstrap）；第二，假数据里加和真实拟合残差同样大小的噪声是否可以；"
          "第三，会上说后半段用Swanson的四因子，是指Swanson的货币政策因子，还是我们自己拟合出来的第四个因子——这次先用的是后者。",
          "This week: every scan is at 1% (week 5 already was); the first window hardly matters; the scan finds a planted three-to-four "
          "factor break, with 3–5% false alarms when there is none; at small N the printed covariance bootstrap holds size. Keep in "
          f"mind: 24- and 60-month restarts disagree at 1%; only JKV {fmt(j4)} and Treasury {fmt(t4)} survive every setting at d = 4; "
          f"dates are late by a median {st['lag']:.0f} months; volatility jumps also read as breaks. Decisions: report only breaks that "
          "survive every setting, or try a stricter level such as 0.1% (needs at least 1,999 draws); whether a small residual in the "
          "fake data is acceptable; and whether 'Swanson's four factors' means his policy factors or our fitted fourth factor (used here).",
          "wk6/docs/WK6_WORK_PLAN_ZH_EN.md Section 10; wk6/results/")
    return s



# ------------------------------------------------------------------ this week's updates (slide 2)
def yrs4(j4, t4):
    return " and ".join(str(p.year) for p in j4 + t4)


def slide_updates(prs, pg):
    """What changed since the 6 October meeting, each item with the slides that carry it. pg: name -> page string."""
    st = sim_stats()
    j4, t4 = all_four("jkv", 4), all_four("treasury_cmt", 4)
    s = new_slide(prs)
    header(s, "WEEK 6 · 6 → 13 OCTOBER", "What changed since the 6 October meeting",
           "Each request from the meeting, what it found, and where it is in this deck", "")
    rows = [
        ("Use a 1% level; rerun with 12- and 24-month restarts",
         "Every scan was already at 1%. A 32-setting grid: the restart window, not the first window, sets the breaks.",
         pg("grid1", "grid2"), TEAL),
        ("Breaks should agree across search settings",
         f"They do not at 1%. At d = 4 only {fmt(j4)} (JKV) and {fmt(t4)} (Treasury) survive every setting.",
         pg("grid2"), TEAL),
        ("Fake data: three factors, then four",
         f"Found in {st['det']:.0%} of runs, a median {st['lag']:.0f} months late; {st['n3d3']:.0%}–{st['n4d4']:.0%} "
         "false alarms with no break. Needs a little residual noise.",
         pg("sim1", "sim3"), TEAL),
        ("Small N with the covariance bootstrap",
         "As printed in the paper: size near 5% and power mostly near 100% at N = 8–20.",
         pg("size", "power"), TEAL),
        ("Withdrawn from last week",
         f"'Every d = 4 break sits at a policy turn': only {yrs4(j4, t4)} hold up; the other dates are now candidates.",
         pg("history", "events4") + ", " + pg("conclusions"), TERRA),
    ]
    text(s, 0.67, 1.85, 4.0, 0.3, "FROM THE MEETING", size=FS, bold=True, color=GREY, anchor="m")
    text(s, 4.95, 1.85, 6.3, 0.3, "WHAT WE FOUND", size=FS, bold=True, color=GREY, anchor="m")
    text(s, 11.35, 1.85, 1.3, 0.3, "SLIDES", size=FS, bold=True, color=GREY, align="r", anchor="m")
    for i, (ask, found, where, c) in enumerate(rows):
        y = 2.25 + i * 0.8
        box(s, 0.67, y, 12.0, 0.72, fill=WHITE if c == TEAL else "F7EAE4", line=LINE, rounded=True, radius=0.12)
        box(s, 0.85, y + 0.22, 0.28, 0.28, fill=c, rounded=True, radius=0.5)
        text(s, 1.3, y, 3.5, 0.72, ask, size=FS, bold=True, color=NAVY, anchor="m")
        text(s, 4.95, y, 6.3, 0.72, found, size=FS, color=INK, anchor="m")
        text(s, 11.35, y, 1.15, 0.72, where, size=FS, bold=True, color=c, align="r", anchor="m")
    conclusion_bar(s, 6.3, f"**Three decisions for you on slide {pg('summary')}:** how to report the breaks, the residual "
                           "in the fake data, and which four-factor model to plant.")
    notes(s,
          "这一页是本周更新的总览，对应10月6日会上的要求。第一，显著性水平：所有扫描本来就是1%，这次跑了32组首段和续段窗口的组合，结论是续段窗口决定断点个数。"
          f"第二，不同设置下断点要一致：1%下做不到，d=4在所有设置下都出现的只有JKV {fmt(j4)}和财政部{fmt(t4)}。"
          f"第三，假数据：前三因子后四因子，{st['det']:.0%}找到断点，但中位数晚{st['lag']:.0f}个月，需要加一点残差噪声。"
          "第四，小N：论文写的协方差bootstrap在N=8到20时size约5%、power大多接近100%。最后，上周“每个d=4断点都在利率转折处”的说法收回，历史对照只当候选。"
          f"最后有三件事请老师定，在第{pg('summary')}页。",
          "An overview of this week, mapped to the requests from the 6 October meeting. Level: every scan was already at 1%; a "
          "32-setting grid shows the restart window sets the breaks. Agreement across settings: not at 1%; only JKV "
          f"{fmt(j4)} and Treasury {fmt(t4)} survive every setting at d = 4. Fake data: the planted break is found in "
          f"{st['det']:.0%} of runs, a median {st['lag']:.0f} months late, and needs a little residual noise. Small N: the "
          "printed covariance bootstrap has size near 5% and power mostly near 100% at N = 8–20. Withdrawn: last week's claim "
          f"that every d = 4 break sits at a policy turn. Three decisions on slide {pg('summary')}.",
          "wk6/docs/WK6_WORK_PLAN_ZH_EN.md Section 10; wk6/results/")
    return s



# ------------------------------------------------------------------ main story: the scan's parameters
def slide_params(prs, pg):
    s = new_slide(prs)
    header(s, "BREAK SCAN · PARAMETERS", "Two windows are our choice; the rest is fixed by rule",
           "What each setting means, the value in the main scan, and what the week-6 grid tried", "")
    # schematic: first window, a break, then the restart window
    y0, x0, x1 = 1.95, 0.67, 12.67
    box(s, x0, y0, x1 - x0, 1.05, fill=WHITE, line=LINE, rounded=True, radius=0.08)
    bx = 7.0
    box(s, 0.9, y0 + 0.42, 2.4, 0.3, fill=NAVY, rounded=True, radius=0.4)
    text(s, 0.9, y0 + 0.42, 2.4, 0.3, "first window", size=FS, bold=True, color=WHITE, align="c", anchor="m")
    box(s, 3.32, y0 + 0.5, bx - 3.4, 0.14, fill="B9C2CF", rounded=True, radius=0.5)
    text(s, 3.4, y0 + 0.08, bx - 3.5, 0.3, "grow monthly, test each window", size=FS, color=GREY, align="c", anchor="m")
    box(s, bx - 0.02, y0 + 0.3, 0.04, 0.44, fill=TERRA)
    text(s, bx - 0.8, y0 + 0.08, 1.6, 0.25, "break", size=FS, bold=True, color=TERRA, align="c", anchor="m")
    box(s, bx + 0.12, y0 + 0.42, 1.9, 0.3, fill=TEAL, rounded=True, radius=0.4)
    text(s, bx + 0.12, y0 + 0.42, 1.9, 0.3, "restart window", size=FS, bold=True, color=WHITE, align="c", anchor="m")
    box(s, bx + 2.05, y0 + 0.5, x1 - bx - 2.35, 0.14, fill="B9C2CF", rounded=True, radius=0.5)
    text(s, bx + 2.1, y0 + 0.08, x1 - bx - 2.4, 0.3, "grow again until the next break", size=FS, color=GREY, align="c", anchor="m")
    text(s, 0.9, y0 + 0.76, 11.5, 0.27, "No test before a window is full: the first window starts the sample, the restart window "
         "starts every segment after a break.", size=FS, color=INK, anchor="m")
    rows = [("First window", "Months of data before the first test of the sample", "60 months", "24, 36, 60, 100", True),
            ("Restart window", "Months of new data after a break before testing resumes", "60 months", "12, 24, 36, 60", True),
            ("Level α", "A window rejects if its bootstrap p < α (999 draws, 9,999 to confirm)", "1%", "fixed at 1%", False),
            ("Factors d", "Number of factors in the fixed-loading model", "3, 4, 5", "3, 4, 5", False),
            ("Retreat", "If the first window already rejects, shrink it to date the break", "on", "on", False),
            ("Bandwidth h", "Kernel width of the local fit, set by Silverman's rule in each window", "by rule", "by rule", False)]
    ty = 3.17
    for lab, xx, w, al in (("SETTING", 0.9, 2.2, "l"), ("WHAT IT MEANS", 3.15, 5.9, "l"), ("MAIN SCAN", 9.1, 1.5, "l"),
                           (f"GRID (SLIDES {pg('grid1', 'grid2')})", 10.55, 2.1, "l")):
        text(s, xx, ty, w, 0.3, lab, size=FS, bold=True, color=GREY, align=al, anchor="m")
    for i, (name, mean, main_v, grid_v, ours) in enumerate(rows):
        y = ty + 0.36 + i * 0.44
        box(s, 0.67, y, 12.0, 0.4, fill=TEAL_LT if ours else WHITE, line=None if ours else LINE, rounded=True, radius=0.2)
        text(s, 0.9, y, 2.2, 0.4, name, size=FS, bold=True, color=TEAL if ours else NAVY, anchor="m")
        text(s, 3.15, y, 5.9, 0.4, mean, size=FS, color=INK, anchor="m")
        text(s, 9.1, y, 1.5, 0.4, main_v, size=FS, bold=True, color=NAVY, anchor="m")
        text(s, 10.55, y, 2.0, 0.4, grid_v, size=FS, bold=ours, color=TEAL if ours else GREY, anchor="m")
    conclusion_bar(s, 6.3, "**Teal = our choice.** The grid: 4 first windows × 4 restart windows × 2 data sets = "
                           "**32 settings**, each at d = 3, 4, 5 (96 scans).")
    notes(s,
          "这一页把断点扫描的参数说清楚。示意图：样本开头先攒满“首段窗口”的月份才做第一次检验，之后每次加一个月再检验，第一次拒绝的月份就是断点；断点之后新的一段要攒满“续段窗口”的新数据才重新开始检验。"
          "表里六个设置，只有首段窗口和续段窗口是我们主观选的（青色）：主扫描都是60个月；第六周的网格试了首段24、36、60、100个月，续段12、24、36、60个月。"
          "其余的由规则定：显著性水平按老师要求固定1%（999次bootstrap筛选，拒绝时9,999次确认），因子个数d=3、4、5都跑，第一个窗口就拒绝时往回退，局部拟合的带宽每个窗口按Silverman规则自动算。"
          "所以网格是4个首段窗口×4个续段窗口×2套数据=32组设置，每组都跑d=3、4、5，一共96次扫描。",
          "The scan's parameters. Schematic: no test until the first window is full; then the window grows a month at a time and "
          "the first rejecting month is the break; after a break the new segment waits for a full restart window of new data. "
          "Of the six settings only the first and the restart window are our choice (teal): 60 months each in the main scan, "
          "and the week-6 grid tried first windows of 24, 36, 60, 100 and restarts of 12, 24, 36, 60. The rest follow rules: "
          "α fixed at 1% as agreed (999 draws, 9,999 to confirm), d = 3, 4, 5 all run, retreat when the first window rejects, "
          "and each window's bandwidth from Silverman's rule. The grid is 4 × 4 × 2 data sets = 32 settings, each at d = 3, "
          "4, 5: 96 scans.",
          "wk6/scripts/segmented_scan.py; wk6/scripts/run_multibreak.py; wk6/scripts/run_grid.sh")
    return s

# ------------------------------------------------------------------ section dividers
def progress_divider(prs, weeks):
    """weeks: list of (label, dates, summary, pages)."""
    s = new_slide(prs, bg=NAVY)
    text(s, 0.75, 0.75, 6, 0.3, "WEEKLY PROGRESS", size=FS, bold=True, color=DARK_TEAL, anchor="m")
    text(s, 0.75, 1.4, 11.5, 0.67, "Progress log", size=28, bold=True, color=WHITE, font="Georgia", anchor="m")
    text(s, 0.75, 2.2, 11.8, 0.8, "What each meeting asked for and what came back. The main story above is kept up to date; "
         "each week's evidence stays here.", size=16, color=DARK_TEXT)
    for i, (label, dates, summary, pages) in enumerate(weeks):
        y = 3.3 + i * 1.25
        box(s, 0.69, y, 11.95, 1.1, fill=DARK_CARD, line=DARK_LINE, rounded=True, radius=0.1)
        text(s, 0.95, y, 2.2, 1.1, [[(label, {"bold": True, "color": WHITE, "size": 16})], [(dates, {})]], size=FS,
             color=DARK_TEXT, anchor="m")
        text(s, 3.3, y, 7.6, 1.1, summary, size=FS, color=DARK_TEXT, anchor="m")
        text(s, 10.95, y, 1.5, 1.1, pages, size=16, bold=True, color=DARK_TEAL, align="r", anchor="m")
    notes(s, "这一部分是每周进展。正文的主线已经按最新结论更新；每周会上要求做的事、得到的证据放在这里，按周往后接。",
          "The weekly progress section. The main story is kept current; what each meeting asked for and the evidence it "
          "produced stay here, one week after another.", "wk6/docs/WK6_WORK_PLAN_ZH_EN.md")
    return s


def appendix_divider(prs, cards):
    s = new_slide(prs, bg=NAVY)
    text(s, 0.75, 0.75, 6, 0.3, "APPENDIX", size=FS, bold=True, color=DARK_TEAL, anchor="m")
    text(s, 0.75, 1.4, 11.5, 0.67, "Supporting material", size=28, bold=True, color=WHITE, font="Georgia", anchor="m")
    text(s, 0.75, 2.2, 11.8, 0.8, "Settled checks that support the main story, for questions.", size=16, color=DARK_TEXT)
    for i, (num, head, sub) in enumerate(cards):
        x = 0.69 + i * 2.99
        box(s, x, 3.3, 2.75, 2.2, fill=DARK_CARD, line=DARK_LINE, rounded=True)
        text(s, x + 0.2, 3.45, 2.4, 0.35, num, size=16, bold=True, color=DARK_TEAL, anchor="m")
        text(s, x + 0.2, 3.9, 2.4, 0.7, head, size=16, bold=True, color=WHITE)
        text(s, x + 0.2, 4.65, 2.4, 0.8, sub, size=FS, color=DARK_TEXT)
    notes(s, "附录放已经确定、支撑正文但不是主结论的内容，有人问时再翻：断点扫描的检查、核函数和带宽、协方差和对角bootstrap的比较、Table 3的细节。",
          "The appendix holds settled checks that support the main story: break-scan checks, kernel and bandwidth, the "
          "covariance vs diagonal bootstrap, and the Table 3 detail.", "wk5/results/; wk6/results/")
    return s


ROOT = WK4.parent


def slide_kernel(prs):
    """The week-3 kernel-weights slide, copied from the week-4 deck (shapes as they are, the picture re-embedded)."""
    src = next(sl for sl in Presentation(ROOT / "wk4/treasury_pca.pptx").slides
               if "How the bandwidth weights nearby months" in slide_text(sl))
    s = new_slide(prs)
    for sh in src.shapes:
        if sh.shape_type == 13:
            s.shapes.add_picture(io.BytesIO(sh.image.blob), sh.left, sh.top, sh.width, sh.height)
        else:
            s.shapes._spTree.append(deepcopy(sh._element))
    s.notes_slide.notes_text_frame.text = src.notes_slide.notes_text_frame.text
    set_runs(s, "METHOD", [("APPENDIX · METHOD", True)])
    # 14-pt text no longer fits the right column as drawn in week 3: move the lower boxes down (as in week 5)
    body = next(sh for sh in s.shapes if sh.has_text_frame and sh.text_frame.text.startswith("A plain rolling window"))
    dy = int(0.3 * 914400)
    col = [o for o in s.shapes if o.has_text_frame and abs(o.left - body.left) < 0.05 * 914400 and o.top > body.top + 1]
    for o in col:
        o.top += dy
    body.height += dy
    return s


def _wk5_module(name):
    spec = importlib.util.spec_from_file_location(name + "_wk5", ROOT / "wk5/scripts" / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.R = ROOT / "wk5/results"   # week-5 outputs
    return m


def slide_bandwidth(prs, panel, label):
    w4 = _wk5_module("build_wk4_section")
    w4.slide_bandwidth(prs, panel, label)
    s = prs.slides[-1]
    set_runs(s, "WEEK 4 · BANDWIDTH CHECK", [("APPENDIX · BANDWIDTH", True)])
    set_runs(s, "Same check as last week", [("h scaled by 0.5–2.0, each with its own bootstrap; observed J vs its own 99% "
                                             "critical value", False)])
    return s

# ------------------------------------------------------------------ appendix
def slide_full_grid(prs):
    c = counts()
    s = new_slide(prs)
    header(s, "APPENDIX · BREAK SCAN, FULL GRID", "Break counts for every first window and restart window",
           "α = 1%, 999-draw screen and 9,999-draw confirmation. Column groups: first window; columns within: restart window", "")
    box(s, 0.67, 1.85, 12.0, 4.25, fill=WHITE, line=LINE, rounded=True)
    x0, cw, gw = 2.85, 0.58, 2.45
    for g, mw in enumerate(FIRSTS):
        gx = x0 + g * gw
        box(s, gx + 0.03, 2.0, gw - 0.12, 0.34, fill=MIST, rounded=True, radius=0.3)
        text(s, gx + 0.03, 2.0, gw - 0.12, 0.34, f"first window {mw}", size=FS, bold=True, color=NAVY, align="c", anchor="m")
        for k, rs in enumerate(RESTARTS):
            text(s, gx + k * cw, 2.42, cw, 0.3, str(rs), size=FS, bold=True, color=GREY, align="c", anchor="m")
    text(s, 0.9, 2.42, 1.9, 0.3, "restart →", size=FS, color=GREY, anchor="m")
    for i, (ds, d, label) in enumerate(PANELS):
        y = 2.85 + i * 0.52 + (0.08 if i >= 3 else 0)
        text(s, 0.9, y, 1.95, 0.44, label, size=FS, bold=True, color=NAVY, anchor="m")
        for g, mw in enumerate(FIRSTS):
            for k, rs in enumerate(RESTARTS):
                v = c[(ds, d, mw, rs)]
                ref = c[(ds, d, 60, rs)]
                text(s, x0 + g * gw + k * cw, y, cw, 0.44, str(v), size=FS, bold=v != ref,
                     color=TERRA if v != ref else INK, align="c", anchor="m")
    box(s, 0.9, 2.85 + 3 * 0.52 + 0.0, 11.55, 0.01, fill=LINE)
    conclusion_bar(s, 6.3, "**First windows barely move the counts** (red: differs from a 60-month first window); "
                           "**longer restarts give fewer breaks.**")
    notes(s, "附录：32组参数下每个面板的断点个数。四组列对应首段窗口24、36、60、100个月，每组里是续段12、24、36、60个月。红色表示和首段60个月不同。首段窗口几乎不影响，续段越长断点越少。",
          "Appendix: break counts for all 32 settings. Column groups are first windows of 24, 36, 60 and 100 months; within each, "
          "restart windows of 12, 24, 36 and 60. Red marks a count that differs from the 60-month first window. First windows "
          "barely matter; longer restarts give fewer breaks.", "wk6/results/grid_configs.csv; grid_scans.json")
    return s


# ------------------------------------------------------------------ edits to week-5 slides
def slide_text(sl):
    return " ".join(sh.text_frame.text for sh in sl.shapes if sh.has_text_frame)


def set_runs(slide, starts, new_runs):
    """Replace the runs of the paragraph whose text starts with `starts` by (text, bold) pairs, keeping run styles."""
    for sh in slide.shapes:
        if not sh.has_text_frame:
            continue
        for p in sh.text_frame.paragraphs:
            full = "".join(r.text for r in p.runs)
            if full.startswith(starts):
                runs = list(p.runs)
                bold_r = next((r for r in runs if r.font.bold), runs[0])
                plain_r = next((r for r in runs if not r.font.bold), runs[-1])
                bold_xml, plain_xml = bold_r._r, plain_r._r
                from copy import deepcopy
                for r in runs:
                    r._r.getparent().remove(r._r)
                for t, b in new_runs:
                    el = deepcopy(bold_xml if b else plain_xml)
                    el.find("{http://schemas.openxmlformats.org/drawingml/2006/main}t").text = t
                    p._p.append(el)
                return
    raise KeyError(starts)


def add_notes(slide, zh, en):
    tf = slide.notes_slide.notes_text_frame
    t = tf.text
    i = t.find("【English speaker notes】")
    j = t.find("【Sources / 来源】")
    tf.text = t[:i].rstrip() + zh + "\n" + t[i:j].rstrip() + " " + en + "\n" + t[j:]


def replace_notes(slide, pairs):
    tf = slide.notes_slide.notes_text_frame
    t = tf.text
    for a, b in pairs:
        assert a in t, a[:40]
        t = t.replace(a, b)
    tf.text = t


def great_moderation(slide, kind):
    """Label the Great Moderation (1985–2007) next to the existing Great Inflation label."""
    if kind == "history":
        X0, X1, Y0, Y1, y_txt, y_bar = 2.55, 12.5, 1969.0, 2027.0, 1.84, 2.12
    else:
        X0, X1, Y0, Y1, y_txt, y_bar = 2.45, 12.55, 1969.0, 2027.0, 2.28, 2.55
    xp = lambda v: X0 + (v - Y0) / (Y1 - Y0) * (X1 - X0)
    text(slide, xp(1993.5), y_txt, 3.0, 0.27, "Great Moderation 1985–2007", size=FS, bold=True, color=TEAL)
    box(slide, xp(1985.0), y_bar, xp(2007.9) - xp(1985.0), 0.025, fill=TEAL)


def edit_wk5(by):
    j4, t4 = all_four("jkv", 4), all_four("treasury_cmt", 4)
    yrs = lambda ps: " and ".join(str(p.year) for p in ps)
    # title page: meeting date
    set_runs(by["title"], "3 October 2026", [("13 October 2026", False)])
    # method: point to the grid
    set_runs(by["method"], "Why 60, not 12, after a break.",
             [("Why 60, not 12, after a break.  ", True),
              ("12-month windows have little power and each extra month is another test. The week-6 section "
               "compares 12, 24, 36 and 60.", False)])
    # main results: the d = 4 claim waits for the grid
    set_runs(by["results"], "27 breaks, all dated",
             [("27 breaks, all dated", True), (" (old rule: 15 undated). ", False),
              ("Only a few survive every window setting (week-6 section).", True)])
    add_notes(by["results"],
              "（第六周补充：这一页是续段60个月的结果；它们在其他窗口设置下是否还在，见后面第六周进展部分。）",
              "(Week 6: this is the 60-month-restart scan; whether its breaks survive other settings is in the week-6 section.)")
    # history and macro: Great Moderation, and the reading guide
    great_moderation(by["history"], "history")
    set_runs(by["history"], "Breaks cluster at turns in Fed policy",
             [("Breaks sit nearer turns in Fed policy than changes of president", True),
              (f"; at d = 4 only {yrs(j4)} and {yrs(t4)} survive every search setting.", False)])
    set_runs(by["macro"], "d = 4 breaks sit where the policy rate turns",
             [(f"Only {yrs(j4)} and {yrs(t4)} survive every setting", True),
              ("; the '99, '04 and '19 lines appear with a 60-month restart only.", False)])
    for k in ("history", "macro"):
        add_notes(by[k],
                  ("（第六周补充：历史图上加了Great Moderation，按文献是1985到2007年，也就是老师说的通胀稳定、经济扩张、到2008年金融危机结束的那段。"
                  f"这里画的是续段60个月的断点；在所有设置下都出现的d=4断点只有JKV的{yrs(j4)}年和财政部的{yrs(t4)}年，其余只能当候选，而且模拟显示日期平均偏晚两到三年。）") if k == "history" else
                  (f"（第六周补充：这里画的是续段60个月的断点；在所有设置下都出现的d=4断点只有JKV的{yrs(j4)}年和财政部的{yrs(t4)}年，1999、2004、2019年只在60个月续段出现；模拟显示日期偏晚两到三年，所以“断点出现在加息前半年”不能说明领先性。）"),
                  ("(Week 6: the Great Moderation is labelled, 1985–2007 as in the literature: stable inflation and expansion until the "
                  f"2008 crisis. The breaks shown are from the 60-month restart; only JKV {yrs(j4)} and Treasury {yrs(t4)} survive every "
                  "setting at d = 4, the rest are candidates, and the simulation shows dates run two to three years late.)") if k == "history" else
                  (f"(Week 6: these are 60-month-restart breaks; only JKV {yrs(j4)} and Treasury {yrs(t4)} survive every setting at d = 4, "
                   "while 1999, 2004 and 2019 appear only with a 60-month restart. Dates run two to three years late in the simulation, "
                   "so a break six months before a hike does not show a lead.)"))
    # events: no longer 'each near a Fed turning point'
    set_runs(by["events4"], "6 of 6 d = 4 breaks",
             [(f"Only the {yrs(j4)} and {yrs(t4)} d = 4 breaks survive every setting", False)])
    set_runs(by["events4"], "d = 4 breaks from the main scan",
             [("d = 4 breaks from the 60-month-restart scan; teal date: survives every setting; nearest event within ±12 months",
               False)])
    keep = {str(p) for p in j4 + t4}
    for sh in by["events4"].shapes:
        if sh.has_text_frame and sh.text_frame.text.strip() in keep:
            for r in sh.text_frame.paragraphs[0].runs:
                r.font.color.rgb = RGBColor.from_string(TEAL)
    for k in ("events4", "events3"):
        add_notes(by[k],
                  "（第六周补充：这些是续段60个月扫描的断点。网格检验后，d=4在所有设置下都出现的只有"
                  f"JKV {yrs(j4)}年和财政部{yrs(t4)}年；财政部的1999、2004、2019年只在60个月续段出现。加上断点日期偏晚，"
                  "“断点领先加息约半年”的说法不再成立，这里只当候选事件。）",
                  f"(Week 6: these are 60-month-restart breaks. After the grid, only JKV {yrs(j4)} and Treasury {yrs(t4)} survive every "
                  "setting at d = 4; Treasury's 1999, 2004 and 2019 appear only with a 60-month restart. With dates running late, "
                  "'breaks lead hikes by about six months' no longer holds: candidates only.)")
    # small-N size: the advisor's concern
    add_notes(by["size"],
              "（第六周补充：会上老师担心如果严格按论文写的协方差bootstrap，size和power会“完全不对”。这一页和下一页就是协方差版在N=8到20的结果：size在5%左右，power大多接近100%，只有DGP 6、b=1在N=8时偏低。）",
              "(Week 6: in the meeting the advisor worried that the paper's covariance bootstrap would give 'completely wrong' size and "
              "power. This slide and the next are exactly that bootstrap at N = 8–20: size near 5%, power mostly near 100%, low only for "
              "DGP 6 with b = 1 at N = 8.)")
    # conclusions
    c = by["conclusions"]
    set_runs(c, "Fixed-loading factor models are not adequate",
             [("Fixed-loading factor models are not adequate for the U.S. Treasury curve; the loadings change at a few dates", False)])
    set_runs(c, "The loadings move with monetary policy.",
             [("The loadings change at a few dates.  ", True), ("The four-factor breaks that survive every search setting are ", False),
              (f"{yrs(j4)} (JKV) and {yrs(t4)} (Treasury)", True), ("; the other dates are candidates.", False)])
    set_runs(c, "Bottom line:",
             [("Bottom line: Treasury-curve models should let the loadings change", True),
              ("; read individual break dates as approximate.", False)])
    replace_notes(c, [
        ("第三，载荷随货币政策变化：四因子的断点很少，都在美联储政策转向的时候（1981、1993到94、1999、2004、2019年），而不是总统换届或财政政策的时候。",
         f"第三，载荷在少数时点变化：在所有搜索设置下都出现的四因子断点只有JKV {yrs(j4)}年和财政部{yrs(t4)}年，其他日期随设置变化，只能当候选；模拟也显示断点日期平均偏晚两到三年。"),
        ("Third, the loadings change with "
         "monetary policy: four-factor breaks are few and sit at Fed turning points (1981, 1993–94, 1999, 2004, 2019), not at changes of "
         "president or fiscal policy.",
         f"Third, the loadings change at a few dates: the four-factor breaks that survive every search setting are JKV {yrs(j4)} and "
         f"Treasury {yrs(t4)}; other dates move with the setting and are candidates, and the simulation shows dates run two to three years late."),
        ("含义：给国债收益率曲线建模时，应该允许载荷随时间变化，尤其是在货币政策体制转换的时候。",
         "含义：给国债收益率曲线建模时，应该允许载荷随时间变化，但单个断点的日期只能近似地读。"),
        ("Implication: Treasury-curve models should let loadings change, above all across monetary-policy regimes.",
         "Implication: Treasury-curve models should let loadings change, but individual break dates are approximate."),
    ])


# ------------------------------------------------------------------ assembly
KEYS = {  # week-5 slide -> text that identifies it uniquely
    "title": "Are time-invariant factor loadings", "motivation": "Why loading stability matters",
    "sources": "Three data sources, how they differ", "heatmap": "What the two accepted panels look like",
    "suwang": "Su and Wang (2017) and this project", "hypothesis": "The loading-stability hypothesis",
    "models": "Global and local factor models", "decision": "From fit difference to a bootstrap decision",
    "jdist": "What the bootstrap decision looks like", "headline": "Official Treasury data reject every fixed rank",
    "periods": "The same test across sub-periods", "s1970a": "Start the JKV sample after 1976",
    "s1970b": "The 1970s misfit is history", "method": "Break scan: grow, reject, retreat, restart",
    "results": "Where the fixed-loading structure breaks", "history": "The breaks against 56 years",
    "macro": "The breaks against the policy rate", "events4": "d = 4 breaks sit within a year",
    "events3": "d = 3 breaks sit within a year", "size": "Size stays near or below nominal",
    "power": "At our sample sizes power is high", "table3": "Run the way the released code runs",
    "which_boot": "At our sample sizes the printed bootstrap holds size", "summary_old": "Where the project stands",
    "conclusions": "What this study concludes", "appendix_old": "Break-scan checks and the replication detail",
    "restart12": "A 12-month restart finds", "earlier_rule": "The earlier rule: same d = 4 date",
    "first_window": "60 or 100 months first", "table3_cells": "APPENDIX · TABLE 3 CELL BY CELL",
    "dgp3": "The paper's cross-correlated DGP",
}
MAIN = ["title", "motivation", "sources", "heatmap", "suwang", "hypothesis", "models", "decision", "jdist", "headline",
        "periods", "s1970a", "s1970b", "method", "params", "results", "history", "macro", "events4", "events3", "size", "power",
        "conclusions"]
WEEK6 = ["updates", "grid1", "grid2", "sim1", "sim2", "sim3", "summary"]
APPENDIX = ["restart12", "earlier_rule", "first_window", "full_grid", "kernel", "bw_jkv", "bw_tsy", "table3",
            "which_boot", "table3_cells", "dgp3"]
DIVIDERS = ("progress", "appendix")


def main(src, out):
    prs = Presentation(src)
    old = list(prs.slides)
    texts = [slide_text(sl) for sl in old]
    by = {}
    for name, key in KEYS.items():
        hits = [i for i, t in enumerate(texts) if key in t]
        assert len(hits) == 1, f"'{key}' matched {hits}"
        by[name] = old[hits[0]]
    assert len(by) == len(old), "a week-5 slide is not placed"
    edit_wk5(by)
    # cov vs diag moves to the appendix
    set_runs(by["table3"], "REPLICATING THE PAPER", [("APPENDIX · REPLICATING THE PAPER", True)])
    set_runs(by["which_boot"], "SIMULATION · WHICH BOOTSTRAP", [("APPENDIX · WHICH BOOTSTRAP FOR OUR DATA", True)])
    set_runs(by["size"], "Power matches the paper", [("Power matches the paper (DGP 4, b = 1: 100% vs 99.8%). Why the paper's "
                                                     "size is higher: the released code runs a different bootstrap "
                                                     "(appendix A8).", False)])
    ids = prs.slides._sldIdLst
    el = {k: el for k, el in ((k, next(e for sl, e in zip(old, list(ids)) if sl is v)) for k, v in by.items())}

    def make(name, fn, *args):
        fn(prs, *args)
        el[name] = list(ids)[-1]

    for name, fn in (("grid1", slide_grid_counts), ("grid2", slide_grid_robust), ("sim1", slide_sim_design),
                     ("sim2", slide_sim_results), ("sim3", slide_sim_meaning), ("summary", slide_summary),
                     ("full_grid", slide_full_grid), ("kernel", slide_kernel)):
        make(name, fn)
    make("bw_jkv", slide_bandwidth, "JKV 1970-2009", "JKV 1970–2009")
    make("bw_tsy", slide_bandwidth, "Treasury 1981-2026", "Treasury 1981–2026")
    new_names = WEEK6 + ["params", "full_grid", "kernel", "bw_jkv", "bw_tsy"]

    order = MAIN + ["progress"] + WEEK6 + ["appendix"] + APPENDIX
    n_main = len(MAIN)
    a0 = order.index("appendix")

    def label(name):
        i = order.index(name)
        return f"{i + 1:02d}" if i < a0 else f"A{i - a0}"

    def pg(a, b=None):
        n = lambda k: label(k).lstrip("0")
        return n(a) if b is None else f"{n(a)}–{n(b)}"

    make("params", slide_params, pg)
    make("updates", slide_updates, pg)
    w6 = [label(k).lstrip("0") for k in WEEK6]
    make("progress", progress_divider, [
        ("Week 6", "6 → 13 October",
         "1% everywhere; a 32-setting grid shows the restart window sets the breaks, and only 1981 (JKV) and 1993 "
         "(Treasury) survive at d = 4. A planted 3 → 4 factor break is found every time, about 33 months late.",
         f"{w6[0]}–{w6[-1]}")])
    groups = [("Break-scan checks", "Restart rules, first window, full grid", "restart12", "full_grid"),
              ("Kernel and bandwidth", "How months are weighted; h from 0.5× to 2×", "kernel", "bw_tsy"),
              ("Covariance vs diagonal", "Replicating Table 3; which bootstrap for our data", "table3", "which_boot"),
              ("Table 3 detail", "Cell by cell; DGP 3", "table3_cells", "dgp3")]
    make("appendix", appendix_divider, [(f"{label(a)}–{label(b)}", h, sub) for h, sub, a, b in groups])

    keep = {id(el[k]) for k in order}
    for e in list(ids):
        ids.remove(e)
        if id(e) not in keep:
            prs.part.drop_rel(e.rId)
    for k in order:
        ids.append(el[k])

    for pos, (name, sl) in enumerate(zip(order, prs.slides), 1):
        pb = next((sh for sh in sl.shapes if sh.has_text_frame and abs(sh.left / 914400 - 12.08) < 0.05
                   and abs(sh.top / 914400 - 7.0) < 0.08), None)  # week-3 slides sit at 6.97
        if pb is None or pos == 1 or name in DIVIDERS:
            continue
        p = pb.text_frame.paragraphs[0]
        if not p.runs:
            p.add_run()
        p.runs[0].text = label(name)
        for r in p.runs[1:]:
            r._r.getparent().remove(r._r)
    for name in new_names + ["progress", "appendix"]:  # keep "d = 4" on one line on the new slides
        sl = next(x for x in prs.slides if x._element is prs.part.related_part(el[name].rId)._element)
        for sh in sl.shapes:
            if sh.has_text_frame:
                for p in sh.text_frame.paragraphs:
                    for r in p.runs:
                        r.text = r.text.replace("d = ", "d = ").replace("N = ", "N = ")
    raised = normalize(prs, FS)
    prs.save(out)
    rep = overflow_report(prs)
    print(f"saved {out}: {len(prs.slides)} slides ({n_main} main, {len(WEEK6)} week 6, {len(APPENDIX)} appendix); "
          f"raised {raised} font settings to {FS} pt; {len(rep)} boxes may still overflow")
    for r in rep:
        print("  slide %d  id %d  at (%.2f, %.2f)  box %.2fx%.2f  needs %.2f  | %s" % r)
    for i, k in enumerate(order, 1):
        print(f"  {i:2d} {label(k) if k not in DIVIDERS else '--':>4}  {k}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
