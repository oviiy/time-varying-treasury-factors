"""Confirmation run for the differenced score test (D-score): 1000 reps, more nulls incl. identification-stress designs
(error variance / cross-correlation changes with constant loadings) and a power curve. CVs: PSY Sec 3.5 iid simulation
(random-walk factors, iid errors, then differenced), B=2000."""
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
from angles import resid

OUT = HERE.parent / "results"; R = 3
NMAP = {"JKV17": 17, "Treasury8": 8}
SCEN = ("null_iid,null_ar06,null_ar09,null_arma11,null_meas,null_cross_ar06,null_hetero,null_ar2,"
        "null_volslope_ar06,null_crosschg_ar06,null_vol15_ar03,"
        "alt_load_ar06_s1,alt_out_ar06_k05,alt_out_ar06_k10,alt_out_ar06_k20,alt_out_ar06_k30,alt_out_ar09_k20,alt_out_meas_k20").split(",")
COLS = ["c1 l=pa", "c1 l=12", "c2 l=pa", "c2 l=12"]


def dscore(X, r=R):
    dX = np.diff(X, axis=0); T, N = dX.shape
    F, E = resid(dX, r); s = F * (E.sum(1) / np.sqrt(N))[:, None]
    return np.concatenate([psyfast._ratio_cols(s, c * (T * N) ** (-0.2), ["pa", 12]).mean(1) for c in (1, 2)])


def null_task(a):
    T, N, b = a
    rng = np.random.default_rng(9_000_000 + 1000 * N + T + 7919 * b)
    X = np.cumsum(rng.standard_normal((T, R)), 0) @ rng.standard_normal((R, N)) + rng.standard_normal((T, N))
    return dict(T=T, N=N, **dict(zip(COLS, dscore(X))))


_M = None; _MU = None


def task(a):
    global _M, _MU
    ds, sc, T, rep = a
    if _M is None:
        _M = dgp.read_models(); _MU = means()
    seed = 7_000_000 + 10_000 * list(dgp.SCENARIOS).index(sc) + rep + (0 if T == 240 else 500_000)
    y, _ = dgp.simulate(_M[ds], sc, T, seed)
    return dict(dataset=ds, scenario=sc, T=T, rep=rep, **dict(zip(COLS, dscore(y + _MU[ds]))))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--reps", type=int, default=1000); ap.add_argument("--B", type=int, default=2000)
    a = ap.parse_args()
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        nd = pd.DataFrame(pool.map(null_task, [(T, N, b) for T in (240, 480) for N in (17, 8) for b in range(a.B)], chunksize=32))
        rows = pd.DataFrame(pool.map(task, [(ds, sc, T, r) for T in (240, 480) for sc in SCEN for ds in NMAP for r in range(a.reps)], chunksize=16))
    cv = nd.groupby(["T", "N"])[COLS].quantile(.95); cv.to_csv(OUT / "dscore_cv.csv")
    rows.to_csv(OUT / "dscore_rows.csv.gz", index=False)
    rows["N"] = rows.dataset.map(NMAP)
    for c in COLS:
        rows[c] = rows[c] > np.array([cv.loc[(t, n), c] for t, n in zip(rows["T"], rows.N)])
    s = rows.groupby(["T", "dataset", "scenario"])[COLS].mean().mul(100).round(1)
    s = s.reindex(SCEN, level="scenario")
    s.to_csv(OUT / "dscore_summary.csv"); pd.set_option("display.width", 250); print(s.to_string()); print(cv.round(3))
