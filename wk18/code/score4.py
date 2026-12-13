"""Cross-fitted score test (beyond PSY). Split maturities into two interleaved folds A/B. Factors F_A from PCA on
fold A (r=3, raw levels); residuals of fold B from time-series regressions of x_i on F_A. Score
s_kt = F_A,kt * N_B^{-1/2} sum_{i in B} e_it; PSY kernel contrast Z per factor, averaged; then averaged over the
two directions (A->B, B->A). Because F_A does not use fold-B data, the fold-B residuals are (under H0 and
cross-sectionally independent errors) independent of F_A, so the circular-shift null (shift E_B in time, project
off F_A) is valid without re-estimation; the contemporaneous coupling between estimated factors and residuals,
which made the full-sample version over-reject, is removed."""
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
CS, LS = (1.0, 2.0), ("pa", 12)
COMBOS = list(itertools.product(CS, LS)); COLS = [f"c{c}_l{l}" for c, l in COMBOS]
SCEN = ("null_iid,null_ar06,null_ar09,null_arma11,null_meas,null_cross_ar06,null_hetero,"
        "alt_out_ar06_k10,alt_out_ar06_k20,alt_out_ar06_k30,alt_out_ar09_k20,alt_out_meas_k20,alt_load_ar06_s1").split(",")
NMAP = {"JKV17": 17, "Treasury8": 8}
if os.environ.get("SCEN"): SCEN = os.environ["SCEN"].split(",")
_M = None; _MU = None


def zstat(F, EB, Ntot):
    T = F.shape[0]
    s = F * (EB.sum(1)[:, None] / np.sqrt(EB.shape[1]))
    return np.concatenate([psyfast._ratio_cols(s, c * (T * Ntot) ** (-0.2), list(LS)).mean(1) for c in CS])


def folds(N):
    i = np.arange(N); return i[i % 2 == 0], i[i % 2 == 1]


def prep(X):
    T, N = X.shape; out = []
    for A, B in (folds(N), folds(N)[::-1]):
        F = np.sqrt(T) * np.linalg.svd(X[:, A], full_matrices=False)[0][:, :R]
        EB = X[:, B] - F @ (F.T @ X[:, B]) / T
        out.append((F, EB))
    return out


def test(X, step=2):
    T, N = X.shape; P = prep(X)
    z0 = np.mean([zstat(F, EB, N) for F, EB in P], axis=0); zs = []
    for s in range(T // 5, 4 * T // 5 + 1, step):
        zz = []
        for F, EB in P:
            Es = np.roll(EB, s, axis=0); Es = Es - F @ (F.T @ Es) / T
            zz.append(zstat(F, Es, N))
        zs.append(np.mean(zz, axis=0))
    zs = np.array(zs)
    return (1 + (zs >= z0).sum(0)) / (1 + len(zs))


def task(a):
    global _M, _MU
    ds, sc, T, rep = a
    if _M is None:
        _M = dgp.read_models(); _MU = means()
    seed = 7_000_000 + 10_000 * list(dgp.SCENARIOS).index(sc) + rep + (0 if T == 240 else 500_000)
    y, _ = dgp.simulate(_M[ds], sc, T, seed)
    return dict(dataset=ds, scenario=sc, T=T, rep=rep, **dict(zip(COLS, test(y + _MU[ds]))))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--reps", type=int, default=200); ap.add_argument("--tag", default="")
    a = ap.parse_args()
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        rows = pd.DataFrame(pool.map(task, [(ds, sc, T, r) for T in (240, 480) for sc in SCEN for ds in NMAP for r in range(a.reps)], chunksize=2))
    rows.to_csv(OUT / f"score4{a.tag}_rows.csv.gz", index=False)
    s = rows.groupby(["T", "dataset", "scenario"])[COLS].agg(lambda p: 100 * np.mean(p <= .05)).round(1)
    s.to_csv(OUT / f"score4{a.tag}_summary.csv"); pd.set_option("display.width", 250); print(s.to_string())
