"""Monte Carlo size/power of the Su-Wang J test at small N (advisor D5)."""
import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from wk4_common import WK4, sw
from sim_dgp import make_cell, simulate

OUT = WK4 / "results/sim_size_power.csv"
COLS = ["dgp", "N", "T", "rep", "seed", "J", "q90", "q95", "q99", "rej10", "rej05", "rej01"]
DGP_CODE = {"1": 1, "2": 2, "3": 3, "4b1": 41, "4b2": 42, "5b1": 51, "5b2": 52,
            "6b1": 61, "6b2": 62, "7b1": 71, "7b2": 72}
MAIN_GRID = [(d, n, t) for d in DGP_CODE for n in (8, 11, 15, 17, 20) for t in (100, 200)]
EXTRA_GRID = [("1", 100, 100), ("4b1", 100, 100)] + [(d, 17, 480) for d in ("1", "2", "3")]
# Power at the empirical sample sizes: JKV (N=17, T=480) and Treasury CMT (N=8, T=540).
LONG_POWER_GRID = [(d, n, t) for d in ("4b1", "5b1", "6b1", "7b1") for n, t in ((17, 480), (8, 540))]
# Validity of the 60-month minimum window used in the break-scan sensitivity run.
SHORT_T_GRID = [(d, n, 60) for d in ("1", "2", "3", "4b1") for n in (17, 8)]


def cell_seed(dgp, N, T):
    return 60_000_000 + (DGP_CODE[dgp] * 1000 + N) * 1000 + T


def one_rep(args):
    dgp, N, T, rep, boot = args
    cs = cell_seed(dgp, N, T)
    cell = make_cell(dgp, N, T, cs)
    seed = cs * 10_000 + rep
    x = simulate(cell, np.random.default_rng(seed))
    x = (x - x.mean(0)) / x.std(0, ddof=1)
    h, k, conv = sw.kernel_matrices(T, N)
    obs, _, draws = sw.bootstrap(x, 2, h, k, conv, boot, seed + 1, verbose=False)
    q90, q95, q99 = np.quantile(draws, [.90, .95, .99])
    return [dgp, N, T, rep, seed, obs["J"], q90, q95, q99,
            int(obs["J"] > q90), int(obs["J"] > q95), int(obs["J"] > q99)]


def done_keys(path):
    if not path.exists():
        return set()
    with path.open() as f:
        return {(r["dgp"], int(r["N"]), int(r["T"]), int(r["rep"])) for r in csv.DictReader(f)}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--grid", choices=["pilot", "main", "extra", "long_power", "short_t", "all"], default="pilot")
    p.add_argument("--reps", type=int, default=500)
    p.add_argument("--boot", type=int, default=199)
    p.add_argument("--jobs", type=int, default=10)
    p.add_argument("--out", type=Path, default=OUT)
    a = p.parse_args()
    grid = {"pilot": [("1", 17, 200), ("4b1", 17, 200)], "main": MAIN_GRID,
            "extra": EXTRA_GRID, "long_power": LONG_POWER_GRID, "short_t": SHORT_T_GRID, "all": EXTRA_GRID + MAIN_GRID}[a.grid]
    a.out.parent.mkdir(exist_ok=True)
    done = done_keys(a.out)
    new_file = not a.out.exists()
    with a.out.open("a", newline="") as f, ProcessPoolExecutor(a.jobs) as pool:
        w = csv.writer(f)
        if new_file:
            w.writerow(COLS)
        for dgp, N, T in grid:
            todo = [(dgp, N, T, r, a.boot) for r in range(a.reps) if (dgp, N, T, r) not in done]
            rows = list(pool.map(one_rep, todo, chunksize=4))
            w.writerows(rows)
            f.flush()
            rej05 = np.mean([r[10] for r in rows]) * 100 if rows else float("nan")
            print(f"done {dgp} N={N} T={T} ({len(todo)} new reps, rej5%={rej05:.1f})", flush=True)


if __name__ == "__main__":
    main()
