"""D-score with a dependent wild bootstrap null (Shao 2010): residuals of the differenced panel are multiplied by a
common (across maturities) multiplier series w_t with Bartlett covariance, bandwidth b=3; panel rebuilt as
common + residual*w, PCA re-estimated, statistic recomputed. Keeps the variance path and cross-sectional dependence
of the errors (robust to volatility breaks); multipliers have mean zero, so a loading change does not carry over.
B = 99 bootstrap draws per sample."""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, argparse
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import numpy as np, pandas as pd
import dgp, psyfast
from lagsweep import means

OUT = HERE.parent / "results"; R = 3; BW = 3
NMAP = {"JKV17": 17, "Treasury8": 8}
SCEN = ("null_iid,null_ar06,null_ar09,null_meas,null_cross_ar06,null_volslope_ar06,null_crosschg_ar06,null_vol15_ar03,"
        "alt_out_ar06_k10,alt_out_ar06_k20,alt_out_ar06_k30,alt_out_ar09_k20,alt_out_meas_k20").split(",")
if os.environ.get("SCEN"): SCEN = os.environ["SCEN"].split(",")
COLS = ["c1 l=pa", "c2 l=pa", "c2 l=12"]


def stat_d(dX):
    T, N = dX.shape
    U = np.linalg.svd(dX, full_matrices=False)[0][:, :R]; F = np.sqrt(T) * U
    E = dX - U @ (U.T @ dX)
    s = F * (E.sum(1) / np.sqrt(N))[:, None]
    z1 = psyfast._ratio_cols(s, (T * N) ** (-0.2), ["pa"]).mean(1)
    z2 = psyfast._ratio_cols(s, 2 * (T * N) ** (-0.2), ["pa", 12]).mean(1)
    return np.r_[z1, z2], U, E


def wild_test(X, rng, B=99):
    dX = np.diff(X, axis=0); T = dX.shape[0]
    z0, U, E = stat_d(dX); C = dX - E
    zs = []
    for _ in range(B):
        z = rng.standard_normal(T + BW - 1)
        w = np.convolve(z, np.ones(BW), "valid") / np.sqrt(BW)
        zs.append(stat_d(C + E * w[:, None])[0])
    zs = np.array(zs)
    return (1 + (zs >= z0).sum(0)) / (1 + B)


_M = None; _MU = None


def task(a):
    global _M, _MU
    ds, sc, T, rep = a
    if _M is None:
        _M = dgp.read_models(); _MU = means()
    seed = 7_000_000 + 10_000 * list(dgp.SCENARIOS).index(sc) + rep + (0 if T == 240 else 500_000)
    y, _ = dgp.simulate(_M[ds], sc, T, seed)
    p = wild_test(y + _MU[ds], np.random.default_rng(seed + 12345))
    return dict(dataset=ds, scenario=sc, T=T, rep=rep, **dict(zip(COLS, p)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--reps", type=int, default=300); ap.add_argument("--tag", default="")
    a = ap.parse_args()
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        rows = pd.DataFrame(pool.map(task, [(ds, sc, T, r) for T in (240, 480) for sc in SCEN for ds in NMAP for r in range(a.reps)], chunksize=4))
    rows.to_csv(OUT / f"dwild{a.tag}_rows.csv.gz", index=False)
    s = rows.groupby(["T", "dataset", "scenario"])[COLS].agg(lambda p: 100 * np.mean(p <= .05)).round(1).reindex(SCEN, level="scenario")
    s.to_csv(OUT / f"dwild{a.tag}_summary.csv"); pd.set_option("display.width", 250); print(s.to_string())
