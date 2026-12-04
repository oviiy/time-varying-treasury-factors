"""wk15 re-run of the yield-curve-calibrated designs (wk14 DGP, same data seeds and bootstrap seeds)
with the wk15 statistic: reports wk14 J (should reproduce wk14 stat exactly) and J_c, each with
N(0,1) and wild-sieve-bootstrap p-values (B=199)."""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import argparse, json, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import dgp, bt15

OUT = Path(__file__).resolve().parents[1] / "results"
T = 240
MODELS = None


def task(a):
    global MODELS
    ds, sc, rep = a
    if MODELS is None:
        MODELS = dgp.read_models()
    seed = 7_000_000 + 10_000 * list(dgp.SCENARIOS).index(sc) + rep
    y, _ = dgp.simulate(MODELS[ds], sc, T, seed)
    x = (y - y.mean(0)) / y.std(0, ddof=1)
    t0 = time.time()
    o = bt15.test(x, dgp.SCENARIOS[sc][5], 199, seed + 13)
    return dict(dataset=ds, scenario=sc, rep=rep, J=o["J"], Jc=o["Jc"], p_ar=o["p_ar"],
                pasy_J=o["pasy_J"], pasy_Jc=o["pasy_Jc"], pboot_J=o["pboot_J"], pboot_Jc=o["pboot_Jc"],
                draws=o["draws"], sec=round(time.time() - t0, 2))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--scenarios", default="null_iid,null_ar06,null_ar09,null_hetero,null_arma11,null_meas,"
                    "null_volslope_ar06,alt_load_ar06,alt_load_ar06_s075")
    a = ap.parse_args()
    path = OUT / "yield_rows.jsonl"
    done = set()
    if path.exists():
        for line in path.read_text().splitlines():
            d = json.loads(line); done.add((d["dataset"], d["scenario"], d["rep"]))
    tasks = [(ds, sc, r) for r in range(a.reps) for sc in a.scenarios.split(",") for ds in ("JKV17", "Treasury8")
             if (ds, sc, r) not in done]
    print(len(tasks), "tasks", flush=True)
    with ProcessPoolExecutor(4) as pool, path.open("a") as fh:
        for i, row in enumerate(pool.map(task, tasks, chunksize=2), 1):
            fh.write(json.dumps(row) + "\n"); fh.flush()
            if i % 200 == 0:
                print(i, time.strftime("%H:%M:%S"), flush=True)
    print("DONE", flush=True)
