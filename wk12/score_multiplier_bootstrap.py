"""Dependent-multiplier bootstrap of factor-residual change scores.

The score process is a cross-product of globally estimated factors and
residuals. Correlated Gaussian multipliers reproduce its serial dependence
without first estimating a structural AR model. This is an exploratory
finite-sample procedure, not an imported asymptotic validity claim.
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
from bootstrap_study import read_models  # noqa: E402
from factor_models import simulate_panel  # noqa: E402

T = 240
CUTS = np.arange(60, 181, 12)
ALPHA = .05


def score_process(y: np.ndarray, rank: int = 3) -> np.ndarray:
    centered = y-y.mean(0)
    eig, vec = np.linalg.eigh(centered.T @ centered)
    basis = vec[:, -rank:]
    factor = centered @ basis
    residual = centered-factor @ basis.T
    z = residual/np.maximum(residual.std(0, ddof=1), 1e-10)
    f = factor/np.maximum(factor.std(0, ddof=1), 1e-10)
    return np.einsum("ti,tj->tij", z, f)


def scan(w: np.ndarray) -> tuple[float, int]:
    c = np.cumsum(w, axis=0)
    total = c[-1]
    best, best_cut = 0., int(CUTS[0])
    for cut in CUTS:
        delta = (total-c[cut-1])/(T-cut)-c[cut-1]/cut
        value = float(np.sqrt(max(np.linalg.eigvalsh(delta.T @ delta)[-1], 0.)))
        if value > best:
            best, best_cut = value, int(cut)
    return best, best_cut


def multipliers(rng: np.random.Generator, length: int) -> np.ndarray:
    eta = rng.standard_normal(T)
    result = sum(np.roll(eta, k) for k in range(length))/np.sqrt(length)
    return result


def one(model: dict, dataset: str, scenario: str, rep: int,
        boot: int, length: int, centering: str) -> dict:
    rho: float | np.ndarray = 0. if scenario == "null_iid" else .3
    if "hetero" in scenario:
        rho = np.linspace(.2, .7, model[3][0].shape[0])
    alternative = scenario.startswith("factor_") or scenario.startswith("loading_")
    kind = "loading_shift" if scenario.startswith("loading_") else "factor_arrival"
    scenario_index = {"null_iid": 0, "null_ar03": 1, "null_hetero": 2,
                      "factor_ar03": 3, "loading_ar03": 4,
                      "factor_hetero": 5, "loading_hetero": 6}[scenario]
    seed = 30_000_000 + (1_000_000 if dataset == "Treasury8" else 0) + \
           100_000*scenario_index + rep
    y = simulate_panel(model, T, seed, rho, alternative,
                       strength=.5, alternative_kind=kind)
    w = score_process(y)
    observed, estimated_cut = scan(w)
    if centering == "global":
        centered = w-w.mean(axis=0)
    elif centering == "segments":
        centered = w.copy()
        centered[:estimated_cut] -= w[:estimated_cut].mean(axis=0)
        centered[estimated_cut:] -= w[estimated_cut:].mean(axis=0)
    else:
        raise ValueError(centering)
    rng = np.random.default_rng(seed*100 + 91 + length + (50 if centering == "segments" else 0))
    exceed = used = 0
    for _ in range(boot):
        xi = multipliers(rng, length)
        star = centered*xi[:, None, None]
        value, _ = scan(star)
        exceed += value >= observed
        used += 1
        if (exceed+1)/(boot+1) >= ALPHA:
            break
    return {"dataset": dataset, "scenario": scenario, "rep": rep,
            "seed": seed, "rank": 3, "B": boot, "length": length,
            "centering": centering, "estimated_cut": estimated_cut,
            "observed_score": observed, "draws_used": used,
            "reject_5pct": (exceed+1)/(boot+1) < ALPHA}


def run(reps: int, boot: int, length: int, centering: str,
        only_dataset: str | None, start_rep: int) -> None:
    models = read_models()
    scenarios = ("null_iid", "null_ar03", "null_hetero", "factor_ar03",
                 "loading_ar03", "factor_hetero", "loading_hetero")
    out = HERE / "results"
    path = out / f"multiplier_{centering}_L{length}_panels.jsonl"
    existing = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            z = json.loads(line)
            existing[(z["dataset"], z["scenario"], z["rep"], z["B"])] = z
    rows = []
    with path.open("a", encoding="utf-8", newline="\n") as fh:
        for dataset, (model, _) in models.items():
            if only_dataset and dataset != only_dataset:
                continue
            for scenario in scenarios:
                for rep in range(start_rep, start_rep+reps):
                    key = (dataset, scenario, rep, boot)
                    if key not in existing:
                        existing[key] = one(model, dataset, scenario, rep, boot,
                                            length, centering)
                        fh.write(json.dumps(existing[key])+"\n")
                        fh.flush()
                    rows.append(existing[key])
                print(dataset, scenario, "done", flush=True)
    df = pd.DataFrame(rows)
    summary = (df.groupby(["dataset", "scenario"], sort=False)
               .agg(reps=("rep", "size"), rejection_rate=("reject_5pct", "mean"),
                    mean_draws=("draws_used", "mean"))
               .reset_index())
    summary["mc_se"] = np.sqrt(summary.rejection_rate*(1-summary.rejection_rate)/summary.reps)
    suffix = f"_start{start_rep}" if start_rep else ""
    summary.to_csv(out / f"multiplier_{centering}_L{length}_summary{suffix}.csv",
                   index=False, float_format="%.6f")
    (out / f"multiplier_{centering}_L{length}_provenance{suffix}.json").write_text(
        json.dumps({"reps": reps, "start_rep": start_rep, "B": boot,
                    "nominal_alpha": ALPHA, "T": T, "rank": 3,
                    "cut_grid": CUTS.tolist(), "length": length,
                    "centering": centering,
                    "multiplier_covariance": "circular moving-average Gaussian, triangular lag kernel",
                    "caution": "Exploratory conditional score bootstrap; PCA estimation uncertainty and real-data validity unproven"},
                   indent=2), encoding="utf-8")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--reps", type=int, default=100)
    parser.add_argument("--boot", type=int, default=199)
    parser.add_argument("--length", type=int, default=12)
    parser.add_argument("--centering", choices=("global", "segments"), default="global")
    parser.add_argument("--dataset", choices=("JKV17", "Treasury8"))
    parser.add_argument("--start-rep", type=int, default=0)
    args = parser.parse_args()
    run(args.reps, args.boot, args.length, args.centering,
        args.dataset, args.start_rep)
