"""Pilot of a prespecified 120-month stable-baseline NS-shape test.

Targets factor arrival at/after midpoint. It cannot assess earlier changes,
so it is not a replacement for the project's full-sample unknown-date test.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from crosscov_ar_bootstrap import ALPHA, T, covariance_root, draw_errors
from crosscov_ar_bootstrap import fit_subspace_var_p, draw_subspace_var_p
from crosscov_ar_bootstrap import read_models, simulate_panel
from ns_shape_bootstrap import ns_loadings
from factor_models import simulate_factors
from rank4_null_audit import generate as generate_fixed4

HERE = Path(__file__).resolve().parent
BASE = 120
CUTS = np.arange(120, 181, 12)
DECAY3 = np.geomspace(.015, .25, 41)
DECAY4 = np.geomspace(.007, .55, 16)


def geometry(maturities: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    bases, shapes = [], []
    for lam1 in DECAY3:
        q, _ = np.linalg.qr(ns_loadings(maturities, np.array([lam1])))
        bases.append(q)
        shapes.append(np.column_stack([
            ns_loadings(maturities, np.array([lam1, lam2]))[:, 3]
            for lam2 in DECAY4]))
    return np.stack(bases), np.stack(shapes)


def fit_score(y: np.ndarray, bases: np.ndarray, shapes: np.ndarray,
              relative: bool = False, correlation: bool = False) -> tuple[float, np.ndarray, np.ndarray]:
    centered = y-y[:BASE].mean(axis=0)
    covariance = centered[:BASE].T @ centered[:BASE]
    total = np.trace(covariance)
    losses = np.array([total-np.trace(q.T @ covariance @ q) for q in bases])
    idx = int(np.argmin(losses))
    q = bases[idx]
    common = centered @ q @ q.T
    residual = centered-common
    sd = np.maximum(residual[:BASE].std(axis=0, ddof=1), 1e-9)
    inv_var = 1/sd**2
    shape = shapes[idx]
    weighted_q = inv_var[:, None]*q
    alpha = np.linalg.solve(q.T @ weighted_q, q.T @ (inv_var[:, None]*shape))
    directions = inv_var[:, None]*(shape-q @ alpha)
    norm = np.linalg.norm(directions, axis=0)
    valid = norm > 1e-9
    if correlation:
        standardized_directions = directions[:, valid]*sd[:, None]
        standardized_directions /= np.maximum(np.linalg.norm(standardized_directions, axis=0), 1e-12)
        cumulative_e = np.cumsum(residual, axis=0)
        cumulative_outer = np.cumsum(np.einsum("ti,tj->tij", residual, residual), axis=0)
        total_e, total_outer = cumulative_e[-1], cumulative_outer[-1]
        best_correlation = -np.inf
        for cut in CUTS:
            pre_mean = cumulative_e[cut-1]/cut
            post_mean = (total_e-cumulative_e[cut-1])/(T-cut)
            pre_cov = cumulative_outer[cut-1]/cut-np.outer(pre_mean, pre_mean)
            post_cov = (total_outer-cumulative_outer[cut-1])/(T-cut)-np.outer(post_mean, post_mean)
            pre_sd = np.sqrt(np.maximum(np.diag(pre_cov), 1e-12))
            post_sd = np.sqrt(np.maximum(np.diag(post_cov), 1e-12))
            delta = post_cov/np.outer(post_sd, post_sd)-pre_cov/np.outer(pre_sd, pre_sd)
            directional = np.einsum("ic,ij,jc->c", standardized_directions, delta, standardized_directions)
            best_correlation = max(best_correlation, float(np.max(directional)))
        return best_correlation, common, residual
    projected = residual @ (directions[:, valid]/norm[valid])
    cumulative = np.cumsum(projected, axis=0)
    cumulative2 = np.cumsum(projected**2, axis=0)
    total_sum, total2 = cumulative[-1], cumulative2[-1]
    global_energy = np.mean((residual/sd)**2, axis=1)
    global_cumulative = np.cumsum(global_energy)
    best = -np.inf
    for cut in CUTS:
        pre_sum, pre2 = cumulative[cut-1], cumulative2[cut-1]
        post_sum, post2 = total_sum-pre_sum, total2-pre2
        pre_var = np.maximum(pre2/cut-(pre_sum/cut)**2, 1e-12)
        post_var = np.maximum(post2/(T-cut)-(post_sum/(T-cut))**2, 1e-12)
        shape_ratio = np.log(post_var/pre_var)
        if relative:
            pre_energy = max(float(global_cumulative[cut-1]/cut), 1e-12)
            post_energy = max(float((global_cumulative[-1]-global_cumulative[cut-1])/(T-cut)), 1e-12)
            shape_ratio = shape_ratio-np.log(post_energy/pre_energy)
        best = max(best, float(np.max(shape_ratio)))
    return best, common, residual


def generate_volshift(model: dict, rho: float | np.ndarray, seed: int,
                      change_at: int, noise_multiplier: float = 1.5,
                      gradient: bool = False) -> np.ndarray:
    """Fixed three factors/loadings; only the post-change error scale rises."""
    rng = np.random.default_rng(seed)
    load, factor_rho, factor_sd, noise_sd = model[3]
    factors = simulate_factors(factor_rho, factor_sd, T, rng)
    err = rng.standard_normal((T, len(noise_sd)))
    if np.any(rho):
        for t in range(1, T):
            err[t] = rho*err[t-1]+np.sqrt(1-np.asarray(rho)**2)*err[t]
    multiplier = (np.linspace(1., noise_multiplier, len(noise_sd))
                  if gradient else noise_multiplier)
    err[change_at:] *= multiplier
    return factors @ load.T + err*noise_sd


def generate_corrshift(model: dict, rho: float | np.ndarray, seed: int,
                       change_at: int, post_corr: float = .5) -> np.ndarray:
    """Fixed factors/loadings; post-change innovations become cross-tenor correlated."""
    rng = np.random.default_rng(seed)
    load, factor_rho, factor_sd, noise_sd = model[3]
    factors = simulate_factors(factor_rho, factor_sd, T, rng)
    n = len(noise_sd)
    shock = rng.standard_normal((T, n))
    corr = post_corr**np.abs(np.arange(n)[:, None]-np.arange(n)[None, :])
    shock[change_at:] = shock[change_at:] @ np.linalg.cholesky(corr).T
    if np.any(rho):
        for t in range(1, T):
            shock[t] = rho*shock[t-1]+np.sqrt(1-np.asarray(rho)**2)*shock[t]
    return factors @ load.T + shock*noise_sd


def innovation_root(e: np.ndarray, shrink: float) -> np.ndarray:
    if shrink == .99:
        return covariance_root(e)
    centered = e-e.mean(axis=0)
    covariance = centered.T @ centered/len(centered)
    eig, vec = np.linalg.eigh(covariance)
    return vec @ np.diag(np.sqrt(np.maximum(eig, 0)))


def one(model: dict, dataset: str, scenario: str, rep: int, boot: int,
        bases: np.ndarray, shapes: np.ndarray, change_at: int = 120,
        error_cross: float = 0., strength: float = .5,
        relative: bool = False, correlation: bool = False,
        error_model: str = "tenor_ar", cov_shrink: float = .99) -> dict:
    n = model[3][0].shape[0]
    rho = (0. if scenario.endswith("iid") else .6 if scenario.endswith("ar06") else
           np.linspace(.2, .7, n) if scenario.endswith("hetero") else .3)
    alternative = scenario.startswith(("factor_", "loading_"))
    alternative_kind = "loading_shift" if scenario.startswith("loading_") else "factor_arrival"
    cases = ("null_iid", "null_ar03", "null_ar06", "null_hetero",
             "factor_ar03", "factor_ar06", "factor_hetero",
             "loading_ar03", "loading_ar06", "loading_hetero",
             "null4_iid", "null4_ar03", "null4_ar06", "null4_hetero",
             "null_vol_ar03", "null_vol_ar06",
             "null_volgrad_ar03", "null_volgrad_ar06",
             "null_corrshift_ar03", "null_corrshift_ar06", "factor_iid")
    seed = (140_000_000 + 10_000_000*(strength != .5) + 5_000_000*(error_cross > 0) +
            1_000_000*(dataset == "Treasury8") + 100_000*cases.index(scenario) + rep)
    y = (generate_corrshift(model, rho, seed, change_at)
         if scenario.startswith("null_corrshift_") else
         generate_volshift(model, rho, seed, change_at,
                           gradient=scenario.startswith("null_volgrad_"))
         if scenario.startswith(("null_vol_", "null_volgrad_")) else
         generate_fixed4(model, rho, seed) if scenario.startswith("null4_") else
         simulate_panel(model, T, seed, rho, alternative, strength=strength,
                        change_at=change_at, alternative_kind=alternative_kind,
                        error_cross=error_cross))
    observed, common, residual = fit_score(y, bases, shapes, relative, correlation)
    e = residual[:BASE]
    if error_model == "tenor_ar":
        ar = np.sum(e[1:]*e[:-1], axis=0)/np.maximum(np.sum(e[:-1]**2, axis=0), 1e-12)
        ar = np.clip(ar, -.95, .95)
        root = innovation_root(e[1:]-ar*e[:-1], cov_shrink)
    elif error_model == "subspace_var2":
        error_basis, coefficient, root = fit_subspace_var_p(e, order=2, rank=3)
    else:
        raise ValueError(error_model)
    rng = np.random.default_rng(seed*100+71)
    exceed = used = 0
    for _ in range(boot):
        error_star = (draw_errors(rng, root, ar, T) if error_model == "tenor_ar" else
                      draw_subspace_var_p(rng, error_basis, coefficient, root, order=2))
        ystar = common+error_star
        score, _, _ = fit_score(ystar, bases, shapes, relative, correlation)
        exceed += score >= observed
        used += 1
        if (exceed+1)/(boot+1) >= ALPHA:
            break
    return {"dataset": dataset, "scenario": scenario, "rep": rep, "seed": seed,
            "B": boot, "T": T, "change_at": change_at,
            "error_cross": error_cross, "strength": strength,
            "relative": relative, "correlation": correlation,
            "error_model": error_model,
            "cov_shrink": cov_shrink,
            "reject_5pct": (exceed+1)/(boot+1) < ALPHA,
            "draws_used": used, "observed_score": observed}


def main() -> None:
    global BASE, CUTS
    parser = argparse.ArgumentParser()
    parser.add_argument("--reps", type=int, default=100)
    parser.add_argument("--boot", type=int, default=99)
    parser.add_argument("--start-rep", type=int, default=0)
    parser.add_argument("--base", type=int, choices=(80, 120), default=120)
    parser.add_argument("--change-at", type=int, choices=(80, 120, 160), default=120)
    parser.add_argument("--error-cross", type=float, choices=(0., .5), default=0.)
    parser.add_argument("--strength", type=float, choices=(.5, 1.), default=.5)
    parser.add_argument("--relative", action="store_true")
    parser.add_argument("--correlation", action="store_true")
    parser.add_argument("--error-model", choices=("tenor_ar", "subspace_var2"), default="tenor_ar")
    parser.add_argument("--cov-shrink", type=float, choices=(.99, 1.), default=.99)
    parser.add_argument("--only-loading", action="store_true")
    parser.add_argument("--factor-only", action="store_true")
    parser.add_argument("--iid-power-only", action="store_true")
    parser.add_argument("--fixed4-audit", action="store_true")
    parser.add_argument("--volshift-audit", action="store_true")
    parser.add_argument("--volgrad-audit", action="store_true")
    parser.add_argument("--corrshift-audit", action="store_true")
    args = parser.parse_args()
    if args.relative and args.correlation:
        parser.error("--relative and --correlation are separate statistics")
    if args.change_at < args.base:
        parser.error("change date must not precede the prespecified stable baseline")
    BASE = args.base
    CUTS = np.arange(BASE, 181, 12)
    out = HERE / "results"
    stem = "ns_shape_refined" if BASE == 120 else f"ns_shape_refined_base{BASE}"
    if args.corrshift_audit:
        stem += "_corrshift"
    elif args.volgrad_audit:
        stem += "_volgrad"
    elif args.volshift_audit:
        stem += "_volshift"
    elif args.fixed4_audit:
        stem += "_fixed4"
    elif args.only_loading:
        stem += "_loading"
    if args.change_at != 120:
        stem += f"_change{args.change_at}"
    if args.error_cross:
        stem += "_cross05"
    if args.strength != .5:
        stem += "_strength1"
    if args.relative:
        stem += "_relative"
    if args.correlation:
        stem += "_correlation"
    if args.error_model != "tenor_ar":
        stem += "_var2"
    if args.cov_shrink == 1.:
        stem += "_unshrunk"
    if args.factor_only:
        stem += "_factor"
    if args.iid_power_only:
        stem += "_iid_power"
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
            scenarios = (("factor_iid",) if args.iid_power_only else
                         ("null_corrshift_ar03", "null_corrshift_ar06") if args.corrshift_audit else
                         ("null_volgrad_ar03", "null_volgrad_ar06") if args.volgrad_audit else
                         ("null_vol_ar03", "null_vol_ar06") if args.volshift_audit else
                         ("null4_iid", "null4_ar03", "null4_ar06", "null4_hetero") if args.fixed4_audit else
                         ("loading_ar03", "loading_ar06", "loading_hetero") if args.only_loading else
                         ("null_iid", "null_ar03", "null_ar06", "null_hetero",
                          "factor_ar03", "factor_ar06", "factor_hetero", "factor_iid") if args.factor_only else
                         ("null_iid", "null_ar03", "null_ar06", "null_hetero",
                          "factor_ar03", "factor_ar06", "factor_hetero",
                          "loading_ar03", "loading_ar06", "loading_hetero", "factor_iid"))
            if args.strength != .5:
                scenarios = tuple(s for s in scenarios if s.startswith(("factor_", "loading_")))
            for scenario in scenarios:
                for rep in range(args.start_rep, args.start_rep+args.reps):
                    key = (dataset, scenario, rep, args.boot)
                    if key not in existing:
                        existing[key] = one(model, dataset, scenario, rep, args.boot, bases, shapes,
                                            args.change_at, args.error_cross, args.strength,
                                            args.relative, args.correlation, args.error_model,
                                            args.cov_shrink)
                        fh.write(json.dumps(existing[key])+"\n")
                        fh.flush()
                    rows.append(existing[key])
                print(dataset, scenario, "done", flush=True)
    df = pd.DataFrame(rows)
    summary = (df.groupby(["dataset", "scenario"], sort=False)
               .agg(reps=("rep", "size"), rejection_rate=("reject_5pct", "mean"),
                    mean_draws=("draws_used", "mean")).reset_index())
    summary["mc_se"] = np.sqrt(summary.rejection_rate*(1-summary.rejection_rate)/summary.reps)
    suffix = f"_start{args.start_rep}" if args.start_rep else ""
    summary.to_csv(out / f"{stem}_summary{suffix}.csv", index=False)
    (out / f"{stem}_provenance{suffix}.json").write_text(json.dumps({
        "rank": 3, "T": T, "B": args.boot, "reps": args.reps,
        "start_rep": args.start_rep, "base_months": BASE,
        "scenario_subset": "IID fourth-factor power only" if args.iid_power_only else "cross-tenor error correlation shift only" if args.corrshift_audit else "gradient error volatility shift only" if args.volgrad_audit else "uniform error volatility shift only" if args.volshift_audit else "fixed-four null only" if args.fixed4_audit else "loading shift only" if args.only_loading else "nulls and factor arrivals" if args.factor_only else "all",
        "change_at": args.change_at,
        "error_cross": args.error_cross,
        "relative": args.relative,
        "correlation": args.correlation,
        "error_model": args.error_model,
        "cov_shrink": args.cov_shrink,
        "cut_grid": CUTS.tolist(), "decay3_grid": DECAY3.tolist(),
        "decay4_grid": DECAY4.tolist(), "strength": args.strength,
        "assumption": f"first {BASE} months unchanged; stable error correlation under the null; one-sided post-baseline NS-shape change test",
        "statistic": "directional residual correlation-matrix increase" if args.correlation else
                     "directional residual variance change relative to global energy" if args.relative else
                     "directional residual variance increase",
        "interpretation": "rejection may arise from factor arrival, changed existing loadings, or a change in error covariance; it does not identify which mechanism occurred",
        "bootstrap": f"{args.error_model} fitted on first {BASE} months; refit NS3 shape and statistic in every bootstrap draw",
        "warning": "narrower hypothesis than original full-sample unknown-date loading test"
    }, indent=2))
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
