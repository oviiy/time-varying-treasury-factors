"""Exploratory full-sample Su-Wang bootstrap comparison under known-truth DGPs.

Run: python wk10/bootstrap_study.py --reps 200 --boot 199
Every result is cached in wk10/results/bootstrap_panel_results.jsonl so an
interrupted run resumes. The entry has a 5% decision, not an exact p-value
when early stopping was used. Do not treat this as a validated new test.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np
import pandas as pd

from diagnose_residuals import HERE, MATURITIES
from factor_models import calibrate, simulate_panel
import su_wang_monthly as sw

METHODS = ("paper_iid", "ar1_global", "ar1_local", "ar1_pooled",
           "ar1_oracle", "ar1_oracle_rho", "prewhiten_pooled",
           "prewhiten_oracle")
SCENARIOS = (("null_iid", 0., False), ("null_ar03", .3, False),
             ("null_ar06", .6, False), ("alt_iid", 0., True),
             ("alt_ar03", .3, True), ("alt_ar06", .6, True),
             ("alt_loading_iid", 0., True), ("alt_loading_ar03", .3, True),
             ("alt_loading_ar06", .6, True),
             ("null_ar03_cross", .3, False), ("alt_ar03_cross", .3, True),
             ("null_ar_hetero", .45, False), ("alt_ar_hetero", .45, True))
ALPHA = .05
T = 240


def read_models() -> dict[str, tuple[dict, np.ndarray]]:
    j = pd.read_csv(HERE / "data" / "UnsmFB_70-09.csv")
    yj = j.drop(columns="date").to_numpy(float)
    mj = np.array([int(c) for c in j.columns if c != "date"])
    c = pd.read_csv(HERE / "data" / "treasury_par_yields_monthly_1990_2026.csv")
    c = c[c.date.between("1990-01-01", "2009-12-31")]
    yc = c[[f"m{k}" for k in MATURITIES]].to_numpy(float)
    mc = np.array(MATURITIES)
    return {"JKV17": (calibrate(yj, mj), mj),
            "Treasury8": (calibrate(yc, mc), mc)}


def covariance_root(e: np.ndarray) -> np.ndarray:
    n = e.shape[1]
    u = e - e.mean(axis=0)
    cov = (u.T @ u / len(u)) * (.99 ** np.abs(np.arange(n)[:, None] - np.arange(n)[None, :]))
    eig, vec = np.linalg.eigh(cov)
    if eig.min() < -1e-10:
        raise ValueError("Shrunk covariance not positive semidefinite")
    return vec @ np.diag(np.sqrt(np.maximum(eig, 0)))


def parameters(x: np.ndarray, fitted: dict, method: str,
               true_rho: float | np.ndarray, true_noise_sd: np.ndarray,
               raw_y_sd: np.ndarray, true_cross: float) -> tuple[np.ndarray, np.ndarray]:
    t, n = x.shape
    if method == "paper_iid":
        return np.zeros(n), covariance_root(x - fitted["fixed_common"])
    if method == "ar1_oracle":
        marginal = true_noise_sd / raw_y_sd
        rho = np.broadcast_to(true_rho, (n,)).astype(float)
        correlation = true_cross ** np.abs(np.arange(n)[:, None] - np.arange(n)[None, :])
        innovation_sd = marginal * np.sqrt(1 - rho ** 2)
        covariance = np.outer(innovation_sd, innovation_sd) * correlation
        return rho, np.linalg.cholesky(covariance)
    if method == "ar1_oracle_rho":
        rho = np.broadcast_to(true_rho, (n,)).astype(float)
        e = x - fitted["fixed_common"]
        return rho, covariance_root(e[1:] - rho * e[:-1])
    e = x - fitted["common" if method == "ar1_local" else "fixed_common"]
    if method == "ar1_pooled":
        rho = np.full(n, np.sum(e[1:] * e[:-1]) / np.sum(e[:-1] ** 2))
    else:
        rho = np.sum(e[1:] * e[:-1], axis=0) / np.sum(e[:-1] ** 2, axis=0)
    rho = np.clip(rho, -.95, .95)
    innovations = e[1:] - rho * e[:-1]
    return rho, covariance_root(innovations)


def draw_errors(rng: np.random.Generator, root: np.ndarray,
                rho: np.ndarray, t: int) -> np.ndarray:
    n = len(rho)
    if np.all(rho == 0):
        return rng.standard_normal((t, n)) @ root.T
    z = rng.standard_normal((t + 100, n)) @ root.T
    e = np.zeros_like(z)
    for s in range(1, len(z)):
        e[s] = rho * e[s - 1] + z[s]
    return e[100:]


def one_panel(model: dict, dataset: str, scenario: tuple[str, float, bool],
              seed: int, boot: int, methods: tuple[str, ...] = METHODS) -> list[dict]:
    name, true_rho, alternative = scenario
    kind = "loading_shift" if "loading" in name else "factor_arrival"
    cross = .3 if "cross" in name else 0.
    rho_dgp = np.linspace(.2, .7, model[3][0].shape[0]) if "hetero" in name else true_rho
    y = simulate_panel(model, T, seed, rho_dgp, alternative, strength=.5,
                       alternative_kind=kind, error_cross=cross)
    raw_sd = y.std(axis=0, ddof=1)
    x = (y - y.mean(axis=0)) / raw_sd
    h, k, conv = sw.kernel_matrices(T, x.shape[1])
    fitted = sw.fit(x, 3, k)
    observed = sw.statistic(x, fitted, h, k, conv)["J"]
    out = []
    for method in methods:
        method_id = METHODS.index(method)
        if method.startswith("prewhiten_"):
            if method == "prewhiten_oracle":
                estimated = float(np.mean(rho_dgp))
            else:
                e0 = x - fitted["fixed_common"]
                estimated = float(np.clip(np.sum(e0[1:] * e0[:-1]) / np.sum(e0[:-1] ** 2), -.95, .95))
            yw = y[1:] - estimated * y[:-1]
            xb0 = (yw - yw.mean(axis=0)) / yw.std(axis=0, ddof=1)
            bh, bk, bc = sw.kernel_matrices(len(xb0), xb0.shape[1])
            bf = sw.fit(xb0, 3, bk)
            observed_method = sw.statistic(xb0, bf, bh, bk, bc)["J"]
            rho, root = np.zeros(x.shape[1]), covariance_root(xb0 - bf["fixed_common"])
            fixed, used_t = bf["fixed_common"], len(xb0)
        else:
            rho, root = parameters(x, fitted, method, rho_dgp, model[3][3], raw_sd, cross)
            bh, bk, bc = h, k, conv
            observed_method = observed
            fixed, used_t = fitted["fixed_common"], T
            estimated = float(np.median(rho))
        rng = np.random.default_rng(seed * 100 + method_id + 10_000_000)
        exceed = 0
        used = 0
        for _ in range(boot):
            xb = fixed + draw_errors(rng, root, rho, used_t)
            j = sw.statistic(xb, sw.fit(xb, 3, bk), bh, bk, bc)["J"]
            exceed += j >= observed_method
            used += 1
            if (exceed + 1) / (boot + 1) >= ALPHA:
                break
        out.append({"dataset": dataset, "scenario": name, "seed": seed,
                    "method": method, "T": T, "N": x.shape[1], "B": boot,
                    "true_error_rho": true_rho, "alternative": alternative,
                    "true_error_rho_min": float(np.min(rho_dgp)),
                    "true_error_rho_max": float(np.max(rho_dgp)),
                    "true_cross_correlation_base": cross,
                    "alternative_kind": kind if alternative else "none",
                    "strength": .5 if alternative else 0., "J": observed_method,
                    "test_T": used_t, "estimated_rho_median": estimated,
                    "reject_5pct": (exceed + 1) / (boot + 1) < ALPHA,
                    "draws_used": used,
                    "p_lower_bound": (exceed + 1) / (boot + 1)})
    return out


def _one_panel_args(args: tuple) -> list[dict]:
    return one_panel(*args)


def run(reps: int, boot: int, jobs: int) -> None:
    if boot < 39 or (boot + 1) * ALPHA < 2:
        raise ValueError("B must resolve the 5% tail")
    models = read_models()
    outdir = HERE / "results"
    outdir.mkdir(exist_ok=True)
    raw_path = outdir / "bootstrap_panel_results.jsonl"
    done = set()
    if raw_path.exists():
        for line in raw_path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            if row["B"] == boot and row["T"] == T:
                done.add((row["dataset"], row["scenario"], row["seed"], row["method"]))
    with ProcessPoolExecutor(max_workers=jobs) as pool, raw_path.open("a", encoding="utf-8") as fh:
        for dataset, (model, _) in models.items():
            for scenario_id, scenario in enumerate(SCENARIOS):
                tasks = []
                for rep in range(reps):
                    seed = 1_000_000 + 100_000 * scenario_id + rep
                    needed = [(dataset, scenario[0], seed, method) for method in METHODS]
                    missing = tuple(method for method, key in zip(METHODS, needed) if key not in done)
                    if missing:
                        tasks.append((model, dataset, scenario, seed, boot, missing))
                for i, results in enumerate(pool.map(_one_panel_args, tasks, chunksize=1), start=1):
                    for row in results:
                        key = (row["dataset"], row["scenario"], row["seed"], row["method"])
                        if key not in done:
                            fh.write(json.dumps(row) + "\n")
                            done.add(key)
                    fh.flush()
                    if i % 25 == 0 or i == len(tasks):
                        print(f"{dataset} {scenario[0]} {i}/{len(tasks)} new panels", flush=True)
    df = pd.read_json(raw_path, lines=True)
    df = df[(df["B"] == boot) & (df["T"] == T) & (df["seed"] % 100_000 < reps)]
    summary = (df.groupby(["dataset", "scenario", "method", "N", "T", "B", "true_error_rho", "alternative"], sort=False)
               .agg(reps=("reject_5pct", "size"), rejection_rate=("reject_5pct", "mean"),
                    mean_draws=("draws_used", "mean"),
                    median_estimated_rho=("estimated_rho_median", "median"))
               .reset_index())
    summary["mc_se"] = np.sqrt(summary.rejection_rate * (1 - summary.rejection_rate) / summary.reps)
    summary.to_csv(outdir / "bootstrap_study_summary.csv", index=False, float_format="%.6f")
    (outdir / "bootstrap_study_provenance.json").write_text(json.dumps({
        "input_hashes": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                         for p in (HERE / "data").glob("*.csv")},
        "paper_hash": hashlib.sha256((HERE / "references" / "Su_Wang_2017.pdf").read_bytes()).hexdigest(),
        "reps": reps, "B": boot, "alpha": ALPHA, "T": T, "jobs": jobs,
        "scenarios": SCENARIOS, "methods": METHODS,
        "DGP": "Week 9 nested NS/NSS 3-to-4 generator plus fixed-rank loading shift; factor AR1 calibrated on source; error SD calibrated on rank-3 residuals; error AR1 common or heterogeneous 0.2..0.7; optional cross-maturity Toeplitz correlation 0.3^distance; innovations scaled to fixed marginal SD",
        "decision": "add-one p < .05; early stop only after nonrejection is certain at .05",
        "ar1_oracle_rho": "known true error rho but innovation covariance estimated from fixed-PCA residuals",
        "ar1_oracle": "known true error rho and diagonal error variance, available only in simulation; not an upper bound on power",
        "prewhiten": "common scalar AR1 filter y_t-rho*y_(t-1), then original independent-month SW bootstrap; pooled rho is estimated from fixed-PCA residuals; requires homogeneous AR1 error under the null",
        "caution": "exploratory finite-grid Monte Carlo; no proof of bootstrap validity"
    }, indent=2), encoding="utf-8")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--reps", type=int, default=200)
    parser.add_argument("--boot", type=int, default=199)
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    run(args.reps, args.boot, args.jobs)
