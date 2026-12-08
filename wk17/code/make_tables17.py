"""wk17: tables (markdown + csv) and figures for the layered comparison SW -> PSY -> PSY-G -> PSY-GT vs BT-GLS J-hat."""
import sys, os
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import psy
R = HERE.parent / "results"; FIG = HERE.parent / "figures"; FIG.mkdir(exist_ok=True)
W16 = Path(os.environ.get("WK16_RES", "/mnt/project-files/wk16/data/results"))
Z5 = 1.6448536269514722
rej = lambda x: 100 * np.mean(np.asarray(x) > Z5)
def wrej(g):
    return 100 * np.mean(g.Jc > np.quantile(g.Jcb, .95))
def sa(x, null):
    return 100 * np.mean(np.asarray(x) > np.quantile(np.asarray(null), .95))
ERR = ["iid", "ar03", "ar06", "ar09", "hetar", "ar06x", "ar2", "garch", "arma"]
ERRZ = dict(iid="iid", ar03="AR(0.3)", ar06="AR(0.6)", ar09="AR(0.9)", hetar="异质 AR", ar06x="AR(0.6)+截面相关",
            ar2="AR(2)", garch="AR(0.6)+GARCH", arma="ARMA(1,1)")
CV = {}
def cv(T, N, r):
    if (T, N, r) not in CV:
        CV[(T, N, r)] = np.quantile(psy.simulated_cv(T, N, r, 999, seed=31), .95)
    return CV[(T, N, r)]
md = []

# ---------- Table A: Su-Wang designs, size ----------
s17 = pd.read_json(R / "mc17_swsize.jsonl", lines=True)
s16 = pd.read_csv(W16 / "mc_size_asym.csv.gz")
b100, b200 = pd.read_csv(W16 / "mc_boot_100.csv.gz"), pd.read_csv(W16 / "mc_boot_200.csv.gz")
rows = []
for n in (100, 200):
    bb = b100 if n == 100 else b200
    for e in ERR:
        a = s17[(s17.N == n) & (s17.error == e)]
        o = s16[(s16.N == n) & (s16["T"] == n) & (s16.error == e) & (s16.b == 0)]
        g = bb[(bb.error == e) & (bb.b == 0) & (bb.alt.isna() | bb.alt.isin(["null", "None"]))]
        rows.append({"N=T": n, "误差": ERRZ[e], "SW": rej(o.SW), "PSY": 100 * np.mean(a.PSY0 > cv(n, n, 2)),
                     "PSY-G": rej(a.PSYG), "PSY-GT": rej(a.PSYGT), "Ĵ (BT-GLS) N(0,1)": rej(o.Jc),
                     "Ĵ bootstrap": wrej(g) if len(g) else np.nan, "reps": len(a)})
A = pd.DataFrame(rows).round(1); A.to_csv(R / "tabA_sw_size.csv", index=False)
md += ["## 表 A　Su–Wang 标准设计下的 size（%，名义 5%）", "", A.drop(columns="reps").to_markdown(index=False), "",
       f"重复次数：PSY 系列 {A.reps.min()} 次；SW、Ĵ 来自 wk16（500 次；bootstrap 为 warp-speed 1000–2000 次）。PSY 用模拟临界值（B=999），PSY-G/PSY-GT 用 N(0,1)。", ""]

# ---------- Table B: Su-Wang designs, power ----------
p17 = pd.read_json(R / "mc17_swpower.jsonl", lines=True)
p16 = pd.read_csv(W16 / "mc_power_asym.csv.gz")
ALTS = [("break", .1), ("break", .2), ("multi", .4), ("multi", .8), ("smooth", .5), ("smooth", 1.)]
ALTZ = dict(break_="单次突变", multi="多次突变", smooth="平滑变化")
rows = []
for n in (100, 200):
    for e in ("iid", "ar06", "hetar"):
        for al, b in ALTS:
            a = p17[(p17.N == n) & (p17.error == e) & (p17.alt == al) & np.isclose(p17.b, b)]
            if al == "smooth":
                an = s17[(s17.N == n) & (s17.error == e)]
                on = s16[(s16.N == n) & (s16["T"] == n) & (s16.error == e) & (s16.b == 0)]
            else:
                an = p17[(p17.N == n) & (p17.error == e) & (p17.alt == al) & (p17.b == 0)]
                on = p16[(p16.N == n) & (p16["T"] == n) & (p16.error == e) & (p16.alt == al) & (p16.b == 0)]
            o = p16[(p16.N == n) & (p16["T"] == n) & (p16.error == e) & (p16.alt == al) & np.isclose(p16.b, b)]
            rows.append({"N=T": n, "误差": ERRZ[e], "备择": f"{ALTZ.get(al, ALTZ.get(al + '_'))} b={b:g}",
                         "SW": sa(o.SW, on.SW), "PSY": sa(a.PSY0, an.PSY0), "PSY-G": sa(a.PSYG, an.PSYG),
                         "PSY-GT": sa(a.PSYGT, an.PSYGT), "Ĵ (BT-GLS)": sa(o.Jc, on.Jc)})
B = pd.DataFrame(rows).round(1); B.to_csv(R / "tabB_sw_power.csv", index=False)
md += ["## 表 B　Su–Wang 标准设计下的 size 调整后功效（%，5%）", "", B.to_markdown(index=False), "",
       "size 调整：临界值取同一统计量在同一误差设计、原假设下的 95% 分位数（不可行，只用于比较功效）。PSY 系列 300 次重复。", ""]

# ---------- Table C: yield-calibrated designs ----------
y = pd.read_json(R / "mc17_yield.jsonl", lines=True)
w = pd.read_csv(W16 / "mc_yield.csv.gz")
sw = pd.read_json(R / "mc17_yield_sw.jsonl", lines=True) if (R / "mc17_yield_sw.jsonl").exists() else pd.DataFrame(columns=["panel", "scenario", "SW"])
SCZ = {"null_iid": "iid", "null_ar06": "AR(0.6)", "null_hetero": "异质 AR", "null_ar09": "AR(0.9)", "null_ar2": "AR(2)",
       "null_arma11": "ARMA(1,1)", "null_meas": "持久成分+测量误差", "null_cross_ar06": "跨期限相关", "null_crosschg_ar06": "跨期限相关变化",
       "null_vol15_ar03": "波动率×1.5", "null_volslope_ar03": "波动率随期限变化 AR(0.3)", "null_volslope_ar06": "波动率随期限变化 AR(0.6)",
       "null_r4_iid": "4 因子, R=4, iid", "null_r4_ar06": "4 因子, R=4, AR(0.6)",
       "alt_load_ar06_s025": "载荷变化 0.25", "alt_load_ar06": "载荷变化 0.5", "alt_load_ar06_s075": "载荷变化 0.75",
       "alt_load_ar06_s1": "载荷变化 1.0", "alt_load_hetero_s075": "载荷变化 0.75, 异质 AR", "alt_load_vol_s1": "载荷变化 1.0+波动率×1.5",
       "alt_fac_ar03": "第 4 因子出现 0.5", "alt_fac_ar06_s1": "第 4 因子出现 1.0"}
rows = []
for sc, lab in SCZ.items():
    r = {"设计": ("[size] " if sc.startswith("null") else "[功效] ") + lab}
    for ds, N in (("JKV17", 17), ("Treasury8", 8)):
        g = y[(y.panel == ds) & (y.scenario == sc)]; rr = 4 if sc.startswith("null_r4") else 3
        s = sw[(sw.panel == ds) & (sw.scenario == sc)]
        ww = w[(w.panel == ds) & (w.scenario == sc)]
        tag = "J" if ds == "JKV17" else "T"
        r[f"SW {tag}"] = rej(s.SW) if len(s) else np.nan
        r[f"PSY {tag}"] = 100 * np.mean(g.PSY0 > cv(240, N, rr))
        r[f"PSY-G {tag}"] = rej(g.PSYG); r[f"PSY-GT {tag}"] = rej(g.PSYGT)
        r[f"Ĵ boot {tag}"] = wrej(ww) if len(ww) else np.nan
    rows.append(r)
C = pd.DataFrame(rows).round(1); C.to_csv(R / "tabC_yield.csv", index=False)
md += ["## 表 C　美债校准设计（T=240，%，5%）。J = JKV17 (N=17)，T = Treasury8 (N=8)", "", C.to_markdown(index=False), "",
       "PSY 系列 500 次重复（同 wk16 种子）；SW 300 次；Ĵ bootstrap 来自 wk16（warp-speed，1000 次）。功效为原始拒绝率（未做 size 调整）。", ""]

# ---------- Table D: empirical ----------
E = pd.read_csv(R / "empirical17.csv")
D = E[["sample", "r", "rho1_med", "SW_J", "p_PSY0_sim", "p_PSYG", "p_PSYGT", "pboot_Jc"]].rename(columns={
    "sample": "样本", "rho1_med": "残差 ρ₁ 中位数", "SW_J": "SW Ĵ", "p_PSY0_sim": "PSY p", "p_PSYG": "PSY-G p", "p_PSYGT": "PSY-GT p", "pboot_Jc": "Ĵ boot p"})
D = D[~D["样本"].isin(["CMT8 1990-2009"])].round(3)   # identical data to Tsy8 1990-2009
D.to_csv(R / "tabD_empirical.csv", index=False)
md += ["## 表 D　15 个美债样本（CMT8 1990–2009 与 Tsy8 1990–2009 数据相同，只列一次）", "", D.to_markdown(index=False), ""]
(HERE.parent / "TABLES17_ZH.md").write_text("# wk17 表格（自动生成：code/make_tables17.py）\n\n" + "\n".join(md))

# ---------- Figures ----------
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#666666",
                     "axes.labelcolor": "#191919", "xtick.color": "#666666", "ytick.color": "#666666"})
COL = {"SW": "#257de0", "PSY": "#f47230", "PSY-G": "#00b894", "PSY-GT": "#f2a600", "Ĵ": "#ee7fac"}
def bars(ax, cats, series, title, ylim=100, ref=None):
    k = len(series); wdt = .8 / k; x = np.arange(len(cats))
    for j, (name, vals) in enumerate(series.items()):
        v = np.asarray(vals, float)
        ax.bar(x + (j - (k - 1) / 2) * wdt, np.nan_to_num(v), wdt * .92, color=COL[name], label=name)
        for xi, vi in zip(x + (j - (k - 1) / 2) * wdt, v):
            if np.isnan(vi): continue
            ax.text(xi, min(vi, ylim) + 1, f"{vi:.0f}", ha="center", va="bottom", fontsize=6.5, color="#191919")
    if ref: ax.axhline(ref, color="#666666", lw=1, ls="--")
    ax.set_xticks(x); ax.set_xticklabels(cats, fontsize=8); ax.set_ylim(0, ylim * 1.08); ax.set_title(title, fontsize=10, loc="left")
    ax.yaxis.grid(True, color="#e5e5e5", lw=.6); ax.set_axisbelow(True)
try:
    plt.rcParams["font.family"] = ["Noto Sans CJK SC", "WenQuanYi Zen Hei", "DejaVu Sans"]
except Exception:
    pass
# Fig 1: yield-calibrated size and power, JKV17
fig, axs = plt.subplots(1, 2, figsize=(11, 3.6))
sz = ["null_iid", "null_ar06", "null_hetero", "null_ar09", "null_arma11", "null_meas"]
pw = ["alt_load_ar06", "alt_load_ar06_s075", "alt_load_ar06_s1", "alt_fac_ar06_s1"]
lab = dict(null_iid="iid", null_ar06="AR .6", null_hetero="het. AR", null_ar09="AR .9", null_arma11="ARMA", null_meas="persist.+meas.",
           alt_load_ar06="shift .5", alt_load_ar06_s075="shift .75", alt_load_ar06_s1="shift 1.0", alt_fac_ar06_s1="4th factor")
Ci = C.set_index("设计")
key = {sc: ("[size] " if sc.startswith("null") else "[功效] ") + SCZ[sc] for sc in SCZ}
for ax, scs, t, ref in ((axs[0], sz, "Size under H0 (%), JKV17 calibration, 5% level", 5), (axs[1], pw, "Raw power (%), JKV17 calibration, AR(0.6) errors (SW omitted: size 100%)", None)):
    ser = {} if ref is None else {"SW": [Ci.loc[key[s], "SW J"] for s in scs]}
    bars(ax, [lab[s] for s in scs], {**ser, "PSY": [Ci.loc[key[s], "PSY J"] for s in scs],
                                    "PSY-G": [Ci.loc[key[s], "PSY-G J"] for s in scs], "PSY-GT": [Ci.loc[key[s], "PSY-GT J"] for s in scs],
                                    "Ĵ": [Ci.loc[key[s], "Ĵ boot J"] for s in scs]}, t, ref=ref)
axs[0].legend(ncol=5, fontsize=8, frameon=False, loc="upper left", bbox_to_anchor=(0, -.12))
fig.tight_layout(); fig.savefig(FIG / "fig17_yield.png", dpi=180); plt.close(fig)
# Fig 2: Su-Wang designs, size N=T=100 and size-adjusted power
fig, axs = plt.subplots(1, 2, figsize=(11, 3.6))
a1 = A[A["N=T"] == 100].set_index("误差")
es = ["iid", "AR(0.6)", "AR(0.9)", "异质 AR", "AR(2)", "ARMA(1,1)"]; esl = ["iid", "AR .6", "AR .9", "het. AR", "AR(2)", "ARMA"]
bars(axs[0], esl, {"SW": a1.loc[es, "SW"], "PSY": a1.loc[es, "PSY"], "PSY-G": a1.loc[es, "PSY-G"], "PSY-GT": a1.loc[es, "PSY-GT"],
                   "Ĵ": a1.loc[es, "Ĵ bootstrap"]}, "Size (%), Su–Wang designs, N=T=100", ref=5)
b1 = B[(B["N=T"] == 100) & (B["误差"] == "AR(0.6)")]
bars(axs[1], ["break .1", "break .2", "multi .4", "multi .8", "smooth .5", "smooth 1"],
     {k: b1[k if k != "Ĵ" else "Ĵ (BT-GLS)"] for k in ("SW", "PSY", "PSY-G", "PSY-GT", "Ĵ")}, "Size-adjusted power (%), AR(0.6) errors, N=T=100")
axs[0].legend(ncol=5, fontsize=8, frameon=False, loc="upper left", bbox_to_anchor=(0, -.12))
fig.tight_layout(); fig.savefig(FIG / "fig17_suwang.png", dpi=180); plt.close(fig)
print((HERE.parent / "TABLES17_ZH.md").read_text()[:6000])
