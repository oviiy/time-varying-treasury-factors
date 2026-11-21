"""Rebuild the small advisor scorecard directly from saved Monte Carlo summaries.

This prevents the short brief from silently drifting away from the simulation
outputs. It does not run or tune a new test.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parent / "results"
TABLES = {
    "shape_variance": "ns_shape_refined_summary_start1000.csv",
    "shape_relative": "ns_shape_refined_relative_factor_summary_start1000.csv",
    "shape_correlation": "ns_shape_refined_correlation_factor_summary_start1000.csv",
    "correlation_cross05": "ns_shape_refined_cross05_correlation_factor_summary_start1000.csv",
    "variance_volshift": "ns_shape_refined_volshift_summary.csv",
    "correlation_volgrad": "ns_shape_refined_volgrad_correlation_summary_start1000.csv",
    "correlation_corrshift": "ns_shape_refined_corrshift_correlation_summary.csv",
    "simple_subspace_pilot": "simple_subspace_summary.csv",
}


def main() -> None:
    records = []
    for method, filename in TABLES.items():
        source = OUT / filename
        frame = pd.read_csv(source)
        for row in frame.itertuples(index=False):
            records.append({
                "method": method,
                "dataset": row.dataset,
                "scenario": row.scenario,
                "panels": int(row.reps),
                "reject_percent": round(100 * row.rejection_rate, 1),
                "mc_se_points": round(100 * row.mc_se, 2),
                "source": filename,
            })
    result = pd.DataFrame(records)
    if result.duplicated(["method", "dataset", "scenario"]).any():
        raise ValueError("duplicate scorecard cell")
    result.to_csv(OUT / "advisor_key_results.csv", index=False, lineterminator="\n")
    print(result.to_string(index=False))


if __name__ == "__main__":
    main()
