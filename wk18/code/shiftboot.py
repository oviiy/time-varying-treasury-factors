"""wk18 candidates, step 3: score-based PSY statistic with a circular-shift null distribution.
Statistic: psyfast.stats_score (PSY's kernel contrast on xi_ikt = f_kt e_it; 'ssum' and 'strace').
Null distribution: keep the estimated factors F, circularly shift the residual matrix E in time by s
(all maturities jointly, so serial AND cross-sectional dependence of the errors are kept exactly),
project off F (M_F E_s, mimicking re-estimation), recompute. Under H0 (errors independent of factors) the shifted
score has the same law; a loading change makes E line up with F only at s=0. No model for the errors is used.
p-value = share of shifts s in [T/5, 4T/5] with stat >= observed."""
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
LAGS = ["pa", 12, 24]
SCEN = ("null_iid,null_ar06,null_ar09,null_arma11,null_meas,null_cross_ar06,null_hetero,"
        "alt_load_ar06,alt_load_ar06_s1,alt_load_hetero_s075,alt_fac_ar06_s1,alt_load_ar09_s1,alt_load_meas_s1").split(",")
NMAP = {"JKV17": 17, "Treasury8": 8}
if os.environ.get("SCEN"): SCEN = os.environ["SCEN"].split(",")
_M = None; _MU = None


def score_from(F, E, h, N):
    T = F.shape[0]
    XI = F[:, :, None] * E[:, None, :]
    Zk = psyfast._ratio_cols(XI.sum(2) / np.sqrt(N), h, LAGS)      # (lags, r)
    return np.r_[Zk.mean(1), Zk.max(1)]


REEST = True


def shift_test(X, r=R, step=2):
    T, N = X.shape; h = (T * N) ** (-0.2)
    U, S, Vt = np.linalg.svd(X, full_matrices=False)
    F = np.sqrt(T) * U[:, :r]
    E = X - F @ (F.T @ X) / T
    z0 = score_from(F, E, h, N)
    zs = []
    for s in range(T // 5, 4 * T // 5 + 1, step):
        Es = np.roll(E, s, axis=0)
        if REEST:   # rebuild the panel and re-run PCA, so the bootstrap carries the factor-estimation effect
            Xs = F @ (F.T @ X) / T + Es
            Us = np.linalg.svd(Xs, full_matrices=False)[0]; Fs = np.sqrt(T) * Us[:, :r]
            zs.append(score_from(Fs, Xs - Fs @ (Fs.T @ Xs) / T, h, N))
        else:
            Es = Es - F @ (F.T @ Es) / T
            zs.append(score_from(F, Es, h, N))
    zs = np.array(zs)
    return z0, (1 + (zs >= z0).sum(0)) / (1 + len(zs))


COLS = [f"{a}_{l}" for a in ("ssum", "smax") for l in LAGS]


def task(a):
    global _M, _MU
    ds, sc, T, rep = a
    if _M is None:
        _M = dgp.read_models(); _MU = means()
    seed = 7_000_000 + 10_000 * list(dgp.SCENARIOS).index(sc) + rep + (0 if T == 240 else 500_000)
    y, _ = dgp.simulate(_M[ds], sc, T, seed)
    z, p = shift_test(y + _MU[ds])
    return dict(dataset=ds, scenario=sc, T=T, rep=rep, **{"p_" + c: v for c, v in zip(COLS, p)})


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--reps", type=int, default=300); ap.add_argument("--tag", default="")
    ap.add_argument("--noreest", action="store_true")
    a = ap.parse_args(); REEST = not a.noreest
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        rows = pd.DataFrame(pool.map(task, [(ds, sc, T, r) for T in (240, 480) for sc in SCEN for ds in NMAP for r in range(a.reps)], chunksize=4))
    rows.to_csv(OUT / f"shift{a.tag}_rows.csv.gz", index=False)
    s = rows.groupby(["T", "dataset", "scenario"])[["p_" + c for c in COLS]].agg(lambda p: 100 * np.mean(p <= .05)).round(1)
    s.columns = COLS; s.to_csv(OUT / f"shift{a.tag}_summary.csv")
    pd.set_option("display.width", 250); print(s.to_string())
