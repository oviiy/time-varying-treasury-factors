"""Audit (week 7): is the scan's bandwidth recomputed per window, or fixed at the full sample's 71 months?
Reads every tested window in wk6/results/grid_scans.json and tabulates window length -> effective bandwidth T*h."""
import json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
d = json.load(open(ROOT / "wk6/results/grid_scans.json"))
rows = []
for key, v in d.items():
    for seg in v["segments"]:
        for t in seg["trajectory"]:
            if t.get("Th_months") is not None and t["Th_months"] == t["Th_months"]:
                rows.append({"setting": key, "length": (pd.Timestamp(t["end_date"]).year - pd.Timestamp(seg["start_date"]).year) * 12 + pd.Timestamp(t["end_date"]).month - pd.Timestamp(seg["start_date"]).month + 1, "Th": t["Th_months"]})
df = pd.DataFrame(rows)
df["data"] = df.setting.str.split("_").str[0]
tab = df.groupby(["data", pd.cut(df.length, [0, 12, 24, 36, 60, 120, 240, 480, 600])], observed=True).Th.agg(["count", "min", "mean", "max"]).round(1)
print(f"windows tested: {len(df)}; distinct Th values: {df.Th.round(3).nunique()}; Th range {df.Th.min():.1f}-{df.Th.max():.1f}")
print(tab)
tab.to_csv(ROOT / "wk7/results/bandwidth_audit.csv")
# Silverman's rule check: h = 2.35/sqrt(12) * T^-.2 * N^-.1, N = 17 (JKV) / 8 (Treasury)
for n in (17, 8):
    print(f"N={n}: full-sample T=480 -> Th = {480 * (2.35/np.sqrt(12)) * 480**-.2 * n**-.1:.1f}; T=60 -> {60 * (2.35/np.sqrt(12)) * 60**-.2 * n**-.1:.1f}")
