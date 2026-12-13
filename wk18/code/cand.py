"""wk18 candidates, step 1: aggregation (cross-sectional sum = PSY vs per-maturity average 'trace') x HAC lag.
Yield-calibrated designs (wk17 DGP and seeds), raw levels (factor means in the loading span, see lagsweep.py).
Critical values: PSY Sec 3.5 iid simulation with the same (T, N, r, h, l, aggregation), B=999."""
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

OUT = HERE.parent / "results"; R = 3
LAGS = ["pa", 12, 18, 24, 36]
SCEN = ("null_iid,null_ar06,null_ar09,null_hetero,null_arma11,null_meas,null_cross_ar06,"
        "alt_load_ar06_s025,alt_load_ar06,alt_load_ar06_s075,alt_load_ar06_s1,alt_load_hetero_s075,alt_fac_ar06_s1,"
        "alt_load_ar09_s05,alt_load_ar09_s1,alt_load_meas_s1").split(",")
NMAP = {"JKV17": 17, "Treasury8": 8}
if os.environ.get("SCEN"): SCEN = os.environ["SCEN"].split(",")
_M = None; _MU = None


def both(X):
    return np.r_[psyfast.stats(X, R, LAGS)[0], psyfast.stats_trace(X, R, LAGS)]


COLS = [f"{a}_{l}" for a in ("sum", "trace") for l in LAGS]


def task(a):
    global _M, _MU
    ds, sc, T, rep = a
    if _M is None:
        _M = dgp.read_models(); _MU = means()
    seed = 7_000_000 + 10_000 * list(dgp.SCENARIOS).index(sc) + rep + (0 if T == 240 else 500_000)
    y, _ = dgp.simulate(_M[ds], sc, T, seed)
    return dict(dataset=ds, scenario=sc, T=T, rep=rep, **dict(zip(COLS, both(y + _MU[ds]))))


def null_task(a):
    T, N, b = a
    rng = np.random.default_rng(3_000_000 + 1000 * N + T + 7919 * b)
    X = rng.standard_normal((T, R)) @ rng.standard_normal((R, N)) + rng.standard_normal((T, N))
    return dict(T=T, N=N, **dict(zip(COLS, both(X))))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--reps", type=int, default=500); ap.add_argument("--B", type=int, default=999)
    a = ap.parse_args()
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        nd = pd.DataFrame(pool.map(null_task, [(T, N, b) for T in (240, 480) for N in (17, 8) for b in range(a.B)], chunksize=32))
        cv = nd.groupby(["T", "N"])[COLS].quantile(.95)
        rows = pd.DataFrame(pool.map(task, [(ds, sc, T, r) for T in (240, 480) for sc in SCEN for ds in NMAP for r in range(a.reps)], chunksize=8))
    rows.to_csv(OUT / f"cand{os.environ.get('TAG','')}_rows.csv.gz", index=False); cv.to_csv(OUT / f"cand{os.environ.get('TAG','')}_cv.csv")
    rows["N"] = rows.dataset.map(NMAP)
    for c in COLS:
        rows["rej_" + c] = rows[c] > np.array([cv.loc[(t, k), c] for t, k in zip(rows["T"], rows.N)])
    s = rows.groupby(["T", "dataset", "scenario"])[["rej_" + c for c in COLS]].mean().mul(100).round(1)
    s.columns = COLS; s.to_csv(OUT / f"cand{os.environ.get('TAG','')}_summary.csv")
    pd.set_option("display.width", 250); print(s.to_string())
