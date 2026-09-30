"""Redo last week's bandwidth and formula-variant checks on the accepted data (JKV, Treasury 1981-2026).

Bandwidth: h multiplied by 0.5, 0.8, 1.0, 1.2, 2.0. Formula: the paper's statistic and MATLAB SM1-SM4, each with
its own bootstrap. d = 3, 4, 5; 9,999 draws. Writes results/robust_bandwidth.csv and results/robust_formula.csv.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor

from wk4_common import WK4, load_jkv, load_treasury_cmt_long, sw  # first: pins BLAS threads
import numpy as np
import pandas as pd
from sw_variants import Config, test

PANELS = {"JKV 1970-2009": load_jkv, "Treasury 1981-2026": load_treasury_cmt_long}
MULTS = (0.5, 0.8, 1.0, 1.2, 2.0)
STATS = ("paper", "matlab_sm1", "matlab_sm2", "matlab_sm3", "matlab_sm4")


def standardized(panel):
    _, y = PANELS[panel]()
    return (y - y.mean(0)) / y.std(0, ddof=1)


def bandwidth_job(args):
    panel, rank, mult, reps = args
    x = standardized(panel)
    t, n = x.shape
    h0 = (2.35 / np.sqrt(12)) * t**-.2 * n**-.1
    h, k, conv = sw.kernel_matrices(t, n, h0 * mult)
    seed = 91_000_000 + list(PANELS).index(panel) * 100_000 + rank * 1000 + int(mult * 10)
    obs, _, _ = sw.bootstrap(x, rank, h, k, conv, reps, seed, verbose=False)
    return {"panel": panel, "d": rank, "h_mult": mult, "h": round(h, 4), "Th_months": round(t * h, 1),
            "J": obs["J"], "critical_99": obs["critical_99"], "p": obs["bootstrap_p_add_one"], "reject": obs["reject_1pct"]}


def formula_job(args):
    panel, rank, stat, reps = args
    x = standardized(panel)
    seed = 92_000_000 + list(PANELS).index(panel) * 100_000 + rank * 1000 + STATS.index(stat)
    j, draws = test(x, rank, reps, seed, Config(stat=stat))
    p = (int(np.sum(draws >= j)) + 1) / (reps + 1)
    return {"panel": panel, "d": rank, "statistic": stat, "J": j, "critical_99": float(np.quantile(draws, .99)),
            "p": p, "reject": p < .01}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=9999)
    ap.add_argument("--jobs", type=int, default=9)
    a = ap.parse_args()
    bw = [(p, r, m, a.reps) for p in PANELS for r in (3, 4, 5) for m in MULTS]
    fm = [(p, r, s, a.reps) for p in PANELS for r in (3, 4, 5) for s in STATS]
    with ProcessPoolExecutor(a.jobs) as pool:
        fb = [pool.submit(bandwidth_job, j) for j in bw]
        ff = [pool.submit(formula_job, j) for j in fm]
        b = pd.DataFrame([f.result() for f in fb])
        b.to_csv(WK4 / "results/robust_bandwidth.csv", index=False)
        f = pd.DataFrame([f.result() for f in ff])
        f.to_csv(WK4 / "results/robust_formula.csv", index=False)
    pd.set_option("display.width", 160)
    print(b.pivot_table(index=["panel", "d"], columns="h_mult", values="p").round(4).to_string())
    print(f.pivot_table(index=["panel", "d"], columns="statistic", values="p").round(4).to_string())


if __name__ == "__main__":
    main()
