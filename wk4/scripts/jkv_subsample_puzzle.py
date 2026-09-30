"""Why does JKV 1980-2009 reject fixed d=4 while JKV 1970-2009 does not? (advisor D2)"""
import argparse
from concurrent.futures import ProcessPoolExecutor

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from wk4_common import WK4, load_jkv, run_test

END = "2009-12-31"


def sweep_one(args):
    year, rank, reps = args
    d, y = load_jkv(f"{year}-01-01", END)
    obs, _, _ = run_test(y, rank, reps, seed=50_000_000 + year * 10 + rank)
    return {"start_year": year, "d": rank, "T": len(y), "Th_months": obs["Th_months"], "J": obs["J"],
            "critical_99": obs["critical_99"], "p": obs["bootstrap_p_add_one"], "reject": obs["reject_1pct"],
            "static_variance_share": obs["static_variance_share"]}


def control_one(args):
    i, label, start, h, scale_start, reps = args
    _, y = load_jkv(start, END)
    scale = None if scale_start is None else load_jkv(scale_start, END)[1]
    obs, _, draws = run_test(y, 4, reps, seed=51_000_000 + i, h=h, scale_from=scale)
    return {"spec": label, "T": len(y), "Th_months": obs["Th_months"], "J": obs["J"], "M": obs["M"],
            "bias": obs["bias"], "variance": obs["variance"], "critical_99": obs["critical_99"],
            "null_median": float(np.median(draws)), "p": obs["bootstrap_p_add_one"],
            "reject": obs["reject_1pct"]}


def control_specs(reps):
    t70, t80, n = 480, 360, 17
    h70 = (2.35 / np.sqrt(12)) * t70**-.2 * n**-.1
    h_matched = h70 * t70 / t80  # same kernel half-width in months as the 1970-2009 fit
    return [(0, "1970-2009 baseline", "1970-01-01", None, None, reps),
            (1, "1980-2009 baseline", "1980-01-01", None, None, reps),
            (2, "1980-2009, 1970 T*h in months", "1980-01-01", h_matched, None, reps),
            (3, "1980-2009, 1970-2009 moments", "1980-01-01", None, "1970-01-01", reps),
            (4, "1980-2009, both controls", "1980-01-01", h_matched, "1970-01-01", reps)]


def per_date_gap():
    out = {}
    for label, start in (("1970-2009", "1970-01-01"), ("1980-2009", "1980-01-01")):
        d, y = load_jkv(start, END)
        _, fitted, _ = run_test(y, 4, reps=1, seed=0)
        out[label] = pd.Series(np.mean((fitted["common"] - fitted["fixed_common"])**2, axis=1), index=d)
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--reps", type=int, default=1999)
    p.add_argument("--control-reps", type=int, default=9999)
    p.add_argument("--jobs", type=int, default=8)
    a = p.parse_args()
    jobs = [(yr, r, a.reps) for yr in range(1970, 1987) for r in (3, 4, 5)]
    with ProcessPoolExecutor(a.jobs) as pool:
        ctrl_future = [pool.submit(control_one, s) for s in control_specs(a.control_reps)]
        sweep = pd.DataFrame(list(pool.map(sweep_one, jobs)))
        ctrl = pd.DataFrame([f.result() for f in ctrl_future])
    sweep.to_csv(WK4 / "results/jkv_puzzle_sweep.csv", index=False)
    ctrl.to_csv(WK4 / "results/jkv_puzzle_controls.csv", index=False)
    print(ctrl.to_string(index=False))
    print(sweep.to_string(index=False))

    gap = per_date_gap()
    fig, ax = plt.subplots(1, 2, figsize=(13, 3.8))
    for r in (3, 4, 5):
        s = sweep[sweep.d == r]
        ax[0].plot(s.start_year, s.J / s.critical_99, marker="o", label=f"d={r}")
    ax[0].axhline(1, color="k", ls="--", lw=1)
    ax[0].set(xlabel="sample start year (end 2009-12)", ylabel="J / own 99% critical", title="Start-year sweep")
    ax[0].legend(frameon=False)
    for label, s in gap.items():
        ax[1].plot(s.index, s.values, label=label, lw=1)
    ax[1].axvspan(pd.Timestamp("1979-10-01"), pd.Timestamp("1982-10-31"), color="grey", alpha=.2)
    ax[1].set(title="Per-date local-vs-fixed gap, d=4 (grey = Volcker experiment)", ylabel="mean_i (C_hat - C_tilde)^2")
    ax[1].legend(frameon=False)
    fig.tight_layout()
    fig.savefig(WK4 / "figures/jkv_puzzle.png", dpi=150)


if __name__ == "__main__":
    main()
