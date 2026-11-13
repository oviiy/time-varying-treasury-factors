"""Three non-overlapping 48-month validation folds for residual AR fits.

Each fold refits PCA and AR coefficients using only earlier months. This
checks whether the single 72-month holdout result is a split-specific artifact.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ar_diagnostics import (load_common, load_modern, pca_residuals,
                            fit_univariate, predict_univariate, ridge_var)
from diagnose_residuals import HERE, acf


def run() -> None:
    panels = {("1990_2009", n): f for n, f in load_common().items() if n != "H15_CMT"}
    panels.update({("2006_2026", n): f for n, f in load_modern().items()})
    rows = []
    for (window, source), frame in panels.items():
        y = frame.to_numpy()
        for train_end in (96, 144, 192):
            test_end = train_end + 48
            for rank in (3, 4):
                e = pca_residuals(y, rank, train_end)
                base = e[train_end:test_end]
                baseline = np.mean(base ** 2)
                models = {"AR0": np.zeros_like(e)}
                for order in (1, 2, 3):
                    coef = fit_univariate(e[:train_end], order)
                    models[f"AR{order}_individual"] = predict_univariate(e, coef)
                pooled = fit_univariate(e[:train_end], 1, pooled=True)
                models["AR1_pooled"] = predict_univariate(e, pooled)
                models["VAR1_ridge"] = ridge_var(e, train_end)[0]
                for method, pred in models.items():
                    innovation = base - pred[train_end:test_end]
                    rows.append({"window": window, "source": source, "rank": rank,
                                 "train_T": train_end, "test_T": 48,
                                 "test_start": str(frame.index[train_end]),
                                 "test_end": str(frame.index[test_end - 1]),
                                 "method": method,
                                 "mse_ratio_to_AR0": float(np.mean(innovation ** 2) / baseline),
                                 "median_rho1_innovation": float(np.median(acf(innovation, 1)))})
    df = pd.DataFrame(rows)
    out = HERE / "results"
    df.to_csv(out / "ar_rolling_folds.csv", index=False, float_format="%.6f")
    summary = (df.groupby(["window", "source", "rank", "method"], sort=False)
               .agg(folds=("train_T", "size"),
                    median_mse_ratio=("mse_ratio_to_AR0", "median"),
                    min_mse_ratio=("mse_ratio_to_AR0", "min"),
                    max_mse_ratio=("mse_ratio_to_AR0", "max"),
                    median_innovation_rho1=("median_rho1_innovation", "median"))
               .reset_index())
    summary.to_csv(out / "ar_rolling_summary.csv", index=False, float_format="%.6f")
    print(summary[(summary["rank"] == 3) & summary.method.isin(["AR0", "AR1_individual", "AR2_individual", "AR3_individual"])].to_string(index=False))


if __name__ == "__main__":
    run()
