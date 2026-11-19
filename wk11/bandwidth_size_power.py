"""Full-sample paper-bootstrap size/power at fixed ranks and bandwidths.

Run: python wk11/bandwidth_size_power.py --reps 200 --boot 199 --jobs 12
This deliberately holds the bootstrap's independent-month error rule fixed:
it asks whether selecting a different local-PCA bandwidth alone repairs the
serial-null rejection. Results are cached per panel for safe resumption.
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

from bandwidth_truth_check import generate
from bootstrap_study import covariance_root, read_models
from diagnose_residuals import acf
from factor_models import simulate_panel
import su_wang_monthly as sw

SCALES = (0.5, 1.0, 2.0)
SCENARIOS = (
    ("null3_iid", 3, 0.0, False),
    ("null3_ar03", 3, 0.3, False),
    ("null3_ar06", 3, 0.6, False),
    ("alt3to4_iid", 3, 0.0, True),
    ("alt3to4_ar03", 3, 0.3, True),
    ("null4_iid", 4, 0.0, False),
    ("null4_ar03", 4, 0.3, False),
)
T = 240
ALPHA = 0.05


def one_panel(args: tuple) -> list[dict]:
    dataset, model, scenario, rep, boot = args
    name, rank, rho, alternative = scenario
    seed = 5_000_000 + SCENARIOS.index(scenario) * 100_000 + rep
    if rank == 3:
        y = simulate_panel(model, T, seed, rho, alternative, strength=0.5)
    else:
        y = generate(model, 4, rho, seed)
    x = (y - y.mean(0)) / y.std(0, ddof=1)
    h0, _, _ = sw.kernel_matrices(T, x.shape[1])
    results = []
    for scale in SCALES:
        h, k, convolution = sw.kernel_matrices(T, x.shape[1], h0 * scale)
        fitted = sw.fit(x, rank, k)
        observed = sw.statistic(x, fitted, h, k, convolution)["J"]
        residual = x - fitted["common"]
        fixed = fitted["fixed_common"]
        root = covariance_root(x - fixed)
        rng = np.random.default_rng(seed * 100 + int(scale * 100))
        exceed, used = 0, 0
        for _ in range(boot):
            xb = fixed + rng.standard_normal(x.shape) @ root.T
            j = sw.statistic(xb, sw.fit(xb, rank, k), h, k, convolution)["J"]
            exceed += j >= observed
            used += 1
            if (exceed + 1) / (boot + 1) >= ALPHA:
                break
        results.append({"dataset": dataset, "scenario": name, "seed": seed,
                        "rank": rank, "true_error_rho": rho,
                        "alternative": alternative, "scale": scale,
                        "h": h, "half_window_months": T * h,
                        "B": boot, "T": T, "N": x.shape[1],
                        "J": observed, "rejection_5pct": (exceed + 1) / (boot + 1) < ALPHA,
                        "draws_used": used,
                        "local_residual_rho1_median": float(np.median(acf(residual, 1)))})
    return results


def run(reps: int, boot: int, jobs: int) -> None:
    if (boot + 1) * ALPHA < 2:
        raise ValueError("Bootstrap count cannot resolve a 5% tail")
    models = read_models()
    path = HERE / "results" / "bandwidth_test_panels.jsonl"
    done = set()
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            if row["B"] == boot and row["T"] == T:
                done.add((row["dataset"], row["scenario"], row["seed"], row["scale"]))
    with ProcessPoolExecutor(max_workers=jobs) as pool, path.open("a", encoding="utf-8") as fh:
        for dataset, (model, _) in models.items():
            for scenario in SCENARIOS:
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
               .agg(reps=("rejection_5pct", "size"),
                    reject_rate=("rejection_5pct", "mean"),
                    median_local_residual_rho1=("local_residual_rho1_median", "median"),
                    mean_draws=("draws_used", "mean"))
               .reset_index())
    summary["mc_se"] = np.sqrt(summary.reject_rate * (1 - summary.reject_rate) / summary.reps)
    summary.to_csv(HERE / "results" / "bandwidth_test_summary.csv", index=False, float_format="%.6f")
    (HERE / "results" / "bandwidth_test_provenance.json").write_text(json.dumps({
        "reps": reps, "B": boot, "T": T, "alpha": ALPHA, "scales": SCALES,
        "scenarios": SCENARIOS, "jobs": jobs,
        "decision": "add-one upper-tail p < .05; early stop only after non-rejection is certain",
        "bootstrap": "independent monthly Gaussian errors with shrinkage of same-month maturity covariance, as in wk10/su_wang_monthly.py",
        "warning": "fixed h by scenario; data-dependent h selection is not repeated inside bootstrap; do not use these as selected-h empirical p-values",
    }, indent=2), encoding="utf-8")
    print(summary.to_string(index=False), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--reps", type=int, default=200)
    parser.add_argument("--boot", type=int, default=199)
    parser.add_argument("--jobs", type=int, default=12)
    args = parser.parse_args()
    run(args.reps, args.boot, args.jobs)
