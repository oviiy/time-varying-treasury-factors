"""Which implementation choice explains our size gap vs the paper (DGP 1, N=T=100: 0.6% vs 6.4%)?

Same simulated datasets (common random numbers) under each configuration; switches one choice
at a time toward the MATLAB reference, then all together.
"""
import argparse
import csv
from concurrent.futures import ProcessPoolExecutor

from wk4_common import WK4  # first: pins BLAS threads before numpy loads
import numpy as np
import pandas as pd
from sim_dgp import make_cell, simulate
from sim_size_power import cell_seed
from sw_variants import MATLAB, OURS, Config, test

CONFIGS = [OURS, Config(stat="matlab_sm1"), Config(restandardize=True), Config(cov="matlab"),
           Config(h_rule="matlab"), Config(boundary=False), MATLAB]
OUT = WK4 / "results/diag_matlab_alignment.csv"


def one(args):
    dgp, n, t, rep, boot, ci = args
    cfg = CONFIGS[ci]
    cs = cell_seed(dgp, n, t)
    seed = cs * 10_000 + rep
    x = simulate(make_cell(dgp, n, t, cs), np.random.default_rng(seed))
    x = (x - x.mean(0)) / x.std(0, ddof=1)
    j, draws = test(x, 2, boot, seed + 1, cfg)
    q90, q95 = np.quantile(draws, [.90, .95])
    return [dgp, n, t, rep, cfg.label(), j, int(j > q90), int(j > q95)]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--jobs", type=int, default=9)
    p.add_argument("--boot", type=int, default=199)
    a = p.parse_args()
    cells = [("1", 100, 100, 200), ("1", 17, 100, 300), ("1", 17, 200, 300)]
    todo = [(d, n, t, r, a.boot, ci) for d, n, t, reps in cells for ci in range(len(CONFIGS)) for r in range(reps)]
    with ProcessPoolExecutor(a.jobs) as pool, OUT.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["dgp", "N", "T", "rep", "config", "J", "rej10", "rej05"])
        for row in pool.map(one, todo, chunksize=2):
            w.writerow(row)
    df = pd.read_csv(OUT, dtype={"dgp": str})
    order = [c.label() for c in CONFIGS]
    tab = (df.groupby(["config", "N", "T"])[["rej05", "rej10"]].mean() * 100).round(1).unstack(["N", "T"])
    print(tab.reindex(order).to_string())
    print("\nmedian J:\n", df.groupby(["config", "N", "T"]).J.median().round(2).unstack(["N", "T"]).reindex(order).to_string())


if __name__ == "__main__":
    main()
