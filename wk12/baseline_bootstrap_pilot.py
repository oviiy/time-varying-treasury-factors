"""Pilot: estimate null factor space and AR errors in an assumed stable prefix.

The first 60 months are assumed unchanged. This is a scientific restriction,
not something inferred from the data. It can reduce alternative contamination
of the null bootstrap, but short-prefix estimation may harm size.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from crosscov_ar_bootstrap import ALPHA, CUTS, T, read_models, simulate_panel
from crosscov_ar_bootstrap import covariance_root, draw_errors

HERE = Path(__file__).resolve().parent
PREFIX = 60


def fit_score(y: np.ndarray) -> tuple[float, np.ndarray, np.ndarray]:
    mean = y[:PREFIX].mean(axis=0)
    centered = y-mean
    _, vec = np.linalg.eigh(centered[:PREFIX].T @ centered[:PREFIX])
    basis = vec[:, -3:]
    factors = centered @ basis
    fixed = factors @ basis.T
    residual = centered-fixed
    residual_sd = np.maximum(residual[:PREFIX].std(axis=0, ddof=1), 1e-10)
    factor_sd = np.maximum(factors[:PREFIX].std(axis=0, ddof=1), 1e-10)
    z = residual/residual_sd
    f = factors/factor_sd
    cumulative = np.cumsum(np.einsum("ti,tj->tij", z, f), axis=0)
    total = cumulative[-1]
    value = 0.
    for cut in CUTS:
        difference = (total-cumulative[cut-1])/(T-cut)-cumulative[cut-1]/cut
        value = max(value, float(np.linalg.svd(difference, compute_uv=False)[0]))
    return value, fixed, residual


def one(model: dict, dataset: str, scenario: str, rep: int, boot: int) -> dict:
    n = model[3][0].shape[0]
    rho = (0. if scenario == "null_iid" else .6 if scenario.endswith("ar06") else
           np.linspace(.2, .7, n) if scenario.endswith("hetero") else .3)
    alternative = not scenario.startswith("null_")
    kind = "loading_shift" if scenario.startswith("loading_") else "factor_arrival"
    scenarios = ("null_iid", "null_ar03", "null_ar06", "null_hetero",
                 "factor_ar03", "loading_ar03", "factor_hetero", "loading_hetero")
    seed = 80_000_000 + 1_000_000*(dataset == "Treasury8") + 100_000*scenarios.index(scenario) + rep
    y = simulate_panel(model, T, seed, rho, alternative, strength=.5, alternative_kind=kind)
    observed, fixed, residual = fit_score(y)
    prefix_e = residual[:PREFIX]
    ar = np.sum(prefix_e[1:]*prefix_e[:-1], axis=0)/np.maximum(np.sum(prefix_e[:-1]**2, axis=0), 1e-12)
    ar = np.clip(ar, -.95, .95)
    root = covariance_root(prefix_e[1:]-ar*prefix_e[:-1])
    rng = np.random.default_rng(seed*100+41)
    exceed = used = 0
    for _ in range(boot):
        ystar = fixed+draw_errors(rng, root, ar, T)
        score, _, _ = fit_score(ystar)
        exceed += score >= observed
        used += 1
        if (exceed+1)/(boot+1) >= ALPHA:
            break
    return {"dataset": dataset, "scenario": scenario, "rep": rep, "B": boot,
            "seed": seed, "reject_5pct": (exceed+1)/(boot+1) < ALPHA,
            "draws_used": used, "median_ar": float(np.median(ar))}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--reps", type=int, default=100)
    parser.add_argument("--boot", type=int, default=99)
    args = parser.parse_args()
    out = HERE / "results"
    path = out / "baseline_bootstrap_pilot_panels.jsonl"
    existing = {}
    if path.exists():
        for line in path.read_text().splitlines():
            z = json.loads(line)
            existing[(z["dataset"], z["scenario"], z["rep"], z["B"])] = z
    rows = []
    with path.open("a", encoding="utf-8") as fh:
        for dataset, (model, _) in read_models().items():
            for scenario in ("null_iid", "null_ar03", "null_ar06", "null_hetero",
                             "factor_ar03", "loading_ar03", "factor_hetero", "loading_hetero"):
                for rep in range(args.reps):
                    key = (dataset, scenario, rep, args.boot)
                    if key not in existing:
                        existing[key] = one(model, dataset, scenario, rep, args.boot)
                        fh.write(json.dumps(existing[key])+"\n")
                        fh.flush()
                    rows.append(existing[key])
                print(dataset, scenario, "done", flush=True)
    df = pd.DataFrame(rows)
    summary = (df.groupby(["dataset", "scenario"], sort=False)
               .agg(reps=("rep", "size"), reject_rate=("reject_5pct", "mean"),
                    median_ar=("median_ar", "median"))
               .reset_index())
    summary.to_csv(out / "baseline_bootstrap_pilot_summary.csv", index=False)
    (out / "baseline_bootstrap_pilot_provenance.json").write_text(json.dumps({
        "prefix": PREFIX, "T": T, "reps": args.reps, "B": args.boot,
        "strength": .5, "note": "first 60 months assumed unchanged; prefix-only PCA and error AR fit; full refit in bootstrap; pilot only"
    }, indent=2))
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
