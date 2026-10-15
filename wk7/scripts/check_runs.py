"""Week 7 acceptance check: every run finished, is complete and sane. Exit 1 on any failure.
1. all 12 bandwidth scans exist (2 data sets x d 3,4,5 x 0.5x / 1.5x Silverman) and every segment ends properly;
2. the 10 NSS simulations (3 Silverman, 1 equal-noise, 6 at 0.5x / 1.5x Silverman) have 100 reps each, with full_p{d} for every rep and no missing seeds;
3. full_sample_bw.csv has 2 x 3 x 4 rows, no NaN;
4. regression: wk7 code with the default (Silverman) bandwidth reproduces wk6's JKV d=4 60/60 break dates exactly."""
import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd

R = Path(__file__).resolve().parents[1] / "results"
W6 = Path(__file__).resolve().parents[2] / "wk6/results"
bad = []


def check(ok, msg):
    print(("ok   " if ok else "FAIL ") + msg)
    if not ok:
        bad.append(msg)


for ds in ("jkv", "treasury_cmt"):
    for d in (3, 4, 5):
        for rule in ("scale0.5", "scale1.5"):
            f = R / f"multibreak_{ds}_d{d}_mw60_restart60_{rule}.json"
            if not f.exists():
                check(False, f"missing {f.name}")
                continue
            j = json.loads(f.read_text())
            segs = j["segments"]
            th = [t["Th_months"] for g in segs for t in g["trajectory"] if t.get("Th_months") == t.get("Th_months")]
            last = segs[-1]
            end_date = pd.Timestamp(last["trajectory"][-1]["end_date"])
            # the scan stops either on an open last segment or on a last break with fewer than 60 months of data left
            left = None if last["break_date"] is None else (end_date.year - pd.Timestamp(last["break_date"]).year) * 12 + end_date.month - pd.Timestamp(last["break_date"]).month
            check(len(segs) > 0 and len(th) > 100 and (left is None or left < 60),
                  f"{f.name}: {len(segs)} segments, {len(th)} window tests, "
                  f"{'last segment open' if left is None else f'last break {left} months before the end'}, bandwidth = {j['spec']['bandwidth']}")
SIMS = [f"{s}_f0.5_mw60_restart60{b}_quick" for b in ("", "_scale0.5", "_scale1.5") for s in ("break", "null3", "null4")]
SIMS.insert(1, "break_f0.5_mw60_restart60_same4_quick")
# the main simulations: the real-data test (999 + 9,999 draws), as the advisor asked
SIMS += [f"{s}_f0.5_mw60_restart60" for s in ("null3", "null4", "break")] + ["break_f0.5_mw60_restart60_same4"]
for name in SIMS:
    f = R / f"simreg_jkv_{name}.json"
    if not f.exists():
        check(False, f"missing {f.name}")
        continue
    j = json.loads(f.read_text())
    reps = j["reps"]
    check(len(reps) == 100 and len({r["seed"] for r in reps}) == 100 and all("full_p3" in r and "full_p4" in r for r in reps)
          and j["spec"]["factor_model"] == "nss"
          # the Silverman null3 run predates --nss-lambda; null3 uses only the 3-factor model, which sharing lambda1 does not
          # change (and verify_early_stop.py reran 5 of its replications with the new code: identical)
          and (j["spec"].get("nss_lambda") == "shared" or (name.startswith("null3") and "nss_lambda" not in j["spec"])),
          f"{f.name}: {len(reps)} reps, NSS (shared lambda1, nested), full-sample p present")
f = R / "full_sample_bw.csv"
if f.exists():
    df = pd.read_csv(f)
    check(len(df) == 24 and not df.isna().any().any(), f"full_sample_bw.csv: {len(df)} rows, no NaN")
else:
    check(False, "missing full_sample_bw.csv")
f = R / "regress_jkv_d4_silverman.json"
if f.exists():
    new = [g["break_date"] for g in json.loads(f.read_text())["segments"]]
    old = [g["break_date"] for g in json.load(open(W6 / "grid_scans.json"))["jkv_d4_mw60_restart60"]["segments"]]
    check(new == old, f"regression vs wk6 (JKV d=4 60/60 Silverman): {new} == {old}")
else:
    check(False, "missing regression run")
print("ALL PASSED" if not bad else f"{len(bad)} FAILED")
sys.exit(1 if bad else 0)
