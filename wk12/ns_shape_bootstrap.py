"""Feasible NS fourth-shape variance scan with full bootstrap refitting.

This is a new test targeted at a factor *arrival*. It does not establish that
fixed four-factor loadings are time varying. All decay-grid selection is
repeated in the bootstrap. The factor and error DGP matches Week 10.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from crosscov_ar_bootstrap import ALPHA, CUTS, T, read_models, simulate_panel
from crosscov_ar_bootstrap import covariance_root, draw_errors

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "wk10"))
from factor_models import ns_loadings  # noqa: E402
DECAY3 = np.geomspace(.015, .25, 11)
DECAY4 = np.geomspace(.007, .55, 16)


def geometry(maturities: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    bases, shapes = [], []
    for lam1 in DECAY3:
        base = ns_loadings(maturities, np.array([lam1]))
        q, _ = np.linalg.qr(base)
        bases.append(q)
        shapes.append(np.column_stack([
            ns_loadings(maturities, np.array([lam1, lam2]))[:, 3]
            for lam2 in DECAY4]))
    return np.stack(bases), np.stack(shapes)


def fit_score(y: np.ndarray, bases: np.ndarray, shapes: np.ndarray,
              scale_fit: str = "full") -> tuple[float, np.ndarray, np.ndarray]:
    centered = y-y.mean(axis=0)
    covariance = centered.T @ centered
    total = np.trace(covariance)
    losses = np.array([total-np.trace(q.T @ covariance @ q) for q in bases])
    index = int(np.argmin(losses))
    q = bases[index]
    common = centered @ q @ q.T
    residual = centered-common
    scale_e = residual[:T//2] if scale_fit == "firsthalf" else residual
    sd = np.maximum(scale_e.std(axis=0, ddof=1), 1e-9)
    weighted = shapes[index]/sd[:, None]**2
    directions = weighted-q @ (q.T @ weighted)
    norms = np.linalg.norm(directions, axis=0)
    valid = norms > 1e-8
    directions = directions[:, valid]/norms[valid]
    projected = residual @ directions
    cumulative = np.cumsum(projected, axis=0)
    cumulative2 = np.cumsum(projected**2, axis=0)
    total_sum, total2 = cumulative[-1], cumulative2[-1]
    best = -np.inf
    for cut in CUTS:
        pre_sum, pre2 = cumulative[cut-1], cumulative2[cut-1]
        post_sum, post2 = total_sum-pre_sum, total2-pre2
        pre_var = np.maximum(pre2/cut-(pre_sum/cut)**2, 1e-12)
        post_var = np.maximum(post2/(T-cut)-(post_sum/(T-cut))**2, 1e-12)
        best = max(best, float(np.max(np.log(post_var/pre_var))))
    return best, common, residual


def one(model: dict, dataset: str, scenario: str, rep: int, boot: int,
        bases: np.ndarray, shapes: np.ndarray, noise_fit: str) -> dict:
    n = model[3][0].shape[0]
    rho = (0. if scenario == "null_iid" else .6 if scenario.endswith("ar06") else
           np.linspace(.2, .7, n) if scenario.endswith("hetero") else .3)
    alternative = scenario.startswith("factor_")
    cases = ("null_iid", "null_ar03", "null_ar06", "null_hetero",
             "factor_ar03", "factor_ar06", "factor_hetero")
    seed = 110_000_000 + 1_000_000*(dataset == "Treasury8") + 100_000*cases.index(scenario) + rep
    y = simulate_panel(model, T, seed, rho, alternative, strength=.5)
    scale_fit = "firsthalf" if noise_fit == "firsthalf_weighted" else "full"
    observed, common, residual = fit_score(y, bases, shapes, scale_fit)
    error_fit = residual[:T//2] if noise_fit.startswith("firsthalf") else residual
    ar = np.sum(error_fit[1:]*error_fit[:-1], axis=0)/np.maximum(np.sum(error_fit[:-1]**2, axis=0), 1e-12)
    ar = np.clip(ar, -.95, .95)
    root = covariance_root(error_fit[1:]-ar*error_fit[:-1])
    rng = np.random.default_rng(seed*100+61)
    exceed = used = 0
    for _ in range(boot):
        ystar = common+draw_errors(rng, root, ar, T)
        score, _, _ = fit_score(ystar, bases, shapes, scale_fit)
        exceed += score >= observed
        used += 1
        if (exceed+1)/(boot+1) >= ALPHA:
            break
    return {"dataset": dataset, "scenario": scenario, "rep": rep, "seed": seed,
            "B": boot, "T": T, "noise_fit": noise_fit,
            "reject_5pct": (exceed+1)/(boot+1) < ALPHA,
            "draws_used": used, "observed_score": observed}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--reps", type=int, default=100)
    parser.add_argument("--boot", type=int, default=99)
    parser.add_argument("--noise-fit", choices=("full", "firsthalf", "firsthalf_weighted"), default="full")
    args = parser.parse_args()
    out = HERE / "results"
    stem = "ns_shape" if args.noise_fit == "full" else f"ns_shape_{args.noise_fit}"
    path = out / f"{stem}_panels.jsonl"
    existing = {}
    if path.exists():
        for line in path.read_text().splitlines():
            z = json.loads(line)
            existing[(z["dataset"], z["scenario"], z["rep"], z["B"])] = z
    rows = []
    with path.open("a", encoding="utf-8") as fh:
        for dataset, (model, maturities) in read_models().items():
            bases, shapes = geometry(maturities)
            for scenario in ("null_iid", "null_ar03", "null_ar06", "null_hetero",
                             "factor_ar03", "factor_ar06", "factor_hetero"):
                for rep in range(args.reps):
                    key = (dataset, scenario, rep, args.boot)
                    if key not in existing:
                        existing[key] = one(model, dataset, scenario, rep, args.boot, bases, shapes, args.noise_fit)
                        fh.write(json.dumps(existing[key])+"\n")
                        fh.flush()
                    rows.append(existing[key])
                print(dataset, scenario, "done", flush=True)
    df = pd.DataFrame(rows)
    summary = (df.groupby(["dataset", "scenario"], sort=False)
               .agg(reps=("rep", "size"), rejection_rate=("reject_5pct", "mean"),
                    mean_draws=("draws_used", "mean")).reset_index())
    summary["mc_se"] = np.sqrt(summary.rejection_rate*(1-summary.rejection_rate)/summary.reps)
    summary.to_csv(out / f"{stem}_summary.csv", index=False)
    (out / f"{stem}_provenance.json").write_text(json.dumps({
        "rank": 3, "T": T, "B": args.boot, "reps": args.reps,
        "strength": .5, "null": "fixed three NS factors",
        "alternative": "fourth NS shape factor arrives at midpoint",
        "decay3_grid": DECAY3.tolist(), "decay4_grid": DECAY4.tolist(),
        "bootstrap": "per-tenor AR1 residual innovations, cross-tenor covariance; refit NS shape grid and scan",
        "noise_fit": args.noise_fit,
        "assumption": "first 120 months unchanged" if args.noise_fit.startswith("firsthalf") else "stationary null fit from full sample",
        "warning": "exploratory; one-sided variance increase; no fixed-rank loading-shift claim"
    }, indent=2))
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
