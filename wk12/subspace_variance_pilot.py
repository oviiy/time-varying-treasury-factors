"""Does an estimated residual-subspace variance scan retain signal?

The direction is learned by a full-sample three-factor PCA, without true DGP
loadings or errors. The cutoff still comes from known-DGP null simulations,
so these are *discrimination diagnostics*, not real-data p-values.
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
STRENGTH = .5
CUTS = np.arange(60, 181, 12)


def statistic(y: np.ndarray) -> dict[str, float]:
    centered = y - y.mean(axis=0)
    _, _, vt = np.linalg.svd(centered, full_matrices=False)
    v = vt[:3].T
    factor_scores = centered @ v
    residual = centered - factor_scores @ v.T
    sd = residual.std(axis=0, ddof=1)
    z = residual / np.maximum(sd, 1e-10)
    f = factor_scores / np.maximum(factor_scores.std(axis=0, ddof=1), 1e-10)
    cumulative = np.cumsum(np.einsum("ti,tj->tij", z, z), axis=0)
    cross_cumulative = np.cumsum(np.einsum("ti,tj->tij", z, f), axis=0)
    total = cumulative[-1]
    vals = []
    cross_vals = []
    for cut in CUTS:
        before = cumulative[cut-1] / cut
        after = (total-cumulative[cut-1]) / (T-cut)
        eig = np.linalg.eigvalsh(after-before)
        vals.append((float(np.max(eig)), float(np.max(np.abs(eig)))))
        cross_before = cross_cumulative[cut-1] / cut
        cross_after = (cross_cumulative[-1]-cross_cumulative[cut-1]) / (T-cut)
        cross_vals.append(float(np.linalg.svd(cross_after-cross_before,
                                              compute_uv=False)[0]))
    return {"scan_positive_eigen": max(v[0] for v in vals),
            "scan_absolute_eigen": max(v[1] for v in vals),
            "midpoint_positive_eigen": vals[list(CUTS).index(T//2)][0],
            "scan_factor_residual_crosscov": max(cross_vals),
            "midpoint_factor_residual_crosscov": cross_vals[list(CUTS).index(T//2)]}


def run(reps: int) -> None:
    if reps < 100:
        raise ValueError("At least 100 panels per phase")
    models = read_models()
    rows = []
    for dataset, (model, _) in models.items():
        for rho_name, rho in (("iid", 0.), ("ar03", .3), ("ar_hetero", np.linspace(.2, .7, model[3][0].shape[0]))):
            for phase, offset in (("calibration_null", 0), ("evaluation_null", 1),
                                  ("factor_arrival", 2), ("loading_shift", 3)):
                for rep in range(reps):
                    seed = 20_000_000 + 2_000_000 * (0 if dataset == "JKV17" else 1) + \
                           400_000 * (0 if rho_name == "iid" else 1 if rho_name == "ar03" else 2) + \
                           100_000 * offset + rep
                    y = simulate_panel(model, T, seed, rho,
                                       phase in ("factor_arrival", "loading_shift"),
                                       strength=STRENGTH,
                                       alternative_kind="loading_shift" if phase == "loading_shift"
                                       else "factor_arrival")
                    rows.append({"dataset": dataset, "rho": rho_name, "phase": phase,
                                 "rep": rep, "seed": seed, **statistic(y)})
    df = pd.DataFrame(rows)
    metrics = ("scan_positive_eigen", "scan_absolute_eigen", "midpoint_positive_eigen",
               "scan_factor_residual_crosscov", "midpoint_factor_residual_crosscov")
    summary = []
    for (dataset, rho), group in df.groupby(["dataset", "rho"], sort=False):
        cal = group[group.phase == "calibration_null"]
        for metric in metrics:
            cutoff = float(cal[metric].quantile(.95))
            for phase in ("evaluation_null", "factor_arrival", "loading_shift"):
                z = group[group.phase == phase]
                rate = float((z[metric] > cutoff).mean())
                summary.append({"dataset": dataset, "rho": rho, "metric": metric,
                                "phase": phase, "reps": reps, "cutoff": cutoff,
                                "rejection_rate": rate,
                                "mc_se": float(np.sqrt(rate*(1-rate)/reps))})
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    df.to_csv(out / "subspace_variance_panels.csv", index=False, float_format="%.7f")
    pd.DataFrame(summary).to_csv(out / "subspace_variance_summary.csv", index=False,
                                 float_format="%.6f")
    (out / "subspace_variance_provenance.json").write_text(json.dumps({
        "purpose": "Estimated-direction J discrimination diagnostic, not a feasible p-value",
        "T": T, "strength": STRENGTH, "candidate_cuts": CUTS.tolist(),
        "reps_per_phase_dataset_rho": reps,
        "factor_fit": "full-sample rank-3 PCA on centered yields",
        "normalization": "each maturity residual divided by its full-panel SD",
        "cutoff": "separate known-DGP calibration-null 95th percentile",
        "limitations": "known-DGP cutoff; only simulated NS/NSS loading families; bootstrap implementation remains to be validated",
    }, indent=2), encoding="utf-8")
    s = pd.DataFrame(summary)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    for ax, dataset in zip(axes, models):
        sub = s[(s.dataset == dataset) & (s.metric == "scan_positive_eigen")]
        for phase, color in (("evaluation_null", "#172554"), ("factor_arrival", "#0F766E"),
                             ("loading_shift", "#C65D3A")):
            z = sub[sub.phase == phase]
            ax.plot(z.rho, z.rejection_rate, marker="o", label=phase.replace("_", " "), color=color)
        ax.axhline(.05, color="black", linewidth=1, linestyle="--")
        ax.set_ylim(0, 1)
        ax.set_title(dataset)
        ax.set_xlabel("Error process")
        ax.legend(fontsize=8)
    axes[0].set_ylabel("Known-DGP cutoff rejection rate")
    fig.tight_layout()
    fig.savefig(out / "subspace_variance_power.png", dpi=180)
    plt.close(fig)
    print(s.to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--reps", type=int, default=300)
    args = parser.parse_args()
    run(args.reps)
