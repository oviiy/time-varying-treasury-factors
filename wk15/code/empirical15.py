"""wk15 empirical application: final statistic J_c (and wk14 J) on the yield panels of wk14,
B = 999 wild sieve bootstrap, fixed seeds (crc32 of sample name), plus the original Su-Wang J-hat
and residual persistence diagnostics."""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import json, sys, time, zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import empirical_data as ed, bt15, su_wang_monthly as sw, serial_suwang as ss

OUT = Path(__file__).resolve().parents[1] / "results"


def one(a):
    name, r, lag, hm, B = a
    x = ed.get(name)
    t, n = x.shape
    t0 = time.time()
    crit, pmax = {"aic6": ("aic", 6), "aic12": ("aic", 12), "bic12": ("bic", 12)}[lag]
    o = bt15.test(x, r, B, seed=zlib.crc32(name.encode()) % 100000 + r, p=crit, pmax=pmax, hmult=hm, early=False)
    h, k, c = sw.kernel_matrices(t, n)
    fit = sw.fit(x, r, k)
    jsw = sw.statistic(x, fit, h, k, c)["J"]
    e = x - fit["fixed_common"]
    rho1 = float(np.median([np.corrcoef(e[:-1, i], e[1:, i])[0, 1] for i in range(n)]))
    return dict(sample=name, T=t, N=n, r=r, lag=lag, hmult=hm, B=B, p_ar=o["p_ar"], J=o["J"], Jc=o["Jc"],
                pasy_Jc=o["pasy_Jc"], pboot_Jc=o["pboot_Jc"], pboot_J=o["pboot_J"], SW_J=jsw,
                rho1_med=rho1, sec=round(time.time() - t0, 1))


if __name__ == "__main__":
    jobs = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    B = 999
    tasks = [(s, r, "aic6", 2., B) for s in ed.SAMPLES for r in (3, 4)]
    tasks += [(s, r, lag, 2., B) for s in ("JKV17 1970-1989", "JKV17 1990-2009", "JKV17 1970-2009",
              "CMT8 1990-2009", "CMT8 1982-2007", "GSW17 1982-2007") for r in (3, 4) for lag in ("aic12", "bic12")]
    tasks = tasks[:30] + [(a, b, c, d, 499) for (a, b, c, d, _) in tasks[30:]]
    tasks += [(s, r, "aic6", hm, B) for s in ("JKV17 1970-1989", "JKV17 1990-2009", "JKV17 1970-2009",
              "CMT8 1990-2009", "CMT8 1982-2007") for r in (3, 4) for hm in (1., 3.)]
    tasks = tasks[:54] + [(a, b, c, d, 499) for (a, b, c, d, _) in tasks[54:]]
    path = OUT / "empirical15_rows.jsonl"
    done = set()
    if path.exists():
        for l in path.read_text().splitlines():
            d = json.loads(l); done.add((d["sample"], d["r"], d["lag"], d["hmult"]))
    tasks = [t for t in tasks if (t[0], t[1], t[2], t[3]) not in done]
    print(len(tasks), "tasks", flush=True)
    with ProcessPoolExecutor(jobs) as pool, path.open("a") as fh:
        for row in pool.map(one, tasks):
            fh.write(json.dumps(row) + "\n"); fh.flush()
            print(row["sample"], row["r"], row["lag"], row["hmult"], round(row["Jc"], 3), row["pboot_Jc"], row["sec"], flush=True)
    print("DONE")
