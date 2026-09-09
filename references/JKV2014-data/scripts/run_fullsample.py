import os
import sys
import time
import json
import numpy as np

os.chdir(os.path.dirname(os.path.abspath(__file__)))

from jkv_lib import (
    load_yields,
    initial_theta,
    em_fit,
    build_system,
    MATURITIES,
)

_, _, y = load_yields()

target_ll = {"dfm": 6135.2, "sdfm": 6110.4, "dns": 5658.6, "fsn": 5093.5}
results = {}
models = sys.argv[1:] or ["dfm", "sdfm", "dns", "fsn"]
for model in models:
    th0 = initial_theta(model, y)
    print(f"\n=== fitting {model} ===", flush=True)
    t0 = time.perf_counter()
    th, ll, iters = em_fit(y, model, theta0=th0, tol=1e-3, verbose=True)
    print(f"  done in {time.perf_counter()-t0:.1f}s, iters={iters}, ll={ll:.3f} "
          f"(paper {target_ll[model]:.1f})", flush=True)
    results[model] = {"theta": th, "ll": ll, "iters": iters}

os.makedirs(os.path.join("..", "results"), exist_ok=True)
for model, res in results.items():
    np.save(os.path.join("..", "results", f"fullsample_{model}.npy"), res["theta"])
    sysm = build_system(res["theta"], model)
    np.save(os.path.join("..", "results", f"fullsample_{model}_Lambda.npy"), sysm["Lambda"])
    np.save(os.path.join("..", "results", f"fullsample_{model}_Phi.npy"), sysm["Phi"])
    np.save(os.path.join("..", "results", f"fullsample_{model}_Q.npy"), sysm["Q"])
    np.save(os.path.join("..", "results", f"fullsample_{model}_h.npy"), sysm["h"])
    if model in ("dfm", "sdfm"):
        np.save(os.path.join("..", "results", f"fullsample_{model}_mu.npy"), sysm["mu"])
    else:
        np.save(os.path.join("..", "results", f"fullsample_{model}_mu_dyn.npy"), sysm["mu_dyn"])

summary = {m: {"ll": round(v["ll"], 3), "iters": v["iters"]} for m, v in results.items()}
with open(os.path.join("..", "results", "fullsample_summary.json"), "w") as fh:
    json.dump(summary, fh, indent=2)
print(summary)
