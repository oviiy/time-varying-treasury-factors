"""Independent AR(0.6) stress audit for the adaptive rank-three bootstrap."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from crosscov_ar_bootstrap import evaluate_one, read_models

HERE = Path(__file__).resolve().parent


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--reps", type=int, default=500)
    parser.add_argument("--boot", type=int, default=199)
    parser.add_argument("--start-rep", type=int, default=1000)
    parser.add_argument("--model", choices=("adaptive_ar", "adaptive_ar2", "subspace_var2"), default="adaptive_ar")
    args = parser.parse_args()
    stem = "adaptive_ar06_stress" if args.model == "adaptive_ar" else f"{args.model}_ar06_stress"
    path = HERE / "results" / f"{stem}_panels.jsonl"
    existing = {}
    if path.exists():
        for line in path.read_text().splitlines():
            z = json.loads(line)
            existing[(z["dataset"], z["scenario"], z["rep"], z["B"])] = z
    rows = []
    with path.open("a", encoding="utf-8") as fh:
        for dataset, (model, _) in read_models().items():
            for scenario in ("null_ar06", "factor_ar06", "loading_ar06"):
                for rep in range(args.start_rep, args.start_rep+args.reps):
                    key = (dataset, scenario, rep, args.boot)
                    if key not in existing:
                        existing[key] = evaluate_one(model, dataset, scenario, rep, args.boot, args.model)
                        fh.write(json.dumps(existing[key])+"\n")
                        fh.flush()
                    rows.append(existing[key])
                print(dataset, scenario, "done", flush=True)
    frame = pd.DataFrame(rows)
    summary = (frame.groupby(["dataset", "scenario"], sort=False)
               .agg(reps=("rep", "size"), rejection_rate=("reject_5pct", "mean"),
                    var2_share=("selected_model", lambda x: (x == "subspace_var2").mean()))
               .reset_index())
    summary["mc_se"] = np.sqrt(summary.rejection_rate*(1-summary.rejection_rate)/summary.reps)
    summary.to_csv(HERE / "results" / f"{stem}_summary.csv", index=False)
    (HERE / "results" / f"{stem}_provenance.json").write_text(json.dumps({
        "reps": args.reps, "B": args.boot, "start_rep": args.start_rep,
        "strength": .5, "scenarios": ["null_ar06", "factor_ar06", "loading_ar06"],
        "nominal_alpha": .05, "T": 240, "test": "rank-three PCA factor-residual crosscov scan",
        "bootstrap": args.model,
    }, indent=2))
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
