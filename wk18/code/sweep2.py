"""wk18: full grid over PSY's own tuning choices (combinations, not one at a time).
Grid: K/HAC kernel in {Bartlett, Parzen, QS} x h constant c in {0.5,1,1.5,2,3} x HAC lag l in {pa(=5/6),8,12,18,24,36,48}
      x prewhitened HAC {no, AR(1)} x r in {3,4} x demean {no, yes}  = 840 variants.
Critical values: (iid) PSY Sec 3.5 simulation; (ar) same with AR(rho) errors matched to rho-hat of eps;
(oracle) the 95% quantile of the worst null design itself -- infeasible, used only to show the best size-power
trade-off any critical value could reach for that variant."""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, argparse, itertools
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import numpy as np, pandas as pd
import dgp
from lagsweep import means
from sweep import kfun, NU0, ar_err, RHO_GRID

OUT = HERE.parent / "results"
NMAP = {"JKV17": 17, "Treasury8": 8}
NULLS = "null_iid,null_ar06,null_ar09,null_arma11,null_meas,null_cross_ar06,null_hetero".split(",")
ALTS = "alt_load_ar06_s1,alt_out_ar06_k10,alt_out_ar06_k20,alt_out_ar09_k20,alt_out_meas_k20".split(",")
KS, CS, LS, PWS, RS, DMS = ("B", "P", "Q"), (.5, 1, 1.5, 2, 3), ("pa", 8, 12, 18, 24, 36, 48), (0, 1), (3, 4), (0, 1)
GRID = list(itertools.product(KS, CS, LS, PWS, RS, DMS))
_KM = {}


def all_stats(X):
    T, N = X.shape
    pa = int(np.ceil(0.75 * T ** (1 / 3)))
    out = np.empty(len(GRID)); rho = None
    cache = {}
    for r, dm in itertools.product(RS, DMS):
        Y = X - X.mean(0) if dm else X
        U = np.linalg.svd(Y, full_matrices=False)[0][:, :r]
        e = (Y - U @ (U.T @ Y)).sum(1) / np.sqrt(N)
        if (r, dm) == (3, 0):
            rho = float(e[1:] @ e[:-1] / (e[:-1] @ e[:-1]))
        phi = float(np.clip(e[1:] @ e[:-1] / (e[:-1] @ e[:-1]), -.97, .97)); u = e[1:] - phi * e[:-1]
        ge = np.array([e[j:] @ e[:T - j] / T for j in range(T)])
        gu = np.array([u[j:] @ u[:T - 1 - j] / (T - 1) for j in range(T - 1)])
        cache[(r, dm)] = (e, ge, gu, phi)
    Qc = {}
    for i, (k, c, l, pw, r, dm) in enumerate(GRID):
        e, ge, gu, phi = cache[(r, dm)]
        h = c * (T * N) ** (-0.2)
        if (k, c, r, dm) not in Qc:
            key = (T, round(h, 10), k)
            if key not in _KM:
                t = np.arange(T); _KM[key] = kfun((t[:, None] - t[None, :]) / (T * h), k)
            Qc[(k, c, r, dm)] = e @ _KM[key] @ e / T
        L = pa if l == "pa" else l
        g = gu if pw else ge
        J = np.arange(1, len(g)) if k == "Q" else np.arange(1, L + 1)
        v = (g[0] + 2 * np.sum(kfun(J / (L + 1), k) * g[J])) / ((1 - phi) ** 2 if pw else 1)
        out[i] = (Qc[(k, c, r, dm)] - v) / (np.sqrt(2 * NU0[k] * h) * v)
    return out, rho


def null_task(a):
    T, N, rho, b = a
    rng = np.random.default_rng(5_000_000 + 1000 * N + T + 7919 * b + int(1e6 * rho))
    X = rng.standard_normal((T, 3)) @ rng.standard_normal((3, N)) + ar_err(rng, T, N, rho)
    z, rh = all_stats(X)
    return T, N, rho, rh, z.astype(np.float32)


_M = None; _MU = None


def task(a):
    global _M, _MU
    ds, sc, T, rep = a
    if _M is None:
        _M = dgp.read_models(); _MU = means()
    seed = 7_000_000 + 10_000 * list(dgp.SCENARIOS).index(sc) + rep + (0 if T == 240 else 500_000)
    y, _ = dgp.simulate(_M[ds], sc, T, seed)
    z, rh = all_stats(y + _MU[ds])
    return ds, sc, T, rh, z.astype(np.float32)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--reps", type=int, default=300); ap.add_argument("--B", type=int, default=400)
    a = ap.parse_args()
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        nd = list(pool.map(null_task, [(T, N, rho, b) for T in (240, 480) for N in (17, 8) for rho in RHO_GRID for b in range(a.B)], chunksize=16))
        rows = list(pool.map(task, [(ds, sc, T, r) for T in (240, 480) for sc in NULLS + ALTS for ds in NMAP for r in range(a.reps)], chunksize=8))
    np.savez_compressed(OUT / "sweep2_raw.npz", null_meta=np.array([(T, N, rho, rh) for T, N, rho, rh, _ in nd]),
                        null_z=np.stack([z for *_, z in nd]),
                        row_meta=np.array([(ds, sc, str(T), str(rh)) for ds, sc, T, rh, _ in rows]), row_z=np.stack([z for *_, z in rows]))
    pd.DataFrame(GRID, columns=["kernel", "c", "l", "prewhite", "r", "demean"]).to_csv(OUT / "sweep2_grid.csv", index_label="v")
    print("done", len(nd), len(rows))
