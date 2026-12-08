"""wk17 Monte Carlo: PSY and its layered extensions on the same data as wk16.
  sw    : Su-Wang DGPs (wk15 swdgp + wk15 data_seed => identical datasets to wk16 SW / J-hat rows)
  yield : wk14 yield-calibrated DGP (wk15 seeds 7e6 + 1e4*scenario + rep)
Writes one JSON row per dataset with PSY0, PSYl, PSYG, PSYGT."""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, zlib, argparse, time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, os.environ.get("WK15_CODE", "/mnt/project-files/wk15/code"))
import numpy as np
import psyx
OUT = HERE.parent / "results"


def data_seed(n, t, error, alt, b, rep):
    return (zlib.crc32(f"{n}|{t}|{error}|{alt}|{b}".encode()) % 10_000_000) * 1000 + rep


MODELS = None


def task(a):
    global MODELS
    if a[0] == "sw":
        import swdgp
        _, n, t, e, alt, b, rep = a
        x = swdgp.simulate(n, t, e, alt=alt, b=b, seed=data_seed(n, t, e, alt, b, rep))
        d = psyx.all_stats(x, 2)
        return dict(exp="sw", N=n, T=t, error=e, alt=alt, b=b, rep=rep, **d)
    import dgp
    _, ds, sc, rep = a
    if MODELS is None:
        MODELS = dgp.read_models()
    y, rank = dgp.simulate(MODELS[ds], sc, 240, 7_000_000 + 10_000 * list(dgp.SCENARIOS).index(sc) + rep)
    d = psyx.all_stats(y, 3 if not sc.startswith("null_r4") else 4)
    return dict(exp="yield", panel=ds, scenario=sc, rep=rep, **d)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("exp"); ap.add_argument("--reps", type=int, default=500)
    a = ap.parse_args(); OUT.mkdir(exist_ok=True)
    import swdgp, dgp
    if a.exp == "swsize":
        tasks = [("sw", n, t, e, None, 0., r) for r in range(a.reps) for (n, t) in [(100, 100), (200, 200)] for e in swdgp.ERRORS]
    elif a.exp == "swpower":
        tasks = [("sw", n, t, e, al, b, r) for r in range(a.reps) for (n, t) in [(100, 100), (200, 200)]
                 for e in ("iid", "ar06", "hetar") for al, bs in (("break", (0., .1, .2)), ("multi", (0., .4, .8)), ("smooth", (.5, 1.)))
                 for b in bs]
    else:
        tasks = [("yield", ds, sc, r) for r in range(a.reps) for sc in dgp.SCENARIOS if sc in (
            "null_iid,null_ar06,null_ar09,null_hetero,null_ar2,null_arma11,null_meas,null_cross_ar06,null_crosschg_ar06,"
            "null_vol15_ar03,null_volslope_ar03,null_volslope_ar06,null_r4_iid,null_r4_ar06,alt_load_ar06_s025,alt_load_ar06,"
            "alt_load_ar06_s075,alt_load_ar06_s1,alt_load_hetero_s075,alt_load_vol_s1,alt_fac_ar03,alt_fac_ar06_s1").split(",")
            for ds in ("JKV17", "Treasury8")]
    path = OUT / f"mc17_{a.exp}.jsonl"
    done = set()
    if path.exists():
        for line in path.read_text().splitlines():
            d = json.loads(line); done.add(tuple(d.get(k) for k in ("N", "T", "error", "alt", "b", "panel", "scenario", "rep")))
    def key(t):
        if t[0] == "sw": return (t[1], t[2], t[3], t[4], t[5], None, None, t[6])
        return (None, None, None, None, None, t[1], t[2], t[3])
    tasks = [t for t in tasks if key(t) not in done]
    print(len(tasks), "tasks", flush=True)
    with ProcessPoolExecutor(os.cpu_count()) as pool, path.open("a") as fh:
        for i, row in enumerate(pool.map(task, tasks, chunksize=4), 1):
            fh.write(json.dumps({k: (float(v) if isinstance(v, np.floating) else v) for k, v in row.items()}) + "\n"); fh.flush()
            if i % 1000 == 0: print(i, time.strftime("%H:%M:%S"), flush=True)
    print("DONE", flush=True)
