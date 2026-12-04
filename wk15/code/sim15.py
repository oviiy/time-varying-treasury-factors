"""wk15 Monte Carlo in Su-Wang (2017) designs with serially correlated errors.

Each task = (experiment tag, N, T, error, alt, b, rep, method).  Methods:
  asy      : Su-Wang J-hat (paper formula, RoT bandwidth, N(0,1)), BT-GLS J (wk14) and J_c (wk15), N(0,1)
  btboot   : BT-GLS J and J_c with the wild sieve bootstrap (B=199, early stopping on both)
  swboot   : Su-Wang J-hat with the Section 4.6 Gaussian shrinkage bootstrap (B=199, early stopping)
Output: results/<tag>_rows.jsonl (resumable) .
Run with 4 processes; BLAS threads pinned to 1.
"""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import argparse, json, time, zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import swdgp, bt15, su_wang_monthly as sw

OUT = Path(__file__).resolve().parents[1] / "results"
ALPHA = .05


def data_seed(n, t, error, alt, b, rep):
    key = f"{n}|{t}|{error}|{alt}|{b}"
    return (zlib.crc32(key.encode()) % 10_000_000) * 1000 + rep


def sw_boot(x, R, boot, seed):
    t, n = x.shape
    h, k, conv = sw.kernel_matrices(t, n)
    fit = sw.fit(x, R, k)
    obs = sw.statistic(x, fit, h, k, conv)["J"]
    e0 = x - fit["fixed_common"]
    cov = (e0.T @ e0 / t) * .99 ** np.abs(np.subtract.outer(np.arange(n), np.arange(n)))
    eig, vec = np.linalg.eigh(cov)
    root = vec * np.sqrt(np.maximum(eig, 0))
    rng = np.random.default_rng(seed)
    exceed = used = 0
    for _ in range(boot):
        xb = fit["fixed_common"] + rng.standard_normal((t, n)) @ root.T
        xb = (xb - xb.mean(0)) / xb.std(0, ddof=1)        # same preprocessing as the data
        jb = sw.statistic(xb, sw.fit(xb, R, k), h, k, conv)["J"]
        exceed += jb >= obs; used += 1
        if (exceed + 1) / (boot + 1) >= ALPHA:
            break
    return obs, (exceed + 1) / (boot + 1), used


def task(a):
    tag, n, t, error, alt, b, rep, method = a
    x = swdgp.simulate(n, t, error, alt=alt, b=b, seed=data_seed(n, t, error, alt, b, rep))
    x = (x - x.mean(0)) / x.std(0, ddof=1)
    t0 = time.time()
    row = dict(tag=tag, N=n, T=t, error=error, alt=alt or "null", b=b, rep=rep, method=method)
    if method == "asy":
        o = bt15.test(x, 2, 0)
        h, k, c = sw.kernel_matrices(t, n)
        row.update(J=o["J"], Jc=o["Jc"], p_ar=o["p_ar"], SW=sw.statistic(x, sw.fit(x, 2, k), h, k, c)["J"])
    elif method == "btboot":
        o = bt15.test(x, 2, 199, seed=rep + 7)
        row.update(J=o["J"], Jc=o["Jc"], p_ar=o["p_ar"], pboot_J=o["pboot_J"], pboot_Jc=o["pboot_Jc"],
                   draws=o["draws"])
    elif method == "swboot":
        j, pb, used = sw_boot(x, 2, 199, rep + 11)
        row.update(SW=j, pboot_SW=pb, draws=used)
    row["sec"] = round(time.time() - t0, 2)
    return row


def run(tag, tasks, jobs=4):
    path = OUT / f"{tag}_rows.jsonl"
    done = set()
    if path.exists():
        for line in path.read_text().splitlines():
            d = json.loads(line)
            done.add((d["N"], d["T"], d["error"], d["alt"], d["b"], d["rep"], d["method"]))
    todo = [a for a in tasks if (a[1], a[2], a[3], a[4] or "null", a[5], a[6], a[7]) not in done]
    print(f"[{tag}] {len(todo)} tasks ({len(tasks) - len(todo)} done)", flush=True)
    with ProcessPoolExecutor(jobs) as pool, path.open("a") as fh:
        for i, row in enumerate(pool.map(task, todo, chunksize=4), 1):
            fh.write(json.dumps(row) + "\n"); fh.flush()
            if i % 500 == 0:
                print(f"[{tag}] {i}/{len(todo)} {time.strftime('%H:%M:%S')}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("exp")
    ap.add_argument("--reps", type=int, default=500)
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    R = range(a.reps)
    sizes = [(100, 100), (100, 200), (200, 100), (200, 200)]
    if a.exp == "size":
        tasks = [("size", n, t, e, None, 0., r, "asy") for r in R for (n, t) in sizes for e in swdgp.ERRORS]
    elif a.exp == "faciid":
        tasks = [("faciid", n, t, e, None, 0., r, "asy") for r in R for (n, t) in [(100, 100), (200, 200)]
                 for e in swdgp.ERRORS_EXTRA]
    elif a.exp == "power":
        alts = [("break", (0., .1, .2)), ("multi", (0., .4, .8)), ("smooth", (0., .5, 1.))]
        tasks = [("power", n, t, e, alt, b, r, "asy") for r in R for (n, t) in [(100, 100), (200, 200)]
                 for e in ("iid", "ar06", "hetar") for alt, bs in alts for b in bs]
    elif a.exp == "boot100":
        tasks = [("boot100", 100, 100, e, None, 0., r, "btboot") for r in R for e in swdgp.ERRORS]
        tasks += [("boot100", 100, 100, e, "break", b, r, "btboot") for r in R for e in ("iid", "ar06")
                  for b in (.1, .2)]
    elif a.exp == "boot200":
        tasks = [("boot200", 200, 200, e, None, 0., r, "btboot") for r in R for e in ("iid", "ar06", "hetar")]
    elif a.exp == "swboot":
        tasks = [("swboot", 100, 100, e, None, 0., r, "swboot") for r in R for e in ("iid", "ar03", "ar06", "hetar")
                 if e == "iid" or r < a.reps // 2]
    else:
        raise SystemExit("unknown experiment")
    run(a.exp, tasks, a.jobs)


if __name__ == "__main__":
    main()
