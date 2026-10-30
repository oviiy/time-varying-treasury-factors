"""Week-9 deck, compact: one topic per slide (16 main slides, appendix A1–A7).
I project (motivation and Su-Wang link, data comparison, model and test, real-data decisions); II this week's re-check (plan,
simulation design, size and power, bandwidth and autocorrelation); III dating beyond Su-Wang (methods tried, why the scan
fails, new statistics and weak signals, trade-offs); IV where we stand and next steps.

One type scale: kicker 12, title 26 (Georgia), subtitle 14, section labels 15, body text and tables 14, takeaway 16; navy, teal, grey.
Figures from scripts/make_wk9_figures.py (drawn at slide size, 11 pt); numbers read from the cached cells.
Usage: python3 code/build_wk9_deck.py   ->  treasury_break_benchmark.pptx
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pptx import Presentation  # noqa: E402
from pptx.util import Inches  # noqa: E402

import benchmark as bm  # noqa: E402
from deck_fonts import normalize, overflow_report  # noqa: E402
from deck_style import GREY, INK, LINE, MIST, NAVY, TEAL, WHITE, box, new_slide, notes, text  # noqa: E402
import final_tables as FT  # noqa: E402
import methods as M  # noqa: E402

OUT = bm.W9 / "treasury_break_benchmark.pptx"
FIG = bm.W9 / "figures"
KICK, TITLE, SUB, BODY, TAB, TAKE = 12, 26, 14, 15, 14, 16
X0, W, TOP = 0.55, 12.23, 1.75
page = [0]
LV = (0.01, 0.05, 0.10)
TAUS = (160, 240, 320)


# ------------------------------------------------------------------------------------------------ helpers
def new(kicker, title, sub):
    s = new_slide(PRS)
    page[0] += 1
    text(s, X0, 0.22, 10.5, 0.28, kicker, size=KICK, bold=True, color=TEAL, anchor="m")
    box(s, X0, 0.55, W, 0.022, fill=NAVY)
    text(s, X0, 0.64, W, 0.55, title, size=TITLE, bold=True, color=NAVY, font="Georgia", anchor="m")
    text(s, X0, 1.2, W, 0.4, sub, size=SUB, color=GREY)
    text(s, 12.2, 7.1, 0.58, 0.25, f"{page[0]:02d}", size=KICK, color=GREY, align="r", anchor="m")
    return s


def takeaway(s, msg):
    box(s, X0, 6.55, W, 0.5, fill=NAVY)
    text(s, X0 + 0.25, 6.55, W - 0.5, 0.5, msg, size=TAKE, color=WHITE, anchor="m")


def head(s, x, y, w, label):
    """Section label inside a slide: teal caps over a hairline."""
    text(s, x, y, w, 0.3, label, size=BODY, bold=True, color=TEAL, anchor="m")
    box(s, x, y + 0.33, w, 0.012, fill=TEAL)


def para(s, x, y, w, h, paras, size=TAB, color=INK):
    text(s, x, y, w, h, paras, size=size, color=color, spacing_after=5)


def table(s, x, y, widths, rows, rowh=0.36, size=TAB, emph=None, align="c"):
    for i, row in enumerate(rows):
        cx = x
        for j, (w, val) in enumerate(zip(widths, row)):
            yy = y + i * rowh
            if i == 0:
                box(s, cx, yy, w, rowh, fill=NAVY)
                text(s, cx + 0.08, yy, w - 0.16, rowh, val, size=size, bold=True, color=WHITE, anchor="m", align="l" if j == 0 else align)
            else:
                box(s, cx, yy, w, rowh, fill=MIST if i % 2 == 0 else WHITE, line=LINE, line_w=0.5)
                strong = j == 0 or (emph is not None and emph(i, j, val))
                text(s, cx + 0.08, yy, w - 0.16, rowh, val, size=size, bold=strong, color=NAVY if strong and j else INK, anchor="m",
                     align="l" if j == 0 else align)
            cx += w
    return y + len(rows) * rowh


def pic(s, name, x, y, w):
    return s.shapes.add_picture(str(FIG / f"fig_{name}.png"), Inches(x), Inches(y), width=Inches(w))


def formula(s, key, tex, x, y, height):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    path = FIG / f"formula_{key}.png"
    plt.rcParams["mathtext.fontset"] = "cm"
    fig = plt.figure(figsize=(0.01, 0.01))
    fig.text(0, 0, tex, fontsize=24, color="#" + NAVY)
    fig.savefig(path, dpi=300, facecolor="#F6F3EC", bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    return s.shapes.add_picture(str(path), Inches(x), Inches(y), height=Inches(height))


_M = []


def model():
    if not _M:
        _M.append(bm.load_model("jkv")[0])
    return _M[0]


def pct(x):
    return f"{100 * x:.1f}"


# ------------------------------------------------------------------------------------------------ I. the project
def s_title():
    s = new_slide(PRS, bg=NAVY)
    page[0] += 1
    text(s, 0.9, 1.5, 11.5, 0.4, "RESEARCH UPDATE", size=16, bold=True, color="8ED1C7")
    text(s, 0.9, 2.1, 11.5, 1.8, "Are time-invariant factor loadings adequate for Treasury yield curves?", size=38, bold=True,
         color=WHITE, font="Georgia")
    text(s, 0.9, 4.2, 11.5, 1.2, ["Re-checking the Su–Wang test on simulated yield curves (size and power) before reading the real-data rejections, "
                                  "and what it takes to date a change."], size=20, color="D9E1F0")
    text(s, 0.9, 6.3, 11.5, 0.4, "29 October 2026", size=16, color="8ED1C7")


def s_project():
    s = new("I · THE PROJECT", "Why loading stability matters, and where Su–Wang comes in",
            "Average yield by maturity in four years: one fixed set of loadings has to describe all of them")
    pic(s, "curves", X0, TOP + 0.2, 6.4)
    x = X0 + 6.65
    head(s, x, TOP, 5.58, "THE QUESTION")
    para(s, x, TOP + 0.42, 5.58, 0.9, size=TAB, paras=["Nelson–Siegel, Svensson and PCA models give every maturity fixed sensitivities (loadings) to level, "
                                       "slope and curvature. Is one fixed set enough from 1970 to 2026?"])
    head(s, x, TOP + 1.3, 5.58, "SU AND WANG (2017, J. ECONOMETRICS 198)")
    para(s, x, TOP + 1.72, 5.58, 1.0, size=TAB, paras=["Compare a global PCA fit (fixed loadings) with a kernel-local one (drifting loadings); "
                                       "a bootstrap turns the gap into a p-value. Their simulations report size and power."])
    head(s, x, TOP + 2.7, 5.58, "THIS PROJECT")
    para(s, x, TOP + 3.12, 5.58, 1.6, size=TAB, paras=["Applied: the test on two Treasury panels at d = 3, 4, 5.",
                                       "Now: check it is reliable on yield curves (small N, persistent errors).",
                                       "Secondary: if loadings change, say when (beyond Su–Wang)."])
    takeaway(s, "The test is Su–Wang's; our part is the application, the reliability check and, secondarily, the dating.")
    notes(s, "动机和项目：1981年高而平、1993年陡、2007年平、2023年倒挂。常见因子模型都假设载荷固定。Su–Wang提供检验并用仿真报告size和power；我们把它用到两套国债数据上，这周检查它在收益率曲线上是否可靠；定日期是次要的扩展。",
          "Motivation, Su–Wang, our project.", "wk8 deck slides 2–5")


def s_data():
    s = new("I · DATA", "Two panels: what each contains and how they differ",
            "Statistics on the standardised panels; residuals after removing 3, 4 and 5 principal components")
    rows = [["", "JKV · CRSP Fama–Bliss", "U.S. Treasury par curve (CMT)", "Why it matters"],
            ["Yield type", "zero-coupon, from bond prices", "par yields on coupon bonds", "never pooled"],
            ["Sample", "1970-01 – 2009-12, T = 480", "1981-09 – 2026-08, T = 540", "eras differ"],
            ["Tenors", "17: 3 months to 10 years", "8: 3M 6M 1Y 2Y 3Y 5Y 7Y 10Y", "N = 8: less power"],
            ["Dropped tenors", "none (no gaps)", "1M, 2M, 4M, 20Y, 30Y (gaps)", "gap-free only"],
            ["Mean yield (s.d.)", "6.55% (2.87)", "4.54% (3.24)", ""],
            ["Variance share, PC 1 / 2 / 3", "97.6 / 2.1 / 0.17%", "97.8 / 2.1 / 0.12%", "3 factors: > 99.8%"],
            ["Noise s.d. after 3 NS factors", "5–14 bp", "4–8 bp", "fake-data noise"],
            ["Lag-1 autocorr., 3 / 4 / 5 PCs", "0.63 / 0.49 / 0.39", "0.73 / 0.55 / 0.47", "errors persist"],
            ["Bandwidth T·h (rule of thumb)", "71 months each side", "85 months each side", ""],
            ["Role here", "benchmark for all simulations", "second calibration (stress test)", ""]]
    table(s, X0, TOP, [3.45, 3.35, 3.35, 2.08], rows, rowh=0.42, align="l")
    takeaway(s, "Both panels are dominated by three factors, and in both the leftover errors are strongly autocorrelated.")
    notes(s, "两套数据的比较：JKV零息、1970–2009、17个期限；CMT平价、1981–2026、只保留无缺口的8个期限。两套数据前三个主成分都解释超过99.8%的方差；但去掉3个主成分后残差一阶自相关都很高（0.63、0.73），去掉4、5个后仍在0.4–0.55——这一点决定了这周最重要的发现。",
          "Data comparison incl. residual autocorrelation.", "computed from data/derived; wk8 deck slide 3")


def s_model():
    s = new("I · MODEL AND TEST", "Hypotheses, global vs local fit, and the bootstrap decision",
            "Loadings: how strongly each maturity responds to the common factors, month by month")
    head(s, X0, TOP, 5.9, "HYPOTHESES")
    formula(s, "m", r"$y_{it}=w_{it}^{\prime}\beta_t+\varepsilon_{it}$", X0, TOP + 0.5, 0.46)
    formula(s, "h0", r"$H_0:\ w_{it}=w_i$", X0 + 3.1, TOP + 0.5, 0.4)
    formula(s, "h1", r"$H_1:\ w_{it}=w_i(t/T)$", X0 + 3.1, TOP + 0.98, 0.4)
    para(s, X0, TOP + 1.55, 5.9, 0.6, "Proposition 1: a rejection at d rules out every fixed model with ≤ d factors.")
    table(s, X0, TOP + 2.2, [0.9, 5.0], [["d", "a rejection rules out"], ["3", "fixed Nelson–Siegel"],
                                         ["4", "fixed Svensson, any fixed 4-factor model"], ["5", "any fixed 5-factor model"]], rowh=0.38, align="l")
    x = X0 + 6.3
    head(s, x, TOP, 5.93, "GLOBAL VS KERNEL-LOCAL PCA")
    pic(s, "kernel", x, TOP + 0.45, 5.93)
    para(s, x, TOP + 2.75, 5.93, 2.0, ["**Global PCA:** one loading vector per maturity from all months (H0).",
                                       "**Local PCA:** at every month, nearby months weighted by an Epanechnikov kernel (H1).",
                                       "**J:** the standardised gap between the two fits. **Bootstrap:** simulate panels under H0 "
                                       "(errors correlated across maturities, independent over months) → p-value."])
    takeaway(s, "Reject fixed loadings when the local fit beats the global one by more than the bootstrap allows.")
    notes(s, "模型和检验：H0载荷固定，H1载荷随时间平滑变化。Proposition 1说明为什么要测d=3、4、5。全局PCA只估一组载荷，局部PCA每个月用核权重重估，带宽JKV约71个月。J是两者差距的标准化；bootstrap在H0下生成期限间相关、时间上独立的误差，得到p值。",
          "H0/H1, Prop 1, global vs local, bootstrap.", "wk8 deck slides 6–8; Su–Wang (2017)")


def s_realdata():
    s = new("I · REAL DATA", "The bootstrap decision on the two panels",
            "Left: 1,999 bootstrap draws of J under H0 (dashed: 99% critical value; red: observed J). Right: 9,999-draw tests at 1%")
    pic(s, "bootdecision", X0, TOP, 7.0)
    hd = pd.read_csv(bm.W9 / "data" / "headline_tests.csv")
    rows = [["", "d", "J", "99% crit.", "p", ""]]
    for name, lab in (("JKV 1970-2009", "JKV"), ("Treasury CMT (H.15) 1981-09-2026-08", "Treasury")):
        for d in (3, 4, 5):
            r = hd[(hd.panel == name) & (hd.d == d)].iloc[0]
            rows.append([lab if d == 3 else "", str(d), f"{r.J:.1f}", f"{r.critical_99:.1f}",
                         "≤ .0001" if r.p <= 0.0001 else f"{r.p:.4f}".lstrip("0"), "reject" if r.reject_1pct else "no"])
    table(s, X0 + 7.2, TOP, [1.05, 0.45, 0.85, 1.05, 0.9, 0.73], rows, rowh=0.42, emph=lambda i, j, v: j == 5 and v == "reject")
    para(s, X0 + 7.2, TOP + 3.1, 5.03, 1.5, ["Treasury rejects fixed loadings at d = 3, 4 and 5; JKV only at d = 3 "
                                             "(the 1970s lower its power at d = 4).", "**The question now:** can these rejections be trusted?"])
    takeaway(s, "Before reading these rejections as changing loadings, check the test on data where we know the truth.")
    notes(s, "真实数据（第5–8周）：财政部d=3、4、5都拒绝；JKV只在d=3拒绝（d=4的p=0.34，1970年代拉低了power）。这周的问题就是：这些拒绝可信吗？",
          "Real-data decisions.", "data/headline_tests.csv; data/j_distribution_draws.npz")


# ------------------------------------------------------------------------------------------------ II. this week
def s_plan():
    s = new("II · RE-CHECK", "Starting fresh: what the advisor asked and what was done",
            "Meeting of 28 October; the test itself is unchanged, only the yardstick is new")
    rows = [["Asked in the meeting", "Done", "Slide"],
            ["Get the simulation right; the code may be wrong", "new harness; independent audit found 9 issues, all fixed", "below"],
            ["Size and power in separate tables, separate DGPs", "no break (size); 3 → 4 factors at τ (power)", "8–9"],
            ["Break at 1/3, 1/2, 2/3, not only the middle", "τ = 160, 240, 320 of T = 480", "8"],
            ["How the bandwidth moves size and power", "h = c × rule of thumb, c = 0.5 … 2", "10"],
            ["Fake data like real yield curves; JKV, d = 3", "JKV-calibrated; plus autocorrelated residuals", "7, 10"],
            ["Can the scan date the switch? AI may explore", "scan evaluated; five alternatives tried", "11–14"],
            ["Real data later", "no new real-data breaks read", "15"]]
    table(s, X0, TOP, [5.0, 6.13, 1.1], rows, rowh=0.42, align="l")
    head(s, X0, TOP + 3.6, W, "CODE AUDIT: THE THREE FIXES THAT MATTERED")
    para(s, X0, TOP + 4.02, W, 0.72, ["(1) Earlier scan simulations reused the same bootstrap draws in every panel. (2) Early-stopped p-values were read at "
                                     "other levels. (3) The earlier break also changed noise and factor dynamics. The new code reproduces earlier results bit for bit."])
    takeaway(s, "Plan: size and power first (Su–Wang's yardstick), then realistic noise, then dating as an extension.")
    notes(s, "会议要求和完成情况一一对应。代码审查找到9个问题，最重要的三个：wk8扫描仿真每个面板共用同一组bootstrap随机数；早停的p值被在别的水平读取；wk8的断点DGP同时改了噪声和因子动态。新代码逐位复现wk8。",
          "Meeting asks → done; code audit.", "wk9 transcript; docs/PHASE0_AUDIT.md")


def s_design():
    s = new("II · SIMULATION", "Fake yield curves that look like JKV, with a known truth",
            "Every parameter is estimated from the real JKV panel; only the 4th factor and its timing are set by us")
    rows = [["", "Real JKV", "Fake: no break (size)", "Fake: break (power)"],
            ["Factors", "3 NS factors fit > 99.8%", "3 NS factors, whole sample", "same 3 factors, whole sample"],
            ["Factor dynamics", "AR(1): ρ = .99, .95, .89", "same AR(1) as estimated", "same"],
            ["4th factor", "Svensson; 95% in span of first 3", "absent", "from τ = T/3, T/2, 2T/3; strength 1, 0.5"],
            ["Noise", "5–14 bp; lag-1 autocorr. 0.63", "same s.d.; i.i.d. (AR(1): slide 10)", "same; unchanged at τ"],
            ["Panel size", "T = 480, N = 17", "T = 480, N = 17, test at d = 3", "same"]]
    table(s, X0, TOP, [2.1, 3.25, 3.45, 3.43], rows, rowh=0.5, align="l")
    head(s, X0, TOP + 3.25, 5.9, "WHAT WE MEASURE")
    para(s, X0, TOP + 3.67, 5.9, 1.05, ["**Size:** share of no-break panels on which the test rejects (target: the level).",
                                       "**Power:** share of break panels on which it rejects (target: high)."])
    head(s, X0 + 6.33, TOP + 3.25, 5.9, "HOW")
    para(s, X0 + 6.33, TOP + 3.67, 5.9, 1.05, ["B = 200 draws per test, as Su–Wang; 200–500 panels per cell.",
                                              "Seeds: tune (to build), final (used once), so no reported number was tuned on."])
    takeaway(s, "Size and power exactly as Su–Wang define them; the break changes only the number of factors.")
    notes(s, "假数据的每个参数都从真实JKV估出：三个NS因子的AR(1)持续性、噪声标准差。我们只设定第四因子出现的时间（T/3、T/2、2T/3）和强度（1或0.5）。第四因子95%落在前三个因子空间里，是弱因子。size和power定义和Su–Wang相同；tune种子用于搭建，final种子只用一次。",
          "Real vs fake, measures, seeds.", "scripts/benchmark.py; results/model_jkv.npz")


def s_sizepower():
    s = new("II · RESULT 1", "Size and power, in Su–Wang's Table 3 and 4 format",
            "Full-sample test; rejection rate in %; JKV calibration, d = 3, B = 200")
    full = bm.FullSample(3)
    head(s, X0, TOP, 5.85, "SIZE: NO BREAK (MC s.e.)")
    rows = [["", "1%", "5%", "10%"]]
    for blk in ("tune", "final"):
        o = FT.get(full, FT.D(model(), "null3"), bm.seeds(blk, 500))
        rows.append([f"This study, {blk} (500)", *[f"{pct(bm.size(o, FT.D(model(), 'null3'), a)['rate'])} ({pct(bm.size(o, FT.D(model(), 'null3'), a)['se'])})"
                                                 for a in LV]])
    rows.append(["Treasury calibration (200)", "–", "5.5", "–"])
    rows.append(["Su–Wang Table 3, DGP 1", "–", "4.4–8.0", "8.8–12.8"])
    table(s, X0, TOP + 0.45, [2.55, 1.1, 1.1, 1.1], rows, rowh=0.42)
    para(s, X0, TOP + 2.75, 5.85, 1.6, ["Close to or below the nominal level, as in Su–Wang (their N, T = 100–200). "
                                        "Final seeds were used once, after all choices were made."], size=TAB, color=GREY)
    x = X0 + 6.2
    head(s, x, TOP, 6.03, "POWER: 3 → 4 FACTORS AT τ")
    rows = [["4th factor", "τ", "1%", "5%", "10%"]]
    for st in (1.0, 0.5):
        S = bm.seeds("tune", 500 if st == 1 else 200)
        for t, lab in zip(TAUS, ("T/3", "T/2", "2T/3")):
            dg = FT.D(model(), "break", t, **FT.strength_kw(st))
            o = FT.get(full, dg, S)
            rows.append([f"strength {st:g}" if t == 160 else "", lab, *[pct(bm.power(o, dg, a)["rate"]) for a in LV]])
    table(s, x, TOP + 0.45, [1.7, 0.85, 1.16, 1.16, 1.16], rows, rowh=0.42)
    para(s, x, TOP + 3.5, 6.03, 1.1, "Power falls when the 4th factor is weaker or arrives later, because fewer months follow the break.",
         size=TAB, color=GREY)
    takeaway(s, "Correctly sized and powerful under its own assumptions; power falls for a weak or late 4th factor.")
    notes(s, "size表和power表放在一起，格式对应Su–Wang Table 3、4。size：final种子1.2/3.8/7.6%，略保守，和Su–Wang DGP1的4.4–8.0%（5%）一致；财政部校准5.5%。power：强度1约100%；强度0.5时66–92%，断点越晚越低（断点后的月份越少）。",
          "Size and power tables.", "final_tables.md tables A, B, G, I")


def s_robust():
    s = new("II · RESULT 2", "Bandwidth is fine; autocorrelated errors are not",
            "Left: h = c × rule of thumb, 300 panels. Right: noise AR(1) with ρ, test at 5%, 200 panels; power: half-strength factor at T/2")
    head(s, X0, TOP, 5.5, "BANDWIDTH (%)")
    rows = [["c", "size 5%", "size 10%", "power 5%"]]
    S = bm.seeds("tune", 300)
    for c in (0.5, 0.75, 1.0, 1.5, 2.0):
        m = bm.FullSample(3, c=c)
        n, b = FT.get(m, FT.D(model(), "null3"), S), FT.get(m, FT.D(model(), "break", 240, strength=0.5), S)
        rows.append([f"{c:g}" + (" (paper)" if c == 1 else ""), pct(bm.size(n, FT.D(model(), "null3"), 0.05)["rate"]),
                     pct(bm.size(n, FT.D(model(), "null3"), 0.10)["rate"]), pct(bm.power(b, FT.D(model(), "break", 240, strength=0.5), 0.05)["rate"])])
    table(s, X0, TOP + 0.45, [1.85, 1.2, 1.25, 1.2], rows, rowh=0.42, emph=lambda i, j, v: i == 3)
    para(s, X0, TOP + 3.1, 5.5, 1.4, "Narrower h: more power, size closer to nominal (11% at 10% for c = 0.5). The rule is valid; keep it.",
         size=TAB, color=GREY)
    x = X0 + 5.8
    head(s, x, TOP, 6.43, "AUTOCORRELATED ERRORS (%)")
    T200 = bm.seeds("tune", 200)
    rows = [["Bootstrap", "", "ρ = 0", ".3", ".5", ".7"]]
    for boot, lab in (("paper", "Su–Wang"), ("ar1", "AR(1), global *"), ("ar1loc", "AR(1), local *")):
        m = M.GatedSplit(3, 0.05, boot=boot)
        szs, pws = [], []
        for rho in (0.0, 0.3, 0.5, 0.7):
            k = {} if rho == 0 else {"resid_rho": rho}
            szs.append(f"{100 * bm.size(FT.get(m, FT.D(model(), 'null3', **k), T200), FT.D(model(), 'null3', **k), 0.05)['rate']:.0f}")
            dg = FT.D(model(), "break", 240, strength=0.5, **k)
            pws.append(f"{100 * bm.power(FT.get(m, dg, T200), dg, 0.05)['rate']:.0f}")
        rows.append([lab, "size", *szs])
        if boot != "paper":
            rows.append(["", "power", *pws])
    table(s, x, TOP + 0.45, [2.0, 0.95, 0.87, 0.87, 0.87, 0.87], rows, rowh=0.42, emph=lambda i, j, v: i == 1 and j >= 3)
    para(s, x, TOP + 3.1, 6.43, 1.5, ["Real residuals have ρ ≈ 0.6. From ρ = 0.3 the i.i.d. bootstrap rejects every time.",
                                      "* My two AR(1) bootstraps: one keeps size but loses power, the other keeps power but over-rejects."],
         size=TAB, color=GREY)
    takeaway(s, "The main finding: with realistic errors the test always rejects, so real-data rejections are not yet evidence.")
    notes(s, "左：带宽越窄power越高、size越接近名义；论文规则合格。右：本周最重要的发现——噪声自相关达到0.3以上，论文bootstrap的size是100%；真实残差约0.6。我试的两种AR(1) bootstrap（不是论文做法）一个太严一个太松。power定义：检验拒绝且最小二乘日期不早于τ−12。",
          "Bandwidth; autocorrelation.", "final_tables.md tables C, H")


def s_benchmark():
    s = new("II · BENCHMARK", "Against Su–Wang: their numbers, ours, and what we add",
            "Left: Su–Wang (2017) Tables 3–4 (their test J_h1) and ours, rejection rate at 5%. Right: how our design extends theirs")
    head(s, X0, TOP, 6.0, "SU–WANG TABLES 3–4 VS THIS STUDY")
    rows = [["Su–Wang DGP, N T =", "100 100", "100 200", "200 100", "200 200"],
            ["Size: 1 i.i.d.", "6.4", "5.0", "8.0", "4.4"],
            ["Size: 2 heterosk.", "5.4", "6.8", "8.0", "4.8"],
            ["Size: 3 cross-corr.", "7.8", "5.0", "7.4", "5.8"],
            ["Power: 4 one jump", "99.8", "100", "100", "100"],
            ["Power: 5 four jumps", "94.2", "100", "98.8", "100"],
            ["Power: 6–7 smooth", "93.8–95", "100", "98.6–99.6", "100"]]
    table(s, X0, TOP + 0.45, [2.2, 0.9, 0.9, 1.05, 0.95], rows, rowh=0.38)
    full = bm.FullSample(3)
    o = FT.get(full, FT.D(model(), "null3"), bm.seeds("final", 500))
    sz5, sz10 = (pct(bm.size(o, FT.D(model(), "null3"), a)["rate"]) for a in (0.05, 0.10))
    rows = [["This study, N = 17, T = 480", "5%"], ["Size: three NS factors, no break", sz5],
            ["Power, strength 1 (T/3 · T/2 · 2T/3)", "100 · 100 · 100"],
            ["Power, strength 0.5", "89.5 · 87.5 · 78.5"]]
    table(s, X0, TOP + 3.25, [4.0, 2.0], rows, rowh=0.38)
    x = X0 + 6.3
    head(s, x, TOP, 5.93, "WHAT WE ADD")
    rows = [["", "Su–Wang", "This study"],
            ["N, T", "100–200, 100–200", "17 (and 8), 480"],
            ["Factors", "2, random loadings", "3 NS, fitted to JKV"],
            ["Factor persistence", "AR .6, .3", "AR .99, .95, .89"],
            ["Errors over time", "i.i.d.", "also AR(1), ρ ≤ .7"],
            ["Alternative", "loadings jump / drift", "a 4th factor appears"],
            ["Break position", "T/2 (DGP 4)", "T/3, T/2, 2T/3"],
            ["Levels", "5%, 10%", "1%, 5%, 10%"],
            ["Bandwidth", "rule of thumb", "0.5–2 × rule"],
            ["Dating", "future work", "6 methods"]]
    table(s, x, TOP + 0.45, [1.95, 2.0, 1.98], rows, rowh=0.38, align="l")
    takeaway(s, "Same test and definitions, comparable size and power; our additions are where yield curves differ from their panels.")
    notes(s, "和Su–Wang对照：左上是他们Table 3（DGP1–3的size）和Table 4（DGP4–7的power，b=1）原文数字，J_h1列，5%（括号10%）。左下是我们在JKV校准假数据上的size和power。右边列出我们在他们设计上的补充：N小T长、三个NS因子且持续性高、误差时间上自相关、备择是第四因子出现、断点位置三处、三个水平、带宽、定日期。",
          "Su–Wang tables vs ours; what we add.", "Su and Wang (2017) Tables 3–4; final_tables.md")


def s_datingillus():
    s = new("III · DATING (BEYOND SU–WANG)", "How the dating methods work, and how they are scored",
            "Illustration: one simulated panel with a 4th factor from month 240 (T/2)")
    pic(s, "datingillus", X0, TOP, W)
    para(s, X0, TOP + 3.65, 3.9, 1.0, "**Scan:** test growing windows; the first window that rejects gives the date. It needs months after the break, so it is late.")
    para(s, X0 + 4.15, TOP + 3.65, 3.9, 1.0, "**Test, then split:** if the test rejects, try every split month; the one where two separate fits gain most is the date.")
    para(s, X0 + 8.3, TOP + 3.65, 3.93, 1.0, "**Scoring:** a date before τ − 12 is a false alarm; power counts dates after it; ±24 and lag measure accuracy.")
    takeaway(s, "The scan waits for evidence to accumulate; the split looks at the whole sample at once.")
    notes(s, "示意：扫描从样本开头逐步加长窗口，第一个拒绝的窗口给出日期，因为需要断点后的数据积累，所以偏晚。先检验再分割：检验拒绝后，在每个候选月份把样本分成两段分别拟合，拟合改善最大的月份就是日期（这个例子是第230个月，真实断点240）。评分：早于τ−12算误报；power只算τ−12之后的日期；±24和滞后衡量准确度。",
          "Dating illustrated.", "scripts/make_wk9_figures.py datingillus")


def a_swtables():
    s = new("APPENDIX · A3", "Su–Wang's simulation design in full", "Su and Wang (2017), Section 5: 500 data sets, B = 200, number of factors chosen by their criterion")
    rows = [["DGP", "Loadings", "Errors", "Role"],
            ["1", "fixed, N(0, I2)", "i.i.d. N(0, 1)", "size"],
            ["2", "fixed", "heteroskedastic, σ_i ~ U(0.5, 1.5)", "size"],
            ["3", "fixed", "cross-correlated, 0.5^|i−j|", "size"],
            ["4", "one jump of size b at T/2", "heteroskedastic", "power"],
            ["5", "four jumps (0.2T … 0.8T)", "i.i.d.", "power"],
            ["6, 7", "smooth logistic drift", "i.i.d.", "power"],
            ["8–10", "as 6, 4, 5", "cross-correlated", "power"]]
    table(s, X0, TOP, [1.0, 4.2, 4.6, 2.43], rows, rowh=0.42, align="l")
    para(s, X0, TOP + 3.55, W, 1.1, ["Factors: two AR(1) factors with coefficients 0.6 and 0.3; b = 1, 2, 4. Competing tests in their tables "
                                     "(Han–Inoue, Chen–Dolado–Gonzalo, Breitung–Eickmeier, Yamamoto–Tanaka) target one break; J also detects smooth "
                                     "drift and several breaks. All errors are independent over time."])
    takeaway(s, "Our benchmark keeps their size and power definitions and replaces their generic panels with yield curves.")
    notes(s, "附录A3：Su–Wang第5节的仿真设计：DGP1–3用于size（i.i.d.、异方差、截面相关），DGP4–10用于power（单次跳跃、多次跳跃、平滑漂移，以及加截面相关的版本）。两个AR(1)因子，系数0.6和0.3；所有误差在时间上独立。",
          "Su–Wang design.", "Su and Wang (2017) §5")


# ------------------------------------------------------------------------------------------------ III. dating
def _methods():
    T100, T200, full = bm.seeds("tune", 100), bm.seeds("tune", 200), bm.FullSample(3)
    return [("Break scan, per-window h", "first rejecting growing window", lambda dg, S: FT.get(bm.Scan(3, 0.01, "silverman"), dg, S), 0.01, T100),
            ("Break scan, full-sample h", "same, full-sample bandwidth", lambda dg, S: FT.get(bm.Scan(3, 0.01, "full"), dg, S), 0.01, T100),
            ("Scan gated by the test", "scan only if the test rejects", lambda dg, S: FT.gate(FT.get(bm.Scan(3, 0.01, "full"), dg, S),
                                                                                            FT.get(full, dg, S), 0.05), 0.01, T100),
            ("Rolling 120 m", "date = midpoint of first rejection", lambda dg, S: FT.get(M.Rolling(3, 0.01, 120), dg, S), 0.01, T100),
            ("SupSplit", "split statistic, own bootstrap", lambda dg, S: FT.get(M.SupSplit(3, 0.05), dg, S), 0.05, T200),
            ("Test, then split", "Su–Wang test; least-squares date", lambda dg, S: FT.get(M.GatedSplit(3, 0.05), dg, S), 0.05, T200)]


def s_tried():
    s = new("III · DATING (BEYOND SU–WANG)", "Ways to find the switch from 3 to 4 factors",
            "Tune seeds; strength 1; three numbers = break at T/3 · T/2 · 2T/3; lag = first dated break − τ (months)")
    rows = [["Method", "Idea", "level", "size %", "power %", "within ±24 m %", "lag"]]
    for lab, idea, f, a, S in _methods():
        n = f(FT.D(model(), "null3"), S)
        cells = []
        for t in TAUS:
            dg = FT.D(model(), "break", t)
            o = f(dg, S)
            l = bm.location(o, dg)["first"]
            cells.append((f"{100 * bm.power(o, dg, a)['rate']:.0f}", f"{100 * l['within_24']:.0f}", f"{l['median_lag']:.0f}"))
        rows.append([lab, idea, f"{a:.0%}", f"{100 * bm.size(n, FT.D(model(), 'null3'), a)['rate']:.0f}",
                     *[" · ".join(c[k] for c in cells) for k in range(3)]])
    table(s, X0, TOP, [2.75, 3.1, 0.75, 0.85, 1.6, 1.75, 1.43], rows, rowh=0.46, emph=lambda i, j, v: i == 6, align="l")
    para(s, X0, TOP + 3.45, W, 1.2, ["**Read:** scans find every break but over-reject as a procedure (6–13% at a nominal 1%) and date it ~20 months "
                                     "late; gating fixes size, not dates. Rolling windows date too early. SupSplit dates like the split (same least-squares estimator) but over-rejects (9% at 5%). "
                                     "Testing once and splitting keeps the test's size and dates mid- and late-sample breaks within two years."],
         size=TAB)
    takeaway(s, "Only separating 'whether' (one Su–Wang test) from 'when' (least squares) improves size and dating together.")
    notes(s, "老师hint的扫描和我试的其他方法放在同一把尺子下：size、power（在τ−12之后报出断点）、±24个月内比例、滞后。扫描size超标、日期晚约20个月；门控只修size；滚动窗口日期偏早；SupSplit size超标；先检验再分割size就是检验的size，中后段断点定得准。",
          "All dating methods.", "final_tables.md tables A, B")


def s_scan():
    import scan_calib as SC
    s = new("III · DATING", "Why the scan dates late, and why tuning cannot fix it",
            "Left: where the first dated break falls (break at T/2, strength 1). Right: 18 scan rules tried (proof of concept)")
    pic(s, "scanlag", X0, TOP, 6.2)
    x = X0 + 6.45
    head(s, x, TOP, 5.78, "THE SCAN'S TWO COSTS")
    para(s, x, TOP + 0.42, 5.78, 1.3, ["Grow windows from 60 months; the first that rejects at 1% dates the break; restart after it.",
                                       "Many 1% tests: false alarms add up. Growing windows reject only after enough post-break months: dates are late."],
         size=TAB)
    by = {r["variant"]: r for r in SC.summary("poc")}
    rows = [["Rule: window, retreat, α", "size %", "±24 %", "lag"]]
    for k in (SC.vkey(60, False, 0.01), SC.vkey(36, False, 0.01), SC.vkey(120, False, 0.01), SC.vkey(60, True, 0.01), SC.vkey(60, False, 0.005),
              SC.vkey(60, False, 0.002)):
        r = by[k]
        rows.append([f"{r['W']}, {'on' if r['retreat'] else 'off'}, {100 * r['alpha_w']:g}%" + (" (now)" if k == SC.vkey(60, False, 0.01) else ""),
                     f"{r['size']:.0f}", f"{r['in24 s=1 t=240']:.0f}", f"{r['lag s=1 t=240']:.0f}"])
    table(s, x, TOP + 1.85, [2.68, 1.0, 1.05, 1.05], rows, rowh=0.38)
    takeaway(s, "A tighter level brings size from 6% to 3% but makes dates later: the delay comes from the rule, not its settings.")
    notes(s, "扫描偏晚的原因：窗口要等断点后数据积累够了才拒绝；很多次1%检验导致误报累积。调参PoC（18种规则、事先写好选择规则、样本小）：窗口长度几乎没影响，退回很少触发，每窗口水平调严能压size但日期更晚。",
          "Scan delay; tuning PoC.", "scripts/scan_calib.py; results/scan_calib_poc.md")


def s_newstats():
    s = new("III · DATING", "New statistics, weak signals and autocorrelation",
            "Left: bootstrap-free statistics, threshold = 95% of the max on 200 no-break panels (known DGP). Right: half-strength 4th factor")
    S = np.load(bm.W9 / "results/newmethods_poc_summary.npy", allow_pickle=True).item()
    head(s, X0, TOP, 6.6, "NEW STATISTICS (PROOF OF CONCEPT, 100 PANELS)")
    rows = [["Statistic", "size", "±24 % (3 τ)", "AR size", "AR ±24"]]
    for k, lab in (("split", "Least-squares split"), ("mosum96", "Two-sided, 96 m"), ("mosum60", "Two-sided, 60 m"),
                   ("eigratio96", "Eigenvalue ratio 4/5"), ("subsp96", "Subspace shift")):
        r = S[k]
        rows.append([lab, f"{r['size']:.0f}", " · ".join(f"{r[(1.0, t)][2]:.0f}" for t in TAUS), f"{r['size_ar']:.0f}", f"{r['ar'][2]:.0f}"])
    table(s, X0, TOP + 0.45, [2.25, 0.8, 1.65, 0.95, 0.95], rows, rowh=0.42, emph=lambda i, j, v: i == 1)
    para(s, X0, TOP + 3.1, 6.6, 1.5, ["AR = noise AR(1), ρ = 0.5, same threshold. Eigenvalue and subspace statistics barely see the 4th factor: "
                                      "95% of its loading lies in the span of the first three."], size=TAB, color=GREY)
    x = X0 + 6.85
    head(s, x, TOP, 5.38, "WEAK 4TH FACTOR (STRENGTH 0.5)")
    rows = [["Method", "size", "±24 % (3 τ)"]]
    T100 = bm.seeds("tune", 100)
    sc_n = FT.get(M.Scan2(3, 0.01, step=6), FT.D(model(), "null3"), T100)
    sc = [f"{100 * bm.location(FT.get(M.Scan2(3, 0.01, step=6), FT.D(model(), 'break', t, strength=0.5), T100), FT.D(model(), 'break', t, strength=0.5))['first']['within_24']:.0f}"
          for t in TAUS]
    rows.append(["Break scan (step 6)", f"{100 * bm.size(sc_n, FT.D(model(), 'null3'), 0.01)['rate']:.0f}", " · ".join(sc)])
    for lab, idea, f, a, Sd in _methods():
        if lab.startswith("Break scan") or lab.startswith("Scan gated"):
            continue
        n = f(FT.D(model(), "null3"), Sd)
        cells = [f"{100 * bm.location(f(FT.D(model(), 'break', t, strength=0.5), Sd), FT.D(model(), 'break', t, strength=0.5))['first']['within_24']:.0f}"
                 for t in TAUS]
        rows.append([lab, f"{100 * bm.size(n, FT.D(model(), 'null3'), a)['rate']:.0f}", " · ".join(cells)])
    table(s, x, TOP + 0.45, [2.5, 0.9, 1.98], rows, rowh=0.42, emph=lambda i, j, v: rows[i][0] == "Test, then split")
    para(s, x, TOP + 2.75, 5.38, 1.8, "With a weak factor every method dates poorly, worst for early breaks; least squares stays the least biased.",
         size=TAB, color=GREY)
    takeaway(s, "Least squares dates best, and still does under autocorrelation (68% within ±24) where every detection step fails.")
    notes(s, "左：不用bootstrap的新统计量PoC（临界值用已知DGP定，只能在仿真里用）。最小二乘分割最好；双侧窗口96个月不偏但不准；特征值和子空间几乎没有power（第四因子太弱）。自相关下所有'有没有'都失效，但最小二乘日期仍准。右：弱信号下所有方法定位都差，早断点最差。",
          "New statistics; weak signal.", "scripts/newmethods_poc.py; final_tables.md table B")


def s_tradeoffs():
    s = new("III · DECISIONS", "What we keep, what we drop, and why", "Every choice made on tune seeds and checked once on final seeds")
    rows = [["Question", "Choice", "Alternatives considered", "Why"],
            ["The test", "Su–Wang, unchanged", "–", "the advisor: the test is not the issue"],
            ["Bandwidth", "rule of thumb (c = 1)", "c = 0.5 … 2", "valid; narrower gains are small"],
            ["Bootstrap with persistent errors", "open (for the advisor)", "i.i.d.; AR(1) global; AR(1) local", "i.i.d.: size 100%; AR(1): too strict / loose"],
            ["Dating method", "test, then split (candidate)", "scan; gated scan; rolling; SupSplit; recursive", "only one with right size and good dates"],
            ["The scan", "support only", "18 tuned rules", "tuning fixes size, not dates"],
            ["New statistics", "not adopted", "two-sided windows; eigenvalues; subspace", "less accurate or no power"],
            ["Real-data breaks", "not read yet", "–", "wait for the bootstrap decision"]]
    table(s, X0, TOP, [2.75, 2.75, 3.6, 3.13], rows, rowh=0.52, align="l")
    takeaway(s, "One open decision blocks the rest: how the bootstrap should handle autocorrelated errors.")
    notes(s, "所有取舍：检验不改；带宽用论文规则；自相关下的bootstrap待老师定；定日期候选是先检验再分割；扫描只作辅助；新统计量不采用；真实数据断点这周不读。",
          "Trade-offs.", "WK9_CONCLUSIONS_ZH.md")


# ------------------------------------------------------------------------------------------------ IV. where we stand
def s_next():
    s = new("IV · WHERE WE STAND", "What holds, what is conditional, and the next step", "Same test and data, re-read with the new yardstick")
    rows = [["Claim", "Status"],
            ["Test correctly sized and powerful (i.i.d. errors)", "holds: 500 panels, two seed blocks"],
            ["Real-data rejections show changing loadings", "conditional: real errors are persistent"],
            ["JKV does not reject at d = 4, 5", "unexplained: residuals still persistent"],
            ["The scan dates changes", "~20 months late: support only"],
            ["Test, then split dates changes", "candidate; one DGP, one break"]]
    table(s, X0, TOP, [3.6, 2.7], rows, rowh=0.62, align="l")
    x = X0 + 6.6
    head(s, x, TOP, 5.63, "QUESTIONS FOR THE ADVISOR")
    para(s, x, TOP + 0.42, 5.63, 2.3, ["1  Which bootstrap for autocorrelated errors: AR sieve, block, other?",
                                       "2  Hold off reading real-data rejections and breaks until 1 is settled?",
                                       "3  Keep the scan only as support?", "4  If dates are needed: test once, date by least squares?"])
    head(s, x, TOP + 2.75, 5.63, "NEXT STEPS")
    para(s, x, TOP + 3.17, 5.63, 1.5, ["Implement the chosen bootstrap; redo the size table with ρ ≈ 0.6.",
                                       "Then re-run the real-data tests (d = 3, 4, 5) and, if needed, the dates."])
    takeaway(s, "The test works under its assumptions; the data violate one of them, and fixing that comes first.")
    notes(s, "现状和下一步：检验在它的假设下可靠；真实数据违反了误差独立这个假设，所以先解决bootstrap，再重做size表（ρ≈0.6），然后重跑真实数据。四个问题请老师定。",
          "Where we stand; questions; next steps.", "WK9_CHEAT_SHEET_ZH.md")


# ------------------------------------------------------------------------------------------------ appendix
def a_section():
    s = new_slide(PRS, bg=NAVY)
    page[0] += 1
    text(s, 0.9, 2.3, 11.5, 0.4, "APPENDIX", size=16, bold=True, color="8ED1C7")
    text(s, 0.9, 2.85, 11.5, 1.2, "Definitions, data and implementation", size=36, bold=True, color=WHITE, font="Georgia")
    text(s, 0.9, 4.2, 11.5, 1.2, "A1 the Su–Wang test · A2 bootstrap and released code · A3 Su–Wang's simulation tables · A4 dating methods and metrics · "
         "A5 data sources · A6 simulation design · A7 project history", size=20, color="D9E1F0")


def a_test():
    s = new("APPENDIX · A1", "The Su–Wang test, step by step", "Su and Wang (2017), Sections 3–4; X is the panel standardised maturity by maturity")
    head(s, X0, TOP, 6.6, "ESTIMATION AND STATISTIC")
    y = TOP + 0.5
    for key, tex, h, note in (
            ("a1g", r"$\tilde F=\sqrt{T}\,\mathrm{eig}_d(XX^{\prime}),\ \ \tilde\Lambda_0=T^{-1}X^{\prime}\tilde F$", 0.36, "global PCA under H0"),
            ("a1l", r"$\min\ \Sigma_{i,t}\,(X_{it}-w_{ir}^{\prime}F_t)^2\,k^{*}_{h,tr}$", 0.36, "local PCA at each month r"),
            ("a1m", r"$\hat M=(NT)^{-1}\,\Sigma_{i,t}\,(\hat w_{it}^{\prime}\hat F_t-\tilde w_{i0}^{\prime}\tilde F_t)^2$", 0.36, "gap between the two fits"),
            ("a1j", r"$\hat J=\hat V^{-1/2}\,(T N^{1/2} h^{1/2}\hat M-\hat B)$", 0.36, "bias-corrected and scaled"),
            ("a1h", r"$h=(2.35/\sqrt{12})\,T^{-1/5}N^{-1/10}$", 0.36, "rule-of-thumb bandwidth")):
        formula(s, key, tex, X0, y, h)
        text(s, X0 + 4.4, y - 0.05, 2.3, max(h, 0.48), note, size=TAB, color=GREY, anchor="m")
        y += h + 0.2
    x = X0 + 6.9
    head(s, x, TOP, 5.33, "WHAT EACH PIECE DOES")
    para(s, x, TOP + 0.45, 5.33, 4.2, ["**Kernel:** Epanechnikov, K(u) = 0.75(1 − u²) on |u| ≤ 1; near the sample ends it is divided by the mass "
                                       "inside the sample (boundary kernel), so weights still sum to one.",
                                       "**Bandwidth:** h = 0.149 for JKV (T·h = 71 months each side), 0.156 for Treasury (85 months).",
                                       "**Bias and variance (B, V):** Su–Wang's estimators from the local residuals; J → N(0, 1) under H0.",
                                       "**One-sided:** large J means the local fit beats the global fit by more than sampling error.",
                                       "**Identification:** only the common component w′β is identified, so the test compares fitted common components, "
                                       "not loadings."])
    takeaway(s, "One number, J, summarises how much better a drifting-loading fit is than a fixed one, beyond noise.")
    notes(s, "附录A1：Su–Wang检验的定义。全局PCA在H0下估计固定载荷；局部PCA在每个月用边界修正的Epanechnikov核加权；M是两种拟合的公共成分之差的平方平均；J是去偏、标准化后的M，H0下渐近N(0,1)。带宽按经验法则，JKV约71个月。",
          "Su–Wang test definitions.", "paper §2; Su and Wang (2017) §3–4")


def a_boot():
    s = new("APPENDIX · A2", "The bootstrap, and how the released code differs", "We use the bootstrap as printed in the paper; the released MATLAB code draws different errors")
    head(s, X0, TOP, 5.9, "THE PRINTED BOOTSTRAP (SU–WANG §4.6)")
    para(s, X0, TOP + 0.45, 5.9, 2.35, ["1  Fit the fixed-loading model; keep residuals ẽ_t and their covariance across maturities.",
                                       "2  Shrink it: σ_ij × 0.99^|i−j|.",
                                       "3  Draw X*_t = fitted common component + Σ̃^½ ς_t, ς_t i.i.d. N(0, I) over months.",
                                       "4  Re-estimate both fits on X* and compute J*; repeat B times.",
                                       "5  p = (1 + #{J* ≥ J}) / (B + 1); reject when p < α."])
    rows = [["Exercise", "draws B", "p-value"], ["Real-data tests", "9,999", "add-one"], ["Sub-samples", "1,999", "add-one"],
            ["Simulations (benchmark)", "200", "as Su–Wang"], ["Break scan", "999 + 9,999", "add-one"]]
    table(s, X0, TOP + 2.85, [3.0, 1.5, 1.4], rows, rowh=0.33)
    x = X0 + 6.3
    head(s, x, TOP, 5.93, "PRINTED VS RELEASED CODE")
    rows = [["", "printed", "released code"],
            ["Errors across maturities", "correlated (Σ̃^½)", "independent (diagonal)"],
            ["Size, DGP 1, N = T = 100, 5%", "1.2%", "7.5% (SW: 6.4%)"],
            ["Size, correlated errors, N, T = 100–200", "5–7%", "17–21%"],
            ["Size at our N and T", "≤ nominal", "12–82%"]]
    table(s, x, TOP + 0.45, [2.95, 1.35, 1.63], rows, rowh=0.5)
    para(s, x, TOP + 3.1, 5.93, 1.4, ["The code reproduces Su–Wang's Table 3 only when run its own way; with yield-curve residuals, which are strongly "
                                      "correlated across maturities, it over-rejects. Neither version models correlation over time."], color=GREY)
    takeaway(s, "Both versions assume errors independent over months, which is exactly what the real residuals violate.")
    notes(s, "附录A2：论文写的bootstrap：用固定载荷模型的残差估计期限间协方差，乘0.99^|i−j|收缩，生成时间上独立的正态误差。公开的MATLAB代码实际生成的是期限间独立的误差（MultiNormal.m先用对角平方根），按代码跑能复现论文Table 3，但在收益率曲线这种期限间强相关的残差下严重过度拒绝，所以我们用论文写的版本。两个版本都假设误差在时间上独立。",
          "Bootstrap; code vs paper.", "paper §2.4, Appendix A; wk4–wk5")


def a_dating():
    s = new("APPENDIX · A4", "Dating methods and metrics: definitions", "RSS_d(A) = residual sum of squares of a rank-d PCA fit on months A; d = 3")
    rows = [["Method", "Definition", "Decision / date"],
            ["Break scan", "test windows [s, e) for e = s + 60, s + 61, …; after a break, restart 60 months later", "first rejecting window; its end month"],
            ["Test, then split", "Su–Wang test; if p < α, the month k minimising RSS_d(1..k) + RSS_d(k+1..T), k in 10–90% of T", "test decides; k is the date"],
            ["SupSplit", "max over k of [RSS_d(all) − RSS_d(1..k) − RSS_d(k+1..T)] / RSS_d(all)", "own bootstrap; same k"],
            ["Rolling windows", "fixed 96–180-month windows every few months", "first rejection; window midpoint"],
            ["Two-sided windows", "same gain statistic on [t − h, t) vs [t, t + h), h = 60 or 96", "argmax over t"],
            ["4th eigenvalue", "log(λ4 / λ5) after t minus before t, windows of h months", "argmax over t"],
            ["Subspace shift", "3 − trace(P_before P_after), P = projection on the top-3 eigenvectors", "argmax over t"]]
    table(s, X0, TOP, [2.3, 6.6, 3.33], rows, rowh=0.46, align="l")
    head(s, X0, TOP + 3.85, W, "METRICS")
    para(s, X0, TOP + 4.25, W, 0.52, "**Size:** no-break panels with any break reported.  **Power:** break panels with a break dated at or after τ − 12.  "
         "**Within ±24:** share of all panels whose first date is within 24 months of τ.  **Lag:** median of first date − τ.")
    takeaway(s, "Test, then split and SupSplit share the least-squares date; they differ only in how they decide.")
    notes(s, "附录A3：所有定日期方法的定义和指标。先检验再分割：Su–Wang检验拒绝后，取左右两段秩d PCA残差平方和之和最小的月份。SupSplit用同一个分割统计量但自带bootstrap决策。双侧窗口、特征值比、子空间距离都是在每个月比较前后两个窗口，取最大处。",
          "Dating definitions.", "scripts/methods.py; scripts/newmethods_poc.py")


def a_data():
    s = new("APPENDIX · A5", "Data sources and construction", "Raw files frozen with hashes (data/raw/manifest.json); every panel standardised maturity by maturity")
    rows = [["Panel", "Source", "Construction", "Used for"],
            ["JKV Fama–Bliss, 1970–2009", "CRSP unsmoothed Fama–Bliss (file of JKV 2014)", "zero-coupon yields from prices; 17 tenors, month-end", "main panel; benchmark"],
            ["Treasury CMT, 1981–2026", "Fed H.15 = treasury.gov par yields (1990 on)", "month-end; 8 gap-free tenors", "second panel"],
            ["GSW + FRED, 2006–2026", "Fed GSW Svensson parameters; FRED 3M, 6M", "3M, 6M FRED; 9M interpolated; 1–10Y from GSW", "first tests only"],
            ["Fed GSW, 1961 →", "Gürkaynak–Sack–Wright fitted curve", "Svensson since 1980; unreliable below 1Y", "comparison only"]]
    table(s, X0, TOP, [2.6, 3.4, 3.73, 2.5], rows, rowh=0.55, align="l")
    head(s, X0, TOP + 3.0, 5.9, "CMT TENORS AND WHY ONLY 8")
    para(s, X0, TOP + 3.42, 5.9, 1.3, ["1M starts 2001; 2M and 4M start 2018; 20Y missing 1987–93; 30Y missing 2002–06. Dropped, not interpolated, "
                                       "so N = 8 from 1981 to 2026. The method changed in 2021-12 (noted, not adjusted)."])
    head(s, X0 + 6.33, TOP + 3.0, 5.9, "THE FIRST PANEL")
    para(s, X0 + 6.33, TOP + 3.42, 5.9, 1.3, ["240 months × 17 maturities built from the advisor's note: d = 3, 4 rejected; d = 5 p = 0.084. "
                                              "Mixed sources, so the two official panels replaced it."])
    takeaway(s, "Two official panels carry all current results; the first mixed panel is kept for reference only.")
    notes(s, "附录A4：数据来源。JKV是CRSP未平滑Fama–Bliss零息收益率（JKV 2014附带文件）；财政部CMT来自Fed H.15，1990年后与treasury.gov平价收益率相同，月末数据，只保留全程无缺口的8个期限；第2–3周最初用的是GSW+FRED混合面板（2006–2026），按老师的Word说明构造；GSW只用于比较。原始文件冻结并记录哈希。",
          "Data sources.", "data/README.md; references/README.md")


def a_dgp():
    s = new("APPENDIX · A6", "Simulation design in equations", "Parameters estimated once from JKV (results/model_jkv.npz); seeds in blocks tune / validate / final")
    head(s, X0, TOP, 6.6, "DATA-GENERATING PROCESS")
    formula(s, "a5y", r"$y_t=\Lambda_3 f_t+\mathbf{1}\{t\geq\tau\}\,s\,\lambda_4 g_t+\Sigma^{1/2}u_t$", X0, TOP + 0.5, 0.42)
    formula(s, "a5f", r"$f_{kt}=\rho_k f_{k,t-1}+\sigma_k\eta_{kt},\ \ g_t=\rho_4 g_{t-1}+\sigma_4\eta_{4t}$", X0, TOP + 1.12, 0.36)
    formula(s, "a5u", r"$u_{it}=\rho\,u_{i,t-1}+\sqrt{1-\rho^2}\,\nu_{it}$", X0, TOP + 1.68, 0.4)
    text(s, X0 + 3.0, TOP + 1.68, 3.0, 0.4, "ρ = 0 unless stated", size=TAB, color=GREY, anchor="m")
    para(s, X0, TOP + 2.3, 6.6, 2.3, ["Λ3: Nelson–Siegel loadings (λ1 = 0.0636); λ4: Svensson 4th loading (λ2 = 0.0359), 95% in the span of Λ3.",
                                      "ρ_k = .99, .95, .89 (NS factors), ρ4 = .82; Σ: diagonal, residual s.d. 5–14 bp.",
                                      "s = 1 or 0.5; τ = 160, 240, 320; T = 480, N = 17. No break: s λ4 g_t omitted."])
    x = X0 + 6.9
    head(s, x, TOP, 5.33, "PANELS AND SEEDS")
    rows = [["Table", "panels", "seeds"], ["Size, full test", "500 + 500", "tune, final"], ["Power, strength 1", "500", "tune"],
            ["Power, strength 0.5", "200", "tune"], ["Bandwidth", "300", "tune"], ["AR noise", "200", "tune"], ["Scans", "100", "tune"],
            ["Test, then split", "200 + 500", "tune, final"]]
    table(s, x, TOP + 0.45, [2.5, 1.45, 1.38], rows, rowh=0.38)
    takeaway(s, "Only τ, the strength s and the noise autocorrelation ρ are set by us; everything else comes from the data.")
    notes(s, "附录A5：DGP公式。三个NS因子AR(1)贯穿全样本；有断点时第四个Svensson因子从τ起出现，乘以强度s；噪声对角、标准差取真实三因子残差，可选AR(1)（保持边际方差）。各表的面板数和种子块。",
          "DGP equations; panels and seeds.", "scripts/benchmark.py panel()")


def a_history():
    s = new("APPENDIX · A7", "Weeks 2–9 at a glance", "How the project reached the current question")
    rows = [["Week", "Main work", "Result"],
            ["2–3", "First panel (GSW + FRED, 2006–26); robustness to bandwidth, periods, formulas", "d = 3, 4 rejected; d = 5 not robust"],
            ["4", "Official JKV and Treasury panels; Su–Wang DGPs at small N", "test sized at our N with the printed bootstrap"],
            ["5", "Break scan (60-month windows, retreat); released-code bootstrap checked", "code bootstrap over-rejects; JKV 1970s lower power"],
            ["6", "Scan robustness (32 settings); planted 3 → 4 break (PCA fake data)", "breaks found, ~2–3 years late"],
            ["7", "Bandwidth per window vs full sample; Svensson fake data", "narrow bandwidth explains scan vs full test"],
            ["8", "Full-sample bandwidth in the scan; size at 1, 5, 10% (i.i.d.)", "test not over-rejecting; scan false alarms grow"],
            ["9", "Fresh benchmark; autocorrelated residuals; dating methods", "i.i.d. bootstrap fails with persistent errors"]]
    table(s, X0, TOP, [0.9, 6.6, 4.73], rows, rowh=0.55, align="l", emph=lambda i, j, v: i == 7)
    takeaway(s, "Each step narrowed the question; the last one found the assumption the real data break.")
    notes(s, "附录A6：第2–9周的脉络。第2–3周用最初的混合面板；第4周换成官方数据并在小N下检查size；第5周确定扫描规则并发现公开代码的bootstrap过度拒绝；第6–7周检查扫描的稳健性和带宽；第8周在独立噪声下检查size；第9周从头复查，发现残差自相关让bootstrap失效。",
          "Project history.", "wk2–wk8 READMEs and cheat sheets")


PRS = Presentation()
PRS.slide_width, PRS.slide_height = 12192000, 6858000
if __name__ == "__main__":
    for f in (s_title, s_project, s_data, s_model, s_realdata, s_plan, s_design, s_sizepower, s_benchmark, s_robust, s_datingillus,
              s_tried, s_scan, s_newstats, s_tradeoffs, s_next, a_section, a_test, a_boot, a_swtables, a_dating, a_data, a_dgp, a_history):
        f()
    normalize(PRS, 12)
    PRS.save(OUT)
    rep = overflow_report(PRS)
    print(f"saved {OUT}: {len(PRS.slides)} slides; {len(rep)} boxes may overflow")
    for r in rep:
        print("  slide %d  id %d  at (%.2f, %.2f)  box %.2fx%.2f  needs %.2f  | %s" % r)
