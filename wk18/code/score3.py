"""Variant of score2: null draws from a reflected series (E followed by E reversed, length 2T), windows of length T,
so no artificial jump at the wrap point. c = 2 (best in score2)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import score2 as S
S.CS = (2.0,); S.LS = ("pa", 12)
import itertools
S.COMBOS = list(itertools.product(S.CS, S.LS)); S.COLS = [f"c{c}_l{l}" for c, l in S.COMBOS]


def shift_test(X, step=2):
    T, N = X.shape
    U = np.linalg.svd(X, full_matrices=False)[0]; F = np.sqrt(T) * U[:, :S.R]
    C = F @ (F.T @ X) / T; E = X - C
    z0 = S.stat(F, E, N); zs = []
    EE = np.vstack([E, E[::-1]])
    for s in range(T // 5, 2 * T - T // 5 - T + 1, step):
        Xs = C + EE[s:s + T]
        Fs = np.sqrt(T) * np.linalg.svd(Xs, full_matrices=False)[0][:, :S.R]
        zs.append(S.stat(Fs, Xs - Fs @ (Fs.T @ Xs) / T, N))
    zs = np.array(zs)
    return (1 + (zs >= z0).sum(0)) / (1 + len(zs))


S.shift_test = shift_test
if __name__ == "__main__":
    import argparse
    from concurrent.futures import ProcessPoolExecutor
    ap = argparse.ArgumentParser(); ap.add_argument("--reps", type=int, default=200); a = ap.parse_args()
    sc = os.environ.get("SCEN", "null_iid,null_ar06,null_ar09,null_meas,alt_out_ar06_k20,alt_out_ar09_k20").split(",")
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        rows = pd.DataFrame(pool.map(S.task, [(ds, s, T, r) for T in (240, 480) for s in sc for ds in S.NMAP for r in range(a.reps)], chunksize=2))
    rows.to_csv(S.OUT / "score3_rows.csv.gz", index=False)
    out = rows.groupby(["T", "dataset", "scenario"])[S.COLS].agg(lambda p: 100 * np.mean(p <= .05)).round(1)
    out.to_csv(S.OUT / "score3_summary.csv"); print(out.to_string())
