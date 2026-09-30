"""Multi-break sequential scan (advisor D3) on JKV 1970-2009 and Treasury 1990-2026."""
import argparse
import json
from concurrent.futures import ProcessPoolExecutor

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from wk4_common import WK4, TREASURY_METHOD_CHANGE, load_jkv, load_treasury, load_treasury_cmt_long, run_test
from segmented_scan import segmented_scan


class WindowTester:
    """Picklable tester: 999-draw screen, then 9,999-draw confirm on screen rejections."""

    def __init__(self, y, rank, screen_reps=999, confirm_reps=9999, seed_base=40_000_000):
        self.y, self.rank = y, rank
        self.screen_reps, self.confirm_reps, self.seed_base = screen_reps, confirm_reps, seed_base

    def __call__(self, s, e):
        seed = self.seed_base + self.rank * 10**7 + s * 10**4 + e
        obs, _, _ = run_test(self.y[s:e], self.rank, self.screen_reps, seed)
        out = {"J": obs["J"], "critical_99": obs["critical_99"], "p": obs["bootstrap_p_add_one"],
               "reject": obs["reject_1pct"], "stage": "screen", "seed": seed, "Th_months": obs["Th_months"]}
        if obs["reject_1pct"] and self.confirm_reps:
            cseed = seed + 5 * 10**6
            c, _, _ = run_test(self.y[s:e], self.rank, self.confirm_reps, cseed)
            out.update(J=c["J"], critical_99=c["critical_99"], p=c["bootstrap_p_add_one"],
                       reject=c["reject_1pct"], stage="confirm", seed=cseed)
        return out


def to_dates(segments, dates):
    iso = lambda i: str(dates.iloc[i].date())
    return [{"start_date": iso(g["start"]),
             "break_date": None if g["break_month"] is None else iso(g["break_month"]),
             "rejected_at_min_window": g["rejected_at_min_window"],
             "trajectory": [{**r, "end_date": iso(r["end"] - 1)} for r in g["trajectory"]]}
            for g in segments]


def plot(dataset, by_rank, path, mark_treasury_change):
    fig, axes = plt.subplots(len(by_rank), 1, figsize=(11, 3.2 * len(by_rank)), squeeze=False)
    colors = ["#eb6834", "#2a6f97", "#6a994e", "#9d4edd", "#bc4749", "#577590"]
    for ax, (rank, segs) in zip(axes[:, 0], by_rank.items()):
        for i, g in enumerate(segs):
            tr = pd.DataFrame(g["trajectory"])
            if tr.empty:
                continue
            x = pd.to_datetime(tr["end_date"])
            c = colors[i % len(colors)]
            ax.plot(x, tr["J"], color=c, lw=1.3, marker="o" if len(tr) < 5 else None,
                    label=f"seg {i+1} J (from {g['start_date'][:7]})")
            ax.plot(x, tr["critical_99"], color=c, lw=1.0, ls="--")
            if g["break_date"]:
                ax.axvline(pd.Timestamp(g["break_date"]), color=c, lw=1.2, ls="-.")
        if mark_treasury_change:
            ax.axvline(pd.Timestamp(TREASURY_METHOD_CHANGE), color="grey", ls=":", lw=1)
        ax.set_title(f"{dataset}, d={rank}: solid = J, dashed = own 99% critical, dash-dot = break", fontsize=10)
        ax.legend(fontsize=7, frameon=False, ncol=3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dataset", choices=["jkv", "treasury", "treasury_cmt"], required=True)
    p.add_argument("--ranks", type=int, nargs="+", default=[3])
    p.add_argument("--min-window", type=int, default=100)
    p.add_argument("--jobs", type=int, default=8)
    p.add_argument("--quick", action="store_true", help="199 screen draws (min add-one p = 0.005), no confirm; smoke test only")
    a = p.parse_args()
    reps = {"screen_reps": 199, "confirm_reps": 0} if a.quick else {}
    dates, y = {"jkv": load_jkv, "treasury": load_treasury, "treasury_cmt": load_treasury_cmt_long}[a.dataset]()
    (WK4 / "results").mkdir(exist_ok=True)
    (WK4 / "figures").mkdir(exist_ok=True)
    suffix = "" if a.min_window == 100 else f"_mw{a.min_window}"
    by_rank = {}
    with ProcessPoolExecutor(a.jobs) as pool:
        for rank in a.ranks:
            segs = segmented_scan(len(y), WindowTester(y, rank, **reps), a.min_window, batch=a.jobs, mapper=pool.map)
            by_rank[rank] = to_dates(segs, dates)
            spec = {"dataset": a.dataset, "rank": rank, "T": len(y), "N": y.shape[1],
                    "sample": [str(dates.iloc[0].date()), str(dates.iloc[-1].date())],
                    "min_window": a.min_window, "screen_reps": reps.get("screen_reps", 999),
                    "confirm_reps": reps.get("confirm_reps", 9999),
                    "standardization": "within each window", "bandwidth": "own h per window",
                    "break_rule": "first month whose inclusion rejects at 1%; next segment starts at that month"}
            out = WK4 / f"results/multibreak_{a.dataset}_d{rank}{suffix}.json"
            out.write_text(json.dumps({"spec": spec, "segments": by_rank[rank]}, indent=2))
            print(rank, [g["break_date"] for g in by_rank[rank]],
                  ["EDGE" if g["rejected_at_min_window"] else "" for g in by_rank[rank]], flush=True)
    plot(a.dataset, by_rank, WK4 / f"figures/multibreak_{a.dataset}{suffix}.png", a.dataset.startswith("treasury"))


if __name__ == "__main__":
    main()
