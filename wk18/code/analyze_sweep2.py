import numpy as np, pandas as pd
from pathlib import Path
OUT = Path("/mnt/project-files/wk18/results")
d = np.load(OUT / "sweep2_raw.npz"); G = pd.read_csv(OUT / "sweep2_grid.csv")
nm = d["null_meta"]; nz = d["null_z"]; rm = d["row_meta"]; rz = d["row_z"]
NMAP = {"JKV17": 17, "Treasury8": 8}
NULLS = "null_iid,null_ar06,null_ar09,null_arma11,null_meas,null_cross_ar06,null_hetero".split(",")
ALTS = "alt_load_ar06_s1,alt_out_ar06_k10,alt_out_ar06_k20,alt_out_ar09_k20,alt_out_meas_k20".split(",")
ds = rm[:, 0]; sc = rm[:, 1]; Tr = rm[:, 2].astype(int); rh = rm[:, 3].astype(float)
recs = []
for T in (240, 480):
    for D, N in NMAP.items():
        m = (nm[:, 0] == T) & (nm[:, 1] == N)
        rhos = np.unique(nm[m, 2])
        cv = np.array([np.quantile(nz[m & (nm[:, 2] == r)], .95, axis=0) for r in rhos])     # (grid, V)
        rmed = np.array([np.median(nm[m & (nm[:, 2] == r), 3]) for r in rhos])
        sel = (Tr == T) & (ds == D)
        Z = rz[sel]; S = sc[sel]; RH = rh[sel]
        cv_iid = cv[0]
        idx = np.clip(np.interp(RH, rmed, np.arange(len(rhos))), 0, len(rhos) - 1)
        lo = np.floor(idx).astype(int); hi = np.ceil(idx).astype(int); w = (idx - lo)[:, None]
        cv_ar = cv[lo] * (1 - w) + cv[hi] * w
        cv_or = np.max([np.quantile(Z[S == s], .95, axis=0) for s in NULLS], axis=0)
        for name, C in (("iid", cv_iid[None, :]), ("ar", cv_ar), ("oracle", cv_or[None, :])):
            R = Z > C
            for s in NULLS + ALTS:
                recs.append(pd.DataFrame(dict(T=T, dataset=D, cv=name, scenario=s, v=G.v, rej=100 * R[S == s].mean(0))))
L = pd.concat(recs)
L.to_csv(OUT / "sweep2_rej_long.csv.gz", index=False)
W = L.pivot_table(index=["cv", "v", "T", "dataset"], columns="scenario", values="rej")
W["size_max"] = W[NULLS].max(1); W["pow_out_k20"] = W["alt_out_ar06_k20"]; W["pow_min"] = W[ALTS[1:]].min(1)
# worst case over the 4 (T, dataset) cells
A = W.groupby(["cv", "v"]).agg(size_max=("size_max", "max"), pow_k20=("pow_out_k20", "min"), pow_k20_mean=("pow_out_k20", "mean"),
                                 pow_min=("pow_min", "min"), size_meas=("null_meas", "max"), size_ar09=("null_ar09", "max"))
A = A.join(G.set_index("v"))
A.to_csv(OUT / "sweep2_variants.csv")
pd.set_option("display.width", 250)
for cvn in ("iid", "ar", "oracle"):
    a = A.loc[cvn]
    print(f"\n=== CV={cvn}: variants with worst-cell size <= 7%: {int((a.size_max <= 7).sum())} / {len(a)}; <=5%: {int((a.size_max <= 5).sum())}")
    print(a[a.size_max <= 7].sort_values("pow_k20", ascending=False).head(8).round(1).to_string())
    print("-- best power overall (any size):"); print(a.sort_values("pow_k20", ascending=False).head(4).round(1).to_string())
print("\n=== PSY default:"); print(A.xs(int(G[(G.kernel=='B')&(G.c==1)&(G.l=='pa')&(G.prewhite==0)&(G.r==3)&(G.demean==0)].v.iloc[0]), level="v").round(1).to_string())
