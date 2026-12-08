"""Su-Wang (2017) J-hat (N(0,1)) on the yield-calibrated designs, same seeds as mc17_yield / wk16 mc_yield."""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, os.environ.get("WK15_CODE", "/mnt/project-files/wk15/code"))
import numpy as np
import dgp, su_wang_monthly as sw
M = None
SC = ("null_iid,null_ar06,null_ar09,null_hetero,null_ar2,null_arma11,null_meas,null_cross_ar06,null_volslope_ar06,"
      "alt_load_ar06,alt_load_ar06_s1").split(",")


def task(a):
    global M
    ds, sc, rep = a
    if M is None: M = dgp.read_models()
    y, rank = dgp.simulate(M[ds], sc, 240, 7_000_000 + 10_000 * list(dgp.SCENARIOS).index(sc) + rep)
    x = (y - y.mean(0)) / y.std(0, ddof=1)
    t, n = x.shape
    h, k, c = sw.kernel_matrices(t, n)
    return dict(panel=ds, scenario=sc, rep=rep, SW=float(sw.statistic(x, sw.fit(x, 3, k), h, k, c)["J"]))


if __name__ == "__main__":
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    tasks = [(ds, sc, r) for r in range(reps) for sc in SC for ds in ("JKV17", "Treasury8")]
    with ProcessPoolExecutor(os.cpu_count()) as p, (HERE.parent / "results" / "mc17_yield_sw.jsonl").open("w") as fh:
        for row in p.map(task, tasks, chunksize=4): fh.write(json.dumps(row) + "\n")
    print("DONE")
