"""Fit all four models on the extended 1970:01-2026:08 panel."""

import os
import sys
import time
import json
import numpy as np

os.chdir(os.path.dirname(os.path.abspath(__file__)))

from jkv_lib import EXT_DATA_PATH, load_yields, initial_theta, em_fit, build_system

_, _, y = load_yields(EXT_DATA_PATH)
print("extended sample:", y.shape)

resdir = os.path.join("..", "results", "ext")
os.makedirs(resdir, exist_ok=True)

models = sys.argv[1:] or ["dfm", "sdfm", "dns", "fsn"]
summary = {}
for model in models:
    print(f"=== fit {model} on extended data ===", flush=True)
    t0 = time.perf_counter()
    th0 = initial_theta(model, y)
    th, ll, it = em_fit(y, model, theta0=th0, tol=1e-3, verbose=False)
    print(f"  ll={ll:.3f} iters={it} ({time.perf_counter()-t0:.1f}s)", flush=True)
    np.save(os.path.join(resdir, f"fullsample_{model}.npy"), th)
    sysm = build_system(th, model)
    np.save(os.path.join(resdir, f"fullsample_{model}_Lambda.npy"), sysm["Lambda"])
    np.save(os.path.join(resdir, f"fullsample_{model}_Phi.npy"), sysm["Phi"])
    np.save(os.path.join(resdir, f"fullsample_{model}_Q.npy"), sysm["Q"])
    summary[model] = {"ll": round(float(ll), 3), "iters": int(it)}

with open(os.path.join(resdir, "fullsample_summary.json"), "w") as fh:
    json.dump(summary, fh, indent=2)
print(summary)
