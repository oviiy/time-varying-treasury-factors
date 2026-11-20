"""Descriptive AR persistence of fixed-rank PCA residuals in real yields."""
from __future__ import annotations

import csv
from pathlib import Path

import numpy as np
import pandas as pd

from crosscov_ar_bootstrap import fit_and_score

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "wk10" / "data"


def main() -> None:
    jkv = pd.read_csv(DATA / "UnsmFB_70-09.csv").drop(columns="date").to_numpy(float)
    treasury = pd.read_csv(DATA / "treasury_par_yields_monthly_1990_2026.csv")
    treasury = treasury[treasury.date.between("1990-01-01", "2009-12-31")]
    treasury = treasury[["m3", "m6", "m12", "m24", "m36", "m60", "m84", "m120"]].to_numpy(float)
    rows = []
    for dataset, y in (("JKV17", jkv), ("Treasury8", treasury)):
        windows = (("full", 0, len(y)), ("first240", 0, 240), ("last240", len(y)-240, len(y)))
        for label, start, end in windows:
            for rank in (3, 4):
                _, _, e = fit_and_score(y[start:end], rank=rank)
                ar = np.sum(e[1:]*e[:-1], axis=0)/np.maximum(np.sum(e[:-1]**2, axis=0), 1e-12)
                rows.append((dataset, label, rank, end-start, float(np.median(ar)), float(np.std(ar)),
                             float(np.min(ar)), float(np.max(ar))))
    out = HERE / "results" / "real_ar_diagnostic.csv"
    with out.open("w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(("dataset", "window", "rank", "T", "median_ar1", "sd_tenor_ar1", "min_ar1", "max_ar1"))
        writer.writerows(rows)
    for row in rows:
        print(row)


if __name__ == "__main__":
    main()
