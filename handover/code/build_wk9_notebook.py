"""Build and execute treasury_curve_research_wk9.ipynb: the week-9 results notebook. It reads the cached simulation
cells (results/cells) through final_tables.get and computes no new simulations. Usage: python3 code/build_wk9_notebook.py"""
from pathlib import Path

import nbformat
from nbclient import NotebookClient

W9 = Path(__file__).resolve().parents[1]
md, code = nbformat.v4.new_markdown_cell, nbformat.v4.new_code_cell

CELLS = [
    md("""# 美国国债收益率曲线的载荷是否固定：第九周结果 notebook（仿真基准）

只读取缓存的仿真结果（`results/cells`，由 `code/` 里的脚本生成），**不重新计算**。表号与 `results/final_tables.md` 一致。
文字结论见 `WK9_CHEAT_SHEET_ZH.md`（精简）和 `docs/WK9_CONCLUSIONS_ZH.md`（详细）。

- 第 1–5 节：10 月 29 日会议上钱老师要求的内容。
- 第 6–7 节：会议之外我加做的（Gated-split、残差自相关），需要老师确认。"""),
    code("""import sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from IPython.display import Markdown, display
warnings.filterwarnings("ignore")
W9 = next(p for p in (Path.cwd(), *Path.cwd().parents) if (p / "code" / "final_tables.py").exists())
sys.path.insert(0, str(W9 / "code"))
import benchmark as bm, methods as M, final_tables as FT
pd.set_option("display.width", 160, "display.max_columns", 30)
model, _ = bm.load_model("jkv")
T100, T200, T300, T500 = (bm.seeds("tune", n) for n in (100, 200, 300, 500))
F500 = bm.seeds("final", 500)
D, get, TAUS, LV = FT.D, FT.get, FT.TAUS, FT.LV
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"   # categorical slots 1-3 of the dataviz reference palette


def size_of(m, S, a, outcomes=None, **kw):
    dg = D(model, "null3", **kw)
    o = outcomes if outcomes is not None else get(m, dg, S)
    return None if o is None else bm.size(o, dg, a)


def dating(m, S, a, tau, st=1.0, outcomes=None, **kw):
    \"\"\"power plus first-break dating (lag = first break - tau) for one break cell.\"\"\"
    dg = D(model, "break", tau, **FT.strength_kw(st), **kw)
    o = outcomes if outcomes is not None else get(m, dg, S)
    if o is None:
        return None
    l = bm.location(o, dg)
    return {"power %": 100 * bm.power(o, dg, a)["rate"], "median lag": l["first"]["median_lag"],
            "±24 %": 100 * l["first"]["within_24"], "early false %": 100 * l["early_false"]}"""),
    md("""## 1. 设定：H0、H1、size、power

- **H0（零假设）**：载荷固定、没有断点。DGP `null3`：整个样本 3 个 Nelson–Siegel 因子，因子是一条连续的 AR(1) 路径。
- **H1（备择假设）**：有断点。DGP `break`：从第 τ 个月起多出第 4 个（Svensson）因子，乘以强度（1 = 拟合出的大小）。断点只改变因子个数。
- 校准：JKV 1970–2009，T = 480 个月，N = 17 个期限，d = 3；τ = 160、240、320（样本的 1/3、1/2、2/3）。
- **size** = `null3` 上报出断点（或拒绝）的比例；**power** = `break` 上在 τ − 12 之后报出断点的比例（τ − 12 之前的算误报）。
- 种子分三块：tune（探索、选方法）、validate、final（只在定稿时用一次）。

全样本带宽 h = (2.35/√12)·T^(−1/5)·N^(−1/10)，换成月数是前后各 T·h 个月："""),
    code("""h = (2.35 / np.sqrt(12)) * 480 ** -.2 * 17 ** -.1
pd.DataFrame({"T": [480], "N": [17], "h": [h], "T·h (months)": [480 * h]}).round(3)"""),
    md("""## 2. 全样本检验（论文的检验，B = 200）的 size 与 power（表 A、B、G）"""),
    code("""full = bm.FullSample(3)
rows = []
for a in LV:
    t, f = size_of(full, T500, a), size_of(full, F500, a)
    rows.append({"level": f"{a:.0%}", "size tune %": 100 * t["rate"], "size final %": 100 * f["rate"], "MC s.e. final": 100 * f["se"],
                 **{f"power s=1 τ={tau}": 100 * bm.power(get(full, D(model, "break", tau), T500), D(model, "break", tau), a)["rate"] for tau in TAUS},
                 **{f"power s=0.5 τ={tau}": 100 * bm.power(get(full, D(model, "break", tau, strength=0.5), T200),
                                                            D(model, "break", tau, strength=0.5), a)["rate"] for tau in TAUS}})
pd.DataFrame(rows).set_index("level").round(1)"""),
    md("""独立噪声下 size 合格（final 种子 1.2 / 3.8 / 7.6%，500 个面板的标准误约 0.5–1.2 个点），强度 1 时 power ≈ 100%；
强度减半时 power 下降，断点越靠后越低（断点后的样本越短）。"""),
    md("""## 3. 断点扫描（老师 hint 的方法）：size 与定位（表 A、B、E）

lag = 报出的第一个断点 − τ；±24 % = 第一个断点落在 τ ± 24 个月内的面板比例（分母是全部面板）。"""),
    code("""scans = {"month-by-month, Silverman h": bm.Scan(3, 0.01, "silverman"), "month-by-month, full-sample h": bm.Scan(3, 0.01, "full"),
         "step 6, full-sample h": M.Scan2(3, 0.01, step=6)}
rows = []
for name, m in scans.items():
    s = size_of(m, T100, 0.01)
    for tau in TAUS:
        rows.append({"scan @1%": name, "size %": 100 * s["rate"], "breaks / null panel": s["mean_breaks"], "τ": tau, **dating(m, T100, 0.01, tau)})
for g in (0.05, 0.01):
    sc, fu = bm.Scan(3, 0.01, "full"), full
    s = size_of(None, None, 0.01, outcomes=FT.gate(get(sc, D(model, "null3"), T100), get(fu, D(model, "null3"), T100), g))
    for tau in TAUS:
        dg = D(model, "break", tau)
        rows.append({"scan @1%": f"gated by full test @{g:.0%}", "size %": 100 * s["rate"], "breaks / null panel": s["mean_breaks"], "τ": tau,
                     **dating(None, None, 0.01, tau, outcomes=FT.gate(get(sc, dg, T100), get(fu, dg, T100), g))})
pd.DataFrame(rows).set_index(["scan @1%", "τ"]).round(2)"""),
    md("""第四因子强度 0.5（只跑了步长 6 的扫描；步长 6 与逐月扫描的一致性见表 E）："""),
    code("""m = M.Scan2(3, 0.01, step=6)
pd.DataFrame([{"τ": tau, **dating(m, T100, 0.01, tau, 0.5)} for tau in TAUS]).set_index("τ").round(1)"""),
    md("""名义 1% 下整套扫描的误报是 6–13%；先用全样本检验把关（门控）能把 size 压到 2%，但日期不变。
强度 1 时日期平均晚约 20 个月，只有一半在 ±24 个月内；强度 0.5 时晚 74–129 个月。**扫描只能作辅助。**"""),
    md("""## 4. 带宽如何影响 size、power、定位（表 C、D）

全样本检验，h = c × 论文规则（tune 种子，300 个面板，τ = 240）："""),
    code("""rows = []
for c in (0.5, 0.75, 1.0, 1.5, 2.0):
    m = bm.FullSample(3, c=c)
    n, b5 = get(m, D(model, "null3"), T300), get(m, D(model, "break", 240, strength=0.5), T300)
    rows.append({"c": c, **{f"size {a:.0%}": 100 * bm.size(n, D(model, "null3"), a)["rate"] for a in LV},
                 **{f"power s=0.5 {a:.0%}": 100 * bm.power(b5, D(model, "break", 240, strength=0.5), a)["rate"] for a in LV}})
pd.DataFrame(rows).set_index("c").round(1)"""),
    md("""步长 6 扫描 @1%（tune 种子，100 个面板，τ = 240）："""),
    code("""rows = []
for name, kw in (("full-sample T·h", {"bw_mode": "full"}), ("Silverman per window", {"bw_mode": "silverman"}),
                 ("0.5 × Silverman", {"bw_mode": "scale", "bw_value": 0.5}), ("2 × Silverman", {"bw_mode": "scale", "bw_value": 2.0})):
    m = M.Scan2(3, 0.01, step=6, **kw)
    s = size_of(m, T100, 0.01)
    rows.append({"bandwidth": name, "size %": 100 * s["rate"],
                 **{f"{k} s={st:g}": v for st in (1.0, 0.5) for k, v in dating(m, T100, 0.01, 240, st).items() if k != "early false %"}})
pd.DataFrame(rows).set_index("bandwidth").round(1)"""),
    md("""全样本检验：带宽越窄，size 越接近名义水平、power 越高；论文规则（c = 1）合格、略保守。
扫描：带宽越宽误报越少但日期越晚，没有一种带宽两头都好。问题在"第一个拒绝的窗口"这个定日期规则，不在带宽。"""),
    md("""## 5. 代码审查

独立审查找到 9 个问题，全部修正，记录在 `docs/PHASE0_AUDIT.md`。回归测试（`tests/test_benchmark.py`，10 项）逐位复现 wk8 全样本检验的 p 值和扫描的断点日期。"""),
    md("""## 6. 我加的：先检验、再分割（Gated-split）（表 G，final 种子，500 个面板）

先用论文的全样本检验判断有没有断点（检验不变）；拒绝后，取左右两段分别用 d = 3 拟合、残差平方和最小的月份作为断点。
final 种子从未用于选方法。"""),
    code("""rows = []
for a in (0.05, 0.01):
    m = M.GatedSplit(3, a)
    s = size_of(m, F500, a)
    for st in (1.0, 0.5):
        for tau in TAUS:
            rows.append({"method": f"Gated-split @{a:.0%}", "size %": 100 * s["rate"], "strength": st, "τ": tau, **dating(m, F500, a, tau, st)})
pd.DataFrame(rows).set_index(["method", "strength", "τ"]).round(1)"""),
    md("""第一个断点的位置误差（τ = 240、强度 1、tune 种子）：扫描（全样本 h，逐月，100 个面板）对比 Gated-split @5%（200 个面板）。"""),
    code("""dg = D(model, "break", 240)
lags = {"Scan, full-sample h @1%": [r["breaks"][0] - 240 for r in get(bm.Scan(3, 0.01, "full"), dg, T100) if r["breaks"]],
        "Gated-split @5%": [r["breaks"][0] - 240 for r in get(M.GatedSplit(3, 0.05), dg, T200) if r["breaks"]]}
fig, axes = plt.subplots(1, 2, figsize=(10, 3.2), sharex=True)
bins = np.arange(-120, 132, 12)
for ax, (name, lag), color in zip(axes, lags.items(), (BLUE, ORANGE)):
    ax.hist(np.clip(lag, -120, 119), bins=bins, color=color, edgecolor="white", linewidth=2, weights=np.full(len(lag), 100 / len(lag)))
    ax.axvspan(-24, 24, color="#52514e", alpha=.08, lw=0)
    ax.set_title(name, fontsize=10, loc="left")
    ax.set_xlabel("first break − τ (months; clipped at ±120; ±24 shaded)")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
axes[0].set_ylabel("% of panels with a break")
plt.tight_layout(); plt.show()"""),
    md("""size 合格，定位明显好于扫描（断点在中间或靠后时中位滞后 0–1 个月）。局限：断点在 1/3 处或信号弱时，日期被拉向样本中间；只找一个断点。"""),
    md("""## 7. 我加的：残差有自相关时（表 H，tune 种子，200 个面板，τ = 240）

JKV 真实面板三因子拟合的残差，一阶自相关中位数 0.63（各期限 0.36–0.79）；DGP 默认的噪声逐月独立。
下面给噪声加 AR(1)（系数 ρ，边际方差不变），比较三种 bootstrap：论文的（逐月独立）、AR(1) 全局残差版（初版）、AR(1) 局部残差版（审查后修正）。后两种是我加的，不是论文做法。"""),
    code("""names = {"paper": "paper bootstrap", "ar1": "AR(1), global residual", "ar1loc": "AR(1), local residual"}
rows = []
for boot in names:
    m = M.GatedSplit(3, 0.05, boot=boot)
    for rho in (0.0, 0.3, 0.5, 0.7):
        kw = {} if rho == 0 else {"resid_rho": rho}
        rows.append({"bootstrap": names[boot], "ρ": rho, "size %": 100 * size_of(m, T200, 0.05, **kw)["rate"],
                     "power s=1 %": dating(m, T200, 0.05, 240, 1.0, **kw)["power %"], "power s=0.5 %": dating(m, T200, 0.05, 240, 0.5, **kw)["power %"]})
ar = pd.DataFrame(rows)
s = size_of(M.Scan2(3, 0.01, step=6), T100, 0.01, resid_rho=0.5)
print(f"scan step 6 @1%, paper bootstrap, ρ = 0.5: size {100 * s['rate']:.1f}%, {s['mean_breaks']:.2f} breaks per null panel")
ar.set_index(["bootstrap", "ρ"]).round(1)"""),
    code("""fig, axes = plt.subplots(1, 2, figsize=(10, 3.2), sharex=True)
for (name, g), color in zip(ar.groupby("bootstrap", sort=False), (BLUE, ORANGE, AQUA)):
    for ax, col in zip(axes, ("size %", "power s=0.5 %")):
        ax.plot(g["ρ"], g[col], color=color, lw=2, marker="o", ms=8, label=name)
axes[0].axhline(5, color="#52514e", lw=1, ls="--")
axes[0].text(0.7, 7, "nominal 5%", ha="right", fontsize=9, color="#52514e")
axes[0].set_title("size, Gated-split @5% (null3)", fontsize=10, loc="left")
axes[1].set_title("power, strength 0.5, τ = 240", fontsize=10, loc="left")
for ax in axes:
    ax.set_xlabel("noise AR(1) coefficient ρ"); ax.set_ylim(0, 105); ax.set_xticks([0, .3, .5, .7])
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
axes[0].legend(frameon=False, fontsize=9)
plt.tight_layout(); plt.show()"""),
    md("""论文的 bootstrap 在 ρ ≥ 0.3 时 size = 100%（扫描在 ρ = 0.5 时也是 100%）。AR(1) 全局残差版 size 合格但 power 大降；局部残差版 power 回升但 size 超标。
两者都不理想；用哪类 bootstrap 需要和老师讨论。**在此之前，真实数据上的拒绝不能直接当作"载荷在变"的证据。**"""),
    md("""## 8. 两个快速 PoC（我加的，概念验证）

扫描调参（18 种规则）和不用 bootstrap 的新定日期统计量。临界值、样本量和局限见各表说明。"""),
    code("""display(Markdown((W9 / "results" / "scan_calib_poc.md").read_text()))
display(Markdown((W9 / "results" / "newmethods_poc.md").read_text()))"""),
    md("""## 9. 完整表 A–I（`results/final_tables.md`，含压力测试表 I）"""),
    code("""display(Markdown((W9 / "results" / "final_tables.md").read_text()))"""),
    md("""## 10. 请老师定的四件事

1. 扫描定位偏晚、弱信号定不准，是否同意只作辅助？
2. "先全样本检验、再最小二乘分割"作为定日期方法是否可以接受？需要补哪些文献？
3. 残差自相关下应该用哪类 bootstrap（AR sieve、block bootstrap），或论文里有没有别的处理？
4. 自相关的处理定下来之前，是否先不在真实数据上解读任何断点？"""),
]

if __name__ == "__main__":
    nb = nbformat.v4.new_notebook(cells=CELLS, metadata={"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                                         "language_info": {"name": "python"}})
    NotebookClient(nb, timeout=600, kernel_name="python3", resources={"metadata": {"path": str(W9)}}).execute()
    out = W9 / "treasury_curve_research_wk9.ipynb"
    nbformat.write(nb, out)
    print("wrote", out)
