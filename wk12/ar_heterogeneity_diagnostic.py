"""Check whether residual AR dispersion identifies the heterogeneous AR null.

This diagnostic does not use the outcome of any hypothesis test. It asks
whether a prespecified bootstrap switch might be identifiable from the panel.
"""
from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

from crosscov_ar_bootstrap import T, fit_and_score, read_models, simulate_panel


def main() -> None:
    rows = []
    for dataset, (model, _) in read_models().items():
        for scenario in ("iid", "ar03", "hetero"):
            rho = 0. if scenario == "iid" else .3 if scenario == "ar03" else np.linspace(.2, .7, model[3][0].shape[0])
            for rep in range(300):
                y = simulate_panel(model, T, 74_000_000 + rep + 100_000 * (scenario == "ar03") + 200_000 * (scenario == "hetero") + 1_000_000 * (dataset == "Treasury8"), rho, False)
                _, _, residual = fit_and_score(y)
                ar = np.sum(residual[1:] * residual[:-1], axis=0) / np.maximum(np.sum(residual[:-1] ** 2, axis=0), 1e-12)
                rows.append((dataset, scenario, rep, float(np.std(ar)), float(np.ptp(ar)), float(np.median(ar))))
    out = Path(__file__).resolve().parent / "results" / "ar_heterogeneity_diagnostic.csv"
    with out.open("w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(("dataset", "scenario", "rep", "sd_tenor_ar", "range_tenor_ar", "median_tenor_ar"))
        writer.writerows(rows)
    for dataset in ("JKV17", "Treasury8"):
        for scenario in ("iid", "ar03", "hetero"):
            vals = [x[3] for x in rows if x[0] == dataset and x[1] == scenario]
            print(dataset, scenario, "median AR SD", round(float(np.median(vals)), 3), "10/90%", np.round(np.quantile(vals, [.1, .9]), 3))


if __name__ == "__main__":
    main()
