"""Oracle-direction signal benchmark for Week 12.

This uses true DGP loadings and noise scales. It is deliberately NOT a
real-data test: its purpose is to separate weak signal from poor calibration.
Independent calibration and evaluation seeds prevent a fitted cutoff from
being scored on the data that set it.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "wk10"))
from bootstrap_study import read_models  # noqa: E402
from factor_models import simulate_panel  # noqa: E402

T = 240
RHO = .3
STRENGTH = .5
TRIM = 60


def oracle_direction(model: dict) -> tuple[np.ndarray, float]:
    """Unit fourth loading after removing the known three-factor span.

    Whitening by true marginal noise SD gives a one-dimensional series with
    unit-variance noise in the diagonal-covariance calibration DGP.
    """
    load3, _, _, noise_sd = model[3]
    load4, rho4, sd4, _ = model[4]
    a = load3 / noise_sd[:, None]
    b = load4[:, 3] / noise_sd
    residual = b - a @ np.linalg.lstsq(a, b, rcond=None)[0]
    direction = residual / np.linalg.norm(residual)
    factor_sd = float(sd4[3] / np.sqrt(1 - rho4[3] ** 2))
    signal_sd = float(STRENGTH * np.linalg.norm(residual) * factor_sd)
    return direction / noise_sd, signal_sd


def scores(y: np.ndarray, direction: np.ndarray) -> tuple[float, float]:
    z = y @ direction
    sq = z * z
    cumulative = np.cumsum(sq)
    cuts = np.arange(TRIM, T - TRIM + 1)
    before = cumulative[cuts - 1] / cuts
    after = (cumulative[-1] - cumulative[cuts - 1]) / (T - cuts)
    scan = float(np.max(np.abs(np.log(after / before))))
    midpoint = float(abs(np.log(after[cuts == T // 2][0] / before[cuts == T // 2][0])))
    return scan, midpoint


def run(reps: int) -> None:
    if reps < 100:
        raise ValueError("Use at least 100 calibration and evaluation panels")
    models = read_models()
    rows = []
    cutoffs = {}
    signal = {}
    for dataset, (model, _) in models.items():
        direction, signal_sd = oracle_direction(model)
        signal[dataset] = signal_sd
        for phase, offset in (("calibration_null", 0), ("evaluation_null", 1),
                              ("factor_arrival", 2), ("loading_shift", 3)):
            for rep in range(reps):
                seed = 12_000_000 + 1_000_000 * offset + rep
                y = simulate_panel(model, T, seed, RHO,
                                   alternative=phase in ("factor_arrival", "loading_shift"),
                                   strength=STRENGTH,
                                   alternative_kind="loading_shift" if phase == "loading_shift"
                                   else "factor_arrival")
                scan, midpoint = scores(y, direction)
                rows.append((dataset, phase, rep, seed, scan, midpoint))
        d = pd.DataFrame(rows, columns=["dataset", "phase", "rep", "seed", "scan_abs_log_var_ratio",
                                        "known_midpoint_abs_log_var_ratio"])
        cal = d[(d.dataset == dataset) & (d.phase == "calibration_null")]
        cutoffs[dataset] = {name: float(np.quantile(cal[name], .95)) for name in
                            ("scan_abs_log_var_ratio", "known_midpoint_abs_log_var_ratio")}
    df = pd.DataFrame(rows, columns=["dataset", "phase", "rep", "seed", "scan_abs_log_var_ratio",
                                     "known_midpoint_abs_log_var_ratio"])
    summary = []
    for dataset in models:
        for phase in ("evaluation_null", "factor_arrival", "loading_shift"):
            z = df[(df.dataset == dataset) & (df.phase == phase)]
            for method, cutoff in cutoffs[dataset].items():
                rate = float((z[method] > cutoff).mean())
                summary.append({"dataset": dataset, "phase": phase, "test": method,
                                "reps": reps, "cutoff": cutoff, "rejection_rate": rate,
                                "mc_se": float(np.sqrt(rate * (1-rate) / reps)),
                                "oracle_signal_sd_over_noise_sd": signal[dataset]})
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    df.to_csv(out / "targeted_variance_panels.csv", index=False, float_format="%.8f")
    pd.DataFrame(summary).to_csv(out / "targeted_variance_summary.csv", index=False,
                                 float_format="%.6f")
    (out / "targeted_variance_provenance.json").write_text(json.dumps({
        "purpose": "Known-direction diagnostic benchmark, not a deployable test",
        "T": T, "error_rho": RHO, "strength": STRENGTH, "trim_each_end": TRIM,
        "reps_per_phase_dataset": reps,
        "cutoff": "independent calibration-null 95th percentile",
        "evaluation": "independent null and alternative seeds",
        "direction": "true fourth loading projected off true first-three loading span; true noise SD whitening",
        "statistic": "max absolute log before/after second-moment ratio; or known-midpoint version",
        "signal_sd_over_noise_sd": signal,
        "limitations": "true loading direction, true noise scale, known DGP calibration; no real-data p-value",
    }, indent=2), encoding="utf-8")
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    for ax, dataset in zip(axes, models):
        for phase, color in (("evaluation_null", "#172554"), ("factor_arrival", "#0F766E"),
                             ("loading_shift", "#C65D3A")):
            z = df[(df.dataset == dataset) & (df.phase == phase)]["scan_abs_log_var_ratio"]
            ax.hist(z, bins=24, density=True, histtype="step", linewidth=1.8, color=color,
                    label=phase.replace("_", " "))
        ax.axvline(cutoffs[dataset]["scan_abs_log_var_ratio"], color="black", linestyle="--",
                   linewidth=1, label="5% null cutoff")
        ax.set_title(dataset)
        ax.set_xlabel("Max |log post/pre variance|")
        ax.legend(fontsize=8)
    axes[0].set_ylabel("Density")
    fig.tight_layout()
    fig.savefig(out / "targeted_variance_distributions.png", dpi=180)
    plt.close(fig)
    print(pd.DataFrame(summary).to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--reps", type=int, default=400)
    args = parser.parse_args()
    run(args.reps)
