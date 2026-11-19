"""Cross bandwidth with a fitted per-maturity AR(1) residual bootstrap.

Run: python wk11/bandwidth_ar_bootstrap.py --reps 200 --boot 199 --jobs 12
This is a separate finite-grid candidate, not a theoretically validated test.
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

from bandwidth_size_power import ALPHA, SCALES, SCENARIOS, T
from bandwidth_truth_check import generate
from bootstrap_study import covariance_root, draw_errors, read_models
from factor_models import simulate_panel
import su_wang_monthly as sw

NAMES = ("null3_iid", "null3_ar03", "alt3to4_ar03", "null4_ar03")


def one_panel(args: tuple) -> list[dict]:
    dataset, model, scenario, rep, boot = args
    name, rank, true_rho, alternative = scenario
    seed = 5_000_000 + SCENARIOS.index(scenario) * 100_000 + rep
    if rank == 3:
        y = simulate_panel(model, T, seed, true_rho, alternative, strength=0.5)
    else:
        y = generate(model, 4, true_rho, seed)
    x = (y - y.mean(0)) / y.std(0, ddof=1)
    h0, _, _ = sw.kernel_matrices(T, x.shape[1])
    results = []
    for scale in SCALES:
        h, k, conv = sw.kernel_matrices(T, x.shape[1], h0 * scale)
        fitted = sw.fit(x, rank, k)
        observed = sw.statistic(x, fitted, h, k, conv)["J"]
        fixed = fitted["fixed_common"]
        error = x - fixed
        rho = np.sum(error[1:] * error[:-1], axis=0) / np.sum(error[:-1] ** 2, axis=0)
        rho = np.clip(rho, -.95, .95)
        root = covariance_root(error[1:] - rho * error[:-1])
        rng = np.random.default_rng(seed * 100 + int(scale * 100) + 17)
        exceed, used = 0, 0
        for _ in range(boot):
            xb = fixed + draw_errors(rng, root, rho, T)
            j = sw.statistic(xb, sw.fit(xb, rank, k), h, k, conv)["J"]
            exceed += j >= observed
            used += 1
            if (exceed + 1) / (boot + 1) >= ALPHA:
                break
        results.append({"dataset": dataset, "scenario": name, "seed": seed,
                        "rank": rank, "true_error_rho": true_rho,
                        "alternative": alternative, "scale": scale,
                        "B": boot, "T": T, "N": x.shape[1],
                        "rejection_5pct": (exceed + 1) / (boot + 1) < ALPHA,
                        "draws_used": used,
                        "estimated_error_rho_median": float(np.median(rho))})
    return results


def run(reps: int, boot: int, jobs: int) -> None:
    models = read_models()
    path = HERE / "results" / "bandwidth_ar_test_panels.jsonl"
    done = set()
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            if row["B"] == boot and row["T"] == T:
                done.add((row["dataset"], row["scenario"], row["seed"], row["scale"]))
    with ProcessPoolExecutor(max_workers=jobs) as pool, path.open("a", encoding="utf-8") as fh:
        for dataset, (model, _) in models.items():
            for scenario in SCENARIOS:
                if scenario[0] not in NAMES:
                    continue
                pending = []
                for rep in range(reps):
                    seed = 5_000_000 + SCENARIOS.index(scenario) * 100_000 + rep
                    if any((dataset, scenario[0], seed, scale) not in done for scale in SCALES):
                        pending.append((dataset, model, scenario, rep, boot))
                for i, rows in enumerate(pool.map(one_panel, pending, chunksize=1), 1):
                    for row in rows:
                        key = (row["dataset"], row["scenario"], row["seed"], row["scale"])
                        if key not in done:
                            fh.write(json.dumps(row) + "\n")
                            done.add(key)
                    fh.flush()
                    if i % 25 == 0 or i == len(pending):
                        print(f"{dataset} {scenario[0]} {i}/{len(pending)} new panels", flush=True)
    df = pd.read_json(path, lines=True)
    df = df[(df.B == boot) & (df["T"] == T) & (df.seed % 100_000 < reps)]
    summary = (df.groupby(["dataset", "scenario", "rank", "true_error_rho", "alternative", "scale"], sort=False)
               .agg(reps=("rejection_5pct", "size"), reject_rate=("rejection_5pct", "mean"),
                    median_estimated_rho=("estimated_error_rho_median", "median"),
                    mean_draws=("draws_used", "mean"))
               .reset_index())
    summary["mc_se"] = np.sqrt(summary.reject_rate * (1 - summary.reject_rate) / summary.reps)
    summary.to_csv(HERE / "results" / "bandwidth_ar_test_summary.csv", index=False, float_format="%.6f")
    (HERE / "results" / "bandwidth_ar_test_provenance.json").write_text(json.dumps({
        "reps": reps, "B": boot, "T": T, "alpha": ALPHA, "scales": SCALES,
        "scenarios": NAMES, "jobs": jobs,
        "method": "full-sample fixed-PCA residual per-maturity AR1 plus shrunk same-month innovation covariance; all factors refitted each bootstrap draw",
        "warning": "Known-truth finite-grid candidate; estimated AR may absorb actual change and reduce power",
    }, indent=2), encoding="utf-8")
    print(summary.to_string(index=False), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--reps", type=int, default=200)
    parser.add_argument("--boot", type=int, default=199)
    parser.add_argument("--jobs", type=int, default=12)
    args = parser.parse_args()
    run(args.reps, args.boot, args.jobs)
