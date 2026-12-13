"""wk18 diagnostic 1: size of the original PSY test as N grows, under persistent errors.
DGP (a) generic: x_it = mu_i + lam_i' f_t + e_it, r=3, lam ~ N(1,1), f AR(0.8) unit var, mu_i=0.
DGP (b) yield: NS loadings calibrated to JKV17 (rank 3), maturities spread evenly on [3,120] months
        to N points, factor AR(1) dynamics from the calibration, residual sd interpolated over maturity,
        factor means = projection of the maturity means on the NS loadings (raw yield levels, mean in factor span).
Errors: AR(rho) unit marginal variance, independent across i (times residual sd in (b)).
Critical values: PSY Sec 3.5 simulation (iid N(0,1) DGP with same T, N, r, h, l), B=999."""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, argparse
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import numpy as np, pandas as pd
import psyfast
from factor_models import fit_nss, ar1_params, ns_loadings

OUT = HERE.parent / "results"; R = 3
NS = (8, 17, 30, 50, 100, 200); TS = (240, 480); RHOS = (0.0, 0.6, 0.9)
LAGS = ["pa"]
_YM = None


def yield_model():
    global _YM
    if _YM is None:
        d = pd.read_csv(os.path.join(os.environ.get("TVTF_RAW", "/mnt/project-files/wk16/data/raw"), "JKV17.csv"))
        y = d.drop(columns="date").to_numpy(float); m = np.array([int(c) for c in d.columns[1:]])
        load, f, decay = fit_nss(y, 3, m)
        rho, sd = ar1_params(f)
        res_sd = (y - y.mean(0) - f @ load.T).std(0, ddof=1)
        # factor means: project the maturity means on the NS loadings so the mean lies in the factor span
        # (an out-of-span mean acts as an extra factor in un-demeaned PCA and distorts size by itself)
        fmean = np.linalg.lstsq(load, y.mean(0), rcond=None)[0]
        _YM = dict(m=m, decay=decay, rho=rho, sd=sd, res_sd=res_sd, fmean=fmean)
    return _YM


def ar_errors(rng, T, N, rho, burn=200):
    z = rng.standard_normal((T + burn, N)); e = np.empty_like(z); e[0] = z[0]
    c = np.sqrt(1 - rho ** 2)
    for s in range(1, T + burn):
        e[s] = rho * e[s - 1] + c * z[s]
    return e[burn:]


def ar_factors(rng, T, rho, sd, burn=200):
    z = rng.standard_normal((T + burn, len(rho))) * sd; f = np.zeros_like(z)
    for s in range(1, T + burn):
        f[s] = rho * f[s - 1] + z[s]
    return f[burn:]


def simulate(design, T, N, rho, seed):
    rng = np.random.default_rng(seed)
    if design == "generic":
        lam = 1 + rng.standard_normal((N, R))
        f = ar_factors(rng, T, np.full(R, .8), np.full(R, np.sqrt(1 - .64)))
        return f @ lam.T + ar_errors(rng, T, N, rho)
    M = yield_model()
    mat = np.linspace(3, 120, N)
    load = ns_loadings(mat, M["decay"])
    f = ar_factors(rng, T, M["rho"], M["sd"])
    sd = np.interp(mat, M["m"], M["res_sd"])
    return (f + M["fmean"]) @ load.T + ar_errors(rng, T, N, rho) * sd


def task(a):
    design, T, N, rho, rep = a
    seed = 18_000_000 + 100_000 * (design == "yield") + 10_000 * NS.index(N) + 1000 * TS.index(T) \
        + 100_000_000 * RHOS.index(rho) + rep
    X = simulate(design, T, N, rho, seed)
    z, l = psyfast.stats(X, R, LAGS)
    return dict(design=design, T=T, N=N, rho=rho, rep=rep, z=float(z[0]), l=int(l[0]))


def null_task(a):
    T, N, b = a
    rng = np.random.default_rng(900_000 + 1000 * N + T + 7919 * b)
    X = rng.standard_normal((T, R)) @ rng.standard_normal((R, N)) + rng.standard_normal((T, N))
    return T, N, float(psyfast.stats(X, R, LAGS)[0][0])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--reps", type=int, default=500); ap.add_argument("--B", type=int, default=999)
    a = ap.parse_args(); OUT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        nd = list(pool.map(null_task, [(T, N, b) for T in TS for N in NS for b in range(a.B)], chunksize=32))
        cv = pd.DataFrame(nd, columns=["T", "N", "z"]).groupby(["T", "N"]).z.quantile(.95)
        tasks = [(d, T, N, rho, rep) for d in ("generic", "yield") for T in TS for N in NS for rho in RHOS for rep in range(a.reps)]
        rows = list(pool.map(task, tasks, chunksize=16))
    df = pd.DataFrame(rows)
    df["cv"] = [cv[(t, n)] for t, n in zip(df["T"], df.N)]
    df["rej_sim"] = df.z > df.cv; df["rej_norm"] = df.z > 1.6449
    df.to_csv(OUT / "ngrad_rows.csv.gz", index=False)
    s = df.groupby(["design", "T", "rho", "N"])[["rej_sim", "rej_norm"]].mean().mul(100).round(1)
    s.to_csv(OUT / "ngrad_summary.csv")
    print(cv.round(3).to_string())
    print(s.rej_sim.unstack("N").to_string())
