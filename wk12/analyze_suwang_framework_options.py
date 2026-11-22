"""Reanalyse existing paired Su–Wang-style J simulation panels.

This does not run a new Monte Carlo experiment. It compares methods on the
same simulated panels using the stored binary decisions, with uncertainty.
"""
from __future__ import annotations

import json
from collections import defaultdict
from math import sqrt
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "wk10/results/bootstrap_panel_results.jsonl"
OUT = ROOT / "wk12/results/suwang_framework_options_reanalysis.csv"
METHODS = ("paper_iid", "ar1_global", "ar1_local", "ar1_pooled", "prewhiten_pooled")
SCENARIOS = ("null_iid", "null_ar03", "alt_loading_ar03",
             "null_ar06", "alt_loading_ar06", "null_ar_hetero", "null_ar03_cross")


def wilson(k: int, n: int) -> tuple[float, float]:
    z = 1.96
    p = k / n
    denominator = 1 + z*z/n
    mid = (p + z*z/(2*n)) / denominator
    rad = z*sqrt((p*(1-p) + z*z/(4*n))/n) / denominator
    return mid-rad, mid+rad


def main() -> None:
    panels: dict[tuple[str, str, int], dict[str, int]] = defaultdict(dict)
    with SOURCE.open(encoding="utf-8") as stream:
        for line in stream:
            r = json.loads(line)
            if r["scenario"] in SCENARIOS and r["method"] in METHODS:
                key = r["dataset"], r["scenario"], int(r["seed"])
                panels[key][r["method"]] = int(r["reject_5pct"])

    rows = []
    for dataset in ("JKV17", "Treasury8"):
        for scenario in SCENARIOS:
            for method in METHODS:
                decisions = [v[method] for (ds, sc, _), v in panels.items()
                             if ds == dataset and sc == scenario and method in v]
                if not decisions:
                    continue
                k, n = sum(decisions), len(decisions)
                lower, upper = wilson(k, n)
                paired = [(v[method], v["ar1_global"])
                          for (ds, sc, _), v in panels.items()
                          if ds == dataset and sc == scenario
                          and method in v and "ar1_global" in v]
                differences = [a-b for a, b in paired]
                delta = sum(differences)/len(differences) if paired else float("nan")
                diff_se = (sqrt(sum((d-delta)**2 for d in differences)/
                                (len(differences)-1)/len(differences))
                           if len(differences) > 1 else float("nan"))
                rows.append(dict(dataset=dataset, scenario=scenario, method=method,
                                 reps=n, rejects=k, rejection_pct=100*k/n,
                                 wilson_low_pct=100*lower, wilson_high_pct=100*upper,
                                 paired_n=len(paired),
                                 delta_vs_ar1_global_pp=100*delta,
                                 paired_diff_se_pp=100*diff_se))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(OUT, index=False, float_format="%.3f")
    print(OUT)


if __name__ == "__main__":
    main()
