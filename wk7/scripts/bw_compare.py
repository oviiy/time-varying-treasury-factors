"""Week 7: break dates at 60/60 under three bandwidth rules (Silverman per window = wk6; 0.5x and 1.5x Silverman),
and which breaks appear under all three (+-3 months). Writes results/bw_compare.csv."""
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
W6 = json.load(open(ROOT / "wk6/results/grid_scans.json"))
R = ROOT / "wk7/results"
TOL = 3
rows = []
for ds, name in (("jkv", "JKV"), ("treasury_cmt", "Treasury")):
    for d in (3, 4, 5):
        b = {"silverman": [g["break_date"] for g in W6[f"{ds}_d{d}_mw60_restart60"]["segments"] if g["break_date"]]}
        for tag, rule in (("scale0.5", "scale0.5"), ("scale1.5", "scale1.5")):
            j = json.load(open(R / f"multibreak_{ds}_d{d}_mw60_restart60_{tag}.json"))
            b[rule] = [g["break_date"] for g in j["segments"] if g["break_date"]]
        P = {k: [pd.Period(x[:7], "M") for x in v] for k, v in b.items()}
        near = lambda a, bs: any(abs((a - c).n) <= TOL for c in bs)
        for k in P:
            others = [o for o in P if o != k]
            for x in P[k]:
                rows.append({"data": name, "d": d, "rule": k, "break": str(x), "in_all_three": all(near(x, P[o]) for o in others)})
        surv = [str(x) for x in P["silverman"] if all(near(x, P[o]) for o in P if o != "silverman")]
        print(f"{name} d={d}: counts " + ", ".join(f"{k} {len(v)}" for k, v in P.items()) + f" | in all three: {surv}")
        for k, v in P.items():
            print(f"      {k:13s}", [str(x) for x in v])
pd.DataFrame(rows).to_csv(R / "bw_compare.csv", index=False)
