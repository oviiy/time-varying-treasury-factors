"""Break-consistency table over the week-6 grid (plan Section 3.3).

For each dataset and rank, pool the break dates of every (first window, restart window) configuration, cluster dates
within --tol months of the cluster's earliest date, and report in how many configurations each cluster appears.
Output: results/grid_configs.csv (breaks per configuration); the cluster table is printed.
"""
import argparse
import json
import re

import pandas as pd

import packed
from wk4_common import WK4

PAT = re.compile(r"(?P<ds>.+)_d(?P<d>\d)_mw(?P<mw>\d+)_restart(?P<rs>\d+)$")


def load_grid():
    rows = []
    for key in packed.scan_keys():
        m = PAT.match(key)
        if not m:  # skips any non-grid run
            continue
        segs = packed._load(packed.GRID)[key]["segments"]
        breaks = [pd.Timestamp(g["break_date"]) for g in segs if g["break_date"]]
        rows.append({"dataset": m["ds"], "d": int(m["d"]), "mw": int(m["mw"]), "restart": int(m["rs"]),
                     "breaks": breaks})
    return pd.DataFrame(rows)


def months(a, b):
    return (b.year - a.year) * 12 + b.month - a.month


def cluster(dates, tol):
    out = []
    for dt in sorted(dates):
        if out and months(out[-1][0], dt) <= tol:
            out[-1].append(dt)
        else:
            out.append([dt])
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--tol", type=int, default=3, help="months; dates within tol of a cluster's first date merge")
    a = p.parse_args()
    grid = load_grid()
    cfg = grid.assign(n_breaks=grid.breaks.str.len(),
                      breaks=grid.breaks.apply(lambda b: " ".join(x.strftime("%Y-%m") for x in b)))
    cfg.sort_values(["dataset", "d", "mw", "restart"]).to_csv(WK4 / "results/grid_configs.csv", index=False)
    rows = []
    for (ds, d), g in grid.groupby(["dataset", "d"]):
        n_cfg = len(g)
        tagged = [(dt, f"{r.mw}/{r.restart}") for r in g.itertuples() for dt in r.breaks]
        for c in cluster([t[0] for t in tagged], a.tol):
            cfgs = sorted({lab for dt, lab in tagged if c[0] <= dt <= c[-1]})
            rows.append({"dataset": ds, "d": d, "first": c[0].strftime("%Y-%m"), "last": c[-1].strftime("%Y-%m"),
                         "n_configs": len(cfgs), "of": n_cfg, "share": round(len(cfgs) / n_cfg, 2),
                         "robust": len(cfgs) / n_cfg >= 0.5, "configs_mw/restart": " ".join(cfgs)})
    out = pd.DataFrame(rows)
    with pd.option_context("display.width", 200, "display.max_rows", 500, "display.max_colwidth", 60):
        print(out.drop(columns="configs_mw/restart").to_string(index=False))


if __name__ == "__main__":
    main()
