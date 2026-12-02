"""Collect wk14 Monte Carlo results (+ wk13 comparison columns on the same seeds) into final tables."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
R = HERE.parent / "results"
W13 = HERE.parents[1] / "wk13" / "results"
NULLMAP = {"alt_load_ar06": "null_ar06", "alt_load_ar06_s025": "null_ar06", "alt_load_ar06_s075": "null_ar06",
           "alt_load_ar06_s1": "null_ar06", "alt_fac_ar06_s1": "null_ar06", "alt_load_hetero_s075": "null_hetero",
           "alt_load_vol_s1": "null_vol15_ar03"}


def load(tag, base=R):
    p = base / f"{tag}_panels.jsonl"
    return pd.read_json(p, lines=True) if p.exists() else pd.DataFrame()


def main():
    d = pd.concat([load(t) for t in ("main", "cmp", "loo", "asy")], ignore_index=True)
    w = pd.concat([load("boot", W13), load("asy", W13)], ignore_index=True)
    w = w[w.method.isin(["gls_aic_h2", "btJ_bt_boot"])]
    w["method"] = w.method.map({"gls_aic_h2": "wk12_sieveGLS", "btJ_bt_boot": "wk13_btJ"})
    d = pd.concat([d, w], ignore_index=True)
    d = d[d.fit_rank == d.scenario.map(lambda s: 4 if "_r4_" in s else 3)]
    tab = d.groupby(["scenario", "dataset", "method"]).agg(rej=("reject", "mean"), n=("reject", "size")).reset_index()
    tab["rej"] *= 100
    tab.to_csv(R / "final14_rejections_long.csv", index=False, float_format="%.2f")
    wide = tab.pivot_table(index=["scenario", "dataset"], columns="method", values="rej").round(1)
    nn = tab.pivot_table(index=["scenario", "dataset"], columns="method", values="n")
    wide.to_csv(R / "final14_rejections.csv")
    nn.to_csv(R / "final14_reps.csv")
    pd.set_option("display.width", 250)
    print(wide.to_string()); print(nn.min())
    out = []
    for (ds, m), g in d.groupby(["dataset", "method"]):
        for alt, nul in NULLMAP.items():
            a, n = g[g.scenario == alt], g[g.scenario == nul]
            if len(a) == 0 or len(n) < 50:
                continue
            q = np.quantile(n.stat, .95)
            out.append(dict(dataset=ds, method=m, scenario=alt, null=nul, raw=100 * a.reject.mean(),
                            sizeadj=100 * (a.stat > q).mean(), n_alt=len(a), n_null=len(n)))
    o = pd.DataFrame(out); o.to_csv(R / "final14_sizeadj.csv", index=False, float_format="%.1f")
    print(o.pivot_table(index=["scenario", "dataset"], columns="method", values="sizeadj").round(1).to_string())
    rm = load("rmis")
    if len(rm):
        print(rm.groupby(["scenario", "dataset", "fit_rank", "method"]).reject.agg(["mean", "size"]).to_string())
        rm.groupby(["scenario", "dataset", "fit_rank", "method"]).reject.agg(["mean", "size"]).to_csv(R / "final14_rank_misspec.csv")


if __name__ == "__main__":
    main()
