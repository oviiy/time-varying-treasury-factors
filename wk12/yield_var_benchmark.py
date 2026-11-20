"""Direct yield VAR benchmark for one-step model fit.

This is a forecasting benchmark, not a factor-loading stability test. It asks
whether the residual predictability left by a two-stage factor + AR model is
predictable from the full lagged curve with training-only tuning.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from joint_forecast_fit import HERE, lag1_median, panels

PENALTIES = (0., 1., 10., 100., 1000.)


def fit_var(x: np.ndarray, penalty: float) -> np.ndarray:
    a, b = x[:-1], x[1:]
    return np.linalg.solve(a.T @ a + penalty * np.eye(a.shape[1]), a.T @ b)


def run() -> None:
    rows = []
    for dataset, y in panels().items():
        for train_end in (96, 144, 192):
            mean, sd = y[:train_end].mean(0), y[:train_end].std(0, ddof=1)
            x = (y-mean)/sd
            valid_start = train_end-24
            scores = []
            for penalty in PENALTIES:
                coef = fit_var(x[:valid_start], penalty)
                pred = x[valid_start-1:train_end-1] @ coef
                scores.append(float(np.mean((x[valid_start:train_end]-pred)**2)))
            chosen = PENALTIES[int(np.argmin(scores))]
            coef = fit_var(x[:train_end], chosen)
            pred = x[train_end-1:train_end+47] @ coef
            innovation = x[train_end:train_end+48]-pred
            rows.append({"dataset": dataset, "train_end": train_end, "test_T": 48,
                         "chosen_ridge": chosen, "mse": float(np.mean(innovation**2)),
                         "median_innovation_rho1": lag1_median(innovation)})
    df = pd.DataFrame(rows)
    summary = (df.groupby("dataset", sort=False)
               .agg(folds=("train_end", "size"), median_mse=("mse", "median"),
                    median_innovation_rho1=("median_innovation_rho1", "median"))
               .reset_index())
    out = HERE / "results"
    df.to_csv(out / "yield_var_folds.csv", index=False, float_format="%.7f")
    summary.to_csv(out / "yield_var_summary.csv", index=False, float_format="%.7f")
    (out / "yield_var_provenance.json").write_text(json.dumps({
        "data_and_folds": "same 1990-2009 panels and 96/144/192 + 48 folds as joint_forecast_fit",
        "model": "ridge VAR(1) on standardized complete yield vector",
        "penalties": PENALTIES, "selection": "last 24 training months; one-step observed-lag validation",
        "limitation": "forecast benchmark, not structural inference or a fixed-loading factor model",
    }, indent=2), encoding="utf-8")
    comparison = pd.read_csv(out / "joint_forecast_summary.csv")
    base = comparison[(comparison["rank"] == 3) & (comparison.residual_ar_order == 1)][
        ["dataset", "median_mse", "median_innovation_rho1"]].rename(
            columns={"median_mse": "factor3_ar1_mse",
                     "median_innovation_rho1": "factor3_ar1_innovation_rho1"})
    print(summary.merge(base, on="dataset").to_string(index=False))


if __name__ == "__main__":
    run()
