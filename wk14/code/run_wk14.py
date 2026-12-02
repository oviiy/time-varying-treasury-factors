"""wk14 Monte Carlo runner. Same DGP / seeds / standardisation as wk13/code/run_wk13.py.

Method spec "factors[+loo][+local][+itN][+asy]", e.g. bt_wp, bt_wp+loo, bt_ar+local, pca+loo+asy.
Special: "wk12gls" = original sieve-AR GLS-J (Claude/code/serial_suwang.py::test_gls2).
--rank-shift d fits rank (true rank + d) to study r misspecification.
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
sys.path.insert(0, str(HERE / "claude_lib"))
import dgp                      # noqa: E402
import serial_suwang as ss      # noqa: E402
import bt14                     # noqa: E402

OUT = HERE.parent / "results"
T = 240


def run_method(spec, x, r, b, s, pmax):
    if spec == "wk12gls":
        return ss.test_gls2(x, r, b, s, p="aic", hmult=2., pmax=pmax)
    parts = spec.split("+")
    kw = dict(factors=parts[0], loo="loo" in parts, resid="local" if "local" in parts else "null",
              asymptotic="asy" in parts, pmax=pmax, prep="std" if "std" in parts else "none")
    for q in parts:
        if q.startswith("it"):
            kw["iters"] = int(q[2:])
    return bt14.test(x, r, b, s, **kw)


def task(args):
    dataset, model, scenario, rep, boot, methods, fit_rank, pmax = args
    seed = 7_000_000 + 10_000 * list(dgp.SCENARIOS).index(scenario) + rep
    y, _ = dgp.simulate(model, scenario, T, seed)
    x = (y - y.mean(0)) / y.std(0, ddof=1)
    rows = []
    for m in methods:
        t0 = time.time()
        r = run_method(m, x, fit_rank, boot, seed + 13, pmax)
        rows.append({"dataset": dataset, "scenario": scenario, "rep": rep, "method": m,
                     "fit_rank": fit_rank, "pmax": pmax, "B": boot, "reject": bool(r["reject"]),
                     "draws": r["draws"], "stat": float(r["stat"]), "p_lb": r["p_lb"],
                     "p_asy": r.get("p_asy"), "p_ar": r.get("p_ar"), "sec": round(time.time() - t0, 2)})
    return rows


def summarize(path, tag):
    df = pd.read_json(path, lines=True)
    s = (df.groupby(["dataset", "scenario", "fit_rank", "pmax", "method"]).agg(
        reps=("reject", "size"), reject_pct=("reject", "mean"), sec=("sec", "mean")).reset_index())
    s["reject_pct"] *= 100
    s["mc_se_pts"] = np.sqrt(s.reject_pct * (100 - s.reject_pct) / s.reps)
    s.to_csv(OUT / f"{tag}_summary.csv", index=False, float_format="%.2f")
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=100)
    ap.add_argument("--rep0", type=int, default=0)
    ap.add_argument("--boot", type=int, default=199)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--scenarios", required=False, default="")
    ap.add_argument("--datasets", default="JKV17,Treasury8")
    ap.add_argument("--methods", default="bt_wp")
    ap.add_argument("--rank-shift", type=int, default=0)
    ap.add_argument("--pmax", type=int, default=6)
    ap.add_argument("--summary-only", action="store_true")
    ap.add_argument("--tag", required=True)
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    path = OUT / f"{a.tag}_panels.jsonl"
    if a.summary_only:
        s = summarize(path, a.tag)
        pd.set_option("display.width", 250)
        print(s.pivot_table(index=["scenario", "dataset", "fit_rank"], columns="method",
                            values="reject_pct").round(1).to_string())
        print(s.groupby("method").reps.min())
        return
    done = set()
    if path.exists():
        for line in path.read_text().splitlines():
            d = json.loads(line); done.add((d["dataset"], d["scenario"], d["rep"], d["method"], d["fit_rank"]))
    models = {k: v for k, v in dgp.read_models().items() if k in a.datasets.split(",")}
    methods = a.methods.split(",")
    tasks = []
    for rep in range(a.rep0, a.rep0 + a.reps):
        for sc in a.scenarios.split(","):
            fit_rank = dgp.SCENARIOS[sc][5] + a.rank_shift
            for ds, model in models.items():
                need = tuple(m for m in methods if (ds, sc, rep, m, fit_rank) not in done)
                if need:
                    tasks.append((ds, model, sc, rep, a.boot, need, fit_rank, a.pmax))
    print(f"{len(tasks)} tasks", flush=True)
    with ProcessPoolExecutor(a.jobs) as pool, path.open("a") as fh:
        for i, rows in enumerate(pool.map(task, tasks, chunksize=1), 1):
            for row in rows:
                fh.write(json.dumps(row) + "\n")
            fh.flush()
            if i % 50 == 0:
                print(f"{i}/{len(tasks)} {time.strftime('%H:%M:%S')}", flush=True)
    summarize(path, a.tag)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
