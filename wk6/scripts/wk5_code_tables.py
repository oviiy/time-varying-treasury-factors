"""Size and power with the bootstrap the released MATLAB code actually runs ("code version"), in the week-4 style.

Results come from run_matlab_tables.sh (diag5 config matlab_eff, one CSV per cell). Paper values are Su and Wang
(2017), Tables 3-4, column J_h1. Cells not yet simulated are shown as "—".
"""
import glob

import numpy as np
import pandas as pd

from deck_style import GREY, INK, LINE, MIST, NAVY, TEAL, TERRA, WHITE, box, header, new_slide, notes, text
from wk4_common import WK4
from wk5_native import FS, OK_FILL, OK_TEXT, REJ_FILL, REJ_TEXT, conclusion_bar

R = WK4 / "results"
PAPER_REPS = 500
# Su and Wang (2017), Table 3 (size, DGPs 1-3) and Table 4 (power, DGPs 4-7), test J_h1: (5%, 10%) rejection rates.
PAPER_T3 = {("1", 100, 100): (6.4, 12.8), ("1", 100, 200): (5.0, 8.8), ("1", 200, 100): (8.0, 11.4), ("1", 200, 200): (4.4, 11.4),
            ("2", 100, 100): (5.4, 12.0), ("2", 100, 200): (6.8, 13.4), ("2", 200, 100): (8.0, 13.2), ("2", 200, 200): (4.8, 10.2),
            ("3", 100, 100): (7.8, 12.0), ("3", 100, 200): (5.0, 10.4), ("3", 200, 100): (7.4, 12.2), ("3", 200, 200): (5.8, 11.0)}
PAPER_T4 = {"4b1": (99.8, 100), "4b2": (100, 100), "5b1": (94.2, 96.6), "5b2": (94.2, 96.6),
            "6b1": (93.8, 97.8), "6b2": (99.6, 100), "7b1": (95.0, 98.6), "7b2": (99.8, 100)}
DGP_NAME = {"1": "DGP 1 i.i.d.", "2": "DGP 2 hetero.", "3": "DGP 3 cross-corr.", "3c": "DGP 3 as coded",
            "4b1": "DGP 4 break, b=1", "4b2": "DGP 4 break, b=2", "5b1": "DGP 5 breaks, b=1", "5b2": "DGP 5 breaks, b=2",
            "6b1": "DGP 6 smooth, b=1", "6b2": "DGP 6 smooth, b=2", "7b1": "DGP 7 smooth, b=1", "7b2": "DGP 7 smooth, b=2"}


def load_code():
    files = glob.glob(str(R / "diag5_bootstrap_errors_*_rep3000_matlab_eff.csv"))
    if not files:
        return pd.DataFrame(columns=["dgp", "N", "T", "rej05", "rej10", "reps"])
    df = pd.concat([pd.read_csv(f, dtype={"dgp": str}) for f in files])
    df = df[df.config == "matlab_eff"]
    g = df.groupby(["dgp", "N", "T"]).agg(rej05=("rej05", "mean"), rej10=("rej10", "mean"), reps=("rej05", "size")).reset_index()
    g[["rej05", "rej10"]] *= 100
    return g


def _get(g, dgp, n, t, col="rej05"):
    r = g[(g.dgp == dgp) & (g.N == n) & (g["T"] == t)]
    return (float(r[col].iloc[0]), int(r.reps.iloc[0])) if len(r) else (None, 0)


def _agree(paper, ours, reps, level):
    """Within 2 Monte Carlo standard errors of the difference (paper: 500 reps)."""
    p = level / 100
    se = 100 * np.sqrt(p * (1 - p) / PAPER_REPS + p * (1 - p) / max(reps, 1))
    return abs(paper - ours) <= 2 * se


def _cell(s, x, y, w, v, fill, fg, bold=True):
    box(s, x + 0.04, y, w - 0.08, 0.36, fill=fill, rounded=True, radius=0.15)
    text(s, x, y, w, 0.36, "—" if v is None else f"{v:.1f}", size=FS, bold=bold, color=fg, align="c", anchor="m")


# ------------------------------------------------------------------ Table 3 replicated
def slide_table3_match(prs):
    g = load_code()
    s = new_slide(prs)
    header(s, "WEEK 5 · TABLE 3 WITH THE CODE'S BOOTSTRAP", "Run the way the code runs, the test reproduces Table 3",
           "Size (%) under fixed loadings: paper's J_h1 vs the released code's bootstrap (300 reps, B = 99); green = within 2 Monte Carlo s.e.", "")
    agree = total = 0
    for b, (dgp, sim) in enumerate((("1", "1"), ("2", "2"), ("3", "3c"))):
        x0 = 0.67 + b * 4.05
        box(s, x0, 1.85, 3.85, 2.95, fill=WHITE, line=LINE, rounded=True)
        text(s, x0 + 0.2, 1.95, 3.5, 0.3, (DGP_NAME[dgp] + (" · as coded" if sim != dgp else "")).upper(), size=FS,
             bold=True, color=TEAL)
        cols = [("N, T", 1.05), ("paper 5%", 0.7), ("code 5%", 0.7), ("paper 10%", 0.7), ("code 10%", 0.7)]
        xs = np.cumsum([x0 + 0.1] + [c[1] for c in cols[:-1]])
        for (lab, w), xx in zip(cols, xs):
            text(s, xx, 2.3, w, 0.5, lab.replace(" ", "\n"), size=FS if lab == "N, T" else 12, bold=True,
                 color=NAVY if "paper" not in lab else GREY, align="c", anchor="m")
        for i, (n, t) in enumerate(((100, 100), (100, 200), (200, 100), (200, 200))):
            y = 2.88 + i * 0.47
            text(s, xs[0], y, cols[0][1], 0.36, f"{n}, {t}", size=FS, bold=True, color=INK, align="c", anchor="m")
            for k, (lvl, col) in enumerate(((5, "rej05"), (10, "rej10"))):
                paper = PAPER_T3[(dgp, n, t)][k]
                ours, reps = _get(g, sim, n, t, col)
                _cell(s, xs[1 + 2 * k], y, cols[1 + 2 * k][1], paper, MIST, GREY, bold=False)
                if ours is None:
                    _cell(s, xs[2 + 2 * k], y, cols[2 + 2 * k][1], None, MIST, GREY)
                    continue
                ok = _agree(paper, ours, reps, lvl)
                agree += ok
                total += 1
                _cell(s, xs[2 + 2 * k], y, cols[2 + 2 * k][1], ours, OK_FILL if ok else REJ_FILL, OK_TEXT if ok else REJ_TEXT)
    # Table 4 strip
    box(s, 0.67, 4.95, 12.0, 1.2, fill=WHITE, line=LINE, rounded=True)
    text(s, 0.9, 5.03, 11.5, 0.3, "POWER (TABLE 4), N = T = 100, 5% LEVEL: PAPER → CODE", size=FS, bold=True, color=TERRA)
    for j, dgp in enumerate(PAPER_T4):
        x = 0.9 + j * 1.47
        ours, reps = _get(g, dgp, 100, 100)
        text(s, x, 5.38, 1.4, 0.3, dgp.replace("b", " b"), size=FS, bold=True, color=NAVY, align="c")
        text(s, x, 5.7, 1.4, 0.32, f"{PAPER_T4[dgp][0]:g} → " + ("—" if ours is None else f"{ours:.0f}"), size=FS,
             color=INK, align="c")
    msg = (f"**{agree} of {total} size cells match the paper** (within 2 s.e.)." if total else "Simulations still running.")
    conclusion_bar(s, 6.3, msg + " DGP 3 uses the code's own data (no cross-correlation): next slide.")
    notes(s,
          "这一页是老师要的：按作者代码实际的跑法重做论文Table 3。说明：每格300次、B=99（论文500次、B=200）；B=99时分位数的取法本身会让size高约0.6个百分点；两个标准误的区间约3个百分点，所以“一致”是比较宽松的检验。“代码版”bootstrap的做法是：先用固定载荷模型拟合，取每个期限残差的方差，"
          "然后每个期限独立地抽正态误差（不保留期限之间的相关），生成的每个bootstrap样本再重新标准化，统计量用MATLAB里的SM1。这就是MultiNormal.m在Cholesky成功时实际执行的东西。"
          f"每格{int(g.reps.max()) if len(g) else 0}次模拟、B=99，论文是500次、B=200。绿色表示和论文的差距在两个蒙特卡洛标准误以内。"
          f"结果：{agree}/{total}格和论文一致。所以论文Table 3的数字来自这个对角bootstrap，而不是论文4.6节写的协方差bootstrap。"
          "注意DGP 3这一列用的是代码实际生成的数据：代码里“截面相关”的误差同样经过MultiNormal，结果是独立的，下一页专门解释。下面一行是Table 4在N=T=100的power。",
          "This is the advisor's request: Table 3 rerun the way the released code runs it (300 replications, B = 99 vs the paper's 500 and 200; with B = 99 the quantile rule alone adds about 0.6 points of size, and the 2-s.e. band is about 3 points, so agreement is a loose test). The code's bootstrap fits the fixed-loading "
          "model, takes each maturity's residual variance, draws independent normal errors maturity by maturity (no cross-maturity "
          "correlation), re-standardizes every bootstrap sample, and uses MATLAB's SM1 statistic: what MultiNormal.m executes when "
          f"Cholesky succeeds. {int(g.reps.max()) if len(g) else 0} replications per cell, B = 99 (paper: 500, B = 200). Green: within two Monte "
          f"Carlo standard errors of the paper. {agree} of {total} cells agree, so Table 3 comes from this diagonal bootstrap, not from "
          "the covariance bootstrap described in Section 4.6. The DGP 3 block uses the data the code actually generates: its "
          "'cross-correlated' errors also pass through MultiNormal and come out independent (next slide). The bottom row compares "
          "Table 4 power at N = T = 100.",
          "Su and Wang (2017) Tables 3-4 (J_h1); wk5/scripts/run_matlab_tables.sh; wk5/scripts/diag5_bootstrap_errors.py (matlab_eff); "
          "references/matlab code-revised/MultiNormal.m")
    return s


# ------------------------------------------------------------------ DGP 3: what the code simulates vs real cross-correlation
def slide_dgp3(prs):
    g = load_code()
    s = new_slide(prs)
    header(s, "WEEK 5 · TABLE 3, DGP 3", "The paper's cross-correlated DGP has no cross-correlation in the code",
           "DGP 3 should draw errors with corr(e_i, e_j) = 0.5^|i−j|; the code passes them through the same MultiNormal", "")
    box(s, 0.67, 1.85, 5.9, 4.3, fill=WHITE, line=LINE, rounded=True)
    text(s, 0.9, 1.98, 5.45, 0.3, "WHAT THE CODE DOES (DGP_determine_factors.m)", size=FS, bold=True, color=TERRA)
    box(s, 0.9, 2.4, 5.45, 1.25, fill="F3F4F6", rounded=True, radius=0.05)
    text(s, 1.05, 2.48, 5.2, 1.15, ["V = 0.5.^ij;          % intended correlation", "e = MultiNormal(mu, V, T);",
                                    "% chol(V) succeeds -> LL stays diagonal", "% -> e is i.i.d. N(0, 1)"],
         size=FS, font="Courier New", color=INK)
    text(s, 0.9, 3.8, 5.45, 2.3, [
        [("Same mechanism as the bootstrap: ", {"bold": True}),
         ("MultiNormal only uses the covariance when Cholesky fails, and for 0.5^|i−j| it never fails.", {})],
        [("So Table 3's DGP 3 row ", {"bold": True}), ("tests independent errors, and never checks the bootstrap under "
                                                        "cross-correlation.", {})]], size=FS, spacing_after=8)
    xr = 6.77
    box(s, xr, 1.85, 5.9, 4.3, fill=WHITE, line=LINE, rounded=True)
    text(s, xr + 0.22, 1.98, 5.4, 0.3, "SIZE AT 5%, CODE'S BOOTSTRAP", size=FS, bold=True, color=TEAL)
    heads = [("N, T", 1.1), ("paper", 1.2), ("as coded", 1.4), ("real corr.", 1.6)]
    xs = np.cumsum([xr + 0.2] + [h[1] for h in heads[:-1]])
    for (lab, w), xx in zip(heads, xs):
        text(s, xx, 2.38, w, 0.3, lab, size=FS, bold=True, color=NAVY if lab != "paper" else GREY, align="c")
    worst = []
    for i, (n, t) in enumerate(((100, 100), (100, 200), (200, 100), (200, 200))):
        y = 2.8 + i * 0.5
        text(s, xs[0], y, heads[0][1], 0.36, f"{n}, {t}", size=FS, bold=True, color=INK, align="c", anchor="m")
        paper = PAPER_T3[("3", n, t)][0]
        _cell(s, xs[1], y, heads[1][1], paper, MIST, GREY, bold=False)
        for k, sim in ((2, "3c"), (3, "3")):
            v, reps = _get(g, sim, n, t)
            if v is None:
                _cell(s, xs[k], y, heads[k][1], None, MIST, GREY)
                continue
            ok = _agree(paper, v, reps, 5)
            if sim == "3":
                worst.append(v)
            _cell(s, xs[k], y, heads[k][1], v, OK_FILL if ok else REJ_FILL, OK_TEXT if ok else REJ_TEXT)
    small = g[(g.dgp == "3") & (g.N <= 20)]
    text(s, xr + 0.22, 4.9, 5.45, 1.2, [
        [("Real cross-correlation: ", {"bold": True, "color": REJ_TEXT}),
         ((f"the code's bootstrap rejects {min(worst):.0f}–{max(worst):.0f}% at a 5% level" if worst else
           "running") + (f"; at N ≤ 20 up to {small.rej05.max():.0f}%." if len(small) else "."), {})]], size=FS, color=INK)
    conclusion_bar(s, 6.3, "Real yields are strongly cross-correlated, so **the code's bootstrap is not safe for our data; "
                           "the printed covariance bootstrap is.**")
    notes(s,
          "这一页解释Table 3里DGP 3这一行。论文说DGP 3的误差是截面相关的，相关系数是0.5的|i-j|次方。但作者代码生成这组误差时，同样调用了MultiNormal：协方差矩阵正定，"
          "Cholesky一定成功，于是保留对角矩阵，生成出来的误差其实是独立的。所以论文Table 3的DGP 3那一行，其实没有检验截面相关的情况。"
          "右边：按代码的做法生成数据（as coded），代码版bootstrap的size和论文基本一致（4格里3格在两个标准误以内，N=200、T=100是4.0%对7.4%）；如果真的加上截面相关（real corr.），size变成17%到21%，严重过度拒绝。"
          "收益率的不同期限之间相关性非常强，所以代码版bootstrap不适合我们的数据；论文4.6节写的协方差bootstrap才是对的，也就是我们第四周实证用的版本。",
          "This explains the DGP 3 row of Table 3. The paper's DGP 3 has cross-correlated errors, corr = 0.5^|i−j|, but the code generates "
          "them through MultiNormal as well: Cholesky succeeds, the square root stays diagonal, and the errors come out independent. "
          "So Table 3 never tests the bootstrap under cross-correlation. Right: with the code's data (as coded) the code's bootstrap "
          "matches the paper in 3 of 4 cells (N = 200, T = 100 gives 4.0% vs 7.4%); with real cross-correlation (17–21%) it rejects far too often. Yields are strongly cross-correlated, so the code's "
          "bootstrap is not safe for our data; the printed covariance bootstrap (week 4's empirical results) is.",
          "references/matlab code-revised/DGP_determine_factors.m (DGP 13), MultiNormal.m; wk5/scripts/sim_dgp.py (3c); "
          "wk5/scripts/run_matlab_tables.sh, run_dgp3c.sh")
    return s


# ------------------------------------------------------------------ small-N size and power, code version
def _grid(s, g, rows, ns, x0, y0, cw, color, extra=(), lw=2.45, rh=0.4, show_t=True):
    text(s, x0, y0, lw, 0.5, "DGP  ·  T", size=FS, bold=True, color=TEAL, anchor="m")
    cols = [(f"N = {n}", n, None) for n in ns] + list(extra)
    for j, (lab, _, _) in enumerate(cols):
        text(s, x0 + lw + j * cw, y0, cw, 0.5, lab, size=FS, bold=True, color=NAVY, align="c", anchor="m")
    for i, (dgp, t) in enumerate(rows):
        y = y0 + 0.56 + i * rh
        text(s, x0, y, lw, 0.34, f"{DGP_NAME[dgp]}" + (f" · {t}" if show_t else ""), size=FS, bold=True, color=INK, anchor="m")
        for j, (_, n, t_over) in enumerate(cols):
            v, _ = _get(g, dgp, n, t_over or t)
            if v is None and t_over:
                continue
            fill, fg = color(v) if v is not None else (MIST, GREY)
            box(s, x0 + lw + j * cw + 0.05, y, cw - 0.1, 0.34, fill=fill, rounded=True, radius=0.15)
            text(s, x0 + lw + j * cw, y, cw, 0.34, "—" if v is None else f"{v:.1f}", size=FS, bold=True, color=fg,
                 align="c", anchor="m")


def slide_size_code(prs):
    g = load_code()
    reps = int(g.reps.max()) if len(g) else 300
    se = 100 * (0.05 * 0.95 / reps) ** 0.5

    def color(v):
        if v > 5 + 2 * se:
            return REJ_FILL, REJ_TEXT
        if v < 5 - 2 * se:
            return OK_FILL, OK_TEXT
        return MIST, INK
    null = g[g.dgp.isin(["1", "2", "3"]) & (g.N <= 20) & g["T"].isin([100, 200])]
    over = int((null.rej05 > 5 + 2 * se).sum())
    s = new_slide(prs)
    title = ("With the code's bootstrap, the test over-rejects at small N" if over > len(null) / 3 else
             "With the code's bootstrap, size stays near nominal at small N") if len(null) else "Size at small N, code's bootstrap"
    header(s, "WEEK 5 · SIZE AT SMALL N (CODE'S BOOTSTRAP)", title,
           f"Rejection rate (%) at the 5% level when loadings are fixed · DGPs 1–3, {reps} replications, B = 99, true R = 2", "")
    rows = [(d, t) for d in ("1", "2", "3") for t in (100, 200)]
    _grid(s, g, rows, (8, 11, 15, 17, 20), 0.67, 1.9, 1.0, color)
    text(s, 0.67, 4.98, 7.4, 0.5, [[("Red: ", {"bold": True, "color": REJ_TEXT}), ("above 5% by > 2 s.e.  ", {}),
                                    ("Grey: ", {"bold": True}), ("within 2 s.e.  ", {}),
                                    ("Green: ", {"bold": True, "color": OK_TEXT}), ("below.", {})]], size=FS, color=GREY)
    text(s, 0.67, 5.45, 7.4, 0.6, [[("Over-rejecting cells: ", {"bold": True}),
                                    (f"{over} of {len(null)}" + (f"; largest {null.rej05.max():.1f}%." if len(null) else "."), {})]],
         size=FS, color=INK)
    xr, w = 8.35, 4.32
    box(s, xr, 1.9, w, 4.15, fill=WHITE, line=LINE, rounded=True)
    text(s, xr + 0.22, 2.03, w - 0.4, 0.3, "AT OUR SAMPLE SIZES", size=FS, bold=True, color=TEAL)
    for i, (n, t, lab) in enumerate(((17, 480, "JKV · N 17, T 480"), (8, 540, "Treasury · N 8, T 540"))):
        y = 2.45 + i * 0.95
        text(s, xr + 0.22, y, w - 0.4, 0.3, lab, size=FS, bold=True, color=INK)
        for k, dgp in enumerate(("1", "2", "3")):
            v, _ = _get(g, dgp, n, t)
            fill, fg = color(v) if v is not None else (MIST, GREY)
            box(s, xr + 0.22 + k * 1.3, y + 0.36, 1.2, 0.36, fill=fill, rounded=True, radius=0.15)
            text(s, xr + 0.22 + k * 1.3, y + 0.36, 1.2, 0.36, f"D{dgp}: " + ("—" if v is None else f"{v:.1f}"), size=FS,
                 bold=True, color=fg, align="c", anchor="m")
    d1 = g[(g.dgp == "1") & (g["T"] == 100) & (g.N <= 20)].sort_values("N")
    if over and len(d1):
        text(s, xr + 0.22, 4.25, w - 0.44, 1.75, [
            [("Why: ", {"bold": True, "color": TERRA}),
             ("even with i.i.d. errors (DGP 1, T = 100) size falls with N: " + ", ".join(f"{v:.0f}%" for v in d1.rej05) +
              f" for N = {', '.join(str(n) for n in d1.N)}. Fitting 2 factors to few series leaves cross-correlated "
              "residuals; drawing them independently ignores that.", {})]], size=FS, color=INK)
    conclusion_bar(s, 6.3, ("At our N this bootstrap rejects true nulls far too often, so our tests use the printed bootstrap instead."
                            if over else "At our N this bootstrap keeps size near nominal, as at the paper's N = 100–200."))
    notes(s,
          "这一页是小N下的size，换成了代码版bootstrap（和论文Table 3一致的那个）。红色是超过5%两个标准误以上，即过度拒绝。"
          f"N=8到20的网格上有{over}/{len(null)}格过度拒绝。即使误差本身是独立的（DGP 1），size也随N下降：N越小越严重。"
          "原因是用很少的期限估计2个因子以后，残差本身是截面相关的（8个期限去掉了2个维度）；代码版对每个期限独立抽误差，忽略了这种相关，原假设分布太窄，所以拒绝过多。"
          "如果误差本来就相关（DGP 3），问题更严重。N=100到200时这个影响很小，所以论文的表没显示出来。"
          "这意味着用代码版做实证时，拒绝的结论需要用论文4.6节的协方差bootstrap再核对一遍（我们第四周的结果就是用协方差版做的）。",
          "Small-N size with the code's bootstrap (the one that reproduces Table 3). Red cells exceed 5% by more than two standard "
          f"errors: {over} of {len(null)} on the N = 8–20 grid. Even with i.i.d. errors (DGP 1) size falls with N: fitting two "
          "factors to few series leaves cross-correlated residuals, and drawing them independently ignores that, so the null is too "
          "narrow. Real cross-correlation (DGP 3) makes it worse. At N = 100–200 the effect is small, which is why the paper's "
          "table does not show it. Empirical rejections from this bootstrap should be checked against the printed "
          "covariance bootstrap, which is what week 4's results used.",
          "wk5/scripts/run_matlab_tables.sh; wk5/scripts/diag5_bootstrap_errors.py (matlab_eff)")
    return s


def slide_power_code(prs):
    g = load_code()
    reps = int(g.reps.max()) if len(g) else 300

    def color(v):
        return (OK_FILL, OK_TEXT) if v >= 80 else ((MIST, INK) if v >= 50 else (REJ_FILL, REJ_TEXT))
    pw = g[g.dgp.str.match(r"[4-7]b") & (g["T"] == 200) & (g.N <= 20)]
    high = int((pw.rej05 >= 80).sum())
    size_max = g[g.dgp.isin(["1", "2", "3"]) & (g.N <= 20)].rej05.max() if len(g) else 0
    title = ("Power at small N, code's bootstrap" if not len(pw) else
             "High power here is not informative: the same test rejects true nulls too" if size_max > 20 else
             f"With the code's bootstrap, {high} of {len(pw)} small-N designs reach 80% power")
    s = new_slide(prs)
    header(s, "WEEK 5 · POWER AT SMALL N (CODE'S BOOTSTRAP)", title,
           f"Rejection rate (%) at the 5% level when loadings change · DGPs 4–7, T = 200, {reps} replications; right: our sample sizes", "")
    rows = [(d, 200) for d in ("4b1", "4b2", "5b1", "5b2", "6b1", "6b2", "7b1", "7b2")]
    _grid(s, g, rows, (8, 11, 15, 17, 20), 0.67, 1.9, 1.08, color,
          extra=[("N=17, T=480", 17, 480), ("N=8, T=540", 8, 540)], rh=0.37, show_t=False)
    low = int((pw.rej05 < 50).sum())
    conclusion_bar(s, 6.28, (f"{high} of {len(pw)} cells reach 80%, but under fixed loadings the same bootstrap rejects up to "
                             f"{size_max:.0f}% at N ≤ 20: power only means something when size is right.") if size_max > 20 else
                   f"Green ≥ 80%, grey 50–80%, red < 50%. {low} of {len(pw)} small-N cells below 50%.")
    notes(s,
          "这一页是小N下的power，同样换成代码版bootstrap。绿色是80%以上，灰色50%到80%，红色低于50%。"
          "和第四周协方差版相比，power明显更高，尤其是DGP 6这种平滑变化；但要注意，power高的一部分原因和size偏高是同一个：原假设分布太窄。"
          "所以power和size要一起看，不能只看power。",
          "Small-N power with the code's bootstrap. Green ≥ 80%, grey 50–80%, red < 50%. Power is higher than with the printed "
          "covariance bootstrap, especially for smooth drift (DGP 6), but part of it comes from the same too-narrow null that inflates "
          "size, so read it together with the previous slide.",
          "wk5/scripts/run_matlab_tables.sh; wk5/scripts/diag5_bootstrap_errors.py (matlab_eff)")
    return s
