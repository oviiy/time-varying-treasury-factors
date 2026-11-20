"""Nested-validation choice of factor VAR order and measurement AR order.

One-step yield forecasts use only past observed curves. PCA and dynamic
coefficients are estimated before each validation/test block. This checks
whether a modestly richer dynamic factor model actually whitens innovations.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from joint_forecast_fit import HERE, lag1_median, panels


def lag_design(z: np.ndarray, order: int) -> np.ndarray:
    return np.column_stack([z[order-k:-k] for k in range(1, order+1)])


def train_and_forecast(x: np.ndarray, train_end: int, last: int,
                       rank: int, factor_order: int, residual_order: int) -> np.ndarray:
    _, _, vt = np.linalg.svd(x[:train_end], full_matrices=False)
    basis = vt[:rank].T
    factor = x @ basis
    residual = x - factor @ basis.T
    f_order = factor_order
    design = lag_design(factor[:train_end], f_order)
    fcoef = np.linalg.lstsq(design, factor[f_order:train_end], rcond=None)[0]
    f_pred = np.zeros_like(factor)
    f_pred[f_order:] = lag_design(factor, f_order) @ fcoef
    if residual_order == 0:
        e_pred = np.zeros_like(residual)
    else:
        p = residual_order
        ecoef = np.zeros((p, residual.shape[1]))
        lagged = lag_design(residual[:train_end], p)
        for j in range(residual.shape[1]):
            ecoef[:, j] = np.linalg.lstsq(lagged[:, j::residual.shape[1]],
                                          residual[p:train_end, j], rcond=None)[0]
        e_pred = np.zeros_like(residual)
        for k in range(1, p+1):
            e_pred[p:] += residual[p-k:-k] * ecoef[k-1]
    return x[train_end:last] - (f_pred @ basis.T + e_pred)[train_end:last]


def run() -> None:
    rows = []
    for dataset, y in panels().items():
        for train_end in (96, 144, 192):
            validation_start = train_end - 24
            mean_v = y[:validation_start].mean(0)
            sd_v = y[:validation_start].std(0, ddof=1)
            xv = (y[:train_end]-mean_v)/sd_v
            candidates = []
            for rank in (3, 4):
                for p in (1, 2, 3):
                    for q in (0, 1, 2, 3):
                        innovation = train_and_forecast(xv, validation_start,
                                                        train_end, rank, p, q)
                        candidates.append((float(np.mean(innovation**2)), rank, p, q))
            validation_mse, rank, p, q = min(candidates)
            mean, sd = y[:train_end].mean(0), y[:train_end].std(0, ddof=1)
            x = (y-mean)/sd
            error = train_and_forecast(x, train_end, train_end+48, rank, p, q)
            rows.append({"dataset": dataset, "train_end": train_end, "test_T": 48,
                         "validation_mse": validation_mse, "selected_rank": rank,
                         "selected_factor_var_order": p, "selected_residual_ar_order": q,
                         "test_mse": float(np.mean(error**2)),
                         "test_median_innovation_rho1": lag1_median(error)})
    df = pd.DataFrame(rows)
    out = HERE / "results"
    df.to_csv(out / "joint_dynamic_selected_folds.csv", index=False, float_format="%.7f")
    (out / "joint_dynamic_provenance.json").write_text(json.dumps({
        "data": "same panels and 48-month test folds as joint_forecast_fit",
        "selection": "last 24 months of prior training only; rank 3/4, factor VAR order 1/2/3, per-tenor measurement AR order 0/1/2/3",
        "PCA": "re-fit using only data before each validation or test block",
        "forecast": "one-step, using last actually observed curve, never future curve",
        "limitations": "two-stage diagnostic; no jointly estimated state-space measurement equation; no structural p-value",
    }, indent=2), encoding="utf-8")
    print(df.to_string(index=False))


if __name__ == "__main__":
    run()
