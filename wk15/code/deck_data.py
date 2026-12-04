"""Collect the numbers the wk15 slide deck needs into slides/deck_data.json (from results/summary15_*.csv)."""
import json
from pathlib import Path
import pandas as pd

W = Path(__file__).resolve().parents[1]
R = W / "results"
out = {}
s = pd.read_csv(R / "summary15_size.csv")
g = s[(s.N == 200) & (s["T"] == 200)].set_index("error")
order = ["iid", "ar03", "ar06", "ar09", "hetar", "ar06x", "ar2", "garch", "arma"]
labels = ["iid", "AR .3", "AR .6", "AR .9", "het. AR", "AR .6+cross", "AR(2)", "AR .6+GARCH", "ARMA"]
out["size200"] = {"labels": labels, "SW": [round(g.loc[e, "SW"], 1) for e in order],
                  "J0": [round(g.loc[e, "J0"], 1) for e in order], "Jc": [round(g.loc[e, "Jc"], 1) for e in order]}
g2 = s[(s.N == 200) & (s["T"] == 100)].set_index("error")
out["center"] = {"labels": labels, "J0_mean": [round(g2.loc[e, "J0_mean"], 2) for e in order],
                 "Jc_mean": [round(g2.loc[e, "Jc_mean"], 2) for e in order],
                 "J0": [round(g2.loc[e, "J0"], 1) for e in order], "Jc": [round(g2.loc[e, "Jc"], 1) for e in order]}
out["size_all"] = s[["N", "T", "error", "SW", "J0", "Jc", "SW_mean"]].round(2).to_dict("records")
for name in ("power", "yield", "boot"):
    p = R / f"summary15_{name}.csv"
    if p.exists() and p.stat().st_size > 5:
        out[name] = pd.read_csv(p).round(1).fillna(-1).to_dict("records")
e = pd.read_csv(R / "empirical15.csv")
out["emp"] = e.round(4).to_dict("records")
(W / "slides").mkdir(exist_ok=True)
(W / "slides" / "deck_data.json").write_text(json.dumps(out, indent=1))
print("wrote", list(out))
# Proposition 1 check: iid factors vs AR factors
fi = pd.read_json(R / "faciid_rows.jsonl", lines=True)
recs = []
for e, base in (("iid_fiid", "iid"), ("ar06_fiid", "ar06"), ("ar09_fiid", "ar09")):
    for n in (100, 200):
        g = fi[(fi.error == e) & (fi.N == n)]
        b = s[(s.error == base) & (s.N == n) & (s["T"] == n)].iloc[0]
        recs.append(dict(error=base, N=n, SW_mean_fiid=round(g.SW.mean(), 2), SW_rej_fiid=round(100 * (g.SW > 1.645).mean(), 1),
                         Jc_rej_fiid=round(100 * (g.Jc > 1.645).mean(), 1), SW_mean_far=round(b.SW_mean, 2), SW_rej_far=round(b.SW, 1)))
out["prop1"] = recs
(W / "slides" / "deck_data.json").write_text(json.dumps(out, indent=1))
print("prop1", recs)
