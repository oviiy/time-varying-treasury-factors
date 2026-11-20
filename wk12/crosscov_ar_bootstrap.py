"""Exploratory full-pipeline AR bootstrap for factor-residual cross-covariance.

The statistic detects a change in how the residual direction co-moves with
the estimated factors. The cutoff is computed anew for every observed panel
under its fitted fixed-rank model. No true DGP loadings enter this test.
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
from factor_models import simulate_panel  # noqa: E402

T = 240
CUTS = np.arange(60, 181, 12)
ALPHA = .05


def fit_and_score(y: np.ndarray, rank: int = 3) -> tuple[float, np.ndarray, np.ndarray]:
    centered = y-y.mean(axis=0)
    eig, vec = np.linalg.eigh(centered.T @ centered)
    basis = vec[:, -rank:]
    scores = centered @ basis
    common = scores @ basis.T
    residual = centered-common
    z = residual / np.maximum(residual.std(axis=0, ddof=1), 1e-10)
    f = scores / np.maximum(scores.std(axis=0, ddof=1), 1e-10)
    cross_cumulative = np.cumsum(np.einsum("ti,tj->tij", z, f), axis=0)
    total = cross_cumulative[-1]
    value = 0.
    for cut in CUTS:
        pre = cross_cumulative[cut-1]/cut
        post = (total-cross_cumulative[cut-1])/(T-cut)
        delta = post-pre
        value = max(value, float(np.sqrt(max(np.linalg.eigvalsh(delta.T @ delta)[-1], 0.))))
    return value, common, residual


def fit_subspace_var(residual: np.ndarray, rank: int = 3) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """VAR(1) on the N-r dimensional PCA residual coordinates."""
    _, vec = np.linalg.eigh(residual.T @ residual)
    basis = vec[:, rank:]
    z = residual @ basis
    x, target = z[:-1], z[1:]
    coefficient = np.linalg.lstsq(x, target, rcond=None)[0]
    radius = float(np.max(np.abs(np.linalg.eigvals(coefficient))))
    if radius > .95:
        coefficient *= .95 / radius
    innovation = target - x @ coefficient
    covariance = np.cov(innovation, rowvar=False)
    eig, vectors = np.linalg.eigh(covariance)
    root = vectors @ np.diag(np.sqrt(np.maximum(eig, 0)))
    return basis, coefficient, root


def draw_subspace_var(rng: np.random.Generator, basis: np.ndarray,
                      coefficient: np.ndarray, root: np.ndarray) -> np.ndarray:
    n = root.shape[0]
    innovation = rng.standard_normal((T+100, n)) @ root.T
    z = np.zeros_like(innovation)
    for t in range(1, len(z)):
        z[t] = z[t-1] @ coefficient + innovation[t]
    return z[100:] @ basis.T


def fit_subspace_var_p(residual: np.ndarray, order: int,
                       rank: int = 3) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    _, vec = np.linalg.eigh(residual.T @ residual)
    basis = vec[:, rank:]
    z = residual @ basis
    n = z.shape[1]
    lagged = np.column_stack([z[order-k:-k] for k in range(1, order+1)])
    target = z[order:]
    coefficient = np.linalg.lstsq(lagged, target, rcond=None)[0]
    companion = np.zeros((order*n, order*n))
    companion[:n, :] = coefficient.T
    if order > 1:
        companion[n:, :-n] = np.eye((order-1)*n)
    radius = float(np.max(np.abs(np.linalg.eigvals(companion))))
    if radius > .95:
        coefficient *= .95 / radius
    innovation = target-lagged @ coefficient
    covariance = np.cov(innovation, rowvar=False)
    eig, vectors = np.linalg.eigh(covariance)
    root = vectors @ np.diag(np.sqrt(np.maximum(eig, 0)))
    return basis, coefficient, root


def draw_subspace_var_p(rng: np.random.Generator, basis: np.ndarray,
                        coefficient: np.ndarray, root: np.ndarray,
                        order: int) -> np.ndarray:
    n = root.shape[0]
    shock = rng.standard_normal((T+150, n)) @ root.T
    z = np.zeros_like(shock)
    for t in range(order, len(z)):
        z[t] = sum(z[t-k] @ coefficient[(k-1)*n:k*n]
                   for k in range(1, order+1)) + shock[t]
    return z[150:] @ basis.T


def draw_vector_blocks(rng: np.random.Generator, residual: np.ndarray,
                       length: int = 12) -> np.ndarray:
    """Circular moving blocks of whole-month residual vectors."""
    starts = rng.integers(0, T, size=(T + length - 1) // length)
    indexes = (starts[:, None] + np.arange(length)[None, :]) % T
    return residual[indexes.ravel()[:T]]


def fit_yield_var2(y: np.ndarray, ridge: float) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Stationary ridge VAR(2) for the whole curve, without a factor decomposition."""
    mean, sd = y.mean(axis=0), y.std(axis=0, ddof=1)
    z = (y-mean)/sd
    n = z.shape[1]
    lagged = np.column_stack((z[1:-1], z[:-2]))
    target = z[2:]
    coefficient = (np.linalg.lstsq(lagged, target, rcond=None)[0] if ridge == 0 else
                   np.linalg.solve(lagged.T @ lagged + ridge*np.eye(2*n),
                                   lagged.T @ target))
    companion = np.block([[coefficient[:n].T, coefficient[n:].T],
                          [np.eye(n), np.zeros((n, n))]])
    radius = float(np.max(np.abs(np.linalg.eigvals(companion))))
    if radius >= .98:
        coefficient *= .98 / radius
    innovation = target - lagged @ coefficient
    covariance = np.cov(innovation, rowvar=False)
    eig, vectors = np.linalg.eigh(covariance)
    root = vectors @ np.diag(np.sqrt(np.maximum(eig, 0)))
    return mean, sd, coefficient, root


def draw_yield_var2(rng: np.random.Generator, mean: np.ndarray, sd: np.ndarray,
                    coefficient: np.ndarray, root: np.ndarray) -> np.ndarray:
    n = len(mean)
    shock = rng.standard_normal((T+150, n)) @ root.T
    z = np.zeros_like(shock)
    for t in range(2, len(z)):
        z[t] = z[t-1] @ coefficient[:n] + z[t-2] @ coefficient[n:] + shock[t]
    return z[150:]*sd + mean


def evaluate_one(model: dict, dataset: str, scenario: str, rep: int, boot: int,
                 bootstrap_model: str, strength: float = .5) -> dict:
    rho: float | np.ndarray = 0. if scenario.endswith("iid") else .6 if scenario.endswith("ar06") else .3
    if "hetero" in scenario:
        rho = np.linspace(.2, .7, model[3][0].shape[0])
    alternative = scenario.startswith("factor_") or scenario.startswith("loading_")
    kind = "loading_shift" if scenario.startswith("loading_") else "factor_arrival"
    scenario_index = {"null_iid": 0, "null_ar03": 1, "null_hetero": 2,
                      "factor_ar03": 3, "loading_ar03": 4,
                      "factor_hetero": 5, "loading_hetero": 6,
                      "null_ar06": 7, "factor_ar06": 8, "loading_ar06": 9}[scenario]
    seed = 30_000_000 + (1_000_000 if dataset == "Treasury8" else 0) + \
           100_000 * scenario_index + rep
    y = simulate_panel(model, T, seed, rho, alternative=alternative,
                       strength=strength, alternative_kind=kind)
    observed, fixed, residual = fit_and_score(y)
    ar_by_tenor = np.sum(residual[1:] * residual[:-1], axis=0) / np.maximum(
        np.sum(residual[:-1] ** 2, axis=0), 1e-12)
    ar_dispersion = float(np.std(ar_by_tenor))
    median_raw_ar = float(np.median(ar_by_tenor))
    if bootstrap_model == "adaptive_ar":
        selected_model = "subspace_var2" if ar_dispersion > .10 else "tenor_ar"
    elif bootstrap_model == "adaptive_ar2":
        selected_model = "subspace_var2" if ar_dispersion > .10 or median_raw_ar > .45 else "tenor_ar"
    else:
        selected_model = bootstrap_model
    if selected_model == "tenor_ar":
        ar = np.sum(residual[1:] * residual[:-1], axis=0) / np.maximum(
            np.sum(residual[:-1] ** 2, axis=0), 1e-12)
        ar = np.clip(ar, -.95, .95)
        innovations = residual[1:] - ar * residual[:-1]
        root = covariance_root(innovations)
        median_ar = float(np.median(ar))
    elif selected_model == "subspace_var":
        basis, coefficient, root = fit_subspace_var(residual)
        median_ar = float(np.median(np.diag(coefficient)))
    elif selected_model in ("subspace_var2", "subspace_var3"):
        order = int(selected_model[-1])
        basis, coefficient, root = fit_subspace_var_p(residual, order)
        median_ar = float(np.median(np.diag(coefficient[:root.shape[0]])))
    elif selected_model == "block12":
        median_ar = float(np.median([
            np.corrcoef(residual[:-1, j], residual[1:, j])[0, 1]
            for j in range(residual.shape[1])]))
    elif selected_model in ("yield_var2", "yield_var2_ols"):
        mean, sd, coefficient, root = fit_yield_var2(y, 0. if selected_model.endswith("ols") else 10.)
        median_ar = float(np.median(np.diag(coefficient[:len(mean)])))
    elif selected_model == "circular_shift":
        median_ar = float(np.median([
            np.corrcoef(residual[:-1, j], residual[1:, j])[0, 1]
            for j in range(residual.shape[1])]))
    else:
        raise ValueError(bootstrap_model)
    rng = np.random.default_rng(seed * 100 + 17)
    exceed = used = 0
    for _ in range(boot):
        if selected_model in ("yield_var2", "yield_var2_ols"):
            ystar = draw_yield_var2(rng, mean, sd, coefficient, root)
        else:
            errors = (draw_errors(rng, root, ar, T) if selected_model == "tenor_ar"
                      else draw_subspace_var(rng, basis, coefficient, root)
                      if selected_model == "subspace_var"
                      else draw_subspace_var_p(rng, basis, coefficient, root, order)
                      if selected_model in ("subspace_var2", "subspace_var3")
                      else np.roll(residual, int(rng.integers(1, T)), axis=0)
                      if selected_model == "circular_shift"
                      else draw_vector_blocks(rng, residual))
            ystar = fixed + errors
        score, _, _ = fit_and_score(ystar)
        exceed += score >= observed
        used += 1
        if (exceed + 1) / (boot + 1) >= ALPHA:
            break
    return {"dataset": dataset, "scenario": scenario, "rep": rep, "seed": seed,
            "rank": 3, "T": T, "B": boot, "bootstrap_model": bootstrap_model,
            "strength": strength,
            "selected_model": selected_model, "ar_dispersion": ar_dispersion,
            "median_raw_ar": median_raw_ar,
            "observed_score": observed,
            "median_estimated_ar": median_ar, "draws_used": used,
            "reject_5pct": (exceed + 1) / (boot + 1) < ALPHA}


def run(reps: int, boot: int, bootstrap_model: str, only_dataset: str | None,
        start_rep: int = 0, strength: float = .5,
        include_ar06: bool = False) -> None:
    if (boot + 1) * ALPHA < 2:
        raise ValueError("Bootstrap resolution too low for 5% test")
    models = read_models()
    scenarios = ("null_iid", "null_ar03", "null_hetero", "factor_ar03",
                 "loading_ar03", "factor_hetero", "loading_hetero")
    if include_ar06 or strength != .5:
        scenarios += ("null_ar06", "factor_ar06", "loading_ar06")
    if strength != .5:
        scenarios = tuple(s for s in scenarios if s.startswith(("factor_", "loading_")))
    rows = []
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    strength_suffix = f"_strength{strength:g}" if strength != .5 else ""
    path = out / f"crosscov_{bootstrap_model}{strength_suffix}_panels.jsonl"
    existing = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            z = json.loads(line)
            existing[(z["dataset"], z["scenario"], z["rep"], z["B"])] = z
    with path.open("a", encoding="utf-8", newline="\n") as fh:
        for dataset, (model, _) in models.items():
            if only_dataset is not None and dataset != only_dataset:
                continue
            for scenario in scenarios:
                for rep in range(start_rep, start_rep + reps):
                    key = (dataset, scenario, rep, boot)
                    if key in existing:
                        z = existing[key]
                    else:
                        z = evaluate_one(model, dataset, scenario, rep, boot, bootstrap_model, strength)
                        fh.write(json.dumps(z) + "\n")
                        fh.flush()
                    rows.append(z)
                print(dataset, scenario, "done", flush=True)
    df = pd.DataFrame(rows)
    summary = (df.groupby(["dataset", "scenario"], sort=False)
               .agg(reps=("rep", "size"), rejection_rate=("reject_5pct", "mean"),
                    median_estimated_ar=("median_estimated_ar", "median"),
                    mean_draws=("draws_used", "mean"))
               .reset_index())
    summary["mc_se"] = np.sqrt(summary.rejection_rate * (1-summary.rejection_rate) / summary.reps)
    suffix = strength_suffix + (f"_start{start_rep}" if start_rep else "")
    summary.to_csv(out / f"crosscov_{bootstrap_model}_summary{suffix}.csv", index=False,
                   float_format="%.6f")
    (out / f"crosscov_{bootstrap_model}_provenance{suffix}.json").write_text(json.dumps({
        "reps_per_dataset_scenario": reps, "B": boot, "T": T, "rank": 3,
        "start_rep": start_rep,
        "cut_grid": CUTS.tolist(), "strength": strength, "nominal_alpha": ALPHA,
        "scenarios": scenarios,
        "scenario_subset": "alternatives only; corresponding null results are independent of signal strength" if strength != .5 else "base seven unless --include-ar06",
        "bootstrap_model": bootstrap_model,
        "method": "global PCA rank 3; max factor-residual cross-covariance singular value; restricted-null serial parametric bootstrap; refit PCA and score each draw",
        "warning": "exploratory small Monte Carlo; untested real-data validity; rank-four null and smoother shifts not included",
    }, indent=2), encoding="utf-8")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--reps", type=int, default=100)
    parser.add_argument("--boot", type=int, default=199)
    parser.add_argument("--model", choices=("tenor_ar", "subspace_var", "subspace_var2", "subspace_var3", "adaptive_ar", "adaptive_ar2", "block12", "yield_var2", "yield_var2_ols", "circular_shift"), default="tenor_ar")
    parser.add_argument("--dataset", choices=("JKV17", "Treasury8"))
    parser.add_argument("--start-rep", type=int, default=0)
    parser.add_argument("--strength", type=float, default=.5)
    parser.add_argument("--include-ar06", action="store_true")
    args = parser.parse_args()
    run(args.reps, args.boot, args.model, args.dataset, args.start_rep, args.strength,
        args.include_ar06)
