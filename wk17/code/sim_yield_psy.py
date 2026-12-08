"""PSY test on the wk14/wk16 yield-calibrated designs (same DGP and data seeds as wk15 sim_yield15.py).
Variants: 'raw' = yield levels as simulated (PSY: no demeaning), 'std' = demeaned+standardized (as in wk16).
Critical values: N(0,1) and simulated (PSY Sec. 3.5, B draws per (N, r, variant))."""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import argparse, json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import dgp, psy

T, R = 240, 3
MODELS = None
OUT = Path(__file__).resolve().parents[1] / "results"


def task(a):
    global MODELS
    ds, sc, rep = a
    if MODELS is None:
        MODELS = dgp.read_models()
    seed = 7_000_000 + 10_000 * list(dgp.SCENARIOS).index(sc) + rep
    y, _ = dgp.simulate(MODELS[ds], sc, T, seed)
    std = (y - y.mean(0)) / y.std(0, ddof=1)
    return dict(dataset=ds, scenario=sc, rep=rep, z_raw=float(psy.psy_stat(y, R)), z_std=float(psy.psy_stat(std, R)),
                ybar=float(y.mean()))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--reps", type=int, default=500); ap.add_argument("--B", type=int, default=999)
    ap.add_argument("--scenarios", default="null_iid,null_ar06,null_ar09,null_hetero,null_ar2,null_arma11,null_meas,"
                    "null_cross_ar06,null_volslope_ar06,alt_load_ar06_s025,alt_load_ar06,alt_load_ar06_s075,alt_load_ar06_s1,"
                    "alt_load_hetero_s075,alt_fac_ar06_s1")
    a = ap.parse_args(); OUT.mkdir(exist_ok=True)
    tasks = [(ds, sc, r) for r in range(a.reps) for sc in a.scenarios.split(",") for ds in ("JKV17", "Treasury8")]
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        rows = list(pool.map(task, tasks, chunksize=8))
    with (OUT / "yield_psy_rows.jsonl").open("w") as fh:
        for r in rows: fh.write(json.dumps(r) + "\n")
    # simulated critical values (pivotal: depend only on T, N, r)
    cvs = {N: psy.simulated_cv(T, N, R, a.B, seed=11) for N in (17, 8)}
    np.savez(OUT / "yield_psy_nulldraws.npz", N17=cvs[17], N8=cvs[8])
    import pandas as pd
    d = pd.DataFrame(rows); d["N"] = d.dataset.map({"JKV17": 17, "Treasury8": 8})
    for v in ("raw", "std"):
        d[f"rej_norm_{v}"] = d[f"z_{v}"] > 1.6449
        d[f"rej_sim_{v}"] = [z > np.quantile(cvs[n], .95) for z, n in zip(d[f"z_{v}"], d.N)]
    s = d.groupby(["scenario", "dataset"])[[c for c in d if c.startswith("rej")]].mean().mul(100).round(1).unstack()
    s = s.reindex(a.scenarios.split(","))
    s.to_csv(OUT / "summary_yield_psy.csv"); print(s.to_string())
    print({n: np.quantile(c, [.9, .95, .99]).round(2) for n, c in cvs.items()})
