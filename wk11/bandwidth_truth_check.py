"""Known-truth check of factor rank, bandwidth, and serial error effects.

Run: python wk11/bandwidth_truth_check.py --reps 60 --jobs 8
The null loadings never change. Rank 3/4 and IID/AR(0.3) errors are crossed
so persistence cannot automatically be attributed to bandwidth or rank.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "wk10"))

from bootstrap_study import read_models
from diagnose_residuals import acf, global_pca
from factor_models import simulate_factors, simulate_panel
from su_wang_monthly import fit, kernel_matrices

SCALES = (0.25, 0.5, 1.0, 2.0)
T = 240


def generate(model: dict, true_rank: int, rho: float, seed: int) -> np.ndarray:
    if true_rank == 3:
        return simulate_panel(model, T, seed, rho, False)
    rng = np.random.default_rng(seed)
    load, factor_rho, factor_sd, noise_sd = model[4]
    f = simulate_factors(factor_rho, factor_sd, T, rng)
    err = rng.standard_normal((T, len(noise_sd)))
    if rho:
        for t in range(1, T):
            err[t] = rho * err[t - 1] + np.sqrt(1 - rho * rho) * err[t]
    return f @ load.T + err * noise_sd


def one_panel(args: tuple) -> list[dict]:
    dataset, model, true_rank, rho, rep = args
    seed = 3_000_000 + 100_000 * (true_rank - 3) + 10_000 * int(rho * 10) + rep
    y = generate(model, true_rank, rho, seed)
    x = (y - y.mean(0)) / y.std(0, ddof=1)
    h0, _, _ = kernel_matrices(T, x.shape[1])
    rows = []
    for rank in (3, 4):
        e, _ = global_pca(x, rank)
        rows.append({"dataset": dataset, "true_rank": true_rank,
                     "fit_rank": rank, "true_error_rho": rho, "rep": rep,
                     "scale": 0.0, "median_rho1": float(np.median(acf(e, 1))),
                     "mse": float(np.mean(e * e))})
    for scale in SCALES:
        _, kernel, _ = kernel_matrices(T, x.shape[1], h0 * scale)
        for rank in (3, 4):
            e = x - fit(x, rank, kernel)["common"]
            rows.append({"dataset": dataset, "true_rank": true_rank,
                         "fit_rank": rank, "true_error_rho": rho, "rep": rep,
                         "scale": scale, "median_rho1": float(np.median(acf(e, 1))),
                         "mse": float(np.mean(e * e))})
    return rows


def run(reps: int, jobs: int) -> None:
    models = read_models()
    tasks = [(name, model, true_rank, rho, rep)
             for name, (model, _) in models.items()
             for true_rank in (3, 4) for rho in (0.0, 0.3)
             for rep in range(reps)]
    rows = []
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        for i, result in enumerate(pool.map(one_panel, tasks, chunksize=1), 1):
            rows.extend(result)
            if i % 40 == 0 or i == len(tasks):
                print(f"{i}/{len(tasks)} panels", flush=True)
    out = HERE / "results"
    df = pd.DataFrame(rows)
    df.to_csv(out / "bandwidth_truth_panels.csv", index=False, float_format="%.6f")
    summary = (df.groupby(["dataset", "true_rank", "fit_rank", "true_error_rho", "scale"], sort=False)
               .agg(reps=("rep", "size"), mean_median_rho1=("median_rho1", "mean"),
                    sd_median_rho1=("median_rho1", "std"), mean_mse=("mse", "mean"))
               .reset_index())
    summary.to_csv(out / "bandwidth_truth_summary.csv", index=False, float_format="%.6f")
    (out / "bandwidth_truth_provenance.json").write_text(json.dumps({
        "reps": reps, "jobs": jobs, "T": T, "scales": SCALES,
        "factor_ranks": [3, 4], "error_rho": [0.0, 0.3],
        "DGP": "fixed NS/NSS loadings and factor AR paths calibrated on JKV17 or historical Treasury8; independent maturity errors, marginal error variance held fixed when rho changes",
        "purpose": "known truth diagnosis of residual autocorrelation, not a size/power experiment",
    }, indent=2), encoding="utf-8")
    plot(summary)
    print(summary.to_string(index=False), flush=True)


def plot(df: pd.DataFrame) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(10, 7), sharex=True, sharey=True)
    for row, dataset in enumerate(("JKV17", "Treasury8")):
        for col, true_rank in enumerate((3, 4)):
            ax = axes[row, col]
            for fit_rank, color in ((3, "#192957"), (4, "#087f78")):
                for rho, linestyle in ((0.0, "--"), (0.3, "-")):
                    part = df[(df.dataset == dataset) & (df.true_rank == true_rank) &
                              (df.fit_rank == fit_rank) & (df.true_error_rho == rho) &
                              (df.scale > 0)].sort_values("scale")
                    ax.plot(part.scale, part.mean_median_rho1, marker="o",
                            color=color, ls=linestyle,
                            label=f"fit {fit_rank}, error rho={rho:g}")
            ax.axvline(1, ls=":", color="#bd613f")
            ax.set(title=f"{dataset}: true rank {true_rank}", xticks=SCALES,
                   ylim=(-.22, .8))
            ax.grid(alpha=.18)
    for ax in axes[1]:
        ax.set_xlabel("Bandwidth multiplier c")
    for ax in axes[:, 0]:
        ax.set_ylabel("Mean median residual lag-1 correlation")
    axes[0, 0].legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(HERE / "results" / "bandwidth_truth_mechanisms.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--reps", type=int, default=60)
    parser.add_argument("--jobs", type=int, default=8)
    args = parser.parse_args()
    run(args.reps, args.jobs)
