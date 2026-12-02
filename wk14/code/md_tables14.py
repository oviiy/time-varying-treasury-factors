"""Markdown tables for the wk14 write-up (reads results/*.jsonl and wk13 panels)."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
R = HERE.parent / "results"
W13 = HERE.parents[1] / "wk13" / "results"
LAB = {"null_iid": "iid", "null_ar06": "AR(0.6)", "null_ar09": "AR(0.9)", "null_hetero": "异质 AR(0.2–0.7)",
       "null_ar2": "AR(2)", "null_arma11": "ARMA(1,1)", "null_meas": "持久成分 + 测量误差",
       "null_cross_ar06": "跨期限相关（恒定）", "null_crosschg_ar06": "跨期限相关后半段改变",
       "null_vol15_ar03": "波动 ×1.5（同比例）", "null_volslope_ar03": "波动不同比例（短×1、长×2），AR(0.3)",
       "null_volslope_ar06": "波动不同比例，AR(0.6)", "null_r4_iid": "真秩 4，r=4，iid", "null_r4_ar06": "真秩 4，r=4，AR(0.6)",
       "alt_load_ar06_s025": "载荷变化 0.25 强度，AR(0.6)", "alt_load_ar06": "载荷变化 0.5 强度，AR(0.6)",
       "alt_load_ar06_s075": "载荷变化 0.75 强度，AR(0.6)", "alt_load_ar06_s1": "载荷变化 全强度，AR(0.6)",
       "alt_load_hetero_s075": "载荷变化 0.75 强度，异质 AR", "alt_load_vol_s1": "载荷变化 + 波动 ×1.5",
       "alt_fac_ar06_s1": "第四因子出现，全强度，AR(0.6)", "alt_fac_ar03": "第四因子出现，半强度，AR(0.3)"}
NULLMAP = {"alt_load_ar06": "null_ar06", "alt_load_ar06_s025": "null_ar06", "alt_load_ar06_s075": "null_ar06",
           "alt_load_ar06_s1": "null_ar06", "alt_fac_ar06_s1": "null_ar06", "alt_load_hetero_s075": "null_hetero",
           "alt_load_vol_s1": "null_vol15_ar03"}


def load(tag, base=R):
    p = base / f"{tag}_panels.jsonl"
    return pd.read_json(p, lines=True) if p.exists() else pd.DataFrame(columns=["dataset", "scenario", "method", "reject", "stat", "fit_rank"])


def rate(d, sc, m, ds):
    g = d[(d.scenario == sc) & (d.method == m) & (d.dataset == ds)]
    return (100 * g.reject.mean(), len(g)) if len(g) else (np.nan, 0)


def sadj(d, sc, m, ds):
    a = d[(d.scenario == sc) & (d.method == m) & (d.dataset == ds)]
    n = d[(d.scenario == NULLMAP.get(sc, "")) & (d.method == m) & (d.dataset == ds)]
    if len(a) == 0 or len(n) < 50:
        return np.nan
    return 100 * (a.stat > np.quantile(n.stat, .95)).mean()


def f(v):
    return "–" if v is None or (isinstance(v, float) and np.isnan(v)) else f"{v:.1f}"


def pair(d, sc, m, fn=rate):
    vals = [fn(d, sc, m, ds) for ds in ("JKV17", "Treasury8")]
    vals = [v[0] if isinstance(v, tuple) else v for v in vals]
    return f"{f(vals[0])} / {f(vals[1])}"


def main():
    d = pd.concat([load(t) for t in ("main", "cmp", "loo", "asy")], ignore_index=True)
    w = pd.concat([load("boot", W13)], ignore_index=True)
    w = w[w.method.isin(["gls_aic_h2", "btJ_bt_boot"])].copy()
    w["method"] = w.method.map({"gls_aic_h2": "wk12", "btJ_bt_boot": "wk13"})
    d = pd.concat([d, w], ignore_index=True)
    d = d[d.fit_rank == d.scenario.map(lambda s: 4 if "_r4_" in s else 3)]
    cols = [("wk12", "原方法 sieve-AR GLS-J（wk12）"), ("wk13", "wk13 BT-GLS J"), ("pca+std", "PC 因子 + 修正 bootstrap"),
            ("bt_ar+std", "wk13 因子步 + 修正 bootstrap"), ("bt_wp+std", "**最终：BT 因子 + 修正 bootstrap**"),
            ("bt_wp+asy", "最终统计量，N(0,1)")]
    nulls = [s for s in LAB if s.startswith("null")]
    alts = [s for s in LAB if s.startswith("alt")]
    out = ["**表 A：size（%，5% 水平；JKV17 / Treasury8）**", "",
           "| null | " + " | ".join(c[1] for c in cols) + " |", "|---" * (len(cols) + 1) + "|"]
    for s in nulls:
        out.append(f"| {LAB[s]} | " + " | ".join(pair(d, s, m) for m, _ in cols) + " |")
    out += ["", "**表 B：power（%，raw；括号里是 size-adjusted power）**", "",
            "| 备择 | " + " | ".join(c[1] for c in cols) + " |", "|---" * (len(cols) + 1) + "|"]
    for s in alts:
        cells = []
        for m, _ in cols:
            raw = pair(d, s, m)
            sa = pair(d, s, m, sadj) if s in NULLMAP and m != "bt_wp+asy" else None
            cells.append(raw + (f"（{sa}）" if sa and sa != "– / –" else ""))
        out.append(f"| {LAB[s]} | " + " | ".join(cells) + " |")
    reps = d.groupby("method").apply(lambda g: g.groupby(["dataset", "scenario"]).size().min())
    out += ["", "每格次数（最少）：" + "，".join(f"{m} {int(reps.get(m, 0))}" for m, _ in cols if m in reps)]
    loo = load("loo")
    if len(loo):
        out += ["", "**表 C：Treasury8 上的留一法因子（每格 100 次）**", "", "| 情形 | 最终方法 | 留一法因子 |", "|---|---|---|"]
        for s in sorted(loo.scenario.unique(), key=lambda s: list(LAB).index(s)):
            a = rate(d, s, "bt_wp+std", "Treasury8")[0]; b = rate(d, s, "bt_wp+loo+std", "Treasury8")[0]
            out.append(f"| {LAB[s]} | {f(a)} | {f(b)} |")
    rm = load("rmis")
    if len(rm):
        out += ["", "**表 D：因子个数设定错误（最终方法，每格 100 次）**", "", "| 情形 | 真秩 | 估计用 r | JKV17 | Treasury8 |", "|---|---|---|---|---|"]
        for (s, fr), g in rm.groupby(["scenario", "fit_rank"]):
            tr = 4 if "_r4_" in s else 3
            v = [100 * g[g.dataset == ds].reject.mean() for ds in ("JKV17", "Treasury8")]
            lab = {"null_r4_iid": "常数载荷，iid", "null_r4_ar06": "常数载荷，AR(0.6)"}.get(s, LAB.get(s, s))
            out.append(f"| {lab} | {tr} | {fr} | {f(v[0])} | {f(v[1])} |")
    (R / "tables14.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
