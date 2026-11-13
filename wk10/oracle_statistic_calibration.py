"""DGP-known 95th-percentile calibration of observed full-sample J statistics.

This is a size-matched diagnostic for the *statistic*, not a feasible
empirical test or an upper bound on attainable power: it uses artificial
null panels from a known DGP to set the cutoff. It helps separate the
statistic's sensitivity from a particular bootstrap's critical values.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from diagnose_residuals import HERE

PAIRINGS = {"null_iid": ("alt_iid", "alt_loading_iid"),
            "null_ar03": ("alt_ar03", "alt_loading_ar03"),
            "null_ar06": ("alt_ar06", "alt_loading_ar06"),
            "null_ar03_cross": ("alt_ar03_cross",),
            "null_ar_hetero": ("alt_ar_hetero",)}
METHODS = ("paper_iid", "prewhiten_pooled", "prewhiten_oracle")


def run() -> None:
    source = HERE / "results" / "bootstrap_panel_results.jsonl"
    df = pd.read_json(source, lines=True)
    df = df[(df["B"] == 199) & (df["T"] == 240)]
    rows = []
    for dataset in sorted(df.dataset.unique()):
        for method in METHODS:
            for null, alts in PAIRINGS.items():
                a = df[(df.dataset == dataset) & (df.method == method) & (df.scenario == null)]
                if len(a) < 100:
                    continue
                threshold = float(np.quantile(a.J, .95))
                for alt in alts:
                    b = df[(df.dataset == dataset) & (df.method == method) & (df.scenario == alt)]
                    if len(b) < 100:
                        continue
                    power = float(np.mean(b.J > threshold))
                    rows.append({"dataset": dataset, "method": method,
                                 "null": null, "alternative": alt,
                                 "null_reps": len(a), "alt_reps": len(b),
                                 "null_J_q95": threshold,
                                 "empirical_null_size": float(np.mean(a.J > threshold)),
                                 "size_matched_power": power,
                                 "power_mc_se": float(np.sqrt(power * (1 - power) / len(b)))})
    result = pd.DataFrame(rows)
    result.to_csv(HERE / "results" / "intrinsic_statistic_power.csv", index=False, float_format="%.6f")
    print(result.to_string(index=False))


if __name__ == "__main__":
    run()
