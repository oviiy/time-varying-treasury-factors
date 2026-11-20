"""Training-only joint factor + residual AR one-step yield forecasts.

Unlike Week 10's residual forecast, this predicts the entire next yield curve
from information available by the previous month. It is a descriptive model
diagnostic and does not itself make a structural-change p-value valid.
"""
from __future__ import annotations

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
from compare_panels import load_common  # noqa: E402
from ar_diagnostics import fit_univariate, predict_univariate  # noqa: E402


def panels() -> dict[str, np.ndarray]:
    common = load_common()
    j = pd.read_csv(HERE.parent / "wk10/data/UnsmFB_70-09.csv")
    j = j[(j.date >= 19900101) & (j.date <= 20091231)]
    return {"JKV17": j.drop(columns="date").to_numpy(float),
            "JKV8": common["JKV_zero"].to_numpy(float),
            "Treasury8": common["Treasury_par"].to_numpy(float)}


def lag1_median(x: np.ndarray) -> float:
    return float(np.median([np.corrcoef(x[:-1, j], x[1:, j])[0, 1]
                            for j in range(x.shape[1])]))


def run() -> None:
    rows = []
    for dataset, y in panels().items():
        if y.shape[0] != 240:
            raise ValueError((dataset, y.shape))
        for train_end in (96, 144, 192):
            last = train_end + 48
            mean, sd = y[:train_end].mean(axis=0), y[:train_end].std(axis=0, ddof=1)
            x = (y - mean) / sd
            for rank in (3, 4):
                _, _, vt = np.linalg.svd(x[:train_end], full_matrices=False)
                basis = vt[:rank].T
                factor = x @ basis
                residual = x - factor @ basis.T
                factor_var = np.linalg.lstsq(factor[:train_end-1],
                                             factor[1:train_end], rcond=None)[0]
                factor_forecast = np.zeros_like(x)
                factor_forecast[1:] = (factor[:-1] @ factor_var) @ basis.T
                for order in (0, 1, 2, 3):
                    predicted_residual = (np.zeros_like(residual) if order == 0 else
                                          predict_univariate(residual,
                                                             fit_univariate(residual[:train_end], order)))
                    innovation = x[train_end:last] - (factor_forecast + predicted_residual)[train_end:last]
                    rows.append({"dataset": dataset, "train_end": train_end,
                                 "test_T": 48, "rank": rank, "residual_ar_order": order,
                                 "mse": float(np.mean(innovation ** 2)),
                                 "median_innovation_rho1": lag1_median(innovation)})
    folds = pd.DataFrame(rows)
    base = folds[folds.residual_ar_order == 0][["dataset", "train_end", "rank", "mse"]].rename(
        columns={"mse": "factor_only_mse"})
    folds = folds.merge(base, on=["dataset", "train_end", "rank"])
    folds["mse_ratio_to_factor_only"] = folds.mse / folds.factor_only_mse
    summary = (folds.groupby(["dataset", "rank", "residual_ar_order"], sort=False)
               .agg(folds=("train_end", "size"), median_mse=("mse", "median"),
                    median_mse_ratio=("mse_ratio_to_factor_only", "median"),
                    median_innovation_rho1=("median_innovation_rho1", "median"))
               .reset_index())
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    folds.to_csv(out / "joint_forecast_folds.csv", index=False, float_format="%.7f")
    summary.to_csv(out / "joint_forecast_summary.csv", index=False, float_format="%.7f")
    (out / "joint_forecast_provenance.json").write_text(json.dumps({
        "data": "JKV17, matched JKV8, Treasury par8; 1990-2009 240 months",
        "folds": "train first 96/144/192 months; test next 48 months",
        "factor_model": "training-only PCA rank 3 or 4; training-only full VAR(1) factor score forecast",
        "measurement_model": "per-maturity OLS AR(0-3) on training PCA residuals",
        "forecast": "one month ahead using only previous observed curve for scores and residual lags",
        "limitations": "two-stage rather than joint state-space MLE; descriptive one-step prediction, not calibrated loading-change inference",
    }, indent=2), encoding="utf-8")
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for rank, ax in zip((3, 4), axes):
        z = summary[summary["rank"] == rank]
        for dataset, color in (("JKV17", "#172554"), ("JKV8", "#0F766E"),
                               ("Treasury8", "#C65D3A")):
            q = z[z.dataset == dataset]
            ax.plot(q.residual_ar_order, q.median_mse_ratio, marker="o", color=color,
                    label=dataset)
        ax.axhline(1, color="black", linestyle="--", linewidth=1)
        ax.set_title(f"{rank} factors")
        ax.set_xlabel("Residual AR order")
        ax.set_ylabel("Yield forecast MSE / factor-only MSE")
        ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out / "joint_forecast_comparison.png", dpi=180)
    plt.close(fig)
    print(summary.to_string(index=False))


if __name__ == "__main__":
    run()
