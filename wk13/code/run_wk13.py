"""wk13 Monte Carlo runner (same seeds / DGP / standardisation as Claude/code/run_pilot.py).

python wk13/code/run_wk13.py --tag bt1 --reps 100 --boot 199 --jobs 14 --scenarios ... --methods ...
python wk13/code/run_wk13.py --tag bt1 --summary-only
"""
from __future__ import annotations
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import argparse, json, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "Claude" / "code"))
import dgp                      # noqa: E402
import serial_suwang as ss      # noqa: E402
import bt_gls_suwang as bt      # noqa: E402

OUT = HERE.parent / "results"
T = 240
METHODS = {
    # current main method (Claude/WORK_PLAN §6): sieve-AR GLS-J, AIC pmax 6, h x2, wild bootstrap
    "gls_aic_h2": lambda x, r, b, s: ss.test_gls2(x, r, b, s, p="aic", hmult=2.),
    # BT loading step only (PC factors), centred + standardised J
    "btJ_pca_asy": lambda x, r, b, s: bt.test_bt(x, r, b, s, factors="pca", asymptotic=True),
    "btJ_pca_boot": lambda x, r, b, s: bt.test_bt(x, r, b, s, factors="pca"),
    # full BT two-step (GLS loadings and GLS factors)
    "btJ_bt_asy": lambda x, r, b, s: bt.test_bt(x, r, b, s, factors="bt", asymptotic=True),
    "btJ_bt_boot": lambda x, r, b, s: bt.test_bt(x, r, b, s, factors="bt"),
    "btJ_bt2_boot": lambda x, r, b, s: bt.test_bt(x, r, b, s, factors="bt", iters=2),
}


def task(args):
    dataset, model, scenario, rep, boot, methods, fit_rank = args
    seed = 7_000_000 + 10_000 * list(dgp.SCENARIOS).index(scenario) + rep
    y, _ = dgp.simulate(model, scenario, T, seed)
    x = (y - y.mean(0)) / y.std(0, ddof=1)
    rows = []
    for m in methods:
        t0 = time.time()
        r = METHODS[m](x, fit_rank, boot, seed + 13)
        rows.append({"dataset": dataset, "scenario": scenario, "rep": rep, "method": m,
                     "fit_rank": fit_rank, "B": boot, "reject": bool(r["reject"]),
                     "draws": r["draws"], "stat": float(r["stat"]), "p_lb": r["p_lb"],
                     "p_ar": r.get("p_ar"), "sec": round(time.time() - t0, 2)})
    return rows


def summarize(path, tag):
    df = pd.read_json(path, lines=True)
    s = (df.groupby(["dataset", "scenario", "fit_rank", "method"]).agg(
        reps=("reject", "size"), reject_pct=("reject", "mean"), sec=("sec", "mean")).reset_index())
    s["reject_pct"] *= 100
    s["mc_se_pts"] = np.sqrt(s.reject_pct * (100 - s.reject_pct) / s.reps)
    s.to_csv(OUT / f"{tag}_summary.csv", index=False, float_format="%.2f")
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=100)
    ap.add_argument("--boot", type=int, default=199)
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--scenarios", default=",".join(dgp.SCENARIOS))
    ap.add_argument("--methods", default=",".join(METHODS))
    ap.add_argument("--summary-only", action="store_true")
    ap.add_argument("--tag", default="bt")
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    path = OUT / f"{a.tag}_panels.jsonl"
    if a.summary_only:
        s = summarize(path, a.tag)
        pd.set_option("display.width", 250)
        print(s.pivot_table(index=["scenario", "dataset"], columns="method", values="reject_pct").round(1).to_string())
        return
    done = set()
    if path.exists():
        for line in path.read_text().splitlines():
            d = json.loads(line); done.add((d["dataset"], d["scenario"], d["rep"], d["method"]))
    models = dgp.read_models()
    methods = a.methods.split(",")
    tasks = []
    for rep in range(a.reps):
        for sc in a.scenarios.split(","):
            fit_rank = dgp.SCENARIOS[sc][5]
            for ds, model in models.items():
                need = tuple(m for m in methods if (ds, sc, rep, m) not in done)
                if need:
                    tasks.append((ds, model, sc, rep, a.boot, need, fit_rank))
    print(f"{len(tasks)} tasks", flush=True)
    with ProcessPoolExecutor(a.jobs) as pool, path.open("a") as fh:
        for i, rows in enumerate(pool.map(task, tasks, chunksize=1), 1):
            for row in rows:
                fh.write(json.dumps(row) + "\n")
            fh.flush()
            if i % 100 == 0:
                print(f"{i}/{len(tasks)} {time.strftime('%H:%M:%S')}", flush=True)
    summarize(path, a.tag)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
