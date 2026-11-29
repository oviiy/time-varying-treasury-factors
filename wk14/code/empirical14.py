"""wk14 empirical robustness grid for the BT-GLS J test.

python wk14/code/empirical14.py --methods bt_wp,bt_ar --boot 499 --jobs 4
Grid: samples (empirical_data14.SAMPLES) x rank {3,4} x lag rule {AIC pmax 6, AIC pmax 12, BIC pmax 12}
      x data form {std: demeaned and standardised per maturity (as in the Monte Carlo and wk10), raw: uncentred
      levels (as in the wk13 / Claude empirical scripts)}; bandwidth x1/x2/x3 on the 20-year core samples.
Bootstrap: wild sieve bootstrap, no early stopping, fixed seeds.
"""
import os
for v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[v] = "1"
import sys, json, argparse, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "claude_lib")]
import empirical_data14 as ed, bt14, serial_suwang as ss

OUT = HERE.parent / "results" / "empirical14_rows.jsonl"
CORE = ["JKV17 1990-2009", "Tsy8 1990-2009", "JKV17 1970-1989", "CMT8 1990-2009", "GSW17 1990-2009"]


def one(job):
    name, form, r, lag, hm, meth, boot = job
    pan, a, b = ed.SAMPLES[name]
    x = ed.window(ed.panels()[pan], a + "-01-01", b)
    if form == "std":
        x = (x - x.mean(0)) / x.std(0, ddof=1)
    crit, pmax = {"aic6": ("aic", 6), "aic12": ("aic", 12), "bic12": ("bic", 12)}[lag]
    t0 = time.time()
    seed = 20261129 + 10 * r + hash(lag) % 7
    if meth == "wk12gls":
        o = ss.test_gls2(x, r, boot, seed, p=crit, hmult=hm, pmax=pmax, early=False); o["p_asy"] = np.nan
    else:
        fac, *opt = meth.split("+")
        o = bt14.test(x, r, boot, seed, p=crit, pmax=pmax, hmult=hm, factors=fac, loo="loo" in opt, early=False,
                      prep="std" if form == "std" else "none")
    return dict(sample=name, T=len(x), N=x.shape[1], form=form, rank=r, lag=lag, hmult=hm, method=meth,
                ar_order=o["p_ar"], J=float(o["stat"]), p_asy=float(o["p_asy"]), p_boot=float(o["p_lb"]),
                B=boot, sec=round(time.time() - t0, 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--methods", default="bt_wp")
    ap.add_argument("--boot", type=int, default=499)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--samples", default=",".join(ed.SAMPLES))
    ap.add_argument("--forms", default="std,raw")
    ap.add_argument("--lags", default="aic6,aic12,bic12")
    ap.add_argument("--bandwidth", action="store_true", help="add hmult 1 and 3 on CORE samples")
    a = ap.parse_args()
    done = set()
    if OUT.exists():
        for l in OUT.read_text().splitlines():
            d = json.loads(l); done.add((d["sample"], d["form"], d["rank"], d["lag"], d["hmult"], d["method"], d["B"]))
    jobs = []
    for meth in a.methods.split(","):
        for name in a.samples.split(","):
            for form in a.forms.split(","):
                for r in (3, 4):
                    for lag in a.lags.split(","):
                        hms = (2.,) + ((1., 3.) if a.bandwidth and name in CORE and form == "std" and lag == "aic6" else ())
                        for hm in hms:
                            j = (name, form, r, lag, hm, meth, a.boot)
                            if j not in done:
                                jobs.append(j)
    jobs.sort(key=lambda j: -ed.window(ed.panels()[ed.SAMPLES[j[0]][0]], "1900-01-01", "2100").shape[0] * 0 - len(j[0]))
    print(len(jobs), "jobs", flush=True)
    with ProcessPoolExecutor(a.jobs) as ex, OUT.open("a") as fh:
        for row in ex.map(one, jobs):
            fh.write(json.dumps(row) + "\n"); fh.flush()
            print(row, flush=True)
    print("DONE")


if __name__ == "__main__":
    main()
