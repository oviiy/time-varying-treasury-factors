"""Evaluate the complete blocked-CV bandwidth + AR bootstrap decision.

Unlike the fixed-h grid, select h on the observed panel AND independently
on every bootstrap panel. This is a finite-grid experiment, not a proof that
the procedure controls size for real Treasury errors.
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

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "wk10"))

from bandwidth_diagnostics import blocked_cv
from bandwidth_size_power import ALPHA, SCENARIOS, T
from bandwidth_truth_check import generate
from bootstrap_study import covariance_root, draw_errors, read_models
from factor_models import simulate_panel
import su_wang_monthly as sw

SCALES = (0.5, 1.0, 2.0)
NAMES = ("null3_iid", "null3_ar03", "alt3to4_ar03", "null4_ar03")


def kernels(t: int, n: int) -> dict[float, tuple]:
    h0, _, _ = sw.kernel_matrices(t, n)
    return {c: sw.kernel_matrices(t, n, h0 * c) for c in SCALES}


def choose(x: np.ndarray, rank: int, grid: dict) -> float:
    scores = []
    for c, (_, k, _) in grid.items():
        mse, coverage, _ = blocked_cv(x, k)[rank]
        if coverage >= .9 and np.isfinite(mse):
            scores.append((mse, c))
    if not scores:
        raise ValueError("No eligible CV bandwidth")
    return min(scores)[1]


def statistic(x: np.ndarray, rank: int, c: float, grid: dict) -> float:
    h, k, conv = grid[c]
    return sw.statistic(x, sw.fit(x, rank, k), h, k, conv)["J"]


def one(args: tuple) -> dict:
    dataset, model, scenario, rep, boot = args
    name, rank, rho, alternative = scenario
    seed = 8_000_000 + SCENARIOS.index(scenario) * 100_000 + rep
    if rank == 3:
        y = simulate_panel(model, T, seed, rho, alternative, strength=.5)
    else:
        y = generate(model, 4, rho, seed)
    x = (y - y.mean(0)) / y.std(0, ddof=1)
    grid = kernels(*x.shape)
    selected = choose(x, rank, grid)
    observed = statistic(x, rank, selected, grid)

    # Null fit and AR innovation covariance match the Week 10/11 AR candidate.
    _, k, _ = grid[selected]
    fixed = sw.fit(x, rank, k)["fixed_common"]
    e = x - fixed
    ar = np.sum(e[1:] * e[:-1], axis=0) / np.sum(e[:-1] ** 2, axis=0)
    ar = np.clip(ar, -.95, .95)
    root = covariance_root(e[1:] - ar * e[:-1])
    rng = np.random.default_rng(seed * 100 + 41)
    exceed = used = 0
    chosen_draws = {str(c): 0 for c in SCALES}
    for _ in range(boot):
        xb = fixed + draw_errors(rng, root, ar, T)
        cb = choose(xb, rank, grid)
        chosen_draws[str(cb)] += 1
        jb = statistic(xb, rank, cb, grid)
        exceed += jb >= observed
        used += 1
        # Once the add-one p value cannot fall below 5%, a nonrejection is certain.
        if (exceed + 1) / (boot + 1) >= ALPHA:
            break
    return {"dataset": dataset, "scenario": name, "seed": seed, "rank": rank,
            "true_error_rho": rho, "alternative": alternative, "T": T,
            "N": x.shape[1], "B": boot, "selected_scale": selected,
            "observed_J": observed, "estimated_ar_median": float(np.median(ar)),
            "rejection_5pct": (exceed + 1) / (boot + 1) < ALPHA,
            "draws_used": used, "bootstrap_scale_counts": chosen_draws}


def run(reps: int, boot: int, jobs: int) -> None:
    if (boot + 1) * ALPHA < 2:
        raise ValueError("Bootstrap count cannot resolve a 5% tail")
    models = read_models()
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    path = out / "selected_bandwidth_panels.jsonl"
    done = set()
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            if row["B"] == boot:
                done.add((row["dataset"], row["scenario"], row["seed"]))
    with ProcessPoolExecutor(max_workers=jobs) as pool, path.open("a", encoding="utf-8", newline="\n") as fh:
        for dataset, (model, _) in models.items():
            for scenario in SCENARIOS:
                if scenario[0] not in NAMES:
                    continue
                pending = []
                for rep in range(reps):
                    seed = 8_000_000 + SCENARIOS.index(scenario) * 100_000 + rep
                    if (dataset, scenario[0], seed) not in done:
                        pending.append((dataset, model, scenario, rep, boot))
                for i, row in enumerate(pool.map(one, pending, chunksize=1), 1):
                    fh.write(json.dumps(row) + "\n")
                    fh.flush()
                    if i % 20 == 0 or i == len(pending):
                        print(f"{dataset} {scenario[0]} {i}/{len(pending)}", flush=True)
    frame = pd.read_json(path, lines=True)
    frame = frame[(frame.B == boot) & (frame.seed % 100_000 < reps)]
    summary = (frame.groupby(["dataset", "scenario", "rank", "true_error_rho", "alternative"])
               .agg(reps=("rejection_5pct", "size"), reject_rate=("rejection_5pct", "mean"),
                    selected_c_median=("selected_scale", "median"),
                    median_estimated_ar=("estimated_ar_median", "median"),
                    mean_draws=("draws_used", "mean")).reset_index())
    summary["mc_se"] = np.sqrt(summary.reject_rate * (1 - summary.reject_rate) / summary.reps)
    summary.to_csv(out / "selected_bandwidth_summary.csv", index=False, float_format="%.6f", lineterminator="\n")
    (out / "selected_bandwidth_provenance.json").write_text(json.dumps({
        "T": T, "B": boot, "reps": reps, "alpha": ALPHA, "scales": SCALES,
        "scenarios": NAMES, "CV": "six-month validation block plus six-month guard gap; >=90% coverage; minimize reconstruction MSE",
        "selection": "same CV applied to observed panel and every bootstrap draw",
        "bootstrap": "per-maturity fitted AR(1) with shrunk same-month innovation covariance",
        "limitations": "four DGPs, two panel calibrations, finite B/R, no proof for real-data errors",
    }, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")
    print(summary.to_string(index=False), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--reps", type=int, default=100)
    p.add_argument("--boot", type=int, default=199)
    p.add_argument("--jobs", type=int, default=10)
    a = p.parse_args()
    run(a.reps, a.boot, a.jobs)
