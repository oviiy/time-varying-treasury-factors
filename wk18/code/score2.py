"""Out-of-framework candidate (beyond PSY): PSY kernel contrast on the factor-residual score xi_kt = N^{-1/2} sum_i f_kt e_it,
averaged over factors, with circular-shift + PCA re-estimation null distribution (see shiftboot.py).
Here we tune the statistic's own knobs: h constant c and HAC lag l."""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, argparse, itertools
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import numpy as np, pandas as pd
import dgp, psyfast
from lagsweep import means

OUT = HERE.parent / "results"; R = 3
CS, LS = (0.5, 1.0, 2.0), ("pa", 12)
COMBOS = list(itertools.product(CS, LS))
COLS = [f"c{c}_l{l}" for c, l in COMBOS]
SCEN = ("null_iid,null_ar06,null_ar09,null_arma11,null_meas,"
        "alt_out_ar06_k10,alt_out_ar06_k20,alt_out_ar06_k30,alt_out_ar09_k20,alt_out_meas_k20").split(",")
NMAP = {"JKV17": 17, "Treasury8": 8}
if os.environ.get("SCEN"): SCEN = os.environ["SCEN"].split(",")
_M = None; _MU = None


def stat(F, E, N):
    T = F.shape[0]
    s = (F[:, :, None] * E[:, None, :]).sum(2) / np.sqrt(N)          # T x r
    out = []
    for c in CS:
        h = c * (T * N) ** (-0.2)
        out.append(psyfast._ratio_cols(s, h, list(LS)).mean(1))     # len(LS)
    return np.concatenate(out)                                       # order matches COMBOS


def shift_test(X, step=2):
    T, N = X.shape
    U = np.linalg.svd(X, full_matrices=False)[0]; F = np.sqrt(T) * U[:, :R]
    C = F @ (F.T @ X) / T; E = X - C
    z0 = stat(F, E, N); zs = []
    for s in range(T // 5, 4 * T // 5 + 1, step):
        Xs = C + np.roll(E, s, axis=0)
        Fs = np.sqrt(T) * np.linalg.svd(Xs, full_matrices=False)[0][:, :R]
        zs.append(stat(Fs, Xs - Fs @ (Fs.T @ Xs) / T, N))
    zs = np.array(zs)
    return (1 + (zs >= z0).sum(0)) / (1 + len(zs))


def task(a):
    global _M, _MU
    ds, sc, T, rep = a
    if _M is None:
        _M = dgp.read_models(); _MU = means()
    seed = 7_000_000 + 10_000 * list(dgp.SCENARIOS).index(sc) + rep + (0 if T == 240 else 500_000)
    y, _ = dgp.simulate(_M[ds], sc, T, seed)
    return dict(dataset=ds, scenario=sc, T=T, rep=rep, **dict(zip(COLS, shift_test(y + _MU[ds]))))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--reps", type=int, default=200); ap.add_argument("--tag", default="")
    a = ap.parse_args()
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        rows = pd.DataFrame(pool.map(task, [(ds, sc, T, r) for T in (240, 480) for sc in SCEN for ds in NMAP for r in range(a.reps)], chunksize=2))
    rows.to_csv(OUT / f"score2{a.tag}_rows.csv.gz", index=False)
    s = rows.groupby(["T", "dataset", "scenario"])[COLS].agg(lambda p: 100 * np.mean(p <= .05)).round(1)
    s.to_csv(OUT / f"score2{a.tag}_summary.csv"); pd.set_option("display.width", 250); print(s.to_string())
