"""Fixed-four-factor size audit for the candidate cross-covariance test.

Only no-change panels are used here. A three-factor factor-arrival alternative
is not a true four-factor loading-change alternative, so it is not mislabeled
as four-factor power.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "wk10"))
from bootstrap_study import covariance_root, draw_errors, read_models  # noqa: E402
from factor_models import simulate_factors  # noqa: E402
from crosscov_ar_bootstrap import (ALPHA, T, draw_subspace_var, fit_and_score,
                                   fit_subspace_var, fit_subspace_var_p,
                                   draw_subspace_var_p)  # noqa: E402


def generate(model: dict, rho: float | np.ndarray, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    load, factor_rho, factor_sd, noise_sd = model[4]
    f = simulate_factors(factor_rho, factor_sd, T, rng)
    err = rng.standard_normal((T, len(noise_sd)))
    if np.any(rho):
        for t in range(1, T):
            err[t] = rho * err[t-1] + np.sqrt(1-np.asarray(rho)**2) * err[t]
    return f @ load.T + err*noise_sd


def one(model: dict, dataset: str, scenario: str, rep: int, boot: int,
        bootstrap_model: str) -> dict:
    n = model[4][0].shape[0]
    rho = 0. if scenario == "iid" else .3 if scenario == "ar03" else .6 if scenario == "ar06" else np.linspace(.2, .7, n)
    seed = 50_000_000 + (1_000_000 if dataset == "Treasury8" else 0) + \
           {"iid": 0, "ar03": 100_000, "hetero": 200_000, "ar06": 300_000}[scenario] + rep
    y = generate(model, rho, seed)
    observed, fixed, residual = fit_and_score(y, rank=4)
    ar_by_tenor = np.sum(residual[1:]*residual[:-1], axis=0) / np.maximum(
        np.sum(residual[:-1]**2, axis=0), 1e-12)
    dispersion = float(np.std(ar_by_tenor))
    median_raw_ar = float(np.median(ar_by_tenor))
    if bootstrap_model == "adaptive_ar":
        selected_model = "subspace_var2" if dispersion > .10 else "tenor_ar"
    elif bootstrap_model == "adaptive_ar2":
        selected_model = "subspace_var2" if dispersion > .10 or median_raw_ar > .45 else "tenor_ar"
    else:
        selected_model = bootstrap_model
    if selected_model == "tenor_ar":
        estimated_ar = np.sum(residual[1:]*residual[:-1], axis=0) / np.maximum(
            np.sum(residual[:-1]**2, axis=0), 1e-12)
        estimated_ar = np.clip(estimated_ar, -.95, .95)
        root = covariance_root(residual[1:] - estimated_ar*residual[:-1])
    elif selected_model == "subspace_var":
        basis, coefficient, root = fit_subspace_var(residual, rank=4)
    elif selected_model == "subspace_var2":
        basis, coefficient, root = fit_subspace_var_p(residual, order=2, rank=4)
    elif selected_model != "circular_shift":
        raise ValueError(bootstrap_model)
    rng = np.random.default_rng(seed * 100 + 31)
    exceed = used = 0
    for _ in range(boot):
        errors = (np.roll(residual, int(rng.integers(1, T)), axis=0)
                  if selected_model == "circular_shift" else
                  draw_errors(rng, root, estimated_ar, T)
                  if selected_model == "tenor_ar" else
                  draw_subspace_var(rng, basis, coefficient, root)
                  if selected_model == "subspace_var" else
                  draw_subspace_var_p(rng, basis, coefficient, root, order=2))
        ystar = fixed + errors
        score, _, _ = fit_and_score(ystar, rank=4)
        exceed += score >= observed
        used += 1
        if (exceed+1)/(boot+1) >= ALPHA:
            break
    return {"dataset": dataset, "scenario": scenario, "rank": 4,
            "bootstrap_model": bootstrap_model, "rep": rep,
            "selected_model": selected_model, "ar_dispersion": dispersion, "median_raw_ar": median_raw_ar,
            "seed": seed, "B": boot, "observed_score": observed,
            "draws_used": used, "reject_5pct": (exceed+1)/(boot+1) < ALPHA}


def run(reps: int, boot: int, bootstrap_model: str, start_rep: int = 0) -> None:
    models = read_models()
    rows = []
    out = HERE / "results"
    path = out / f"rank4_{bootstrap_model}_null_panels.jsonl"
    existing = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            z = json.loads(line)
            existing[(z["dataset"], z["scenario"], z["rep"], z["B"])] = z
    with path.open("a", encoding="utf-8", newline="\n") as fh:
        for dataset, (model, _) in models.items():
            for scenario in ("iid", "ar03", "hetero", "ar06"):
                for rep in range(start_rep, start_rep+reps):
                    key = (dataset, scenario, rep, boot)
                    if key not in existing:
                        existing[key] = one(model, dataset, scenario, rep, boot, bootstrap_model)
                        fh.write(json.dumps(existing[key])+"\n")
                        fh.flush()
                    rows.append(existing[key])
                print(dataset, scenario, "done", flush=True)
    df = pd.DataFrame(rows)
    summary = (df.groupby(["dataset", "scenario"], sort=False)
               .agg(reps=("rep", "size"), rejection_rate=("reject_5pct", "mean"))
               .reset_index())
    summary["mc_se"] = np.sqrt(summary.rejection_rate*(1-summary.rejection_rate)/summary.reps)
    suffix = f"_start{start_rep}" if start_rep else ""
    summary.to_csv(out / f"rank4_{bootstrap_model}_null_summary{suffix}.csv", index=False,
                   float_format="%.6f")
    (out / f"rank4_{bootstrap_model}_null_provenance{suffix}.json").write_text(json.dumps({
        "rank": 4, "T": T, "B": boot, "reps": reps, "start_rep": start_rep, "nominal_alpha": ALPHA,
        "method": f"same cross-covariance scan and {bootstrap_model} as rank3, fit and refit at rank4",
        "purpose": "size under true fixed four-factor null, not power",
    }, indent=2), encoding="utf-8")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--reps", type=int, default=300)
    parser.add_argument("--boot", type=int, default=199)
    parser.add_argument("--model", choices=("tenor_ar", "subspace_var", "subspace_var2", "adaptive_ar", "adaptive_ar2", "circular_shift"),
                        default="circular_shift")
    parser.add_argument("--start-rep", type=int, default=0)
    args = parser.parse_args()
    run(args.reps, args.boot, args.model, args.start_rep)
