"""Is small-N power sensitive to the single loading draw per cell?

The main grid (like Su-Wang) draws loadings once per cell. For selected cells,
redo the experiment with K independent loading draws x R replications each.
"""
import argparse
import csv
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from wk4_common import WK4, sw
from sim_dgp import make_cell, simulate
from sim_size_power import DGP_CODE

OUT = WK4 / "results/sim_loading_draws.csv"


def one(args):
    dgp, N, T, draw, rep, boot = args
    cs = 90_000_000 + (DGP_CODE[dgp] * 1000 + N) * 1000 + T * 10 + draw
    cell = make_cell(dgp, N, T, cs)
    seed = cs * 1000 + rep
    x = simulate(cell, np.random.default_rng(seed))
    x = (x - x.mean(0)) / x.std(0, ddof=1)
    h, k, conv = sw.kernel_matrices(T, N)
    obs, _, draws = sw.bootstrap(x, 2, h, k, conv, boot, seed + 1, verbose=False)
    return [dgp, N, T, draw, rep, obs["J"], int(obs["J"] > np.quantile(draws, .95))]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--cells", nargs="+", default=["4b1:15:100", "4b1:11:100", "4b1:17:100", "1:17:100"])
    p.add_argument("--draws", type=int, default=5)
    p.add_argument("--reps", type=int, default=100)
    p.add_argument("--boot", type=int, default=199)
    p.add_argument("--jobs", type=int, default=9)
    a = p.parse_args()
    cells = [(c.split(":")[0], int(c.split(":")[1]), int(c.split(":")[2])) for c in a.cells]
    todo = [(d, n, t, k, r, a.boot) for d, n, t in cells for k in range(a.draws) for r in range(a.reps)]
    with ProcessPoolExecutor(a.jobs) as pool, OUT.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["dgp", "N", "T", "draw", "rep", "J", "rej05"])
        w.writerows(pool.map(one, todo, chunksize=4))
    import pandas as pd
    df = pd.read_csv(OUT, dtype={"dgp": str})
    print((df.groupby(["dgp", "N", "T", "draw"]).rej05.mean() * 100).unstack("draw").round(1).to_string())


if __name__ == "__main__":
    main()
