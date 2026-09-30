"""Insert two data slides (overview with tenor limits, coverage timeline) after slide 2 of the base deck; other slides untouched.

Usage: python3 build_data_slides.py BASE.pptx OUT.pptx
Every coverage date was re-verified against the official source by verify_data_sources.py.
"""
import sys

from pptx import Presentation

from deck_style import (GREY, INK, LINE, MIST, NAVY, TEAL, TERRA, WHITE, box, header, move_slide, new_slide,
                        notes, text)

OVERVIEW = [
    ("JKV · CRSP Fama–Bliss", TEAL, [
        ("Type", "zero-coupon yields"),
        ("Built", "forward rates bootstrapped from bond prices; no curve fitted"),
        ("Coverage", "1970-01 – 2009-12 (fixed research file)"),
        ("Tenors", "17: 3M–10Y, none missing")]),
    ("U.S. Treasury par curve (CMT)", NAVY, [
        ("Type", "par yields on coupon bonds"),
        ("Built", "curve through the newest bills, notes and bonds; method changed 2021-12"),
        ("Coverage", "treasury.gov 1990 →; spliced archive back to 1981-09"),
        ("Tenors", "8 complete (3M–10Y) out of up to 14")]),
    ("Federal Reserve GSW", TERRA, [
        ("Type", "zero-coupon yields from a fitted model"),
        ("Built", "Svensson (6 parameters) since 1980, Nelson–Siegel before"),
        ("Coverage", "1961 →; 10Y only from 1971"),
        ("Tenors", "any maturity ≥ 1Y; unreliable below 1Y")]),
]


def slide_overview(prs):
    s = new_slide(prs)
    header(s, "DATA", "Three data sources, how they differ, and their tenor limits",
           "All analyses use JKV and the U.S. Treasury curve; the Fed's fitted GSW curve was last week's baseline and is retired", "03")
    for j, (name, color, rows) in enumerate(OVERVIEW):
        x = 0.67 + j * 4.1
        box(s, x, 1.85, 3.9, 2.55, fill=WHITE, line=LINE, rounded=True)
        box(s, x, 1.85, 3.9, 0.42, fill=color, rounded=True, radius=0.12)
        text(s, x, 1.85, 3.9, 0.42, name, size=11, bold=True, color=WHITE, align="c", anchor="m")
        for i, (lab, val) in enumerate(rows):
            y = 2.4 + i * 0.49
            text(s, x + 0.2, y, 0.95, 0.45, lab.upper(), size=7.75, bold=True, color=GREY, anchor="m")
            text(s, x + 1.1, y, 2.65, 0.45, val, size=9.75, color=INK, anchor="m")
    box(s, 0.67, 4.55, 12.0, 1.75, fill="EEF4F2", rounded=True, radius=0.06)
    text(s, 0.9, 4.65, 6, 0.26, "TENOR LIMITATIONS AND HOW THEY ARE HANDLED", size=8.25, bold=True, color=TEAL)
    text(s, 0.9, 4.95, 11.55, 1.85, [
        [("Treasury: ", {"bold": True}), ("only 3M, 6M, 1Y, 2Y, 3Y, 5Y, 7Y and 10Y exist over the whole sample. 1M starts in 2001, "
                                          "2M/4M/1.5M after 2018, 20Y is missing 1987–93 and 30Y 2002–06. These are dropped, never "
                                          "interpolated or filled, so the Treasury panels have N = 8.", {})],
        [("JKV: ", {"bold": True}), ("17 tenors with no gaps, but nothing beyond 10Y and no data after 2009.", {})],
        [("Consequence: ", {"bold": True}), ("the two grids differ (JKV has 9M, 15M, 18M, 21M, 30M, 4Y, 6Y, 8Y, 9Y; Treasury does not), "
                                            "so results are compared side by side, never pooled. Zero-coupon (JKV) and par (Treasury) "
                                            "yields are different objects too. N = 8 costs power; the small-N simulation covers it.", {})],
    ], size=10, spacing_after=5)
    notes(s,
          "这一页简要介绍三套数据的区别，以及期限上的局限。JKV是CRSP的未平滑Fama–Bliss零息收益率，从国债价格直接剥离，17个期限没有缺失，"
          "但只到10年期，而且2009年就结束了。财政部par曲线是官方的附息债收益率，官网从1990年开始，用存档可以拼接回1981年9月；"
          "它的问题是期限不全：只有3个月到10年的8个期限全程都有，1个月2001年才开始，2个月、4个月、1.5个月2018年以后才有，"
          "20年期1987到1993年停发，30年期2002到2006年停发。我们把这些不全的期限去掉，不做插值或补值，所以财政部面板只有8个期限。"
          "美联储GSW是模型拟合的零息曲线，任何一年以上的期限都能算，但一年以下不可靠；它是上周的基准数据，现在已经不再使用。"
          "后果是两套数据的期限网格不同，零息和par也不是同一个量，所以结果分别报告、互相印证，不混在一起；只有8个期限会降低功效，小N仿真专门检查了这一点。",
          "A brief comparison of the three sources and their tenor limits. JKV is CRSP's unsmoothed Fama–Bliss zero-coupon panel "
          "bootstrapped from bond prices, with 17 complete tenors but nothing beyond 10 years and no data after 2009. The Treasury par "
          "curve is the official coupon-bond curve, on treasury.gov from 1990 and spliced from its archive back to September 1981. Its "
          "tenors are incomplete: only the eight from 3 months to 10 years exist throughout; 1M starts in 2001, 2M/4M/1.5M after 2018, "
          "20Y is missing in 1987–93 and 30Y in 2002–06. Those are dropped rather than interpolated, so the Treasury panels have N = 8. "
          "The Fed's GSW curve is a fitted zero curve available at any maturity above one year but unreliable below it; it was last "
          "week's baseline and is no longer used. The grids differ and zero and par yields are different objects, so results are reported side by side, "
          "not pooled; N = 8 lowers power, which the small-N simulation checks.",
          "references/关于收益率曲线数据.docx; references/JKV2014-data/readme.jkv.txt; treasury.gov Yield Curve Methodology; "
          "wk4/results/data_verification.txt")
    return s

X0, X1, Y0, Y1 = 2.95, 8.35, 1960.0, 2027.0


def xpos(year):
    return X0 + (year - Y0) / (Y1 - Y0) * (X1 - X0)


def bar(slide, y, start, end, fill, label=None, label_color=WHITE):
    box(slide, xpos(start), y, xpos(end) - xpos(start), 0.26, fill=fill, rounded=True, radius=0.3)
    if label:
        text(slide, xpos(start) + 0.07, y, xpos(end) - xpos(start) - 0.1, 0.26, label, size=7.75, bold=True,
             color=label_color, anchor="m")


def slide_coverage(prs):
    s = new_slide(prs)
    header(s, "DATA COVERAGE AND USE", "Official availability and use of the three sources",
           "One bar per source; shades show where a series is spliced or has fewer maturities",
           "02b")
    box(s, 0.67, 1.85, 7.95, 4.3, fill=WHITE, line=LINE, rounded=True)
    rows = [
        ("JKV Fama–Bliss", "zero-coupon · 17 maturities",
         [(1970.0, 2010.0, TEAL, "1970-01 – 2009-12", WHITE)],
         [(TEAL, "fixed research file (JAE archive)")]),
        ("U.S. Treasury par / CMT", "par · 8 maturities used",
         [(1962.0, 1981.67, "C9D1E0", "4 maturities", NAVY), (1981.67, 1990.0, "7D8FB3", "all 8", WHITE),
          (1990.0, 2026.75, NAVY, "treasury.gov, 1990-01-02 →", WHITE)],
         [("C9D1E0", "1962–81: 1Y, 3Y, 5Y, 10Y (archive)"), ("7D8FB3", "1981-09 – 1989: all 8 (archive)"),
          (NAVY, "1990 →: treasury.gov")]),
        ("Federal Reserve GSW", "zero-coupon · fitted curve",
         [(1961.45, 1971.6, "F0D5C9", "≤ 7Y", TERRA), (1971.6, 2026.75, TERRA, "1Y–10Y from 1971-08 (30Y from 1985)", WHITE)],
         [("F0D5C9", "1961–71: up to 7Y"), (TERRA, "1971 →: 1Y–10Y and longer")]),
    ]
    for i, (name, meta, bars, legend) in enumerate(rows):
        y = 2.2 + i * 1.2
        text(s, 0.88, y - 0.03, 2.05, 0.28, name, size=10.5, bold=True, color=NAVY)
        text(s, 0.88, y + 0.26, 2.05, 0.24, meta, size=8.5, color=GREY)
        for start, end, fill, label, fg in bars:
            box(s, xpos(start), y, xpos(end) - xpos(start), 0.32, fill=fill, rounded=True, radius=0.3)
            text(s, xpos(start) + 0.07, y, xpos(end) - xpos(start) - 0.1, 0.32, label, size=8, bold=True, color=fg, anchor="m")
        lx = X0
        for fill, lab in legend:
            box(s, lx, y + 0.47, 0.13, 0.13, fill=fill, rounded=True, radius=0.3)
            text(s, lx + 0.18, y + 0.42, 1.95, 0.24, lab, size=7.5, color=GREY, anchor="m")
            lx += 1.83
    axis_y = 5.72
    box(s, X0, axis_y, X1 - X0, 0.01, fill=LINE)
    for yr in range(1960, 2030, 10):
        box(s, xpos(yr), axis_y - 0.04, 0.01, 0.08, fill=GREY)
        text(s, xpos(yr) - 0.3, axis_y + 0.06, 0.6, 0.2, str(yr), size=8, color=GREY, align="c")

    box(s, 8.83, 1.85, 3.84, 4.3, fill=WHITE, line=LINE, rounded=True)
    text(s, 9.05, 2.02, 3.4, 0.22, "WHICH ANALYSIS USES WHICH DATA", size=8.25, bold=True, color=TEAL)
    uses = [("JKV", TEAL, "Main test, bandwidth check, start-year diagnosis and multi-break scan, 1970–2009"),
            ("U.S. Treasury", NAVY, "Main test, bandwidth check and multi-break scan; two samples: 1981–2026 (spliced, longest) "
                                    "and 1990–2026 (treasury.gov only)"),
            ("Federal Reserve GSW", TERRA, "Last week's baseline with a Treasury short end (2006–2026); superseded by "
                                           "the reruns on JKV and Treasury")]
    for i, (head, color, body) in enumerate(uses):
        y = 2.4 + i * 1.2
        box(s, 9.05, y + 0.06, 0.14, 0.14, fill=color, rounded=True, radius=0.5)
        text(s, 9.3, y, 3.2, 0.28, head, size=11, bold=True, color=NAVY)
        text(s, 9.3, y + 0.3, 3.2, 0.8, body, size=9.5, color=INK)

    box(s, 0.67, 6.33, 12.0, 0.5, fill=MIST, rounded=True, radius=0.2)
    text(s, 0.88, 6.33, 11.58, 0.5,
         [[("Verified against the official sources:  ", {"bold": True}),
           ("treasury.gov has no par-curve data before 1990, and its yearly counts for 1990–2025 match our files; the pre-1990 "
            "archive rates equal treasury.gov on all 430 overlapping month-ends; the JKV file equals the JAE archive.", {})]],
         size=9.5, anchor="m")
    notes(s,
          "这一页是三套数据在官方来源上的可得时间，以及每项分析用哪套数据。每套数据一条，颜色深浅表示拼接的几段或期限较少的时期。"
          "JKV是固定的研究数据文件，1970到2009年。财政部数据由三段拼接：财政部官网从1990年1月2日开始，我们逐年查询官网接口，"
          "1990年以前返回为空，所以这是官网本身的长度；1990年以前的财政部CMT利率保存在美联储H.15的存档里，数字和财政部官网完全一致，"
          "1981年9月起8个期限齐全，1962年起只有4个期限。美联储GSW从1961年开始，但10年期从1971年才有。"
          "右边是用途：JKV用于主检验、起始年份诊断和多断点扫描；财政部数据有两个样本，1981到2026年的拼接样本和1990到2026年只用官网数据的样本；"
          "GSW是上周的基准，结论已经被用JKV和财政部数据重做的结果取代。",
          "Official availability of the three sources and the analyses that use them. One bar per source; shades mark spliced segments or "
          "periods with fewer maturities. JKV is a fixed research file, 1970–2009. The Treasury series is spliced from three segments: "
          "treasury.gov starts on 2 January 1990 (its feed returns nothing earlier, so this is the site's own length); before 1990 the "
          "Treasury CMT rates come from the archive in the Fed's H.15, identical to treasury.gov, with all 8 maturities from September 1981 "
          "and 4 maturities from 1962. The Fed's GSW curve starts in 1961, with 10-year yields from 1971. JKV is used for the main test, the "
          "start-year diagnosis and the multi-break scan; the Treasury data give two samples (1981–2026 spliced, 1990–2026 treasury.gov "
          "only); GSW was last week's baseline; its results are superseded by the reruns on JKV and Treasury data.",
          "wk4/scripts/verify_data_sources.py; wk4/results/data_verification.txt; wk4/WK4_TALKING_POINTS_ZH_EN.md")
    return s

def main(base, out):
    prs = Presentation(base)
    a, b = slide_overview(prs), slide_coverage(prs)
    for pos, sl in enumerate((a, b), 2):
        move_slide(prs, sl, pos)
    prs.save(out)
    print(f"saved {out} with {len(prs.slides)} slides")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
