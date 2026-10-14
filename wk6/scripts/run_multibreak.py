"""Multi-break sequential scan (advisor D3) on JKV 1970-2009 and Treasury 1990-2026."""
import argparse
import json
from concurrent.futures import ProcessPoolExecutor

import pandas as pd

from wk4_common import WK4, TREASURY_METHOD_CHANGE, load_jkv, load_treasury, load_treasury_cmt_long, run_test
from segmented_scan import segmented_scan


class WindowTester:
    """Picklable tester: 999-draw screen, then 9,999-draw confirm on screen rejections."""

    def __init__(self, y, rank, screen_reps=999, confirm_reps=9999, seed_base=40_000_000, alpha=0.01):
        self.y, self.rank, self.alpha = y, rank, alpha
        self.screen_reps, self.confirm_reps, self.seed_base = screen_reps, confirm_reps, seed_base

    def __call__(self, s, e):
        seed = self.seed_base + self.rank * 10**7 + s * 10**4 + e
        try:
            obs, _, _ = run_test(self.y[s:e], self.rank, self.screen_reps, seed)
        except ValueError:
            # Window too short for local PCA at this rank: no evidence, so no rejection.
            return {"J": float("nan"), "critical_99": float("nan"), "p": float("nan"), "reject": False,
                    "stage": "degenerate", "seed": seed, "Th_months": float("nan")}
        out = {"J": obs["J"], "critical_99": obs["critical_99"], "p": obs["bootstrap_p_add_one"],
               "reject": obs["bootstrap_p_add_one"] < self.alpha, "stage": "screen", "seed": seed, "Th_months": obs["Th_months"]}
        if out["reject"] and self.confirm_reps:
            cseed = seed + 5 * 10**6
            c, _, _ = run_test(self.y[s:e], self.rank, self.confirm_reps, cseed)
            out.update(J=c["J"], critical_99=c["critical_99"], p=c["bootstrap_p_add_one"],
                       reject=c["bootstrap_p_add_one"] < self.alpha, stage="confirm", seed=cseed)
        return out


def to_dates(segments, dates):
    iso = lambda i: str(dates.iloc[i].date())
    return [{"start_date": iso(g["start"]),
             "break_date": None if g["break_month"] is None else iso(g["break_month"]),
             "rejected_at_min_window": g["rejected_at_min_window"],
             "retreated": g.get("retreated", False), "break_p": g.get("break_p"),
             "trajectory": [{**r, "end_date": iso(r["end"] - 1)} for r in g["trajectory"]]}
            for g in segments]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dataset", choices=["jkv", "treasury", "treasury_cmt"], required=True)
    p.add_argument("--ranks", type=int, nargs="+", default=[3])
    p.add_argument("--min-window", type=int, default=60,
                    help="minimum window for the first segment (advisor, 2026-09-29: 60, was 100)")
    p.add_argument("--restart-min-window", type=int, default=None,
                    help="minimum window for segments after a break (advisor: can be much shorter, e.g. 12; "
                         "defaults to --min-window)")
    p.add_argument("--no-retreat", action="store_true",
                    help="disable the 2026-09-29 retreat fix and reproduce the old (buggy) EDGE behaviour")
    p.add_argument("--alpha", type=float, default=0.01,
                    help="significance level of each window test (add-one bootstrap p < alpha); default 1%%")
    p.add_argument("--run-k", type=int, default=1,
                    help="consecutive rejecting windows needed for a break (week 6); 1 = the original rule")
    p.add_argument("--jobs", type=int, default=8)
    p.add_argument("--quick", action="store_true", help="199 screen draws (min add-one p = 0.005), no confirm; smoke test only")
    a = p.parse_args()
    reps = {"screen_reps": 199, "confirm_reps": 0} if a.quick else {}
    reps["alpha"] = a.alpha
    dates, y = {"jkv": load_jkv, "treasury": load_treasury, "treasury_cmt": load_treasury_cmt_long}[a.dataset]()
    (WK4 / "results").mkdir(exist_ok=True)
    restart_mw = a.restart_min_window if a.restart_min_window is not None else a.min_window
    suffix = "" if a.min_window == 100 and restart_mw == 100 else f"_mw{a.min_window}"
    if a.restart_min_window is not None:
        suffix += f"_restart{restart_mw}"
    if a.alpha != 0.01:
        suffix += f"_a{a.alpha:g}"
    if a.run_k != 1:
        suffix += f"_k{a.run_k}"
    if a.quick:
        suffix += "_quick"
    by_rank = {}
    with ProcessPoolExecutor(a.jobs) as pool:
        for rank in a.ranks:
            segs = segmented_scan(len(y), WindowTester(y, rank, **reps), a.min_window,
                                   restart_min_window=restart_mw, retreat=not a.no_retreat, run_k=a.run_k,
                                   batch=a.jobs, mapper=pool.map)
            by_rank[rank] = to_dates(segs, dates)
            spec = {"dataset": a.dataset, "rank": rank, "T": len(y), "N": y.shape[1],
                    "sample": [str(dates.iloc[0].date()), str(dates.iloc[-1].date())],
                    "min_window": a.min_window, "restart_min_window": restart_mw, "retreat": not a.no_retreat,
                    "alpha": a.alpha, "run_k": a.run_k, "screen_reps": reps.get("screen_reps", 999),
                    "confirm_reps": reps.get("confirm_reps", 9999),
                    "standardization": "within each window", "bandwidth": "own h per window",
                    "break_rule": f"first month whose inclusion rejects at {a.alpha:.2%}; next segment starts at that month; "
                                  "if the very first test already rejects, retreat to the true non-rejecting "
                                  "boundary, record that boundary as the break and restart there (advisor, 2026-09-29)"}
            out = WK4 / f"results/multibreak_{a.dataset}_d{rank}{suffix}.json"
            out.write_text(json.dumps({"spec": spec, "segments": by_rank[rank]}, indent=2))
            print(rank, [g["break_date"] for g in by_rank[rank]],
                  ["EDGE" if g["rejected_at_min_window"] else "" for g in by_rank[rank]], flush=True)


if __name__ == "__main__":
    main()
