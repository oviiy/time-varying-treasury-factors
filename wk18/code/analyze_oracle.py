"""Infeasible 'oracle' frontier: for each PSY variant, critical value = 95% quantile of the worst null in a set;
power at that critical value. Shows the best any critical-value rule could do for that statistic."""
import numpy as np, pandas as pd
from pathlib import Path
OUT = Path("/mnt/project-files/wk18/results")
d = np.load(OUT / "sweep2_raw.npz"); G = pd.read_csv(OUT / "sweep2_grid.csv")
rm = d["row_meta"]; rz = d["row_z"]; ds = rm[:, 0]; sc = rm[:, 1]; Tr = rm[:, 2].astype(int)
SETS = {"全部原假设": "null_iid,null_ar06,null_ar09,null_arma11,null_meas,null_cross_ar06,null_hetero",
        "去掉持久+测量误差": "null_iid,null_ar06,null_ar09,null_arma11,null_cross_ar06,null_hetero",
        "只到 AR(0.6)类": "null_iid,null_ar06,null_arma11,null_cross_ar06,null_hetero"}
ALTS = "alt_load_ar06_s1,alt_out_ar06_k10,alt_out_ar06_k20,alt_out_ar09_k20,alt_out_meas_k20".split(",")
res = []
for nm_, ns in SETS.items():
    ns = ns.split(",")
    for T in (240, 480):
        for D in ("JKV17", "Treasury8"):
            sel = (Tr == T) & (ds == D); Z = rz[sel]; S = sc[sel]
            cv = np.max([np.quantile(Z[S == s], .95, axis=0) for s in ns], axis=0)
            for a in ALTS:
                if a in ("alt_out_ar09_k20", "alt_out_meas_k20") and nm_ != "全部原假设" and (("ar09" in a and "null_ar09" not in ns) or ("meas" in a and "null_meas" not in ns)):
                    continue
                res.append(pd.DataFrame(dict(set=nm_, T=T, dataset=D, alt=a, v=G.v, pow=100 * (Z[S == a] > cv).mean(0))))
R = pd.concat(res)
best = R.groupby(["set", "alt", "v"]).pow.min().reset_index()          # worst over 4 cells
top = best.loc[best.groupby(["set", "alt"]).pow.idxmax()].merge(G, on="v")
pd.set_option("display.width", 250); print(top.round(1).to_string())
base = int(G[(G.kernel == 'B') & (G.c == 1) & (G.l == 'pa') & (G.prewhite == 0) & (G.r == 3) & (G.demean == 0)].v.iloc[0])
print("\nPSY default:"); print(best[best.v == base].round(1).to_string())
top.to_csv(OUT / "sweep2_oracle_best.csv", index=False)
