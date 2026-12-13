"""wk18 exploratory angles close to PSY (all evaluated on the yield-calibrated designs, raw levels).
 D-PSY    : PSY statistic on first differences dX (transformation of the data only; H0 is preserved under differencing).
 D-score  : score version (f_kt x averaged residual) on dX.
 L-geig   : levels, direction-optimal aggregation: largest generalized eigenvalue of (E'K_h E/T, E'W_l E/T),
            i.e. the PSY contrast for the worst-case weight vector w instead of w = 1 (no cancellation).
 D-geig   : same on dX.
 L-maxh   : levels, PSY with several h (c = 0.5, 1, 2), max of the standardized statistics.
Critical values: PSY Sec 3.5 simulation (iid factor model), same transformation applied, B=500."""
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
from scipy.linalg import eigh

OUT = HERE.parent / "results"; R = 3
NMAP = {"JKV17": 17, "Treasury8": 8}
SCEN = ("null_iid,null_ar06,null_ar09,null_arma11,null_meas,null_cross_ar06,null_hetero,"
        "alt_load_ar06_s1,alt_out_ar06_k10,alt_out_ar06_k20,alt_out_ar06_k30,alt_out_ar09_k20,alt_out_meas_k20").split(",")
NAMES = []


def resid(X, r=R):
    T = X.shape[0]
    U = np.linalg.svd(X, full_matrices=False)[0][:, :r]
    return np.sqrt(T) * U, X - U @ (U.T @ X)


def wmat(T, l):
    t = np.arange(T); return np.clip(1 - np.abs(t[:, None] - t[None, :]) / (l + 1), 0, None)


_W = {}


def geig(E, c, l):
    T, N = E.shape; h = c * (T * N) ** (-0.2)
    K = psyfast.kern(T, h)
    if (T, l) not in _W: _W[(T, l)] = wmat(T, l)
    A = E.T @ K @ E / T; B = E.T @ _W[(T, l)] @ E / T
    B = B + 1e-10 * np.trace(B) / N * np.eye(N)
    ev = eigh(A, B, eigvals_only=True)
    return ev[-1]


def stats(X):
    out = {}
    T, N = X.shape
    dX = np.diff(X, axis=0); Td = T - 1
    for lab, Y in (("L", X), ("D", dX)):
        F, E = resid(Y)
        eps = E.sum(1) / np.sqrt(N)
        for c in (1, 2):
            h = c * (len(Y) * N) ** (-0.2)
            z = psyfast._ratio_cols(eps[:, None], h, ["pa", 12])[:, 0]
            out[f"{lab}-PSY c{c} l=pa"], out[f"{lab}-PSY c{c} l=12"] = z
            s = F * eps[:, None]
            z = psyfast._ratio_cols(s, h, ["pa", 12]).mean(1)
            out[f"{lab}-score c{c} l=pa"], out[f"{lab}-score c{c} l=12"] = z
        rr = Y.shape[0]
        out[f"{lab}-geig l=pa"] = geig(E, 1, psyfast.pa_lag(rr)); out[f"{lab}-geig l=12"] = geig(E, 1, 12)
    zz = [psyfast._ratio_cols((resid(X)[1].sum(1) / np.sqrt(N))[:, None], c * (T * N) ** (-0.2), ["pa"])[0, 0] for c in (.5, 1, 2)]
    out["L-maxh"] = max(zz)
    return out


def null_task(a):
    T, N, b = a
    rng = np.random.default_rng(8_000_000 + 1000 * N + T + 7919 * b)
    X = rng.standard_normal((T, R)) @ rng.standard_normal((R, N)) + rng.standard_normal((T, N))
    # factors as random walks so that differencing returns iid factor innovations, matching dX of yields
    Xrw = np.cumsum(rng.standard_normal((T, R)), 0) @ rng.standard_normal((R, N)) + rng.standard_normal((T, N))
    s1 = stats(X); s2 = stats(Xrw)
    d = {k: v for k, v in s1.items() if k.startswith("L")}
    d.update({k: v for k, v in s2.items() if k.startswith("D")})
    return dict(T=T, N=N, **d)


_M = None; _MU = None


def task(a):
    global _M, _MU
    ds, sc, T, rep = a
    if _M is None:
        _M = dgp.read_models(); _MU = means()
    seed = 7_000_000 + 10_000 * list(dgp.SCENARIOS).index(sc) + rep + (0 if T == 240 else 500_000)
    y, _ = dgp.simulate(_M[ds], sc, T, seed)
    return dict(dataset=ds, scenario=sc, T=T, rep=rep, **stats(y + _MU[ds]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--reps", type=int, default=300); ap.add_argument("--B", type=int, default=500)
    a = ap.parse_args()
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        nd = pd.DataFrame(pool.map(null_task, [(T, N, b) for T in (240, 480) for N in (17, 8) for b in range(a.B)], chunksize=16))
        rows = pd.DataFrame(pool.map(task, [(ds, sc, T, r) for T in (240, 480) for sc in SCEN for ds in NMAP for r in range(a.reps)], chunksize=8))
    cols = [c for c in rows if c[:2] in ("L-", "D-")]
    cv = nd.groupby(["T", "N"])[cols].quantile(.95)
    rows.to_csv(OUT / "angles_rows.csv.gz", index=False); cv.to_csv(OUT / "angles_cv.csv")
    rows["N"] = rows.dataset.map(NMAP)
    for c in cols:
        rows[c] = rows[c] > np.array([cv.loc[(t, n), c] for t, n in zip(rows["T"], rows.N)])
    s = rows.groupby(["T", "dataset", "scenario"])[cols].mean().mul(100).round(1)
    s.to_csv(OUT / "angles_summary.csv"); pd.set_option("display.width", 300); print(s.T.to_string())
