"""Week 7: check that the early-stopped bootstrap gives exactly the same simulation results as the full one.
Reruns stored replications (same seeds) with early stopping and compares break months and full-sample decisions."""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor

from wk4_common import WK4, load_jkv
import numpy as np
import sim_regime_break as m


def main():
    _, y = load_jkv()
    model = m.make_model(y, "nss", m.maturities("jkv"), True)
    bad, n = 0, 0
    t0 = time.time()
    for setup, k in (("break", 10), ("null3", 5)):
        stored = [json.loads(l) for l in open(WK4 / f"results/simreg_jkv_{setup}_f0.5_mw60_restart60_quick.partial.jsonl")]
        stored = sorted(stored, key=lambda r: r["seed"])[:k]
        jobs = [(model, 480, setup, 240, [3, 4], 60, 60, 0.01, True, "real", 1, ("silverman", None), r["seed"]) for r in stored]
        with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 5) as pool:
            for old, new in zip(stored, pool.map(m.one_rep, jobs)):
                n += 1
                same = all(old[f"d{d}"] == new[f"d{d}"] and (old[f"full_p{d}"] < 0.01) == (new[f"full_p{d}"] < 0.01) for d in (3, 4))
                bad += not same
                print(setup, old["seed"], "same" if same else f"DIFFERENT old {old} new {new}", flush=True)
    print(f"{n - bad}/{n} identical; {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
