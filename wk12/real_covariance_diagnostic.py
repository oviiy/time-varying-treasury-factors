"""Descriptive pre/post residual covariance diagnostics in real yields.

These are not hypothesis tests: changes in fitted residual covariance may
reflect loadings, extra factors, measurement error, or misspecification.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from ns_shape_refined import geometry, fit_score

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "wk10"))
from diagnose_residuals import MATURITIES  # noqa: E402
DATA = HERE.parent / "wk10" / "data"


def summarize(dataset: str, window: str, y: np.ndarray,
              maturities: np.ndarray, model: str) -> tuple:
    if model == "NS3_baseline":
        bases, shapes = geometry(maturities)
        _, _, residual = fit_score(y, bases, shapes, correlation=True)
    elif model == "PCA4_baseline":
        centered = y-y[:120].mean(axis=0)
        _, vec = np.linalg.eigh(centered[:120].T @ centered[:120])
        basis = vec[:, -4:]
        residual = centered-centered @ basis @ basis.T
    else:
        raise ValueError(model)
    first, second = residual[:120], residual[120:]
    sd_first = np.maximum(first.std(axis=0, ddof=1), 1e-10)
    sd_second = np.maximum(second.std(axis=0, ddof=1), 1e-10)
    corr_first = np.corrcoef(first, rowvar=False)
    corr_second = np.corrcoef(second, rowvar=False)
    offdiag = np.triu_indices(y.shape[1], k=1)
    delta = corr_second[offdiag]-corr_first[offdiag]
    return (dataset, window, model, len(y), float(np.median(sd_second/sd_first)),
            float(np.min(sd_second/sd_first)), float(np.max(sd_second/sd_first)),
            float(np.median(np.abs(delta))), float(np.sqrt(np.mean(delta**2))),
            float(np.max(np.abs(delta))))


def main() -> None:
    j = pd.read_csv(DATA / "UnsmFB_70-09.csv")
    mj = np.array([int(c) for c in j.columns if c != "date"])
    yj = j.drop(columns="date").to_numpy(float)
    c = pd.read_csv(DATA / "treasury_par_yields_monthly_1990_2026.csv")
    c = c[c.date.between("1990-01-01", "2009-12-31")]
    mc = np.array(MATURITIES)
    yc = c[[f"m{k}" for k in mc]].to_numpy(float)
    panels = [("JKV17", "1970-1989", yj[:240], mj),
              ("JKV17", "1990-2009", yj[-240:], mj),
              ("Treasury8", "1990-2009", yc, mc)]
    rows = [summarize(dataset, window, y, mat, model)
            for dataset, window, y, mat in panels
            for model in ("NS3_baseline", "PCA4_baseline")]
    path = HERE / "results" / "real_covariance_diagnostic.csv"
    with path.open("w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(("dataset", "window", "model", "T", "median_sd_ratio_post_pre",
                         "min_sd_ratio", "max_sd_ratio", "median_abs_corr_change",
                         "rms_corr_change", "max_abs_corr_change"))
        writer.writerows(rows)
    for row in rows:
        print(row)


if __name__ == "__main__":
    main()
