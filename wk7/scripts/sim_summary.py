"""Week 7: one table of every NSS simulation (test version / bandwidth rule x setup x d) for the deck and talking points.
Writes results/sim_summary.csv."""
import json
from pathlib import Path
import numpy as np
import pandas as pd

R = Path(__file__).resolve().parents[1] / "results"
# (label, file suffix). "Silverman" = the real-data test (999 + 9,999 draws, alpha = 1%), the main rows. The other three are
# the 199-draw (--quick, effective per-window level 0.5%) runs of the extra bandwidth check, compared among themselves.
RULES = {"": "Silverman", "_quick": "Silverman (199 draws)", "_scale0.5_quick": "0.5 × Silverman (199 draws)",
         "_scale1.5_quick": "1.5 × Silverman (199 draws)"}
W6 = json.loads((R.parents[1] / "wk6/results/sim_planted_break.json").read_text())


def summarize(rule, setup, j):
    reps, bm = j["reps"], j["true_break"]
    out = []
    for d in (3, 4):
        scan = np.array([len(r[f"d{d}"]) > 0 for r in reps])
        full = np.array([r[f"full_p{d}"] < 0.01 for r in reps]) if f"full_p{d}" in reps[0] else np.full(len(reps), np.nan)
        row = {"rule": rule, "setup": setup, "d": d, "reps": len(reps), "scan_any_break": scan.mean(),
               "full_sample_rejects": np.nanmean(full) if not np.isnan(full).all() else np.nan,
               "scan_only": (scan & (full == 0)).mean() if not np.isnan(full).all() else np.nan,
               "mean_breaks": np.mean([len(r[f"d{d}"]) for r in reps])}
        if setup.startswith("break"):
            lags = [min((b - bm for b in r[f"d{d}"] if b >= bm - 12), default=None) for r in reps]
            hit = [x for x in lags if x is not None and x <= 36]
            found = [x for x in lags if x is not None]
            # median_lag_all: no 36-month cap, the definition behind week 6's "33 months late"
            row.update(false_before=np.mean([any(b < bm - 12 for b in r[f"d{d}"]) for r in reps]),
                       found_within_36m=len(hit) / len(reps), median_lag_36m=float(np.median(hit)) if hit else np.nan,
                       found_after=len(found) / len(reps), median_lag_all=float(np.median(found)) if found else np.nan)
        out.append(row)
    return out


rows = []
for setup, key in (("null3", "null3_f0.5_mw60_restart60_quick"), ("null4", "null4_f0.5_mw60_restart60_quick"),
                   ("break", "break_f0.5_mw60_restart60_quick"), ("break_same4", "break_f0.5_mw60_restart60_same4_quick")):
    rows += summarize("wk6 PCA (Silverman)", setup, W6[key])
for tag, rule in RULES.items():
    for setup in ("null3", "null4", "break", "break_same4"):
        if setup == "break_same4" and tag not in ("", "_quick"):
            continue
        name = (f"break_f0.5_mw60_restart60_same4{tag}" if setup == "break_same4"
                else f"{setup}_f0.5_mw60_restart60{tag.replace('_quick', '')}{'_quick' if 'quick' in tag else ''}")
        rows += summarize(rule, setup, json.loads((R / f"simreg_jkv_{name}.json").read_text()))
df = pd.DataFrame(rows)
df.to_csv(R / "sim_summary.csv", index=False)
pd.set_option("display.width", 200)
print(df.round(2).to_string(index=False))
