"""wk18 diagnostic 2: PSY with different HAC lags l on the wk17 yield-calibrated designs.
Same DGP and seeds as wk17 sim_yield_psy.py for T=240 (dgp.simulate). Two level conventions:
 'zero' = as simulated in wk17 (zero-mean factors), 'level' = maturity means of the calibration sample added
 (raw yield levels; PSY's power needs non-zero factor means).
Critical values: PSY Sec 3.5 simulation with the same (T, N, r, h, l-rule), B=999. For l proportional to T this
is the fixed-b critical value."""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, argparse
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import numpy as np, pandas as pd
import dgp, psyfast

OUT = HERE.parent / "results"; R = 3
LAGS = ["pa", 8, 12, 18, 24, 36, 48, 60, "and", "nw", "Th"]
LNAMES = ["l=5(PSY)" if False else "pa", "8", "12", "18", "24", "36", "48", "60", "Andrews", "NW", "Th"]
SCEN = ("null_iid,null_ar06,null_ar09,null_arma11,null_meas,"
        "alt_load_ar06_s025,alt_load_ar06,alt_load_ar06_s1,alt_fac_ar06_s1").split(",")
NMAP = {"JKV17": 17, "Treasury8": 8}
_M = None; _MU = None


def means():
    raw = Path(os.environ.get("TVTF_RAW", "/mnt/project-files/wk16/data/raw"))
    j = pd.read_csv(raw / "JKV17.csv").drop(columns="date").to_numpy(float)
    c = pd.read_csv(raw / "Tsy8.csv"); c = c[c.date.between("1990-01-01", "2009-12-31")].drop(columns="date").to_numpy(float)
    M = dgp.read_models()
    out = {}
    for k, y in (("JKV17", j), ("Treasury8", c)):     # project means on the rank-3 loadings (mean in factor span)
        L = M[k][3][0]; out[k] = L @ np.linalg.lstsq(L, y.mean(0), rcond=None)[0]
    return out


def task(a):
    global _M, _MU
    ds, sc, T, rep = a
    if _M is None:
        _M = dgp.read_models(); _MU = means()
    seed = 7_000_000 + 10_000 * list(dgp.SCENARIOS).index(sc) + rep + (0 if T == 240 else 500_000)
    y, _ = dgp.simulate(_M[ds], sc, T, seed)
    z0, l0 = psyfast.stats(y, R, LAGS)
    z1, l1 = psyfast.stats(y + _MU[ds], R, LAGS)
    return dict(dataset=ds, scenario=sc, T=T, rep=rep, **{f"zero_{n}": v for n, v in zip(LNAMES, z0)},
                **{f"level_{n}": v for n, v in zip(LNAMES, z1)}, l_and=int(l1[8]), l_nw=int(l1[9]))


def null_task(a):
    T, N, b = a
    rng = np.random.default_rng(3_000_000 + 1000 * N + T + 7919 * b)
    X = rng.standard_normal((T, R)) @ rng.standard_normal((R, N)) + rng.standard_normal((T, N))
    return dict(T=T, N=N, **dict(zip(LNAMES, psyfast.stats(X, R, LAGS)[0])))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--reps", type=int, default=500); ap.add_argument("--B", type=int, default=999)
    a = ap.parse_args()
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        nd = pd.DataFrame(pool.map(null_task, [(T, N, b) for T in (240, 480) for N in (17, 8) for b in range(a.B)], chunksize=32))
        cv = nd.groupby(["T", "N"])[LNAMES].quantile(.95)
        rows = pd.DataFrame(pool.map(task, [(ds, sc, T, r) for T in (240, 480) for sc in SCEN for ds in NMAP for r in range(a.reps)], chunksize=8))
    rows.to_csv(OUT / "lagsweep_rows.csv.gz", index=False); cv.to_csv(OUT / "lagsweep_cv.csv")
    rows["N"] = rows.dataset.map(NMAP)
    out = []
    for lv in ("zero", "level"):
        for n in LNAMES:
            c = np.array([cv.loc[(t, k), n] for t, k in zip(rows["T"], rows.N)])
            rows[f"rej_{lv}_{n}"] = rows[f"{lv}_{n}"] > c
    s = rows.groupby(["T", "dataset", "scenario"])[[c for c in rows if c.startswith("rej_")]].mean().mul(100).round(1)
    s.to_csv(OUT / "lagsweep_summary.csv")
    print(cv.round(2).to_string())
    for lv in ("level", "zero"):
        print("\n==", lv); print(s[[f"rej_{lv}_{n}" for n in LNAMES]].rename(columns=lambda c: c.split("_")[-1]).to_string())
    print(rows.groupby(["T", "dataset", "scenario"])[["l_and", "l_nw"]].median().to_string())
