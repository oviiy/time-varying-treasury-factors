"""Build the week-7 deck from the delivered week-6 deck (read-only input).

Adds eight week-7 slides after the week-6 section (what changed, the bandwidth audit, full sample vs scan, choosing the
bandwidth by simulation, real breaks under three bandwidth rules, the Nelson-Siegel-Svensson fake data and its results,
a summary), rebuilds the progress divider with a week-7 card, sets the meeting date, and narrows the main-story claim
that breaks "survive every setting" to every *window* setting, since week 7 shows the dates move with the bandwidth.
Every new number is read from wk7/results/ (and wk6/results/ for the week-6 comparison).

Usage: python3 build_wk7_deck.py ../../wk6/treasury_pca.pptx ../treasury_pca.pptx
"""
import sys
from copy import deepcopy

import numpy as np
import pandas as pd
from pptx import Presentation
from pptx.chart.data import XyChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.util import Inches, Pt

from deck_fonts import normalize, overflow_report
from deck_style import (DARK_CARD, DARK_LINE, DARK_TEAL, DARK_TEXT, GREY, INK, LINE, MIST, NAVY, TEAL, TERRA, WHITE,
                        box, header, new_slide, notes, rgb, text)
from wk4_common import WK4, load_jkv
import sim_regime_break as simmod

R = WK4 / "results"
FS = 14
TEAL_LT = "D5EDE9"
TERRA_LT = "F7EAE4"
MEETING = "20 October 2026"
TOL = 3

AUDIT = pd.read_csv(R / "bandwidth_audit.csv")
FULL = pd.read_csv(R / "full_sample_bw.csv")
SIM = pd.read_csv(R / "sim_summary.csv")
BWC = pd.read_csv(R / "bw_compare.csv")
MAIN = "Silverman"  # main simulations: the real-data scan test (999-draw screen, 9,999-draw confirmation, alpha = 1%)
TEST = "the real-data test (999 + 9,999 draws, α = 1%)"
# extra bandwidth check (appendix): 199-draw runs, compared among themselves; per-window level 0.5% (no draw may exceed J)
RULES = ["Silverman (199 draws)", "0.5 × Silverman (199 draws)", "1.5 × Silverman (199 draws)"]
DISP = dict(zip(RULES, ["Silverman (current)", "0.5 × Silverman", "1.5 × Silverman"]))
RULE_KEY = {"silverman": "Silverman (current)", "scale0.5": "0.5 × Silverman", "scale1.5": "1.5 × Silverman"}
SCALE = dict(zip(RULES, [1.0, 0.5, 1.5]))
LEVEL = "0.5%"


def conclusion_bar(s, y, msg, h=0.62):
    box(s, 0.67, y, 12.0, h, fill=NAVY, rounded=True, radius=0.08)
    text(s, 0.95, y, 11.45, h, [[(msg, {"bold_color": WHITE})]], size=FS, color="D3DAE6", anchor="m")


def sim(rule, setup, d, col):
    r = SIM[(SIM["rule"] == rule) & (SIM["setup"] == setup) & (SIM["d"] == d)]
    assert len(r) == 1, (rule, setup, d)
    return float(r[col].iloc[0])


def prange(a, b):
    """'4–5%' from two rates in either order ('5%' when they round equal)."""
    lo, hi = sorted((round(100 * a), round(100 * b)))
    return f"{lo}%" if lo == hi else f"{lo}–{hi}%"


def pct(x):
    return f"{x:.0%}"


def full_p(data, d, bw):
    r = FULL[(FULL["data"] == data) & (FULL["d"] == d) & (FULL["bandwidth"] == bw)]
    assert len(r) == 1
    return float(r["p"].iloc[0]), float(r["Th_months"].iloc[0])


def breaks(data, d, rule):
    r = BWC[(BWC["data"] == data) & (BWC["d"] == d) & (BWC["rule"] == rule)]
    return [pd.Period(b, "M") for b in r["break"]]


def survivors(data, d):
    b = {k: breaks(data, d, k) for k in RULE_KEY}
    return [x for x in b["silverman"] if all(any(abs((x - y).n) <= TOL for y in b[k]) for k in ("scale0.5", "scale1.5"))]


def audit_th(data, lo, hi):
    """Mean T*h over windows whose length falls in (lo, hi]."""
    r = AUDIT[(AUDIT["data"] == data) & (AUDIT["length"] == f"({lo}, {hi}]")]
    return float(r["mean"].iloc[0]), float(r["min"].iloc[0]), float(r["max"].iloc[0])


def silverman_th(t, n):
    return t * (2.35 / np.sqrt(12)) * t ** -.2 * n ** -.1


# ------------------------------------------------------------------ numbers used on several slides
def facts():
    f = {}
    f["th_lo"], f["th_hi"] = AUDIT["min"].min(), AUDIT["max"].max()
    f["full_jkv"], f["full_tsy"] = full_p("JKV 1970-2009", 3, "silverman")[1], full_p("Treasury 1981-2026", 3, "silverman")[1]
    f["n_windows"] = int(AUDIT["count"].sum())
    S = MAIN
    f["fa3"], f["fa4"] = sim(S, "null3", 3, "scan_any_break"), sim(S, "null4", 4, "scan_any_break")
    f["fa34"] = sim(S, "null3", 4, "scan_any_break")
    f["full3"], f["full4"] = sim(S, "null3", 3, "full_sample_rejects"), sim(S, "null4", 4, "full_sample_rejects")
    f["det"] = sim(S, "break", 3, "found_after")
    f["det36"] = sim(S, "break", 3, "found_within_36m")
    f["lag"] = sim(S, "break", 3, "median_lag_all")
    f["lag_pca"] = sim("wk6 PCA (Silverman)", "break", 3, "median_lag_all")
    f["d4_break"], f["d4_same4"] = sim(S, "break", 4, "scan_any_break"), sim(S, "break_same4", 4, "scan_any_break")
    f["p_jkv4"], f["p_jkv4_36"] = full_p("JKV 1970-2009", 4, "silverman")[0], full_p("JKV 1970-2009", 4, "Th=36")[0]
    f["n_jkv4"] = [len(breaks("JKV", 4, k)) for k in RULE_KEY]
    f["n_tsy4"] = [len(breaks("Treasury", 4, k)) for k in RULE_KEY]
    surv = {(ds, d): survivors(ds, d) for ds in ("JKV", "Treasury") for d in (3, 4, 5)}
    f["survivors"] = {k: v for k, v in surv.items() if v}
    f["n_survivors"] = sum(len(v) for v in surv.values())
    fa = {r: sim(r, "null3", 3, "scan_any_break") for r in RULES}
    f["fa3_rules"] = fa
    f["silverman_lowest_fa3"] = fa[RULES[0]] == min(fa.values())
    det = [sim(r, "break", 3, "found_after") for r in RULES + [MAIN]]
    assert min(det) == 1.0, "slides say the planted break is dated after the truth in every run, under every rule"
    f["se"] = np.sqrt(.05 * .95 / 100)
    return f


def survivor_text(f):
    if not f["survivors"]:
        return "no date appears under all three rules within ±3 months"
    items = [f"{ds} d = {d} {', '.join(str(p.year) for p in v)}" for (ds, d), v in f["survivors"].items()]
    return f"only {f['n_survivors']} date{'s' if f['n_survivors'] > 1 else ''} ({'; '.join(items)}) appear{'s' if f['n_survivors'] == 1 else ''} under all three rules within ±3 months"


# ------------------------------------------------------------------ week 7 · 1: what changed
def slide_updates(prs, page, pg):
    f = facts()
    s = new_slide(prs)
    header(s, "WEEK 7 · 13 → 20 OCTOBER", "What changed since the 13 October meeting",
           "Each request from the meeting, what it found, and where it is in this deck", page)
    n4 = "/".join(map(str, f["n_jkv4"]))
    rows = [
        ("Recompute the bandwidth h in every window",
         f"Already the case: across {f['n_windows']:,} scan windows T·h runs {f['th_lo']:.1f}–{f['th_hi']:.0f} months; "
         f"{f['full_jkv']:.0f} months is the full sample only.", pg("audit"), TEAL),
        ("Why does the full sample not reject when the scan does?",
         f"Likely the bandwidth: JKV's full test rejects d = 4 once T·h ≤ 24 months. The scan's chance breaks "
         f"({prange(f['fa3'], f['fa4'])} at the true rank) are a smaller part.", pg("puzzle"), TEAL),
        ("Choose the bandwidth by simulation",
         "h already follows each window, so Silverman stays. Extra check: simulation cannot tell 0.5× and 1.5× apart from it.",
         pg("bwsim"), TEAL),
        ("Extra check: real breaks under 0.5× and 1.5×",
         f"Break count and dates move: JKV d = 4 has {n4} breaks; {survivor_text(f)}.", pg("bwreal"), TERRA),
        ("Fake data from the Svensson model",
         f"Planted break dated in every run, within 3 years in {pct(f['det36'])}, a median {f['lag']:.0f} months late; "
         f"d = 4 reacts to the noise change ({pct(f['d4_break'])} → {pct(f['d4_same4'])}).", f"{pg('nss1')}–{pg('nss2')}", TEAL),
    ]
    text(s, 0.67, 1.85, 4.0, 0.3, "FROM THE MEETING", size=FS, bold=True, color=GREY, anchor="m")
    text(s, 4.95, 1.85, 6.3, 0.3, "WHAT WE FOUND", size=FS, bold=True, color=GREY, anchor="m")
    text(s, 11.35, 1.85, 1.3, 0.3, "SLIDES", size=FS, bold=True, color=GREY, align="r", anchor="m")
    for i, (ask, found, where, c) in enumerate(rows):
        y = 2.25 + i * 0.8
        box(s, 0.67, y, 12.0, 0.72, fill=WHITE if c == TEAL else TERRA_LT, line=LINE, rounded=True, radius=0.12)
        box(s, 0.85, y + 0.22, 0.28, 0.28, fill=c, rounded=True, radius=0.5)
        text(s, 1.3, y, 3.5, 0.72, ask, size=FS, bold=True, color=NAVY, anchor="m")
        text(s, 4.95, y, 6.3, 0.72, found, size=FS, color=INK, anchor="m")
        text(s, 11.35, y, 1.15, 0.72, where, size=FS, bold=True, color=c, align="r", anchor="m")
    conclusion_bar(s, 6.3, f"**Three questions for you on slide {pg('summary')}:** which bandwidth you meant, how to "
                           "report approximate dates, and whether the scan's false alarms are acceptable.")
    notes(s,
          "这一页是本周进展的总览，对应10月13日会上的要求。第一，带宽：老师说每次检验要按样本长度重新算h。查代码和结果后发现扫描本来就是这样做的，"
          f"{f['n_windows']:,}个窗口的有效带宽T·h从{f['th_lo']:.1f}个月到{f['th_hi']:.0f}个月不等，{f['full_jkv']:.0f}个月只是全样本的值；会上我说一直用71，是我说错了。"
          f"第二，为什么全样本不拒绝而扫描拒绝：很可能是带宽，JKV全样本把带宽缩到24个月d=4就拒绝；扫描的偶然断点在真实秩下只有{prange(f['fa3'], f['fa4'])}，是次要原因。"
          "第三，用模拟选带宽：h本来就跟着窗口走，所以保留Silverman；另外额外比较了0.5倍和1.5倍（附录），模拟分不出差别。"
          f"第四，真实数据换带宽后，断点个数和日期都会变：JKV d=4分别是{n4}个，所以日期只能近似地读。第五，按老师的要求用Svensson模型做假数据，"
          f"每次都在真实断点之后报出断点，三年内找到的占{pct(f['det36'])}，中位数晚{f['lag']:.0f}个月；d=4在断点数据里的拒绝来自噪声变化，两段噪声相同时从{pct(f['d4_break'])}降到{pct(f['d4_same4'])}。",
          "An overview of week 7, mapped to the 13 October requests. Bandwidth: the advisor asked to recompute h from each "
          f"window's length. The code already does: across {f['n_windows']:,} windows the effective bandwidth T·h runs "
          f"{f['th_lo']:.1f}–{f['th_hi']:.0f} months, and {f['full_jkv']:.0f} months is the full sample only; I misspoke in the "
          "meeting. Why the full sample does not reject while the scan does: likely the bandwidth, since JKV's full test rejects "
          f"d = 4 once T·h is 24 months or less; the scan's chance breaks ({prange(f['fa3'], f['fa4'])} at the true rank) are a "
          "smaller part. Choosing the bandwidth by simulation: h already follows each window, so Silverman stays; an extra check "
          f"(appendix) cannot tell 0.5× and 1.5× apart from it in simulation. On the real data the break count and dates move with the rule (JKV d = 4: {n4} breaks), so dates "
          f"are approximate. Svensson fake data: a break is dated after the truth in every run, within three years in "
          f"{pct(f['det36'])}, a median {f['lag']:.0f} months late; d = 4 reacts to the noise change ({pct(f['d4_break'])} → "
          f"{pct(f['d4_same4'])} with equal noise).",
          "wk7/docs/WK7_WORK_PLAN_ZH_EN.md; wk7/results/")
    return s


# ------------------------------------------------------------------ week 7 · 2: bandwidth audit
def slide_audit(prs, page):
    f = facts()
    s = new_slide(prs)
    header(s, "WEEK 7 · BANDWIDTH (1 OF 2)", "The scan already recomputes h in every window",
           f"Effective bandwidth T·h (months each side) by window length, every window of the robustness grid (slides 17–18, "
           f"{f['n_windows']:,} tests)", page)
    box(s, 0.67, 1.85, 7.4, 4.25, fill=WHITE, line=LINE, rounded=True)
    buckets = [(36, 60), (60, 120), (120, 240), (240, 480)]
    labels = ["37–60", "61–120", "121–240", "241–480"]
    X0, X1, vmax = 2.55, 7.55, 90.0
    xp = lambda v: X0 + v / vmax * (X1 - X0)
    text(s, 0.9, 2.0, 1.6, 0.3, "WINDOW (MO)", size=FS, bold=True, color=GREY, anchor="m")
    for v in (0, 20, 40, 60, 80):
        box(s, xp(v) - 0.005, 2.35, 0.01, 3.05, fill="E3E7ED")
        text(s, xp(v) - 0.3, 5.45, 0.6, 0.25, str(v), size=FS, color=GREY, align="c", anchor="m")
    for i, ((lo, hi), lab) in enumerate(zip(buckets, labels)):
        y = 2.45 + i * 0.72
        text(s, 0.9, y, 1.5, 0.56, lab, size=FS, bold=True, color=NAVY, anchor="m")
        for k, (data, color) in enumerate((("jkv", TEAL), ("treasury", NAVY))):
            m, mn, mx = audit_th(data, lo, hi)
            yy = y + k * 0.28
            box(s, X0, yy + 0.03, xp(m) - X0, 0.22, fill=color)
            box(s, xp(mn), yy + 0.12, xp(mx) - xp(mn), 0.04, fill=GREY)
            text(s, xp(mx) + 0.08, yy, 0.6, 0.28, f"{m:.0f}", size=FS, bold=True, color=color, anchor="m")
    for v, c, lab in ((f["full_jkv"], TEAL, f"JKV full sample {f['full_jkv']:.0f}"),
                      (f["full_tsy"], NAVY, f"Treasury full {f['full_tsy']:.0f}")):
        box(s, xp(v) - 0.012, 2.35, 0.024, 3.05, fill=TERRA)
    text(s, xp(f["full_jkv"]) - 2.6, 2.0, 2.55, 0.3, f"full sample {f['full_jkv']:.0f} / {f['full_tsy']:.0f}", size=FS,
         bold=True, color=TERRA, align="r", anchor="m")
    text(s, 0.9, 5.72, 7.0, 0.3, [[("■ JKV  ", {"color": TEAL, "bold": True}), ("■ Treasury  ", {"color": NAVY, "bold": True}),
                                   ("bar: mean, line: min–max; red: full-sample T·h", {"color": GREY})]], size=FS, anchor="m")
    xr = 8.27
    box(s, xr, 1.85, 4.4, 4.25, fill=MIST, rounded=True)
    text(s, xr + 0.25, 2.0, 3.9, 0.3, "SU–WANG'S BANDWIDTH RULE", size=FS, bold=True, color=TEAL)
    text(s, xr + 0.25, 2.38, 3.95, 3.7, [
        [("h = (2.35/√12) · T^(−1/5) · N^(−1/10)", {"bold": True, "color": NAVY})],
        [("1/√12: ", {"bold": True}), ("s.d. of the time index t/T, uniform on [0, 1]", {})],
        [("2.35: ", {"bold": True}), ("Silverman's constant for the Epanechnikov kernel", {})],
        [("T^(−1/5): ", {"bold": True}), ("the usual rate; N^(−1/10): the paper's panel term", {})],
        [("T is the window being tested, ", {"bold": True}),
         (f"so T·h is about {silverman_th(60, 17):.0f} months at 60 and {silverman_th(480, 17):.0f} at 480.", {})],
        [("I said 71 months throughout; that was wrong.", {"bold": True, "color": TERRA})]],
        size=FS, color=INK, spacing_after=5)
    conclusion_bar(s, 6.3, f"**No code change is needed:** every window gets its own h (T·h {f['th_lo']:.1f}–"
                           f"{f['th_hi']:.0f} months), so the full sample and the scan windows smooth very differently: next slide.")
    notes(s,
          "这一页回答会上的第一件事。老师说扫描时每个窗口的样本不同，带宽h要按Silverman规则重新算。我当时说扫描一直用全样本的71个月，这是我说错了。"
          f"代码里h=2.35/√12乘T的负五分之一次方乘N的负十分之一次方，这里的T是被检验窗口的长度。把第六周网格里{f['n_windows']:,}个窗口检验的有效带宽T·h按窗口长度画出来："
          f"60个月左右的窗口只有十几个月，扫描里最长的窗口约60个月，完整的480个月样本是71个月；红线是全样本的值，JKV {f['full_jkv']:.0f}个月、财政部{f['full_tsy']:.0f}个月。"
          "所以老师要求的做法本来就在用，不需要改代码；也正因为每个窗口的带宽都比全样本窄得多，两者的结论才可能不一致，见下一页。",
          "The first request from the meeting: each window should get its own Silverman bandwidth. In the meeting I said the "
          "scan used the full sample's 71 months throughout; that was wrong. In the code h = 2.35/√12 · T^−1/5 · N^−1/10 with "
          f"T the length of the window being tested. Plotting T·h for all {f['n_windows']:,} window tests of the week-6 grid: "
          "around 14 months for a 60-month window, about 60 for the longest scan windows; the red line is the full sample (JKV "
          f"{f['full_jkv']:.0f}, Treasury {f['full_tsy']:.0f}). So the advisor's rule was already in use and no code change is "
          "needed; and because every window smooths far more narrowly than the full sample, the two can disagree (next slide).",
          "tool/su_wang_monthly.py:21-23; wk7/scripts/bandwidth_audit.py; wk7/results/bandwidth_audit.csv")
    return s


# ------------------------------------------------------------------ week 7 · 3: full sample vs scan
def slide_puzzle(prs, page):
    f = facts()
    s = new_slide(prs)
    header(s, "WEEK 7 · BANDWIDTH (2 OF 2)", "Why the scan rejects where the full sample does not",
           "Left: JKV full-sample test at four bandwidths (9,999 draws). Right: how often each test rejects on fake data "
           "with no break (100 runs)", page)
    # left: JKV p-values
    box(s, 0.67, 1.85, 6.0, 4.25, fill=WHITE, line=LINE, rounded=True)
    text(s, 0.9, 2.0, 5.5, 0.3, "REAL DATA · JKV 1970–2009, FULL SAMPLE", size=FS, bold=True, color=TEAL)
    cols = [("silverman", f"{f['full_jkv']:.0f}"), ("Th=36", "36"), ("Th=24", "24"), ("Th=12", "12")]
    x0, cw = 2.05, 1.12
    text(s, 0.9, 2.45, 1.1, 0.3, "T·h (mo)", size=FS, bold=True, color=GREY, anchor="m")
    for k, (_, lab) in enumerate(cols):
        text(s, x0 + k * cw, 2.45, cw, 0.3, lab + ("*" if k == 0 else ""), size=FS, bold=True, color=GREY, align="c",
             anchor="m")
    for i, d in enumerate((3, 4, 5)):
        y = 2.85 + i * 0.62
        text(s, 0.9, y, 1.1, 0.5, f"d = {d}", size=FS, bold=True, color=NAVY, anchor="m")
        for k, (bw, _) in enumerate(cols):
            p, _ = full_p("JKV 1970-2009", d, bw)
            rej = p < 0.01
            box(s, x0 + k * cw + 0.06, y + 0.04, cw - 0.12, 0.42, fill=TEAL if rej else MIST, rounded=True, radius=0.2)
            text(s, x0 + k * cw + 0.06, y + 0.04, cw - 0.12, 0.42, "<0.001" if p < 0.001 else f"{p:.3f}", size=FS,
                 bold=True, color=WHITE if rej else NAVY, align="c", anchor="m")
    tsy_all = all(full_p("Treasury 1981-2026", d, bw)[0] < 0.01 for d in (3, 4, 5) for bw, _ in cols)
    text(s, 0.9, 4.8, 5.6, 1.2, [
        [("Teal: rejects at 1%. * Silverman, the rule used so far.", {"color": GREY})],
        [("JKV d = 4 rejects once T·h ≤ 24 months; ", {"bold": True}),
         ("Treasury rejects at every bandwidth" if tsy_all else "Treasury does not reject everywhere", {}),
         (". d = 4 at 36 months is borderline (p = 0.011; A6, 0.5× h: p = 0.0095).", {})]], size=FS, color=INK, spacing_after=4)
    # right: fake data, no break
    xr = 6.87
    box(s, xr, 1.85, 5.8, 4.25, fill=WHITE, line=LINE, rounded=True)
    text(s, xr + 0.23, 2.0, 5.4, 0.3, "FAKE DATA, NO BREAK · REJECTION RATE", size=FS, bold=True, color=TEAL)
    S = MAIN
    items = [("3 factors, test d = 3", "null3", 3), ("4 factors, test d = 4", "null4", 4), ("3 factors, test d = 4", "null3", 4)]
    bx0, bx1, vmax = xr + 2.35, xr + 5.25, 0.12
    bp = lambda v: bx0 + v / vmax * (bx1 - bx0)
    for i, (lab, setup, d) in enumerate(items):
        y = 2.55 + i * 0.95
        text(s, xr + 0.23, y, 2.1, 0.62, lab, size=FS, bold=True, color=NAVY, anchor="m")
        for k, (col, name, c) in enumerate((("scan_any_break", "scan", TERRA), ("full_sample_rejects", "full", NAVY))):
            v = sim(S, setup, d, col)
            yy = y + k * 0.32
            box(s, bx0, yy + 0.04, max(bp(v) - bx0, 0.03), 0.24, fill=c)
            text(s, max(bp(v), bx0 + 0.03) + 0.06, yy, 1.2, 0.32, f"{name} {pct(v)}", size=FS, bold=True, color=c, anchor="m")
    box(s, bp(0.01) - 0.008, 2.5, 0.016, 2.85, fill=GREY)
    text(s, bp(0.01) - 0.65, 5.4, 1.3, 0.25, "nominal 1%", size=FS, color=GREY, align="c", anchor="m")
    text(s, xr + 0.23, 5.65, 5.4, 0.4, "Scan: hundreds of windows. Full test: one (999 draws).",
         size=FS, color=GREY, anchor="m")
    conclusion_bar(s, 6.3, "**Likely the bandwidth, not chance:** the full test rejects d = 4 once it smooths like the scan "
                           f"windows (T·h ≤ 24); chance breaks ({prange(f['fa3'], f['fa4'])}) are too rare. Unchecked: its size "
                           "at narrow bandwidths.")
    notes(s,
          "这一页回答老师的疑问：既然扫描能在子样本里找到断点，为什么全样本反而不拒绝。左边是真实数据：JKV全样本检验在四种带宽下的p值，青色表示1%下拒绝。"
          f"用Silverman规则（T·h约{f['full_jkv']:.0f}个月）时d=4的p是{f['p_jkv4']:.2f}，不拒绝；把带宽缩到24个月，p小于0.001，拒绝。财政部在所有带宽下都拒绝。d=4在36个月时p=0.011，在1%边界上；第四周附录A6用0.5倍h（约36个月）得到p=0.0095，同样是临界，两者一致。要注意窄带宽下全样本检验的size没有单独模拟过。"
          f"右边是假数据，真实情况没有断点：扫描找到断点的概率是{prange(f['fa3'], f['fa34'])}，全样本检验只有{prange(f['full3'], f['full4'])}。"
          f"原因是扫描对几百个相互重叠的窗口逐个检验，只要有一个拒绝就算断点，而全样本只做一次检验。模拟和真实数据用同样的检验（999+9,999次，1%）。不过在真实秩下扫描的偶然断点只有{prange(f['fa3'], f['fa4'])}，单靠它解释不了；所以很可能是带宽：全样本的带宽约71个月，远宽于扫描窗口，缩到和扫描窗口差不多时就拒绝。但这个结论还不算强：窄带宽下全样本检验本身会不会过度拒绝没有验证过，d=5也不单调（24个月拒绝、12个月不拒绝），而且只有JKV有这个矛盾，财政部在所有带宽下都拒绝。",
          "The advisor's question: if the scan finds breaks in sub-samples, why does the full sample not reject? Left, real data: "
          "the JKV full-sample test at four bandwidths, teal = rejects at 1%. With Silverman's rule (T·h about "
          f"{f['full_jkv']:.0f} months) d = 4 has p = {f['p_jkv4']:.2f}; at 24 months p < 0.001. Treasury rejects at every "
          "bandwidth. d = 4 at 36 months is borderline (p = 0.011), as in appendix A6 (0.5× h, p = 0.0095); the full test's size at "
          "narrow bandwidths has not been simulated. Right, fake data with no break: the scan finds "
          f"a break {prange(f['fa3'], f['fa34'])} of the time, the full test {prange(f['full3'], f['full4'])}, because the "
          "scan tests hundreds of overlapping windows and any rejection counts, while the full sample is a single test (the "
          f"simulations use {TEST}). At the true rank these chance breaks are only "
          f"{prange(f['fa3'], f['fa4'])}, too rare to explain the gap alone, so the bandwidth is the likely reason: about 71 months for "
          "the full sample, far wider than the scan windows, and the full test rejects once it is narrowed to window size. The "
          "case is not yet strong: the full test's size at narrow bandwidths is unchecked, d = 5 is not monotone (rejects at "
          "24, not at 12), and only JKV shows the puzzle; Treasury rejects at every bandwidth.",
          "wk7/scripts/full_sample_bw.py → results/full_sample_bw.csv; wk7/scripts/sim_regime_break.py (full_p per replication) "
          "→ results/sim_summary.csv")
    return s


# ------------------------------------------------------------------ week 7 · 4: choose the bandwidth by simulation
def slide_bwsim(prs, page):
    f = facts()
    s = new_slide(prs)
    header(s, "APPENDIX · EXTRA BANDWIDTH CHECK (1 OF 2)", "Simulation cannot tell the three bandwidths apart",
           f"Extra check, not rerun: 199 draws (per-window level {LEVEL}), Svensson data, 100 runs per cell; ±2 points = 1 s.e.", page)
    cols = [("RULE", 2.6), ("T·h AT 60 / 480 MO", 2.0), ("3 FACTORS\nd = 3", 1.85), ("4 FACTORS\nd = 4", 1.85),
            ("FOUND IN 3 YRS\nd = 3", 1.85), ("MEDIAN\nDELAY", 1.4)]
    x = 0.67
    xs = []
    for lab, w in cols:
        xs.append((x, w))
        text(s, x + 0.15, 1.95, w - 0.2, 0.65, lab.split("\n"), size=FS, bold=True, color=GREY, anchor="b",
             align="l" if len(xs) <= 2 else "c")
        x += w + 0.08
    gx = xs[2][0]
    text(s, gx + 0.15, 1.82, xs[3][0] + xs[3][1] - gx - 0.3, 0.3, "FALSE ALARM, NO BREAK", size=FS, bold=True, color=TEAL,
         align="c", anchor="m")
    box(s, gx + 0.3, 2.12, xs[3][0] + xs[3][1] - gx - 0.6, 0.015, fill=TEAL)
    for i, rule in enumerate(RULES):
        y = 2.65 + i * 0.95
        cur = i == 0
        c = SCALE[rule]
        box(s, 0.67, y, 12.0, 0.82, fill=TEAL_LT if cur else WHITE, line=None if cur else LINE, rounded=True, radius=0.12)
        vals = [DISP[rule], f"{c * silverman_th(60, 17):.0f} / {c * silverman_th(480, 17):.0f}",
                pct(sim(rule, "null3", 3, "scan_any_break")), pct(sim(rule, "null4", 4, "scan_any_break")),
                pct(sim(rule, "break", 3, "found_within_36m")), f"{sim(rule, 'break', 3, 'median_lag_all'):.0f} mo"]
        for k, ((xx, w), v) in enumerate(zip(xs, vals)):
            text(s, xx + 0.15, y, w - 0.2, 0.82, v, size=FS if k == 0 else 16, bold=k != 1, color=TEAL if cur and k == 0 else NAVY,
                 align="l" if k < 2 else "c", anchor="m")
    text(s, 0.67, 5.55, 12.0, 0.6, [
        [("Every rule dates a break after the true one in every run; 'found in 3 years' counts the first within 36 months, "
          "and the delay is to that first break. T·h for JKV (17 maturities); h is capped at 0.5.", {"color": GREY})]],
        size=FS, anchor="m")
    best = "it has the fewest false alarms at d = 3, " if f["silverman_lowest_fa3"] else ""
    conclusion_bar(s, 6.3, f"**No rule does clearly better, so Silverman stays:** {best}and detection and delay are alike; "
                           "the gaps are about 1–1.5 standard errors.")
    notes(s,
          "这是额外检查：老师会上说“也可以尝试用仿真看看用什么带宽”，前提是以为h没有跟着窗口变；既然h本来就在变，这一页放在附录。我比较了三种规则：现在的Silverman规则（每个窗口按自己的长度算h），以及它的0.5倍和1.5倍，也就是更窄和更宽。"
          "原来用来对比的“T·h固定36个月”在60个月的窗口里h超过0.5，核函数的边界修正会出错，“h固定0.149”和Silverman几乎一样，所以换掉了。"
          f"用的是后面两页的Svensson假数据，每格100次。假警报：三因子数据检d=3分别是{pct(sim(RULES[0], 'null3', 3, 'scan_any_break'))}、{pct(sim(RULES[1], 'null3', 3, 'scan_any_break'))}、{pct(sim(RULES[2], 'null3', 3, 'scan_any_break'))}；"
          f"四因子数据检d=4分别是{pct(sim(RULES[0], 'null4', 4, 'scan_any_break'))}、{pct(sim(RULES[1], 'null4', 4, 'scan_any_break'))}、{pct(sim(RULES[2], 'null4', 4, 'scan_any_break'))}。"
          f"三年内找到人为断点的比例是{pct(sim(RULES[0], 'break', 3, 'found_within_36m'))}、{pct(sim(RULES[1], 'break', 3, 'found_within_36m'))}、{pct(sim(RULES[2], 'break', 3, 'found_within_36m'))}，中位数延迟都在27到28个月。"
          f"注意模拟里每个窗口用199次bootstrap，实际水平是{LEVEL}，真实扫描约1%。100次模拟下一个比例的标准误约2个百分点，差距不显著。结论：模拟分不出三种规则，Silverman不比别的差，保留。",
          "An extra check: the advisor suggested trying a simulation to choose the bandwidth, on the premise that h did not "
          "follow the window; since it does, this sits in the appendix. Three rules: Silverman per window (current), and 0.5× and "
          "1.5× Silverman, narrower and wider. The earlier comparators were replaced: a fixed T·h of 36 months puts h above 0.5 "
          "in 60-month windows, where the kernel's boundary correction fails, and a fixed h = 0.149 is barely different from "
          "Silverman. Svensson fake data, 100 runs per cell. False alarms on three-factor data at d = 3: "
          f"{pct(sim(RULES[0], 'null3', 3, 'scan_any_break'))}, {pct(sim(RULES[1], 'null3', 3, 'scan_any_break'))}, "
          f"{pct(sim(RULES[2], 'null3', 3, 'scan_any_break'))}; on four-factor data at d = 4: "
          f"{pct(sim(RULES[0], 'null4', 4, 'scan_any_break'))}, {pct(sim(RULES[1], 'null4', 4, 'scan_any_break'))}, "
          f"{pct(sim(RULES[2], 'null4', 4, 'scan_any_break'))}. The planted break is found within three years in "
          f"{pct(sim(RULES[0], 'break', 3, 'found_within_36m'))}, {pct(sim(RULES[1], 'break', 3, 'found_within_36m'))} and "
          f"{pct(sim(RULES[2], 'break', 3, 'found_within_36m'))} of runs, with median delays of 27–28 months. Each simulated "
          f"window uses 199 draws, so its level is {LEVEL}, against about 1% in the real scans. With 100 runs a rate has about 2 "
          "points of standard error, so the gaps are not significant. Simulation cannot separate the rules; Silverman is no "
          "worse and stays.",
          "wk7/scripts/run_bw_scale.sh; wk7/scripts/sim_summary.py → results/sim_summary.csv; superseded rules in "
          "wk7/results/superseded_bw_rules/")
    return s


# ------------------------------------------------------------------ week 7 · 5: real breaks under three rules
def slide_bwreal(prs, page):
    f = facts()
    s = new_slide(prs)
    header(s, "APPENDIX · EXTRA BANDWIDTH CHECK (2 OF 2)", "On the real data the breaks move with the bandwidth",
           "60/60 scan, α = 1% (999 + 9,999 draws). Lanes per panel, top to bottom: Silverman (weeks 4–6), 0.5× and 1.5× "
           "Silverman", page)
    box(s, 0.67, 1.85, 12.0, 4.3, fill=WHITE, line=LINE, rounded=True)
    X0, X1, Y0, Y1 = 2.95, 12.4, 1970.0, 2027.0
    xp = lambda v: X0 + (v - Y0) / (Y1 - Y0) * (X1 - X0)
    top, lane, ph, gap = 2.3, 0.15, 0.45, 0.12
    panels = [("JKV", 3), ("JKV", 4), ("JKV", 5), ("Treasury", 3), ("Treasury", 4), ("Treasury", 5)]
    bottom = top + len(panels) * (ph + gap) - gap
    for y_ in range(1970, 2028):
        if y_ % 5 == 0:
            box(s, xp(y_) - 0.008, top - 0.03, 0.016, bottom - top + 0.03, fill="C3CAD5" if y_ % 10 == 0 else "E3E7ED")
            if y_ % 10 == 0:
                text(s, xp(y_) - 0.35, 1.93, 0.7, 0.3, str(y_), size=FS, bold=True, color=GREY, align="c", anchor="m")
    colors = {"silverman": NAVY, "scale0.5": TEAL, "scale1.5": TERRA}
    for i, (ds, d) in enumerate(panels):
        y = top + i * (ph + gap)
        n = [len(breaks(ds, d, k)) for k in RULE_KEY]
        text(s, 0.9, y - 0.04, 2.0, 0.3, f"{ds} · d = {d}", size=FS, bold=True, color=NAVY, anchor="m")
        text(s, 0.9, y + 0.24, 2.0, 0.3, " / ".join(map(str, n)) + " breaks", size=FS, color=GREY, anchor="m")
        for k, rule in enumerate(RULE_KEY):
            ly = y + k * lane
            box(s, xp(1970), ly + 0.03, xp(2026.7) - xp(1970), lane - 0.06, fill="F1F3F6")
            for p in breaks(ds, d, rule):
                box(s, xp(p.year + (p.month - 0.5) / 12) - 0.02, ly, 0.04, lane, fill=colors[rule])
    text(s, 0.9, 5.82, 11.5, 0.3, [[("■ Silverman  ", {"color": NAVY, "bold": True}), ("■ 0.5×  ", {"color": TEAL, "bold": True}),
                                    ("■ 1.5×   ", {"color": TERRA, "bold": True}),
                                    ("JKV covers 1970–2009, Treasury 1981–2026", {"color": GREY})]], size=FS, anchor="m")
    n4, t4 = "/".join(map(str, f["n_jkv4"])), "/".join(map(str, f["n_tsy4"]))
    conclusion_bar(s, 6.3, f"**Break count and dates move with the bandwidth:** JKV d = 4 finds {n4} breaks, Treasury {t4}; "
                           f"{survivor_text(f)}. Read dates as approximate.")
    jl = {k: ", ".join(str(p) for p in breaks("JKV", 4, k)) for k in RULE_KEY}
    tl = {k: ", ".join(str(p) for p in breaks("Treasury", 4, k)) for k in RULE_KEY}
    notes(s,
          "这一页是真实数据在三种带宽下的断点，每个面板三条线：深蓝是Silverman（第四到第六周一直用的），青色是0.5倍，红色是1.5倍。"
          f"断点个数和日期都会变：JKV d=4分别是{n4}个（Silverman {jl['silverman']}；0.5倍 {jl['scale0.5']}；1.5倍 {jl['scale1.5']}），财政部d=4分别是{t4}个。"
          f"按第六周的标准（日期相差不超过3个月算同一个），{'三种规则下都出现的只有' + '、'.join(f'{ds} d={d}的' + '、'.join(str(p) for p in v) for (ds, d), v in f['survivors'].items()) if f['survivors'] else '没有一个断点在三种规则下都出现'}。"
          "上一页模拟显示三种规则表现差不多，所以不是某个规则坏了，而是真实数据的断点本身对带宽很敏感，比模拟预期的更不稳。"
          "所以正文里断点日期改成按近似读，建议按区间报告。",
          "Real-data breaks under the three rules, three lanes per panel: navy Silverman (weeks 4–6), teal 0.5×, red 1.5×. The "
          f"count and dates move: JKV d = 4 finds {n4} breaks (Silverman {jl['silverman']}; 0.5× {jl['scale0.5']}; 1.5× "
          f"{jl['scale1.5']}), Treasury d = 4 finds {t4}. With week 6's ±3-month standard, {survivor_text(f)}. The rules "
          "perform alike in simulation, so no rule is broken: the real breaks are more sensitive to the bandwidth than the "
          "simulation predicts. The main story now reads dates as approximate; I suggest reporting ranges.",
          "wk7/scripts/run_bw_scale.sh; wk7/scripts/bw_compare.py → results/bw_compare.csv; wk6/results/grid_scans.json (Silverman)")
    return s


# ------------------------------------------------------------------ week 7 · 6: the Svensson fake data
def nss_fit():
    _, y = load_jkv()
    tau = simmod.maturities("jkv")
    _, _, l3 = simmod.fit_nss(y, 3, tau)
    _, _, l4 = simmod.fit_nss(y, 4, tau, lam1=l3[0])
    return tau, l3, l4


def slide_nss_design(prs, page):
    f = facts()
    tau, l3, l4 = nss_fit()
    _, yj = load_jkv()
    mod = simmod.make_model(yj, "nss", tau, True)
    s3, s4 = mod[3][3] * 100, mod[4][3] * 100  # residual s.d. per maturity, basis points
    s = new_slide(prs)
    header(s, "WEEK 7 · PLANTED BREAK (1 OF 2)", "Two ways to plant a 3-to-4 factor break: Svensson and PCA",
           "Fake yield curves on JKV's 17 maturities: three factors for 240 months, four after; λ, factors and noise fitted to "
           "JKV 1970–2009", page)
    box(s, 0.67, 1.85, 5.75, 4.25, fill=WHITE, line=LINE, rounded=True)
    text(s, 0.9, 1.97, 5.3, 0.3, "SVENSSON LOADINGS BY MATURITY (MONTHS)", size=FS, bold=True, color=TEAL)
    grid = np.linspace(tau.min(), tau.max(), 60)
    L = simmod.ns_loadings(grid, l4)
    cd = XyChartData()
    names = ["Level", "Slope", f"Curvature (λ1 = {l4[0]:.3f})", f"2nd curvature (λ2 = {l4[1]:.3f}), after the break"]
    for j, nm in enumerate(names):
        ser = cd.add_series(nm)
        for g, v in zip(grid, L[:, j]):
            ser.add_data_point(float(g), float(v))
    gf = s.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER_SMOOTH_NO_MARKERS, Inches(0.8), Inches(2.3), Inches(5.5),
                            Inches(3.3), cd)
    ch = gf.chart
    ch.has_legend = True
    ch.legend.position = XL_LEGEND_POSITION.BOTTOM
    ch.legend.include_in_layout = False
    ch.legend.font.size = Pt(FS)
    for ax in (ch.value_axis, ch.category_axis):
        ax.tick_labels.font.size = Pt(FS)
        ax.has_major_gridlines = False
    ch.category_axis.maximum_scale, ch.category_axis.minimum_scale = 120, 0
    for ser, c in zip(ch.series, (NAVY, TEAL, GREY, TERRA)):
        ser.format.line.color.rgb = rgb(c)
        ser.format.line.width = Pt(2.5)
    text(s, 0.9, 5.65, 5.35, 0.35, "Level loading = 1 by definition: a parallel shift.", size=FS, color=GREY, anchor="m")
    xr = 6.62
    box(s, xr, 1.85, 6.05, 4.25, fill=MIST, rounded=True)
    text(s, xr + 0.22, 1.97, 5.6, 0.3, "HOW THE FAKE CURVES ARE MADE", size=FS, bold=True, color=TEAL)
    text(s, xr + 0.22, 2.32, 5.65, 3.75, [
        [("Yields: ", {"bold": True}), ("y_it = Σ_k Λ_k(τ_i) f_kt + e_it", {"color": NAVY, "bold": True})],
        [("Svensson: ", {"bold": True}), ("Λ = 1, (1−e^(−λ1τ))/(λ1τ), that − e^(−λ1τ); after month 240 add the same hump "
                                          f"with λ2. λ1 = {l3[0]:.4f} is shared, so 3 factors nest in 4.", {})],
        [("PCA: ", {"bold": True}), ("Λ = JKV's first 3, then 4, principal components.", {})],
        [("Factors: ", {"bold": True}), ("f_kt = ρ_k f_k,t−1 + u_kt, u_kt ~ N(0, σ_k²); ρ, σ from the real fit.", {})],
        [("Noise: ", {"bold": True}), (f"e_it ~ iid N(0, s_i²), s_i = s.d. of maturity i's real residual: "
                                      f"{s3.min():.0f}–{s3.max():.0f} bp with 3 factors, {s4.min():.0f}–{s4.max():.0f} bp with 4.", {})],
        [("Controls: ", {"bold": True}), ("3 factors throughout, 4 throughout, and the break with equal noise.", {})]],
        size=FS, color=INK, spacing_after=4)
    conclusion_bar(s, 6.3, "**480 months, break at month 240, 100 runs per setup;** each fake panel is scanned with the "
                           f"60/60 rule and {TEST}.")
    notes(s,
          "这一页说明假数据怎么造。做了两种设计：一种是按老师说的Svensson模型，前240个月Nelson-Siegel三因子（水平、斜率、曲率），之后Nelson-Siegel-Svensson四因子（多一个曲率）；另一种用JKV的主成分作为载荷，前三个、后四个。"
          f"Svensson的λ用JKV 1970到2009年拟合：三因子的λ1={l3[0]:.4f}（每月），四因子保留同一个λ1，只拟合λ2={l4[1]:.4f}，这样断点前后前三个载荷完全一样，三因子嵌套在四因子里。"
          "左图里水平因子的载荷在所有期限上都是1，这是Nelson-Siegel的定义：水平因子让整条曲线平行移动，不是我们把它固定的。"
          "收益率等于载荷乘因子加噪声。因子按老师的设计用AR(1)，系数和冲击大小用真实拟合估计；噪声对每个期限独立抽，标准差等于真实拟合里这个期限的残差标准差，"
          f"三因子时{s3.min():.0f}到{s3.max():.0f}个基点，四因子时{s4.min():.0f}到{s4.max():.0f}个基点，所以断点处噪声会变小。对照组：全程三因子、全程四因子、以及两段噪声相同的断点。"
          "480个月，断点在第240个月，每种设定100次，60/60扫描，用和真实数据完全相同的检验（999次筛选、9,999次确认，1%水平）。",
          "How the fake data are built. Two designs: the Svensson model the advisor asked for, Nelson–Siegel (level, slope, "
          "curvature) for 240 months and Nelson–Siegel–Svensson (a second curvature) after; and JKV's principal components as "
          f"loadings, three then four. λ is fitted on JKV 1970–2009: λ1 = {l3[0]:.4f} per month, kept in the four-factor model, "
          f"which fits only λ2 = {l4[1]:.4f}, so three factors are nested in four. In the chart the level loading is 1 at every "
          "maturity by definition of Nelson–Siegel: its factor moves the whole curve in parallel; we did not fix it. Yields are "
          "loadings times factors plus noise. Each factor is an AR(1), as the advisor specified, with persistence and shock size "
          "from the real fit; the noise is drawn independently per maturity with the s.d. of that maturity's real residual, "
          f"{s3.min():.0f}–{s3.max():.0f} bp with three factors and {s4.min():.0f}–{s4.max():.0f} bp with four, so the noise drops "
          "at the break. Controls: three factors throughout, four throughout, and the break with equal noise. 480 months, break "
          "at 240, 100 runs per setup, the 60/60 scan with exactly the real-data test (999-draw screen, 9,999-draw "
          "confirmation, α = 1%).",
          "wk7/scripts/sim_regime_break.py (fit_nss, ns_loadings, fit_pca, simulate_curve); wk7/scripts/run_sim_full.sh")
    return s


# ------------------------------------------------------------------ week 7 · 7: Svensson results
def slide_nss_results(prs, page):
    f = facts()
    s = new_slide(prs)
    header(s, "WEEK 7 · PLANTED BREAK (2 OF 2)", "Both designs tell the same story",
           "100 runs per cell. Svensson: real-data test (999 + 9,999 draws, α = 1%). *PCA: 199 draws; equal-noise row 50 runs", page)
    P, S = "wk6 PCA (Silverman)", MAIN
    rows = [("False alarm: 3 factors, d = 3", lambda r: pct(sim(r, "null3", 3, "scan_any_break")), "null3", False),
            ("False alarm: 4 factors, d = 4", lambda r: pct(sim(r, "null4", 4, "scan_any_break")), "null4", False),
            ("Planted break found within 3 years", lambda r: pct(sim(r, "break", 3, "found_within_36m")), "break", False),
            ("Median delay (d = 3)", lambda r: f"{sim(r, 'break', 3, 'median_lag_all'):.0f} mo", "break", False),
            ("d = 4 'finds' the break", lambda r: pct(sim(r, "break", 4, "scan_any_break")), "break", True),
            ("… with equal noise", lambda r: pct(sim(r, "break_same4", 4, "scan_any_break")), "same4", True)]
    xs = [(0.67, 4.6), (5.35, 2.3), (7.73, 2.3)]
    for (x, w), lab in zip(xs, ["", "PCA LOADINGS*", "SVENSSON"]):
        text(s, x + 0.2, 1.9, w - 0.3, 0.32, lab, size=FS, bold=True, color=GREY, align="l" if not lab else "c", anchor="m")
    for i, (lab, fn, _, hi) in enumerate(rows):
        y = 2.3 + i * 0.6
        box(s, 0.67, y, 9.36, 0.52, fill=TERRA_LT if hi else WHITE, line=LINE, rounded=True, radius=0.15)
        text(s, 0.87, y, 4.4, 0.52, lab, size=FS, bold=True, color=NAVY, anchor="m")
        for (x, w), r in zip(xs[1:], (P, S)):
            text(s, x, y, w, 0.52, fn(r), size=16, bold=True, color=NAVY, align="c", anchor="m")
    xr = 10.23
    box(s, xr, 2.3, 2.44, 3.52, fill=MIST, rounded=True)
    text(s, xr + 0.18, 2.42, 2.1, 3.3, [
        [("Why d = 4 'finds' it: ", {"bold": True, "color": TERRA})],
        [("the noise is larger with three factors. Equal noise removes most of it.", {})],
        [("Delay: ", {"bold": True, "color": NAVY})],
        [("dates run more than two years late.", {})]], size=FS, color=INK, spacing_after=6)
    conclusion_bar(s, 6.3, f"**Few false alarms; a break is dated after the planted one in every run, {f['lag']:.0f}–{f['lag_pca']:.0f} months late;** "
                           "d = 4 reacts to the jump in noise, not to the extra factor.")
    notes(s,
          "这一页把两种假数据设计并排比较：左列用JKV主成分作载荷，右列用Svensson模型。假警报（真实秩、没有断点）："
          f"PCA {pct(sim(P, 'null3', 3, 'scan_any_break'))}和{pct(sim(P, 'null4', 4, 'scan_any_break'))}，Svensson {pct(sim(S, 'null3', 3, 'scan_any_break'))}和{pct(sim(S, 'null4', 4, 'scan_any_break'))}。"
          f"两种设计都是每次都在真实断点之后报出断点，三年内找到的分别是{pct(sim(P, 'break', 3, 'found_within_36m'))}和{pct(sim(S, 'break', 3, 'found_within_36m'))}，中位数延迟{f['lag_pca']:.0f}和{f['lag']:.0f}个月，所以日期偏晚两年多。"
          f"d=4在断点数据里也会“找到”断点（{pct(sim(P, 'break', 4, 'scan_any_break'))}和{pct(f['d4_break'])}）；两段噪声一样大时降到{pct(sim(P, 'break_same4', 4, 'scan_any_break'))}和{pct(f['d4_same4'])}。"
          "原因是三因子模型的残差更大，断点处噪声方差突然变小，检验把它当成了断点：d=4的拒绝来自噪声变化，而不是因子多了一个。"
          f"另外，因子少会反复断：全程四因子的数据用d=3扫，平均找到{sim(S, 'null4', 3, 'mean_breaks'):.1f}个断点，所以真实数据里d=3断点多，可能部分是少了一个因子。"
          "需要说明：PCA那一列用的是199次bootstrap（每个窗口实际水平0.5%），Svensson这一列用和真实数据完全相同的检验，所以两列的假警报不能逐个数字比，只能看方向是否一致。",
          "The two fake-data designs side by side: JKV principal components as loadings (left) and the Svensson model (right). "
          f"False alarms at the true rank with no break: PCA {pct(sim(P, 'null3', 3, 'scan_any_break'))} and "
          f"{pct(sim(P, 'null4', 4, 'scan_any_break'))}, Svensson {pct(sim(S, 'null3', 3, 'scan_any_break'))} and "
          f"{pct(sim(S, 'null4', 4, 'scan_any_break'))}. Both date a break after the planted one in every run, within three years "
          f"in {pct(sim(P, 'break', 3, 'found_within_36m'))} and {pct(sim(S, 'break', 3, 'found_within_36m'))} of runs, a median "
          f"{f['lag_pca']:.0f} and {f['lag']:.0f} months late. d = 4 also 'finds' the break ({pct(sim(P, 'break', 4, 'scan_any_break'))} "
          f"and {pct(f['d4_break'])}), but with equal noise in both halves this falls to {pct(sim(P, 'break_same4', 4, 'scan_any_break'))} "
          f"and {pct(f['d4_same4'])}: the three-factor residual is larger, so the noise drops at the break and the test reads that "
          "as a break; d = 4 reacts to the noise change, not the extra factor. Too few factors also break repeatedly: d = 3 on "
          f"four-factor data finds {sim(S, 'null4', 3, 'mean_breaks'):.1f} breaks on average, so the many real d = 3 breaks may "
          "partly reflect a missing factor. Note: the PCA column uses 199 draws (per-window level 0.5%), the Svensson column the "
          "real-data test, so compare directions, not individual rates.",
          "wk7/results/sim_summary.csv (PCA rows from wk6/results/sim_planted_break.json)")
    return s


# ------------------------------------------------------------------ week 7 · 8: summary
def slide_summary(prs, page):
    f = facts()
    s = new_slide(prs)
    header(s, "WEEK 7 · SUMMARY", "Where the project stands", "What is settled, what to keep in mind, and three questions for you",
           page)
    n4 = "/".join(map(str, f["n_jkv4"]))
    cols = [("SETTLED", TEAL, [
        "**Each scan window already has its own bandwidth;** no code change.",
        "**Silverman stays;** an extra check (A12) cannot tell 0.5× and 1.5× apart from it.",
        "**Svensson fake data:** a break is dated after the planted one in every run.",
        "**d = 4 reacts to noise jumps,** not to the extra factor."]),
            ("KEEP IN MIND", TERRA, [
        f"**The scan rejects more easily than the full test:** {prange(f['fa3'], f['fa4'])} with no break at the true rank.",
        f"**Break count and dates move with the bandwidth** (JKV d = 4: {n4} breaks).",
        f"**Dates run late:** median {f['lag']:.0f} months; within 3 years in {pct(f['det36'])} of runs."]),
            ("FOR YOU", NAVY, [
        "**Bandwidth:** per-window Silverman, or one T·h for full and sub-samples? (JKV's full test rejects d = 4 only at "
        "T·h ≤ 24.)",
        "**Dates:** report ranges, e.g. the span across bandwidths?",
        f"**False alarms of {prange(f['fa3'], f['fa4'])}:** accept, or a stricter level (dates even later)?"])]
    for i, (head, color, items) in enumerate(cols):
        x = 0.67 + i * 4.1
        box(s, x, 1.85, 3.8, 4.25, fill=WHITE, line=LINE, rounded=True)
        text(s, x + 0.25, 2.0, 3.3, 0.3, head, size=FS, bold=True, color=color)
        text(s, x + 0.25, 2.4, 3.35, 3.65, [[(t, {})] for t in items], size=FS, spacing_after=9)
    conclusion_bar(s, 6.3, "**Three decisions needed:** which bandwidth you meant, how to report approximate dates, "
                           "and whether the scan's false alarms are acceptable.")
    notes(s,
          "总结一下这周。确定的：扫描里每个窗口本来就有自己的带宽，不用改代码；模拟分不出Silverman、0.5倍和1.5倍，保留Silverman；"
          "Svensson假数据里每次都在真实断点之后报出断点；d=4的拒绝来自噪声突变，不是多一个因子。"
          f"需要注意的：扫描比全样本检验更容易拒绝，真实秩下没有断点时也有{prange(f['fa3'], f['fa4'])}；换带宽后断点个数和日期都会变，JKV d=4是{n4}个；"
          f"日期中位数晚{f['lag']:.0f}个月，三年内找到的只有{pct(f['det36'])}。"
          "想请老师定三件事：第一，带宽是现在这样每个窗口按Silverman算，还是全样本和子样本用同样的有效带宽——要注意JKV全样本只有在T·h不超过24个月时d=4才拒绝；"
          f"第二，断点日期能否按区间报告，比如三种带宽下的日期范围；第三，扫描在真实秩下有{prange(f['fa3'], f['fa4'])}的假警报，可以接受，还是用更严的水平——更严会让日期更晚。",
          "This week: every scan window already has its own bandwidth, so no code change; simulation cannot tell Silverman, "
          "0.5× and 1.5× apart, so Silverman stays; on Svensson fake data a break is dated after the planted one in every run; "
          "d = 4 reacts to noise jumps, not to the extra factor. Keep in mind: the scan rejects more easily than the full test "
          f"({prange(f['fa3'], f['fa4'])} with no break at the true rank); the break count and dates move with the bandwidth "
          f"(JKV d = 4: {n4}); dates run a median {f['lag']:.0f} months late, within three years in {pct(f['det36'])} of runs. "
          "Decisions: per-window Silverman, or one T·h for full and sub-samples (JKV's full test rejects d = 4 only at T·h ≤ 24); "
          f"may dates be reported as ranges, e.g. the span across bandwidths; and are {prange(f['fa3'], f['fa4'])} false alarms "
          "acceptable, or should the level be stricter, which makes dates later still.",
          "wk7/docs/WK7_WORK_PLAN_ZH_EN.md; wk7/results/")
    return s


# ------------------------------------------------------------------ main story · 4: the curve in four eras
ERA_COLORS = ["2A78D6", "EB6834", "1BAF7A", "4A3AA7"]  # validated categorical slots (dataviz reference palette)
ERAS = [("Late 1981", "1981-09-01", "1981-12-31"), ("1993", "1993-01-01", "1993-12-31"),
        ("2007", "2007-01-01", "2007-12-31"), ("2023", "2023-01-01", "2023-12-31")]


def era_curves():
    """Average yield by maturity (years) in each era, for JKV and Treasury; None where the panel does not cover it."""
    from wk4_common import load_treasury_cmt_long, TSY_LONG_COLS
    dj, yj = load_jkv()
    dt, yt = load_treasury_cmt_long()
    out = {}
    for name, d, y, tau in (("JKV", dj, yj, simmod.maturities("jkv")), ("Treasury", dt, yt,
                             np.array([int(c[1:]) for c in TSY_LONG_COLS], float))):
        df = pd.DataFrame(y, index=pd.DatetimeIndex(d))
        out[name] = (tau / 12, [df[(df.index >= a) & (df.index <= b)].mean().values if ((df.index >= a) & (df.index <= b)).any()
                                else None for _, a, b in ERAS])
    return out


def curve_chart(s, x, y, w, h, tau, curves):
    cd = XyChartData()
    used = []
    for (lab, _, _), c, v in zip(ERAS, ERA_COLORS, curves):
        if v is None:
            continue
        ser = cd.add_series(lab)
        for t, val in zip(tau, v):
            ser.add_data_point(float(t), float(val))
        used.append(c)
    gf = s.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER_LINES, Inches(x), Inches(y), Inches(w), Inches(h), cd)
    ch = gf.chart
    ch.has_legend = False
    for ax in (ch.value_axis, ch.category_axis):
        ax.tick_labels.font.size = Pt(FS)
        ax.tick_labels.font.color.rgb = rgb(GREY)
        ax.format.line.color.rgb = rgb(LINE)
    ch.value_axis.has_major_gridlines = True
    ch.value_axis.major_gridlines.format.line.color.rgb = rgb("E3E7ED")
    ch.category_axis.has_major_gridlines = False
    ch.value_axis.minimum_scale, ch.value_axis.maximum_scale, ch.value_axis.major_unit = 2, 16, 2
    ch.category_axis.minimum_scale, ch.category_axis.maximum_scale, ch.category_axis.major_unit = 0, 13, 2
    for ser, c in zip(ch.series, used):
        ser.format.line.color.rgb = rgb(c)
        ser.format.line.width = Pt(2.25)
        ser.marker.style = 8  # circle
        ser.marker.size = 6
        ser.marker.format.fill.solid()
        ser.marker.format.fill.fore_color.rgb = rgb(c)
        ser.marker.format.line.color.rgb = rgb(c)
        ser.smooth = False
        last = ser.points[len(list(ser.values)) - 1]
        dl = last.data_label
        dl.has_text_frame = True
        dl.text_frame.text = ser.name
        dl.position = 3  # XL_LABEL_POSITION.RIGHT
        for p in dl.text_frame.paragraphs:
            for r in p.runs:
                r.font.size, r.font.bold = Pt(FS), True
                r.font.color.rgb = rgb(INK)
    return gf


def slide_data_curves(prs, page):
    cur = era_curves()
    s = new_slide(prs)
    header(s, "DATA", "What the two accepted panels look like",
           "Average yield (%) by maturity in four periods; same scale in both panels. Late 1981 = Sep–Dec, when both "
           "panels exist", page)
    for i, (name, sub) in enumerate((("JKV", "zero-coupon · 17 maturities · 1970–2009"),
                                     ("Treasury", "par · 8 maturities · 1981–2026"))):
        x = 0.67 + i * 6.1
        box(s, x, 1.85, 5.9, 4.25, fill=WHITE, line=LINE, rounded=True)
        text(s, x + 0.22, 1.95, 5.5, 0.3, [[(name + "  ", {"bold": True, "color": NAVY}), (sub, {"color": GREY})]], size=FS,
             anchor="m")
        tau, curves = cur[name]
        curve_chart(s, x + 0.05, 2.25, 5.8, 3.45, tau, curves)
        text(s, x + 0.22, 5.68, 5.5, 0.32, "maturity (years) →", size=FS, color=GREY, anchor="m")
    conclusion_bar(s, 6.3, "**The curve looks very different from era to era:** high and flat in 1981, steep in 1993, flat "
                           "in 2007, inverted in 2023. Can one fixed set of loadings describe all of it?")
    lv = {lab: (cur["Treasury"][1][k][0], cur["Treasury"][1][k][-1]) for k, (lab, _, _) in enumerate(ERAS)}
    notes(s,
          "这一页看两套数据的收益率曲线在不同年代长什么样。横轴是期限（年），纵轴是平均收益率，左右两张图用同一个刻度。选了四个时期：1981年末（9到12月，两套数据都有）、1993、2007和2023年（JKV只到2009年，所以左图没有2023）。"
          f"以财政部为例，3个月和10年的平均收益率分别是：1981年末{lv['Late 1981'][0]:.1f}%和{lv['Late 1981'][1]:.1f}%，1993年{lv['1993'][0]:.1f}%和{lv['1993'][1]:.1f}%，2007年{lv['2007'][0]:.1f}%和{lv['2007'][1]:.1f}%，2023年{lv['2023'][0]:.1f}%和{lv['2023'][1]:.1f}%。"
          "沃尔克时期整条曲线在14%左右，1993年陡峭向上，2007年几乎是平的，2023年短端高于长端、曲线倒挂。在两套数据重叠的年份，形状基本一样。"
          "这就是固定载荷要描述的对象：曲线的水平和形状在不同时期差别很大。原来的年度热力图放在附录A14。",
          "What the curve looks like in different eras. Maturity (years) on the x-axis, average yield on the y-axis, one scale "
          "for both panels. Four periods: late 1981 (September to December, when both panels exist), 1993, 2007 and 2023 (JKV "
          "ends in 2009, so the left panel has no 2023). Treasury 3-month and 10-year averages: "
          f"late 1981 {lv['Late 1981'][0]:.1f}% and {lv['Late 1981'][1]:.1f}%, 1993 {lv['1993'][0]:.1f}% and "
          f"{lv['1993'][1]:.1f}%, 2007 {lv['2007'][0]:.1f}% and {lv['2007'][1]:.1f}%, 2023 {lv['2023'][0]:.1f}% and "
          f"{lv['2023'][1]:.1f}%. The Volcker-era curve sits near 14%, 1993 is steep, 2007 is flat, 2023 is inverted; where "
          "the panels overlap the shapes agree. That is what a fixed-loading model has to describe: the curve's level and shape "
          "change a lot across periods. The annual heat map is in appendix A14.",
          "references/JKV2014-data; data/derived/treasury_cmt_h15_monthly_1962_2026.csv; wk7/scripts/build_wk7_deck.py "
          "(slide_data_curves)")
    return s


# ------------------------------------------------------------------ progress divider (weeks 6 and 7)
def progress_divider(prs, weeks):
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
          "produced stay here, one week after another.", "wk6/docs/WK6_WORK_PLAN_ZH_EN.md; wk7/docs/WK7_WORK_PLAN_ZH_EN.md")
    return s


# ------------------------------------------------------------------ edits to existing slides
def slide_text(sl):
    return " ".join(sh.text_frame.text for sh in sl.shapes if sh.has_text_frame)


def replace_in_runs(slides, old, new):
    n = 0
    for sl in slides:
        for sh in sl.shapes:
            if sh.has_text_frame:
                for p in sh.text_frame.paragraphs:
                    for r in p.runs:
                        if old in r.text:
                            r.text = r.text.replace(old, new)
                            n += 1
    return n


def add_notes(slide, zh, en):
    tf = slide.notes_slide.notes_text_frame
    t = tf.text
    i, j = t.find("【English speaker notes】"), t.find("【Sources / 来源】")
    assert i > 0 and j > i
    tf.text = t[:i].rstrip() + zh + "\n" + t[i:j].rstrip() + " " + en + "\n" + t[j:]


def find(slides, key):
    hits = [s for s in slides if key in slide_text(s)]
    assert len(hits) == 1, f"'{key}' matched {len(hits)} slides"
    return hits[0]


def replace_notes(slide, pairs):
    tf = slide.notes_slide.notes_text_frame
    t = tf.text
    for a, b in pairs:
        assert a in t, a[:50]
        t = t.replace(a, b)
    tf.text = t


GRID1 = "The restart window, not the first window, sets the break count"
GRID2 = "Only a handful of breaks appear under every restart window"
# week-6 progress slides that are not carried forward: the 6 October overview and summary (answered or superseded by
# week 7's questions) and the PCA planted-break slides (rebuilt with the Svensson model in week 7, same conclusions)
DROP = ["What changed since the 6 October meeting", "Can the scan find a break we plant ourselves?",
        "The scan finds the planted break every time", "How to read the real break dates", "WEEK 6 · SUMMARY"]


def set_runs(slide, starts, new_runs):
    """Replace the runs of the paragraph whose text starts with `starts` by (text, bold) pairs, keeping run styles."""
    for sh in slide.shapes:
        if not sh.has_text_frame:
            continue
        for p in sh.text_frame.paragraphs:
            runs = list(p.runs)
            if runs and "".join(r.text for r in runs).startswith(starts):
                bold_xml = next((r for r in runs if r.font.bold), runs[0])._r
                plain_xml = next((r for r in runs if not r.font.bold), runs[-1])._r
                for r in runs:
                    r._r.getparent().remove(r._r)
                for t, b in new_runs:
                    el = deepcopy(bold_xml if b else plain_xml)
                    el.find("{http://schemas.openxmlformats.org/drawingml/2006/main}t").text = t
                    p._p.append(el)
                return
    raise KeyError(starts)


def edit_existing(old, grid_pages):
    """Fold the week-6 robustness grid into the main story and point every reference at it. grid_pages: e.g. '17–18'."""
    main = old[:23]
    g1, g2 = find(old, GRID1), find(old, GRID2)
    # title page: the meeting date
    n = replace_in_runs([old[0]], "13 October 2026", MEETING)
    assert n == 1, n
    # main story: breaks survive every *window* setting, not every bandwidth rule
    n = sum(replace_in_runs(main, a, b) for a, b in (
        ("survive every search setting", "survive every window setting"),
        ("survive every setting", "survive every window setting")))
    print(f"  main story: {n} 'every setting' claims narrowed to window settings")
    # references to the week-6 section now point at the grid slides inside the main story
    for a, b in (("The week-6 section compares 12, 24, 36 and 60.", f"Slides {grid_pages} compare 12, 24, 36 and 60."),
                 ("what the week-6 grid tried", "what the robustness grid tried"),
                 ("GRID (SLIDES 26–27)", f"GRID (SLIDES {grid_pages})"),
                 ("(week-6 section)", f"(slides {grid_pages})")):
        assert replace_in_runs(main, a, b) == 1, a
    replace_notes(find(main, "Where the fixed-loading structure breaks"), [
        ("（第六周补充：这一页是续段60个月的结果；它们在其他窗口设置下是否还在，见后面第六周进展部分。）",
         f"（这一页是续段60个月的结果；它们在其他窗口设置下是否还在，见第{grid_pages}页。）"),
        ("(Week 6: this is the 60-month-restart scan; whether its breaks survive other settings is in the week-6 section.)",
         f"(This is the 60-month-restart scan; whether its breaks survive other settings is on slides {grid_pages}.)")])
    replace_notes(find(main, "Two windows are our choice; the rest is fixed by rule"), [
        ("第六周的网格试了", f"稳健性网格（第{grid_pages}页）试了"), ("the week-6 grid tried", f"the robustness grid (slides {grid_pages}) tried")])
    for sl in main:  # the week-6 additions are now simply part of the main notes
        tf = sl.notes_slide.notes_text_frame
        tf.text = tf.text.replace("（第六周补充：", "（").replace("(Week 6: ", "(")
    # the two grid slides join the main story
    for sl, k in ((g1, "1 OF 2"), (g2, "2 OF 2")):
        assert replace_in_runs([sl], f"WEEK 6 · BREAK-SCAN ROBUSTNESS ({k})", f"BREAK SCAN · ROBUSTNESS ({k})") == 1
    assert replace_in_runs([g1], "THE QUESTION FROM 6 OCTOBER", "THE QUESTION") == 1
    set_runs(g1, "First window: yes.", [("First window: yes. ", True),
             ("Every first window (24–100 months) gives the same d\u00a0=\u00a04 breaks; d\u00a0=\u00a03 and 5 move a little.", False)])
    # conclusions, item 3 on the slide face: week 7 shows the bandwidth moves the breaks, and noise shifts can mimic them
    set_runs(find(main, "What this study concludes"), "The loadings change at a few dates.",
             [("The loadings change at a few dates.  ", True),
              ("Four-factor breaks near 1981 (JKV) and 1993 (Treasury) survive every window setting, but their number and "
               "dates move with the bandwidth, and a volatility shift can give the same signal", False),
              ("; read dates as approximate.", False)])
    replace_notes(g1, [("这一页回答上次会上的问题：", "这一页回答10月6日会上的问题："),
                       ("This answers the question from the meeting:", "This answers the question from the 6 October meeting:")])
    replace_notes(g2, [("所以上周“每个d=4断点都在利率转折处”的说法要收回，后面几页的事件对照只能当候选。",
                        "所以并不是每个d=4断点都在利率转折处，后面几页的事件对照只能当候选。"),
                       ("so last week's claim that every d = 4 break sits at a policy turn is withdrawn; the event matches "
                        "that follow are candidates only.",
                        "so not every d = 4 break sits at a policy turn; the event matches that follow are candidates only.")])
    for key, zh, en in (
        ("Where the fixed-loading structure breaks",
         "（第七周补充：这里是Silverman带宽的结果。换成0.5倍或1.5倍Silverman，断点个数和日期都会变，见第七周进展部分，所以日期按近似读。）",
         "(Week 7: these use the Silverman bandwidth; under 0.5× or 1.5× Silverman the number and dates of breaks change, see "
         "the week-7 section, so read them as approximate.)"),
        ("What this study concludes",
         "（第七周补充：在所有窗口设置下都出现的d=4断点，换成0.5倍或1.5倍Silverman后断点个数和日期都会变；模拟里三种带宽表现差不多，所以不稳定来自数据本身，日期只能近似地读。另外模拟显示，噪声方差的变化也会让d=4拒绝，所以这些断点可能部分反映波动率的变化。）",
         "(Week 7: under 0.5× or 1.5× Silverman the number and dates of the d = 4 breaks change; the rules perform alike in "
         "simulation, so the instability is in the data and dates are approximate. The simulation also shows a change in noise "
         "variance alone makes d = 4 reject, so these breaks may partly reflect volatility shifts.)"),
        ("Two windows are our choice; the rest is fixed by rule",
         "（第七周补充：带宽这一行“按规则”指每个窗口按自己的长度用Silverman规则重新算h，这周核对过代码和结果；第七周还比较了0.5倍和1.5倍Silverman，见第七周进展部分。）",
         "(Week 7: 'by rule' means h is recomputed from each window's own length with Silverman's rule, checked this week in "
         "code and results; week 7 compares 0.5× and 1.5× Silverman.)")):
        add_notes(find(main, key), zh, en)
    add_notes(g2, "（第七周补充：这里只换了窗口；换成0.5倍或1.5倍Silverman后，断点个数和日期也会变，见第七周进展部分。）",
              "(Week 7: only the windows change here; under 0.5× or 1.5× Silverman the number and dates of breaks also "
              "change, see the week-7 section.)")


# ------------------------------------------------------------------ assembly
WEEK7 = ["updates", "audit", "puzzle", "nss1", "nss2", "summary"]
EXTRA = ["bwsim", "bwreal"]  # appendix A12-A13: the extra bandwidth check


def renumber(prs, labels):
    """Write each slide's page label into its page-number box (bottom right; week-3 slides sit at 6.97)."""
    for sl, lab in zip(prs.slides, labels):
        if lab is None:
            continue
        pb = next((sh for sh in sl.shapes if sh.has_text_frame and abs(sh.left / 914400 - 12.08) < 0.05
                   and abs(sh.top / 914400 - 7.0) < 0.08), None)
        if pb is None:
            continue
        p = pb.text_frame.paragraphs[0]
        if not p.runs:
            p.add_run()
        p.runs[0].text = lab
        for r in p.runs[1:]:
            r._r.getparent().remove(r._r)


def main(src, out):
    prs = Presentation(src)
    old = list(prs.slides)
    assert len(old) == 43, f"expected the 43-slide week-6 deck, got {len(old)}"
    assert "WEEKLY PROGRESS" in slide_text(old[23]) and "Supporting material" in slide_text(old[31])
    ids = prs.slides._sldIdLst
    old_ids = list(ids)
    el = dict(zip(map(id, old), old_ids))
    grid = [find(old, GRID1), find(old, GRID2)]
    # main story: week 5's 1-16 (to the break-scan results), the week-6 grid, then week 5's 17-23 (history ... conclusions)
    heat = find(old, "What the two accepted panels look like")  # week-3 heat map, restored at the advisor's request
    main_slides = old[:16] + grid + old[16:23]
    n_main = len(main_slides)
    grid_pages = f"{main_slides.index(grid[0]) + 1}–{main_slides.index(grid[1]) + 1}"
    edit_existing(old, grid_pages)
    first = n_main + 2  # after the main story and the progress divider
    pages = {k: f"{first + i:02d}" for i, k in enumerate(WEEK7)}
    n_app = len(old) - 32  # week-6 appendix slides A1..A11 (old[32:]); the extra check follows them
    pages.update({k: f"A{n_app + 1 + i}" for i, k in enumerate(EXTRA)})
    pg = lambda k: pages[k].lstrip("0")
    builders = {"updates": lambda: slide_updates(prs, pages["updates"], pg), "audit": lambda: slide_audit(prs, pages["audit"]),
                "puzzle": lambda: slide_puzzle(prs, pages["puzzle"]), "bwsim": lambda: slide_bwsim(prs, pages["bwsim"]),
                "bwreal": lambda: slide_bwreal(prs, pages["bwreal"]), "nss1": lambda: slide_nss_design(prs, pages["nss1"]),
                "nss2": lambda: slide_nss_results(prs, pages["nss2"]), "summary": lambda: slide_summary(prs, pages["summary"])}
    new = {}
    for k in WEEK7 + EXTRA:
        builders[k]()
        new[k] = list(ids)[-1]
    heat_label = f"A{n_app + 1 + len(EXTRA)}"
    slide_data_curves(prs, "04")
    curves_el = list(ids)[-1]
    assert replace_in_runs([heat], "DATA", "APPENDIX · DATA") == 1
    assert replace_in_runs([heat], "The curve looks very different from era to era.", "The same data as slide 4, year by year.") == 1
    add_notes(heat, "（第七周：正文第4页改成了四个时期的曲线图，这张年度热力图移到附录。）",
              "(Week 7: main slide 4 now shows the curve in four periods; this annual heat map moved to the appendix.)")
    f = facts()
    progress_divider(prs, [
        ("Week 7", "13 → 20 October",
         "Each window already had its own bandwidth, so Silverman stays; the gap with the full test is mainly the bandwidth. "
         f"Svensson fake data, same test as the real data: break dated in every run, {f['lag']:.0f} months late; "
         f"{prange(f['fa3'], f['fa4'])} false alarms.",
         f"{pg('updates')}–{pg('summary')}")])
    divider = list(ids)[-1]
    appendix = old[31:]
    assert len(appendix) - 1 == n_app
    text(appendix[0], 0.75, 5.7, 11.8, 0.75, [f"{pages[EXTRA[0]]}–{pages[EXTRA[-1]]} · Extra bandwidth check (week 7): 0.5× and "
         "1.5× Silverman, in simulation and on the real data.", f"{heat_label} · The data as an annual heat map (week 3)."],
         size=FS, color=DARK_TEXT, anchor="t", spacing_after=2)
    order = ([curves_el if s is heat else el[id(s)] for s in main_slides] + [divider] + [new[k] for k in WEEK7]
             + [el[id(s)] for s in appendix] + [new[k] for k in EXTRA] + [el[id(heat)]])
    dropped = [s for s in old if s not in main_slides and s not in appendix]
    assert len(dropped) == 1 + len(DROP) and all(any(find(dropped, k) is d for k in DROP) for d in dropped[1:]), \
        "dropped slides must be the old divider and exactly the DROP list"
    keep = {id(e) for e in order}
    for e in list(ids):
        ids.remove(e)
        if id(e) not in keep:
            prs.part.drop_rel(e.rId)
    for e in order:
        ids.append(e)
    labels = ([None] + [f"{i:02d}" for i in range(2, n_main + 1)] + [None] + [pages[k] for k in WEEK7] + [None]
              + [f"A{i}" for i in range(1, len(appendix))] + [pages[k] for k in EXTRA] + [heat_label])
    assert len(labels) == len(prs.slides)
    renumber(prs, labels)
    raised = normalize(prs, FS)
    prs.save(out)
    rep = overflow_report(prs)
    print(f"saved {out}: {len(prs.slides)} slides (main 1–{n_main} incl. the robustness grid on {grid_pages}; week 7 "
          f"{pg('updates')}–{pg('summary')}; appendix A1–{heat_label}); dropped {len(dropped)} week-6 slides; "
          f"raised {raised} font settings to {FS} pt; {len(rep)} boxes may still overflow")
    for r in rep:
        print("  slide %d  id %d  at (%.2f, %.2f)  box %.2fx%.2f  needs %.2f  | %s" % r)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
