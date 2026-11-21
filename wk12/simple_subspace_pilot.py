"""Transparent pilot: did the fitted three-factor maturity directions rotate?

First 120 months are prespecified as a stable baseline. A bootstrap with
tenor-specific AR(1) errors calibrates the pre/post PCA projector distance.
This is exploratory and is not the Su-Wang statistic.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from crosscov_ar_bootstrap import covariance_root, draw_errors, read_models, simulate_panel
from ns_shape_refined import generate_corrshift, generate_volshift

HERE = Path(__file__).resolve().parent
T = 240
BASE = 120


def projector(segment: np.ndarray, rank: int = 3) -> np.ndarray:
    centered = segment-segment.mean(axis=0)
    covariance = centered.T @ centered/len(segment)
    _, vectors = np.linalg.eigh(covariance)
    q = vectors[:, -rank:]
    return q @ q.T


def score(y: np.ndarray) -> tuple[float, np.ndarray, np.ndarray]:
    centered = y-y[:BASE].mean(axis=0)
    pre = projector(centered[:BASE])
    post = projector(centered[BASE:])
    distance = np.linalg.norm(pre-post, ord="fro")/np.sqrt(2)
    common = centered @ pre
    residual = centered-common
    return float(distance), common, residual


def one(model: dict, dataset: str, scenario: str, rep: int, boot: int) -> dict:
    n = model[3][0].shape[0]
    rho = (0. if scenario.endswith("iid") else .6 if scenario.endswith("ar06") else
           np.linspace(.2, .7, n) if scenario.endswith("hetero") else .3)
    cases = ("null_iid", "null_ar03", "null_ar06", "null_hetero",
             "factor_ar03", "factor_ar06", "factor_hetero", "loading_ar03",
             "volshift_ar03", "volshift_ar06", "corrshift_ar03", "corrshift_ar06")
    seed = 180_000_000+1_000_000*(dataset == "Treasury8")+100_000*cases.index(scenario)+rep
    if scenario.startswith("volshift_"):
        y = generate_volshift(model, rho, seed, BASE)
    elif scenario.startswith("corrshift_"):
        y = generate_corrshift(model, rho, seed, BASE)
    else:
        alternative = scenario.startswith(("factor_", "loading_"))
        y = simulate_panel(model, T, seed, rho, alternative, strength=.5,
                           change_at=BASE,
                           alternative_kind="loading_shift" if scenario.startswith("loading_")
                           else "factor_arrival")
    observed, common, residual = score(y)
    e = residual[:BASE]
    ar = np.sum(e[1:]*e[:-1], axis=0)/np.maximum(np.sum(e[:-1]**2, axis=0), 1e-12)
    ar = np.clip(ar, -.95, .95)
    root = covariance_root(e[1:]-ar*e[:-1])
    rng = np.random.default_rng(seed*100+73)
    exceed = used = 0
    for _ in range(boot):
        ystar = common+draw_errors(rng, root, ar, T)
        trial, _, _ = score(ystar)
        exceed += trial >= observed
        used += 1
        if (exceed+1)/(boot+1) >= .05:
            break
    return {"dataset": dataset, "scenario": scenario, "rep": rep, "seed": seed,
            "B": boot, "reject_5pct": (exceed+1)/(boot+1) < .05,
            "observed_score": observed, "draws_used": used}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--reps", type=int, default=100)
    parser.add_argument("--boot", type=int, default=99)
    parser.add_argument("--start-rep", type=int, default=0)
    args = parser.parse_args()
    out = HERE / "results"
    path = out / "simple_subspace_panels.jsonl"
    existing = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            z = json.loads(line)
            existing[(z["dataset"], z["scenario"], z["rep"], z["B"])] = z
    rows = []
    scenarios = ("null_iid", "null_ar03", "null_ar06", "null_hetero",
                 "factor_ar03", "factor_ar06", "factor_hetero", "loading_ar03",
                 "volshift_ar03", "volshift_ar06", "corrshift_ar03", "corrshift_ar06")
    with path.open("a", encoding="utf-8", newline="\n") as fh:
        for dataset, (model, _) in read_models().items():
            for scenario in scenarios:
                for rep in range(args.start_rep, args.start_rep+args.reps):
                    key = (dataset, scenario, rep, args.boot)
                    if key not in existing:
                        existing[key] = one(model, dataset, scenario, rep, args.boot)
                        fh.write(json.dumps(existing[key])+"\n")
                        fh.flush()
                    rows.append(existing[key])
                print(dataset, scenario, "done", flush=True)
    frame = pd.DataFrame(rows)
    summary = (frame.groupby(["dataset", "scenario"], sort=False)
               .agg(reps=("rep", "size"), rejection_rate=("reject_5pct", "mean"),
                    mean_draws=("draws_used", "mean")).reset_index())
    summary["mc_se"] = np.sqrt(summary.rejection_rate*(1-summary.rejection_rate)/summary.reps)
    suffix = f"_start{args.start_rep}" if args.start_rep else ""
    summary.to_csv(out / f"simple_subspace_summary{suffix}.csv", index=False, lineterminator="\n")
    (out / f"simple_subspace_provenance{suffix}.json").write_text(json.dumps({
        "status": "exploratory pilot", "baseline_months": BASE, "rank": 3,
        "T": T, "B": args.boot, "reps": args.reps, "start_rep": args.start_rep,
        "statistic": "Frobenius distance between pre/post PCA rank-three projectors",
        "bootstrap": "pre-baseline residual tenor AR(1), full statistic recomputed",
        "warning": "baseline must be stable; a covariance change can rotate PCA without changing loadings"
    }, indent=2)+"\n", encoding="utf-8")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
