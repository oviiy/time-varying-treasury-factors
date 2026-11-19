"""Check whether blocked reconstruction CV reaches the bandwidth-grid edge."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "wk10"))

from bandwidth_diagnostics import blocked_cv
from bootstrap_study import read_models
from factor_models import simulate_panel
from su_wang_monthly import kernel_matrices

T = 240
SCALES = (.5, 1., 2., 3., 5.)
SCENARIOS = (
    ("null_iid", 0., False, "factor_arrival"),
    ("null_ar03", .3, False, "factor_arrival"),
    ("factor_arrival_ar03", .3, True, "factor_arrival"),
    ("loading_shift_ar03", .3, True, "loading_shift"),
)


def run(reps=100):
    rows = []
    for dataset, (model, _) in read_models().items():
        n = model[3][0].shape[0]
        h0, _, _ = kernel_matrices(T, n)
        kernels = {c: kernel_matrices(T, n, h0 * c)[1] for c in SCALES}
        for s, (name, rho, alternative, kind) in enumerate(SCENARIOS):
            for rep in range(reps):
                seed = 9_000_000 + s * 100_000 + rep
                y = simulate_panel(model, T, seed, rho, alternative, strength=.5,
                                   alternative_kind=kind)
                x = (y - y.mean(0)) / y.std(0, ddof=1)
                vals = {c: blocked_cv(x, k)[3] for c, k in kernels.items()}
                eligible = {c: item[0] for c, item in vals.items()
                            if item[1] >= .9 and np.isfinite(item[0])}
                chosen = min(eligible, key=lambda c: (eligible[c], c))
                rows.append({"dataset": dataset, "scenario": name, "seed": seed,
                             "selected_c": chosen,
                             **{f"cv_mse_c{c:g}": vals[c][0] for c in SCALES}})
            print(dataset, name, flush=True)
    out = HERE / "results"
    pd.DataFrame(rows).to_csv(out / "cv_boundary_panels.csv", index=False,
                              float_format="%.8g", lineterminator="\n")
    summary = (pd.DataFrame(rows).groupby(["dataset", "scenario", "selected_c"])
               .size().rename("panels").reset_index())
    summary.to_csv(out / "cv_boundary_summary.csv", index=False, lineterminator="\n")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    run()
