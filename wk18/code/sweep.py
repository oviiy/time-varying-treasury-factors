"""wk18: systematic sweep of the tuning choices inside the Peng-Su-Yan (2025) test, on the yield-calibrated designs.
Statistic (PSY eq.): Z = (Q - LRV) / (sqrt(2 nu0 h) LRV), Q = T^{-1} sum_{t,s} K((t-s)/(T h)) eps_t eps_s,
eps_t = N^{-1/2} sum_i e_it from global PCA with r factors. Knobs varied one at a time around the PSY default
(Bartlett K, h = (TN)^{-1/5}, Bartlett HAC with l = ceil(.75 T^{1/3}), r = 3, no demeaning):
  h constant c (h = c (TN)^{-1/5}); kernel K and HAC kernel (Bartlett/Parzen/QS); HAC lag l;
  prewhitened HAC (Andrews-Monahan AR(1)); r = 4; demeaned data; a few combinations.
Critical values: (a) PSY Sec. 3.5 simulation, iid errors; (b) same simulation but with AR(rho) errors, rho matched to
the AR(1) coefficient of eps estimated from the data (interpolated on a grid). (b) extends the paper's simulation scheme."""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, argparse
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import numpy as np, pandas as pd
import dgp
from lagsweep import means

OUT = HERE.parent / "results"
NMAP = {"JKV17": 17, "Treasury8": 8}
SCEN = ("null_iid,null_ar06,null_ar09,null_arma11,null_meas,null_cross_ar06,null_hetero,"
        "alt_load_ar06,alt_load_ar06_s1,alt_out_ar06_k10,alt_out_ar06_k20,alt_out_ar09_k20,alt_out_meas_k20").split(",")
RHO_GRID = (0.0, 0.3, 0.5, 0.6, 0.7, 0.8, 0.85, 0.9, 0.95)

NU0 = {"B": 2 / 3, "P": 151 / 280, "Q": 1.0}


def kfun(x, k):
    x = np.abs(x)
    if k == "B":
        return np.clip(1 - x, 0, None)
    if k == "P":
        return np.where(x <= .5, 1 - 6 * x ** 2 + 6 * x ** 3, np.where(x <= 1, 2 * (1 - x) ** 3, 0.0))
    z = 6 * np.pi * x / 5
    with np.errstate(divide="ignore", invalid="ignore"):
        v = 25 / (12 * np.pi ** 2 * x ** 2) * (np.sin(z) / z - np.cos(z))
    return np.where(x == 0, 1.0, v)


# name: (c, kernel, lag, prewhite, r, demean)
V = {
    "base(PSY)": (1, "B", "pa", 0, 3, 0),
    "h×0.5": (.5, "B", "pa", 0, 3, 0), "h×2": (2, "B", "pa", 0, 3, 0),
    "Parzen": (1, "P", "pa", 0, 3, 0), "QS": (1, "Q", "pa", 0, 3, 0),
    "l=12": (1, "B", 12, 0, 3, 0), "l=24": (1, "B", 24, 0, 3, 0), "l=36": (1, "B", 36, 0, 3, 0),
    "prewhite": (1, "B", "pa", 1, 3, 0), "prewhite,l=12": (1, "B", 12, 1, 3, 0),
    "r=4": (1, "B", "pa", 0, 4, 0), "demean": (1, "B", "pa", 0, 3, 1),
    "h×2,l=24": (2, "B", 24, 0, 3, 0), "h×2,l=36": (2, "B", 36, 0, 3, 0), "QS,l=24": (1, "Q", 24, 0, 3, 0),
    "Parzen,l=24": (1, "P", 24, 0, 3, 0),
}
NAMES = list(V)
_KM = {}


def eps_of(X, r, dm):
    X = X - X.mean(0) if dm else X
    T, N = X.shape
    U = np.linalg.svd(X, full_matrices=False)[0][:, :r]
    return (X - U @ (U.T @ X)).sum(1) / np.sqrt(N)


def stat(eps, N, c, k, l, pw):
    T = len(eps); h = c * (T * N) ** (-0.2)
    key = (T, round(h, 10), k)
    if key not in _KM:
        t = np.arange(T); _KM[key] = kfun((t[:, None] - t[None, :]) / (T * h), k)
    Q = eps @ _KM[key] @ eps / T
    l = int(np.ceil(0.75 * T ** (1 / 3))) if l == "pa" else l
    u, phi = eps, 0.0
    if pw:
        phi = float(np.clip(eps[1:] @ eps[:-1] / (eps[:-1] @ eps[:-1]), -.97, .97)); u = eps[1:] - phi * eps[:-1]
    Tu = len(u); J = np.arange(1, Tu if k == "Q" else l + 1)
    g = np.array([u[j:] @ u[:Tu - j] / Tu for j in np.r_[0, J]])
    v = g[0] + 2 * np.sum(kfun(J / (l + 1), k) * g[1:])
    v = v / (1 - phi) ** 2
    return (Q - v) / (np.sqrt(2 * NU0[k] * h) * v)


def all_stats(X):
    N = X.shape[1]; E = {}
    out = []
    for n in NAMES:
        c, k, l, pw, r, dm = V[n]
        if (r, dm) not in E:
            E[(r, dm)] = eps_of(X, r, dm)
        out.append(stat(E[(r, dm)], N, c, k, l, pw))
    e = E[(3, 0)]
    rho = float(e[1:] @ e[:-1] / (e[:-1] @ e[:-1]))
    return np.array(out), rho


def ar_err(rng, T, N, rho, burn=200):
    z = rng.standard_normal((T + burn, N)); e = np.empty_like(z); e[0] = z[0]
    for s in range(1, T + burn):
        e[s] = rho * e[s - 1] + np.sqrt(1 - rho ** 2) * z[s]
    return e[burn:]


def null_task(a):
    T, N, rho, b = a
    rng = np.random.default_rng(5_000_000 + 1000 * N + T + 7919 * b + int(1e6 * rho))
    X = rng.standard_normal((T, 3)) @ rng.standard_normal((3, N)) + ar_err(rng, T, N, rho)
    z, rh = all_stats(X)
    return dict(T=T, N=N, rho=rho, rhohat=rh, **dict(zip(NAMES, z)))


_M = None; _MU = None


def task(a):
    global _M, _MU
    ds, sc, T, rep = a
    if _M is None:
        _M = dgp.read_models(); _MU = means()
    seed = 7_000_000 + 10_000 * list(dgp.SCENARIOS).index(sc) + rep + (0 if T == 240 else 500_000)
    y, _ = dgp.simulate(_M[ds], sc, T, seed)
    z, rh = all_stats(y + _MU[ds])
    return dict(dataset=ds, scenario=sc, T=T, rep=rep, rhohat=rh, **dict(zip(NAMES, z)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--reps", type=int, default=300); ap.add_argument("--B", type=int, default=400)
    a = ap.parse_args()
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        nd = pd.DataFrame(pool.map(null_task, [(T, N, rho, b) for T in (240, 480) for N in (17, 8) for rho in RHO_GRID
                                                for b in range(a.B)], chunksize=16))
        nd.to_csv(OUT / "sweep_null.csv.gz", index=False)
        rows = pd.DataFrame(pool.map(task, [(ds, sc, T, r) for T in (240, 480) for sc in SCEN for ds in NMAP
                                            for r in range(a.reps)], chunksize=8))
    rows.to_csv(OUT / "sweep_rows.csv.gz", index=False)
    rows["N"] = rows.dataset.map(NMAP)
    g = nd.groupby(["T", "N", "rho"])
    cv = g[NAMES].quantile(.95); rmed = g.rhohat.median()
    recs = []
    for (T, N), d in rows.groupby(["T", "N"]):
        grid_r = rmed.loc[(T, N)].values                          # median rho-hat at each true rho (monotone)
        for n in NAMES:
            cvi = cv.loc[(T, N), n].values
            c_iid = cvi[0]
            c_ar = np.interp(d.rhohat.clip(grid_r[0], grid_r[-1]), grid_r, cvi)
            recs.append(pd.DataFrame(dict(T=T, dataset=d.dataset, scenario=d.scenario, variant=n,
                                          rej_iid=d[n] > c_iid, rej_ar=d[n] > c_ar)))
    R = pd.concat(recs)
    s = R.groupby(["variant", "T", "dataset", "scenario"])[["rej_iid", "rej_ar"]].mean().mul(100).round(1)
    s.to_csv(OUT / "sweep_summary.csv")
    print(s.unstack("scenario").to_string())
