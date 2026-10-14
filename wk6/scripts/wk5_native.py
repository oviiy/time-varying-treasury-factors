"""Week-5 slides drawn with native PowerPoint shapes, in the week-4 deck style (cards, pills, navy-tick timelines).

Charts are drawn from rectangles on a known data-to-inches frame, so bars, reference lines and shaded periods land
exactly where the data puts them in PowerPoint, Keynote and Quick Look alike.
"""
import json

import numpy as np
import pandas as pd
from lxml import etree
from pptx.oxml.ns import qn

from deck_style import GREY, INK, LINE, NAVY, TEAL, TERRA, WHITE, box, header, new_slide, notes, text
from wk4_common import TSY_LONG_COLS, WK4, load_jkv, load_treasury_cmt_long

R = WK4 / "results"
FS = 14
REJ_FILL, REJ_TEXT, OK_FILL, OK_TEXT = "F4DDD5", "B8473A", "DDEFE9", "18876D"
BAR_REJ, BAR_OK = "C65D3A", "B9C2CF"
BLUE, BLUE_LT = "3D7AB8", "8FB3DA"
SEG = (BLUE, BLUE_LT)


# ------------------------------------------------------------------ helpers
def conclusion_bar(s, y, msg, h=0.62):
    box(s, 0.67, y, 12.0, h, fill=NAVY, rounded=True, radius=0.08)
    text(s, 0.95, y, 11.45, h, [[(msg, {"bold_color": WHITE})]], size=FS, color="D3DAE6", anchor="m")


def logic_strip(s, steps, y=4.98, h=1.17):
    """Three numbered reasoning steps under the charts: (heading, text)."""
    w = 12.0 / len(steps)
    for i, (head, body) in enumerate(steps):
        x = 0.67 + i * w
        box(s, x + 0.03, y, w - 0.06, h, fill="EEF4F2" if i < len(steps) - 1 else "F0E2DA", rounded=True, radius=0.08)
        box(s, x + 0.18, y + 0.14, 0.36, 0.36, fill=NAVY if i < len(steps) - 1 else TERRA, rounded=True, radius=0.5)
        text(s, x + 0.18, y + 0.14, 0.36, 0.36, str(i + 1), size=FS, bold=True, color=WHITE, align="c", anchor="m")
        text(s, x + 0.65, y + 0.1, w - 0.8, h - 0.15, [[(head + "  ", {"bold": True, "color": NAVY}), (body, {})]],
             size=FS, color=INK)


def pill(s, x, y, w, h, label, rej):
    box(s, x, y, w, h, fill=REJ_FILL if rej else OK_FILL, rounded=True, radius=0.3)
    text(s, x, y, w, h, label, size=FS, bold=True, color=REJ_TEXT if rej else OK_TEXT, align="c", anchor="m")


def swatch(s, x, y, color, label, w=2.5):
    box(s, x, y + 0.06, 0.22, 0.22, fill=color, rounded=True, radius=0.2)
    text(s, x + 0.3, y, w, 0.34, label, size=FS, color=INK, anchor="m")


def alpha(shape, pct):
    clr = shape.fill._xPr.find(qn("a:solidFill")).find(qn("a:srgbClr"))
    etree.SubElement(clr, qn("a:alpha")).set("val", str(int(pct * 1000)))
    return shape


class Frame:
    """Maps data coordinates to slide inches for a shape-drawn chart."""

    def __init__(self, x, y, w, h, xmin, xmax, ymin, ymax):
        self.x, self.y, self.w, self.h = x, y, w, h
        self.xmin, self.xmax, self.ymin, self.ymax = xmin, xmax, ymin, ymax

    def X(self, v):
        return self.x + (v - self.xmin) / (self.xmax - self.xmin) * self.w

    def Y(self, v):
        v = min(max(v, self.ymin), self.ymax)
        return self.y + (self.ymax - v) / (self.ymax - self.ymin) * self.h

    @property
    def bottom(self):
        return self.y + self.h


def grid(s, f, ticks, fmt="{:g}", labels=True):
    for t in ticks:
        if t != f.ymin:
            box(s, f.x, f.Y(t) - 0.004, f.w, 0.008, fill="E3E6EB")
        if labels:
            text(s, f.x - 0.62, f.Y(t) - 0.14, 0.54, 0.28, fmt.format(t), size=FS, color=GREY, align="r", anchor="m")
    box(s, f.x, f.bottom - 0.006, f.w, 0.012, fill=LINE)


def xlabels(s, f, pairs, w=0.8):
    for v, lab in pairs:
        text(s, f.X(v) - w / 2, f.bottom + 0.05, w, 0.28, lab, size=FS, color=GREY, align="c")


def bar(s, f, x0, x1, v, color, pct=None):
    top = f.Y(v)
    if f.bottom - top < 0.004:
        return None
    sh = box(s, f.X(x0), top, max(f.X(x1) - f.X(x0), 0.004), f.bottom - top, fill=color)
    return alpha(sh, pct) if pct else sh


def hist(s, f, draws, edges, color, pct=None):
    cnt, _ = np.histogram(draws, edges)
    for c, a, b in zip(cnt, edges[:-1], edges[1:]):
        bar(s, f, a, b - (b - a) * 0.12, c, color, pct)
    return cnt


def vref(s, f, v, color, w=0.03, dash=False, top=None):
    x = f.X(v)
    y1 = f.y if top is None else top
    if not dash:
        box(s, x - w / 2, y1, w, f.bottom - y1, fill=color)
        return
    n = 14
    seg = (f.bottom - y1) / n
    for k in range(0, n, 2):
        box(s, x - w / 2, y1 + k * seg, w, seg, fill=color)


def href(s, f, v, color, w=0.025):
    y = f.Y(v)
    n = 50
    seg = f.w / n
    for k in range(0, n, 2):
        box(s, f.x + k * seg, y - w / 2, seg, w, fill=color)


# ------------------------------------------------------------------ heat map (annual averages as tiles)
def _ramp(v, lo=0.0, hi=16.0):
    stops = [(0.0, (244, 247, 251)), (0.35, (143, 179, 218)), (0.7, (61, 122, 184)), (1.0, (23, 37, 84))]
    t = min(max((v - lo) / (hi - lo), 0), 1)
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if t <= b:
            u = (t - a) / (b - a)
            return "%02X%02X%02X" % tuple(int(round(ca[k] + u * (cb[k] - ca[k]))) for k in range(3))
    return "172554"


def slide_heatmap(prs):
    s = new_slide(prs)
    header(s, "DATA · RESTORED FROM WEEK 3", "What the two accepted panels look like",
           "Annual average yield by maturity (rows, short at top) and year; darker = higher; same scale in both panels", "")
    X0, X1, Y0, Y1 = 2.45, 11.35, 1970, 2027
    xp = lambda yr: X0 + (yr - Y0) / (Y1 - Y0) * (X1 - X0)
    panels = [("JKV", "zero-coupon · 17 maturities", load_jkv(), [3, 6, 9, 12, 15, 18, 21, 24, 30, 36, 48, 60, 72, 84, 96, 108, 120]),
              ("Treasury", "par · 8 maturities", load_treasury_cmt_long(), [int(c[1:]) for c in TSY_LONG_COLS])]
    box(s, 0.67, 1.85, 12.0, 4.3, fill=WHITE, line=LINE, rounded=True)
    tops = (2.3, 4.1)
    for (name, meta, (d, y), mats), top in zip(panels, tops):
        h = 1.5
        text(s, 0.9, top + 0.3, 1.5, 0.3, name, size=FS, bold=True, color=NAVY)
        text(s, 0.9, top + 0.62, 1.5, 0.6, meta, size=FS, color=GREY)
        yrs = pd.Series(d).dt.year.to_numpy()
        rh = h / len(mats)
        for yr in np.unique(yrs):
            m = yrs == yr
            vals = y[m].mean(0)
            for i, v in enumerate(vals):
                box(s, xp(yr), top + i * rh, xp(yr + 1) - xp(yr) + 0.012, rh + 0.012, fill=_ramp(v))
        for lab, mm in (("3M", 3), ("1Y", 12), ("5Y", 60), ("10Y", 120)):
            i = mats.index(mm)
            text(s, X0 - 0.55, top + i * rh + rh / 2 - 0.13, 0.5, 0.26, lab, size=FS, color=GREY, align="r", anchor="m")
    axis_y = tops[1] + 1.55
    for yr in range(1970, 2030, 10):
        box(s, xp(yr), axis_y, 0.01, 0.07, fill=GREY)
        text(s, xp(yr) - 0.35, axis_y + 0.08, 0.7, 0.26, str(yr), size=FS, color=GREY, align="c")
    for yr, lab in ((1980.5, "Volcker"), (2009.0, "zero bound"), (2020.3, "COVID")):
        text(s, xp(yr) - 0.6, 1.95, 1.2, 0.28, lab, size=FS, bold=True, color=TERRA, align="c")
    lx = 11.55
    text(s, lx, 2.05, 1.0, 0.3, "Yield", size=FS, bold=True, color=GREY)
    for k, v in enumerate((0, 4, 8, 12, 16)):
        box(s, lx, 2.45 + k * 0.42, 0.3, 0.32, fill=_ramp(v), rounded=True, radius=0.2)
        text(s, lx + 0.38, 2.45 + k * 0.42, 0.6, 0.32, f"{v}%", size=FS, color=GREY, anchor="m")
    conclusion_bar(s, 6.3, "**The curve looks very different from era to era.** The question: can one fixed set of loadings describe all of it?")
    notes(s,
          "这张热力图是第三周版本里的图，按导师要求放回来，用现在的两套数据重画成年度平均。每一行是一个期限，短端在上；颜色越深利率越高，两张图用同一个颜色刻度。"
          "可以看到1979到1984年沃尔克时期的高利率，2009到2015年和2020到2021年短端贴近零、长端还在变动。这就是固定载荷要描述的对象：不同时期曲线形状差别很大。",
          "The week-3 heat map, restored and redrawn as annual averages on the two accepted panels. Rows are maturities (short end at "
          "the top), darker is higher, one colour scale for both. The Volcker peak and the zero-bound periods stand out: the curve's "
          "shape changes a lot across regimes.",
          "wk5/scripts/wk5_native.py (slide_heatmap); references/JKV2014-data; data/derived/treasury_cmt_h15_monthly_1962_2026.csv")
    return s


# ------------------------------------------------------------------ J distribution (shape histograms)
def _nice(lo, hi, n=4):
    raw = (hi - lo) / n
    mag = 10 ** np.floor(np.log10(raw))
    step = min((1, 2, 5, 10), key=lambda m: abs(m * mag - raw)) * mag
    return [float(v) + 0.0 for v in np.arange(np.ceil(lo / step) * step, hi, step) if v > -1e-9]


def _hist_plot(s, x, y, w, h, draws, J, crit, title, rej, bins=30):
    hi_edge = max(np.quantile(draws, 0.998), crit) * 1.12
    lo_edge = min(np.quantile(draws, 0.002), 0)
    edges = np.linspace(lo_edge, hi_edge, bins + 1)
    cnt, _ = np.histogram(draws, edges)
    text(s, x, y, w - 1.45, 0.34, title, size=FS, bold=True, color=NAVY, anchor="m")
    pill(s, x + w - 1.4, y + 0.02, 1.35, 0.32, "REJECT" if rej else "NO REJECT", rej)
    f = Frame(x + 0.05, y + 0.48, w - 0.1, h - 0.85, lo_edge, hi_edge, 0, cnt.max() * 1.12)
    hist(s, f, draws, edges, "9FB3D1")
    box(s, f.x, f.bottom - 0.006, f.w, 0.012, fill=LINE)
    if J <= hi_edge:
        vref(s, f, crit, NAVY, w=0.022, dash=True)
        vref(s, f, J, BAR_REJ, w=0.05)
    else:
        vref(s, f, crit, NAVY, w=0.022, dash=True, top=f.y + 0.4)
        text(s, f.x + f.w - 1.9, f.y, 1.9, 0.3, f"observed J = {J:.0f} →", size=FS, bold=True, color=BAR_REJ, align="r")
    xlabels(s, f, [(v, f"{v:g}") for v in _nice(lo_edge, hi_edge)], w=0.7)


def slide_j_distribution(prs):
    df = pd.read_csv(R / "period_replication.csv")
    z = np.load(R / "j_distribution_draws.npz")
    s = new_slide(prs)
    header(s, "TEST · RESTORED FROM WEEK 3", "What the bootstrap decision looks like",
           "Bars: 1,999 bootstrap draws of J with loadings held fixed · dashed: 99% critical value · red: observed J (reject if right of dashed)", "")
    lab = {"jkv": "JKV 1970–2009", "tsy": "Treasury 1981–2026"}
    for r, pn in enumerate(("jkv", "tsy")):
        box(s, 0.67, 1.85 + r * 2.2, 12.0, 2.1, fill=WHITE, line=LINE, rounded=True)
        for c, d in enumerate((3, 4, 5)):
            row = df[(df.period == lab[pn]) & (df.d == d)].iloc[0]
            name = "JKV" if pn == "jkv" else "Treasury"
            _hist_plot(s, 0.85 + c * 3.95, 1.95 + r * 2.2, 3.7, 1.95, z[f"{pn}_d{d}"], row.J, row.critical_99,
                       f"{name}, d = {d}", bool(row.reject))
    conclusion_bar(s, 6.35, "Red line right of the dashed line = reject. **Only JKV d = 4 and d = 5 fail to reject.**")
    jk = df[df.period == "JKV 1970–2009"].set_index("d")
    notes(s,
          "这是第三周里的J分布图，按导师要求放回来。每个小图是在载荷固定的原假设下模拟1,999次得到的J的分布，虚线是99%临界值，红线是实际观测到的J，红线在虚线右边就拒绝。"
          f"JKV的d=3观测J是{jk.loc[3,'J']:.0f}，远在分布之外；d=4是{jk.loc[4,'J']:.0f}，落在分布中间，所以不拒绝。下面一行是1981到2026年的财政部数据，三个秩都拒绝。",
          "The week-3 J-distribution plot, restored. Each panel is J's bootstrap distribution with loadings fixed (1,999 draws), its 99% "
          f"critical value (dashed) and the observed J (red). JKV d = 3: J = {jk.loc[3,'J']:.0f}, far off the chart; JKV d = 4: "
          f"J = {jk.loc[4,'J']:.0f}, inside the null. Treasury 1981–2026 rejects at every rank.",
          "wk5/scripts/restored_wk3_figures.py; wk5/results/j_distribution_draws.npz; wk5/results/period_replication.csv")
    return s


# ------------------------------------------------------------------ sub-periods (week-4 card grid)
PERIOD_COLS = [("JKV", "1970–2009", "JKV 1970–2009"), ("JKV", "1977–2009", "JKV 1977–2009"),
               ("JKV", "1983–2009", "JKV 1983–2009"), ("JKV", "1990–2009", "JKV 1990–2009"),
               ("Treasury", "1990–2009", "Treasury 1990–2009"), ("Treasury", "1990–2026", "Treasury 1990–2026"),
               ("Treasury", "1981–2026", "Treasury 1981–2026"), ("Treasury", "2010–2026", "Treasury 2010–2026")]


def slide_periods(prs):
    df = pd.read_csv(R / "period_replication.csv").set_index(["period", "d"])
    s = new_slide(prs)
    header(s, "ROBUSTNESS · RESTORED FROM WEEK 3", "The same test across sub-periods",
           "Each card is a separate full test (own standardization, bandwidth and 1,999-draw bootstrap)", "")
    x0, cw, lw = 1.45, 1.4, 0.75
    xs = [x0 + j * cw + (0.12 if j >= 4 else 0) for j in range(8)]
    text(s, xs[0], 1.8, 4 * cw, 0.3, "JKV zero-coupon", size=FS, bold=True, color=TEAL, align="c")
    text(s, xs[4], 1.8, 4 * cw, 0.3, "Treasury par", size=FS, bold=True, color=NAVY, align="c")
    box(s, xs[3] - 0.05, 2.12, 2 * cw + 0.22, 3.72, line=TEAL, rounded=True, radius=0.04, line_w=2)
    text(s, xs[3], 5.86, 2 * cw + 0.12, 0.3, "shared 1990–2009 window", size=FS, bold=True, color=TEAL, align="c")
    for j, (_, yrs, key) in enumerate(PERIOD_COLS):
        text(s, xs[j], 2.18, cw - 0.1, 0.3, yrs, size=FS, bold=True, color=INK, align="c")
        T = int(df.loc[(key, 3), "T"])
        text(s, xs[j], 2.46, cw - 0.1, 0.3, f"T = {T}", size=FS, color=GREY, align="c")
    for i, d in enumerate((3, 4, 5)):
        y = 2.85 + i * 0.98
        text(s, 0.67, y, lw, 0.88, f"d = {d}", size=16, bold=True, color=NAVY, font="Georgia", anchor="m")
        for j, (_, _, key) in enumerate(PERIOD_COLS):
            r = df.loc[(key, d)]
            rej = bool(r.reject)
            box(s, xs[j], y, cw - 0.1, 0.88, fill=REJ_FILL if rej else OK_FILL, rounded=True, radius=0.1)
            text(s, xs[j], y + 0.06, cw - 0.1, 0.34, "REJECT" if rej else "NO REJECT", size=FS, bold=True,
                 color=REJ_TEXT if rej else OK_TEXT, align="c")
            text(s, xs[j], y + 0.44, cw - 0.1, 0.34, f"J/crit {r.J / r.critical_99:.2f}", size=FS, color=INK, align="c")
    rej = df.reset_index().groupby("d").reject.agg(["sum", "size"])
    shared = df.reset_index()
    a = shared[shared.period == "JKV 1990–2009"].set_index("d").reject
    b = shared[shared.period == "Treasury 1990–2009"].set_index("d").reject
    same = bool((a == b).all())
    conclusion_bar(s, 6.3, f"**d = 3 rejects in {rej.loc[3, 'sum']} of {rej.loc[3, 'size']} samples, d = 4 in {rej.loc[4, 'sum']} of "
                           f"{rej.loc[4, 'size']}.** " + ("Where they overlap, **JKV and Treasury agree at every rank.**" if same else
                                                        "Where they overlap, JKV and Treasury differ at some rank."))
    notes(s,
          "这是第三周里“不同时间段复现”那一页，按导师要求用现在的数据重做，版式和第四周的主结果页一样。每张卡片是一次独立的完整检验，红色是拒绝固定载荷，绿色是不拒绝，下面是J和99%临界值的比例。"
          f"d=3在{rej.loc[3,'size']}个样本里有{rej.loc[3,'sum']}个拒绝，d=4有{rej.loc[4,'sum']}个拒绝。JKV只要去掉1970年代前期，d=4就拒绝。"
          "绿框里是两套数据重叠的1990到2009年，JKV和财政部在三个秩上的结论完全一样，说明结论不取决于数据来源。财政部2010到2026年只有200个月，d=4和d=5不拒绝，样本短、功效低。",
          "The week-3 sub-period slide, rebuilt in the week-4 card style. Each card is a separate full test: red rejects fixed loadings, "
          f"green does not; the ratio is J over its 99% critical value. d = 3 rejects in {rej.loc[3,'sum']} of {rej.loc[3,'size']} samples, "
          f"d = 4 in {rej.loc[4,'sum']} of {rej.loc[4,'size']}. In the outlined shared window (1990–2009) JKV and Treasury agree at every "
          "rank. Treasury 2010–2026 (200 months) does not reject d = 4 or 5: a short, low-power sample.",
          "wk5/scripts/restored_wk3_figures.py; wk5/results/period_replication.csv")
    return s


# ------------------------------------------------------------------ the 1970s (two slides)
def slide_1970s_ab(prs):
    sw = pd.read_csv(R / "jkv_puzzle_sweep.csv")
    s4 = sw[sw.d == 4].sort_values("start_year")
    ratio = (s4.J / s4.critical_99).to_numpy()
    years = s4.start_year.to_numpy()
    cross = int(years[ratio > 1].min())
    sh = pd.read_csv(R / "jkv_1970s_shares.csv").set_index("period")
    e = sh.loc["1970–76"]
    s = new_slide(prs)
    header(s, "WEEK 5 · THE 1970s (1 OF 2)", "Start the JKV sample after 1976 and fixed four factors are rejected",
           "JKV, d = 4, every sample ends in 2009-12. Left: one full test per start year. Right: where the fixed model's misfit sits", "")
    box(s, 0.67, 1.85, 7.45, 3.02, fill=WHITE, line=LINE, rounded=True)
    text(s, 0.9, 1.97, 7.0, 0.3, "J / 99% CRITICAL VALUE, BY SAMPLE START YEAR", size=FS, bold=True, color=TEAL)
    f = Frame(1.5, 2.35, 6.35, 1.75, years[0] - 0.5, years[-1] + 0.5, 0, 3.5)
    grid(s, f, [0, 1, 2, 3])
    for yv, r in zip(years, ratio):
        bar(s, f, yv - 0.34, yv + 0.34, r, BAR_REJ if r > 1 else BAR_OK)
    href(s, f, 1.0, NAVY)
    text(s, f.X(years[0] - 0.4), f.Y(1.0) - 0.38, 3.2, 0.3, "reject above this line", size=FS, bold=True, color=NAVY)
    xlabels(s, f, [(yv, str(yv)) for yv in years if yv % 2 == 0], w=0.7)
    swatch(s, 1.0, 4.47, BAR_REJ, "rejects fixed loadings")
    swatch(s, 4.0, 4.47, BAR_OK, "does not reject", w=2.0)

    box(s, 8.3, 1.85, 4.37, 3.02, fill=WHITE, line=LINE, rounded=True)
    text(s, 8.52, 1.97, 4.0, 0.3, "SHARE OF 1970–2009 (%)", size=FS, bold=True, color=TERRA)
    f2 = Frame(9.15, 2.4, 3.3, 1.7, 0, 3, 0, 80)
    grid(s, f2, [0, 40, 80])
    for i, per_ in enumerate(sh.index):
        for k, (col, c) in enumerate((("months_share", BAR_OK), ("rss_share", BAR_REJ))):
            v = sh.loc[per_, col] * 100
            x0 = i + 0.14 + k * 0.37
            bar(s, f2, x0, x0 + 0.34, v, c)
            text(s, f2.X(x0) - 0.15, f2.Y(v) - 0.3, f2.X(x0 + 0.34) - f2.X(x0) + 0.3, 0.28, f"{v:.0f}", size=FS,
                 bold=True, color=INK, align="c")
    xlabels(s, f2, [(0.5, "70–76"), (1.5, "77–82"), (2.5, "83–09")], w=1.05)
    swatch(s, 8.55, 4.47, BAR_OK, "months", w=1.2)
    swatch(s, 10.0, 4.47, BAR_REJ, "misfit (RSS)", w=2.0)
    logic_strip(s, [
        ("The puzzle.", "Full-sample JKV **does not reject** fixed four factors, yet 1980–2009 **does.**"),
        ("The test.", f"Rerun it {len(years)} times, moving only the start year (left); measure where the misfit sits (right)."),
        ("The answer.", f"It flips **exactly when 1970–76 leaves** the sample: {e.months_share:.0%} of the months, "
                        f"**{e.rss_share:.0%} of the misfit.**")])
    conclusion_bar(s, 6.3, f"**Start in {cross} or later and fixed loadings are rejected.** 1970–76 is only {e.months_share:.0%} of the months "
                           f"but **{e.rss_share:.0%} of the misfit.**")
    notes(s,
          f"这一页回答“1970年代到底怎么回事”。左图：同样到2009年结束，只改变样本开始的年份，每根柱子是一次完整的检验。柱子超过虚线就是拒绝固定四因子。"
          f"1970到1976年开始的样本都不拒绝（灰色），从{cross}到{int(years[-1])}年开始的样本全部拒绝（红色）。"
          f"右图：1970到1976年只占{e.months_share:.0%}的月份，却贡献了固定四因子模型{e.rss_share:.0%}的残差平方和，是固定模型拟合最差的一段。下一页解释为什么拟合差反而让检验不拒绝。",
          f"What happens in the 1970s. Left: same end date, only the start year changes; each bar is a full test and a bar above the "
          f"dashed line rejects fixed four factors. Starts in 1970–76 do not reject (grey); every start from {cross} to {int(years[-1])} rejects (red). "
          f"Right: 1970–76 is {e.months_share:.0%} of the months but {e.rss_share:.0%} of the fixed model's misfit. The next slide explains why "
          "that misfit stops the test from rejecting.",
          "wk5/results/jkv_puzzle_sweep.csv; wk5/results/jkv_1970s_shares.csv; wk5/scripts/jkv_1970s_evidence.py")
    return s


def slide_1970s_cd(prs):
    mm = pd.read_csv(R / "jkv_1970s_monthly_misfit.csv", parse_dates=["date"])
    q = mm.set_index("date").rss.resample("QE").mean()
    nd = pd.read_csv(R / "jkv_1970s_null_draws.csv")
    obs = pd.read_csv(R / "jkv_1970s_null_obs.csv").set_index("sample")
    ctrl = pd.read_csv(R / "jkv_puzzle_controls.csv").set_index("spec")
    bw, sc = ctrl.loc["1980-2009, 1970 T*h in months"], ctrl.loc["1980-2009, 1970-2009 moments"]
    o70, o80 = obs.loc["1970–2009"], obs.loc["1980–2009"]
    s = new_slide(prs)
    header(s, "WEEK 5 · THE 1970s (2 OF 2)", "The 1970s misfit is history, and the bootstrap reads it as noise",
           "JKV, d = 4. Left: the fixed model's misfit by quarter. Right: J's bootstrap null starting in 1970 vs 1980", "")
    box(s, 0.67, 1.85, 5.9, 3.02, fill=WHITE, line=LINE, rounded=True)
    text(s, 0.9, 1.97, 5.5, 0.3, "FIXED 4-FACTOR MISFIT BY QUARTER", size=FS, bold=True, color=TEAL)
    yr = lambda ts: ts.year + (ts.month - 0.5) / 12
    f = Frame(0.95, 2.35, 5.35, 1.75, 1970, 2010, 0, q.max() * 1.12)
    for sp0, sp1, col, lab in ((1970.0, 1977.0, TERRA, "1970–76"), (1979.75, 1982.85, "5E6878", "Volcker")):
        alpha(box(s, f.X(sp0), f.y, f.X(sp1) - f.X(sp0), f.h, fill=col), 16)
        text(s, f.X(sp0) + 0.03, f.y + 0.03, 1.2, 0.28, lab, size=FS, bold=True, color=col)
    step = 0.25
    for ts, v in q.items():
        x1 = yr(ts) + 0.125
        bar(s, f, x1 - step, x1 - step * 0.15, v, BLUE)
    box(s, f.x, f.bottom - 0.006, f.w, 0.012, fill=LINE)
    xlabels(s, f, [(y_, str(y_)) for y_ in (1970, 1980, 1990, 2000, 2010)], w=0.7)
    text(s, 0.9, 4.5, 5.5, 0.3, "taller = the fixed four factors fit worse", size=FS, color=GREY)

    box(s, 6.77, 1.85, 5.9, 3.02, fill=WHITE, line=LINE, rounded=True)
    text(s, 7.0, 1.97, 5.5, 0.3, "BOOTSTRAP NULL OF J", size=FS, bold=True, color=TERRA)
    edges = np.linspace(0, 110, 45)
    c80, _ = np.histogram(nd["1980–2009"], edges)
    c70, _ = np.histogram(nd["1970–2009"], edges)
    f2 = Frame(7.0, 2.35, 3.25, 1.75, 0, 110, 0, max(c80.max(), c70.max()) * 1.1)
    hist(s, f2, nd["1980–2009"], edges, BLUE_LT, 85)
    hist(s, f2, nd["1970–2009"], edges, "E7B3A2", 85)
    box(s, f2.x, f2.bottom - 0.006, f2.w, 0.012, fill=LINE)
    for o, col in ((o80, "2456A6"), (o70, BAR_REJ)):
        vref(s, f2, o.critical_99, col, w=0.022, dash=True)
        vref(s, f2, o.J, col, w=0.05)
    xlabels(s, f2, [(v, str(v)) for v in (0, 25, 50, 75, 100)], w=0.6)
    text(s, 10.45, 2.3, 2.1, 0.95, [[("Start 1980", {"bold": True, "color": "2456A6"})],
                                   [(f"J {o80.J:.0f} > crit {o80.critical_99:.0f}", {})],
                                   [("REJECT", {"bold": True, "color": REJ_TEXT})]], size=FS, color=INK)
    text(s, 10.45, 3.35, 2.1, 0.95, [[("Start 1970", {"bold": True, "color": BAR_REJ})],
                                   [(f"J {o70.J:.0f} < crit {o70.critical_99:.0f}", {})],
                                   [("NO REJECT", {"bold": True, "color": OK_TEXT})]], size=FS, color=INK)
    text(s, 7.0, 4.5, 5.5, 0.3, "solid = observed J · dashed = 99% critical value", size=FS, color=GREY)
    logic_strip(s, [
        ("The misfit is history.", "The fixed model fits worst in **the 1970s inflation and the Volcker years** (left)."),
        ("The bootstrap reuses it.", f"Null data are built from these residuals, so **the bar moves up** "
                                     f"(median {o80.null_median:.0f} → {o70.null_median:.0f})."),
        ("So the test loses power.", f"J rises only {o80.J:.0f} → {o70.J:.0f}, **below the new critical value "
                                     f"{o70.critical_99:.0f}**: no rejection.")])
    conclusion_bar(s, 6.3, f"The bar rises ({o80.null_median:.0f} → {o70.null_median:.0f}) faster than J ({o80.J:.0f} → {o70.J:.0f}): "
                           "**lost power, not evidence for fixed loadings.**")
    notes(s,
          "左图：固定四因子模型逐月的拟合误差（12个月平均）。误差集中在70年代中期的高通胀和沃尔克时期。按老师的说法，这不是数据差，而是那段历史留下的痕迹：曲线形状变化大，可能需要更多因子。"
          f"右图：Su-Wang的bootstrap用这些残差生成原假设下的数据。从1980年开始（蓝色），观测J是{o80.J:.0f}，超过临界值{o80.critical_99:.0f}，拒绝；"
          f"加进1970到1976年以后（红色），原假设分布整体右移，中位数从{o80.null_median:.0f}升到{o70.null_median:.0f}，临界值升到{o70.critical_99:.0f}，"
          f"而观测J只升到{o70.J:.0f}，于是不拒绝。所以全样本不拒绝是功效下降，不是固定载荷成立。"
          f"另外两个技术原因已经排除：用1970年样本的带宽，1980年样本仍拒绝（p={bw.p:.4f}）；用1970到2009年的均值方差标准化，也仍拒绝（p≤{max(sc.p, 0.0001):.4f}）。",
          "Left: the fixed four-factor model's misfit by month; it sits in the mid-1970s inflation and the Volcker years, which the "
          "advisor reads as history, not bad data. Right: the bootstrap builds its null from those residuals. Starting in 1980 (blue), "
          f"J = {o80.J:.0f} exceeds its critical value {o80.critical_99:.0f}: reject. Adding 1970–76 (red) shifts the null right (median "
          f"{o80.null_median:.0f} → {o70.null_median:.0f}, critical {o70.critical_99:.0f}) while J rises only to {o70.J:.0f}: no reject. "
          f"Ruled out: the 1970 bandwidth (p = {bw.p:.4f}) and 1970–2009 scaling (p ≤ {max(sc.p, 0.0001):.4f}) still reject on 1980–2009.",
          "wk5/results/jkv_1970s_monthly_misfit.csv; wk5/results/jkv_1970s_null_draws.csv; wk5/results/jkv_1970s_null_obs.csv; "
          "wk5/results/jkv_puzzle_controls.csv")
    return s


# ------------------------------------------------------------------ break-scan timeline (week-4 style, longer)
SCAN_ROWS = [("jkv", 3, "JKV · d = 3"), ("jkv", 4, "JKV · d = 4"), ("jkv", 5, "JKV · d = 5"),
             ("treasury_cmt", 3, "Treasury · d = 3"), ("treasury_cmt", 4, "Treasury · d = 4"),
             ("treasury_cmt", 5, "Treasury · d = 5")]


def _year(iso):
    return int(iso[:4]) + (int(iso[5:7]) - 0.5) / 12


def _segments(ds, d, suffix):
    return json.loads((R / f"multibreak_{ds}_d{d}{suffix}.json").read_text())


def _n_breaks(suffix):
    return sum(1 for ds, d, _ in SCAN_ROWS for g in _segments(ds, d, suffix)["segments"]
               if g["break_date"] and not g["rejected_at_min_window"])


def slide_scan_timeline(prs, suffix="_mw60_restart60", appendix=False):
    restart = suffix.split("restart")[1] if "restart" in suffix else "100"
    week4 = suffix == ""
    s = new_slide(prs)
    if week4:
        header(s, "APPENDIX · BREAK SCAN, EARLIER RULE",
               "The earlier rule: same d = 4 date for Volcker, and a d = 5 break at 1982-12",
               "Week-4 rule: 100-month windows, no retreat, 100-month restart. Grey bars: undated edge breaks; ticks: dated breaks", "")
    elif appendix:
        header(s, "APPENDIX · BREAK SCAN, 12-MONTH RESTART",
               f"A 12-month restart finds {_n_breaks(suffix)} breaks instead of {_n_breaks('_mw60_restart60')}",
               "Same scan, but after each break testing restarts at 12 months (the meeting's example). Bars: stable stretches; ticks: breaks", "")
    else:
        header(s, "BREAK SCAN · RESULTS", "Where the fixed-loading structure breaks",
               "Each bar = a stretch where fixed loadings hold; dark/light only alternate to separate neighbours. Navy tick = break month", "")
    box(s, 0.67, 1.85, 12.0, 4.3, fill=WHITE, line=LINE, rounded=True)
    X0, X1, Y0, Y1 = 2.75, 12.4, 1970.0, 2027.0
    xp = lambda yr: X0 + (yr - Y0) / (Y1 - Y0) * (X1 - X0)
    top, rh, gap = 2.42, 0.52, 0.1
    bottom = top + len(SCAN_ROWS) * rh + gap
    for yr in range(1970, 2028):
        major = yr % 5 == 0
        box(s, xp(yr) - 0.01, top - 0.02, 0.02, bottom - top,
            fill="C3CAD5" if yr % 10 == 0 else ("D6DBE3" if major else "E9ECF1"))
        box(s, xp(yr) - 0.008, 2.25, 0.016, 0.12 if major else 0.08, fill=GREY)
        if major:
            text(s, xp(yr) - 0.35, 1.95, 0.7, 0.28, str(yr), size=FS if yr % 10 == 0 else 12, bold=yr % 10 == 0,
                 color=GREY if yr % 10 == 0 else "9AA3B2", align="c")
    edges = 0
    for i, (ds, d, label) in enumerate(SCAN_ROWS):
        y = top + i * rh + (gap if i >= 3 else 0)
        j = _segments(ds, d, suffix)
        end = _year(j["spec"]["sample"][1])
        text(s, 0.85, y + 0.2, 1.85, 0.3, label, size=FS, bold=True, color=NAVY, anchor="m")
        brks = []
        for k, g in enumerate(j["segments"]):
            a0 = _year(g["start_date"])
            b0 = _year(g["break_date"]) if g["break_date"] else end
            edge = bool(g["rejected_at_min_window"])
            edges += edge
            box(s, xp(a0) + 0.006, y + 0.26, max(xp(b0) - xp(a0) - 0.012, 0.02), 0.2,
                fill="C9CDD4" if edge else SEG[k % 2], rounded=True, radius=0.5)
            if g["break_date"] and not edge:
                brks.append(b0)
        for b0 in brks:
            box(s, xp(b0) - 0.016, y + 0.2, 0.032, 0.32, fill=NAVY)
        clusters = []
        for b0 in brks:
            if clusters and xp(b0) - xp(clusters[-1][-1]) < 0.42:
                clusters[-1].append(b0)
            else:
                clusters.append([b0])
        merged = True
        while merged:
            merged = False
            for k in range(len(clusters) - 1):
                ca, cb = clusters[k], clusters[k + 1]
                need = 0.19 * (len(ca) + len(cb)) + 0.06
                if (xp(np.mean(cb)) - xp(np.mean(ca))) < need:
                    clusters[k:k + 2] = [ca + cb]
                    merged = True
                    break
        for c in clusters:
            lab = "/".join("'" + str(int(b))[2:] for b in c)
            wl = 0.38 * len(c) + 0.1
            text(s, xp(np.mean(c)) - wl / 2, y - 0.04, wl, 0.22, lab, size=12, bold=True, color=NAVY, align="c")
    box(s, 0.85, top + 3 * rh + gap / 2 - 0.005, 11.6, 0.01, fill=LINE)
    ly = bottom + 0.06
    box(s, 0.9, ly + 0.09, 0.3, 0.16, fill=SEG[0], rounded=True, radius=0.5)
    box(s, 1.22, ly + 0.09, 0.3, 0.16, fill=SEG[1], rounded=True, radius=0.5)
    text(s, 1.6, ly, 3.9, 0.34, "stable stretch: dark, light, dark…", size=FS, color=INK, anchor="m")
    box(s, 5.75, ly + 0.03, 0.03, 0.28, fill=NAVY)
    text(s, 5.86, ly, 2.6, 0.34, "break, labelled '81 = 1981", size=FS, color=INK, anchor="m")
    box(s, 8.6, ly + 0.09, 0.3, 0.16, fill="C9CDD4", rounded=True, radius=0.5)
    text(s, 8.98, ly, 1.9, 0.34, "undated edge", size=FS, color=INK, anchor="m")
    text(s, 10.55, ly, 2.05, 0.34, "ticks: every year", size=FS, color=GREY, anchor="m")
    old = sum(g["rejected_at_min_window"] for ds in ("jkv", "treasury", "treasury_cmt") for d in (3, 4, 5)
              for g in _segments(ds, d, "")["segments"])
    nb = _n_breaks(suffix)
    if week4:
        conclusion_bar(s, 6.3, "**JKV d = 4 breaks at 1981-08 under every rule.** This rule also adds d = 5 at 1982-12, "
                               "just after the Fed dropped M1 targeting.")
    elif appendix:
        conclusion_bar(s, 6.3, "**Restart at 12 months and false breaks pile up**, one every 2–3 years: short windows are weak, "
                               "and each extra month is another 1% test.")
    else:
        conclusion_bar(s, 6.3, f"**{nb} breaks, all dated** (old rule: {old} undated). "
                               "**d = 4: few breaks, each near a Fed turning point.**")
    d4j = [g["break_date"][:7] for g in _segments("jkv", 4, suffix)["segments"] if g["break_date"]]
    d4t = [g["break_date"][:7] for g in _segments("treasury_cmt", 4, suffix)["segments"] if g["break_date"]]
    notes(s,
          ("附录：第四周原来的断点规则（100个月窗口、不往回退、断点后也等满100个月）。灰色段是第一个窗口就拒绝、没有可信日期的边界断点。"
           "和沃尔克时期对比：JKV的d=4在所有规则下都是1981-08，新旧一样；这个旧规则下d=5在1982-12有一个断点，正好在1982年10月美联储放弃货币总量目标之后两个月，"
           "新规则下这个断点没有出现，因为60个月的首段在1970年代就找到了第一个断点，后面整条链前移。所以新规则在沃尔克时期并不更吻合，正文用新规则是因为日期都可信、断点少。"
           if week4 else
           "附录：断点后从12个月就重新开始检验时的结果。断点明显变多，几乎每两三年一个：12个月的窗口几乎没有功效，而逐月检验相当于做很多次1%的检验，即使结构没变也会碰到假断点。所以正文用60个月。"
           if appendix else
           f"这是正文的断点扫描：60个月窗口，第一个窗口就拒绝时往回退，断点之后同样从60个月重新开始。上面三行是JKV，下面三行是1981到2026年的财政部数据；每一条是一段稳定期，深浅交替区分前后段；深蓝竖线是断点，上面标年份。"
           f"一共{nb}个断点，没有日期的{edges}个（旧规则下有{old}个）。d=4的断点：JKV是{'、'.join(d4j)}；财政部是{'、'.join(d4t)}。下一页把它们和附近的政策事件对照。"),
          ("Appendix: the week-4 rule (100-month windows, no retreat, 100 months after a break); grey stretches are undated edge breaks. "
           "Against the Volcker era: JKV d = 4 breaks at 1981-08 under every rule; this rule also gives a d = 5 break at 1982-12, two "
           "months after the Fed ended M1 targeting in October 1982, which the new rule does not find because its 60-month first window "
           "already breaks in the 1970s and shifts the chain. The new rule is not closer to the Volcker dates; it is used because every "
           "date is credible and breaks are few."
           if week4 else
           "Appendix: the same scan with testing restarting at 12 months after each break. Breaks become frequent, about every two or "
           "three years: 12-month windows have almost no power, and testing month after month at 1% adds false breaks. The main slides use 60."
           if appendix else
           f"The main break scan: 60-month windows, retreat when the first window rejects, and again 60 months after each break. Top three "
           f"rows JKV, bottom three Treasury 1981–2026; each bar is a stable stretch, each tick a break with its year. {nb} dated breaks, "
           f"{edges} undated (the old rule left {old}). d = 4 breaks, JKV: {', '.join(d4j)}; Treasury: {', '.join(d4t)}. The next slide matches them to events."),
          f"wk5/results/multibreak_*{suffix}.json; wk5/scripts/segmented_scan.py")
    return s


# ------------------------------------------------------------------ 60 vs 100 months (table)
def slide_scan_compare(prs):
    rows = [(ds, name, d) for ds, name in (("jkv", "JKV"), ("treasury_cmt", "Treasury 81–26"), ("treasury", "Treasury 90–26"))
            for d in (3, 4, 5)]
    yrs = lambda ds, d, suf: [g["break_date"][:4] for g in _segments(ds, d, suf)["segments"]
                              if g["break_date"] and not g["rejected_at_min_window"]]
    table = []
    for ds, name, d in rows:
        a, b = yrs(ds, d, "_mw60_restart12"), yrs(ds, d, "_mw100_restart12")
        kind = "same" if a == b else ("first" if a[1:] == b[1:] or a[1:] == b or b[1:] == a else "chain")
        table.append((name, d, a, b, kind))
    n_same = sum(t[4] == "same" for t in table)
    n_first = sum(t[4] == "first" for t in table)
    chain = [f"{t[0]} d = {t[1]}" for t in table if t[4] == "chain"]
    s = new_slide(prs)
    header(s, "WEEK 5 · BREAK SCAN, 60 VS 100 MONTHS",
           f"60 or 100 months first: {n_same + n_first} of {len(table)} rows agree after the first break",
           "Break years with a 60- and a 100-month first window (both with retreat and a 12-month restart); red = not in the other list", "")
    x = [0.67, 2.85, 7.15, 11.45]
    w = [2.15, 4.25, 4.25, 1.2]
    for xi, wi, hd in zip(x, w, ["PANEL · RANK", "60-MONTH FIRST WINDOW", "100-MONTH FIRST WINDOW", ""]):
        text(s, xi + 0.1, 1.85, wi, 0.3, hd, size=FS, bold=True, color=TEAL)
    labels = {"same": ("SAME", False), "first": ("1ST ONLY", True), "chain": ("SHIFTS", True)}
    for i, (name, d, a, b, kind) in enumerate(table):
        rh = 0.62 if max(len(a), len(b)) > 12 else 0.36
        if i == 0:
            y = 2.2
        box(s, 0.67, y, 12.0, rh, fill=WHITE, line=LINE, rounded=True, radius=0.15 if rh < 0.5 else 0.08)
        text(s, x[0] + 0.12, y, w[0], rh, f"{name}, d = {d}", size=FS, bold=True, color=NAVY, anchor="m")
        for xi, wi, mine, other in ((x[1], w[1], a, b), (x[2], w[2], b, a)):
            runs = [("'" + yv[2:] + " ", {"bold": yv not in other, "color": REJ_TEXT if yv not in other else INK}) for yv in mine]
            text(s, xi + 0.05, y, wi, rh, [runs] if runs else "none", size=FS, color=INK, anchor="m")
        lab, bad = labels[kind]
        pill(s, x[3] + 0.02, y + (rh - 0.3) / 2, 1.15, 0.3, lab, bad)
        y += rh + 0.05 + (0.08 if i in (2, 5) else 0)
    conclusion_bar(s, 6.3, f"**{n_same} of {len(table)} rows give the same break years**, {n_first} "
                           f"{'differs' if n_first == 1 else 'differ'} only in the first break. "
                           f"{', '.join(chain[:-1]) + ' and ' + chain[-1] if len(chain) > 1 else ''.join(chain)}: a different first break shifts the rest.")
    notes(s,
          "这一页回答导师的问题：初始窗口用60个月还是100个月，结果有没有区别。每一行列出两种做法下断点的年份，红色粗体是另一边没有的年份。"
          f"9行里{n_same}行断点年份完全一样（按月份看，个别断点会差几个月），{n_first}行只有第一个断点不同，后面全部一样。"
          f"{'、'.join(chain)}不一样：60个月的窗口让第一个断点落在更早的位置，后面每一段都从不同的位置开始，整条链跟着移动。"
          "老师说理论上不会有区别，大部分情况确实如此；区别只来自第一个断点。",
          f"Does the first window matter? Each row lists the break years under a 60- and a 100-month first window; red years are "
          f"missing from the other list. {n_same} of {len(table)} rows give identical break years (a few dates differ by a month or two) and {n_first} differ only in their first break. "
          f"{', '.join(chain)} differ throughout: a different first break makes every later segment start elsewhere. As the "
          "advisor expected, the choice mostly does not matter; any difference starts at the first break.",
          "wk5/results/multibreak_*_mw60_restart12.json; wk5/results/multibreak_*_mw100_restart12.json")
    return s
