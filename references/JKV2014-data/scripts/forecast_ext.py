"""Expanding-window forecasting on the extended panel.

Same scheme as JKV Section 3.6 but with data through 2026:08:
forecast origins from 1992:01 (24 months before the first 1994:01 target) to
2026:07 (h=1 target 2026:08).
"""

import os
import sys
import time
import numpy as np
from concurrent.futures import ProcessPoolExecutor

os.chdir(os.path.dirname(os.path.abspath(__file__)))

from jkv_lib import (
    EXT_DATA_PATH,
    load_yields,
    initial_theta,
    em_fit,
    build_system,
    kalman_filter,
    h_step_forecast,
)

HORIZONS = [1, 6, 12, 18, 24]


def ym_index(ymd, ym):
    return int(np.where(ymd == ym)[0][0])


def run_model(model, y, ymd, out_dir):
    origin_first = ym_index(ymd, 199201)
    origin_last = ym_index(ymd, 202608) - 1  # Jul 2026
    target_first = ym_index(ymd, 199401)
    target_last = ym_index(ymd, 202608)
    origins = np.arange(origin_first, origin_last + 1)
    err = np.full((len(origins), len(HORIZONS), y.shape[1]), np.nan)
    theta = None
    t_start = time.perf_counter()
    full_path = os.path.join(out_dir, f"fullsample_{model}.npy")
    th_full = np.load(full_path) if os.path.exists(full_path) else None

    for k in range(len(origins) - 1, -1, -1):
        o = int(origins[k])
        sample = y[: o + 1]
        if th_full is not None and o == origin_last:
            theta = th_full.copy()
        else:
            th0 = theta if theta is not None else initial_theta(model, sample)
            theta, _, _ = em_fit(
                sample, model, theta0=th0, max_iter=160, tol=1e-3
            )
        system = build_system(theta, model)
        _, states = kalman_filter(sample, system, return_states=True)
        f_o = states[-1]
        for hi, h in enumerate(HORIZONS):
            target = o + h
            if target_first <= target <= target_last:
                yhat = h_step_forecast(system, f_o, h, model)
                err[k, hi, :] = y[target] - yhat
        if (k % 40 == 0) or k == 0:
            print(
                f"[{model}] origin {o} done; elapsed {time.perf_counter()-t_start:.0f}s",
                flush=True,
            )

    np.save(os.path.join(out_dir, f"forecast_errors_{model}.npy"), err)
    print(f"[{model}] finished in {time.perf_counter()-t_start:.0f}s", flush=True)
    return model


if __name__ == "__main__":
    models = sys.argv[1:] or ["dfm", "sdfm", "dns", "fsn"]
    _, ymd, y = load_yields(EXT_DATA_PATH)
    out_dir = os.path.abspath(os.path.join("..", "results", "ext"))
    os.makedirs(out_dir, exist_ok=True)
    if len(models) == 1:
        run_model(models[0], y, ymd, out_dir)
    else:
        with ProcessPoolExecutor(max_workers=len(models)) as ex:
            futs = [ex.submit(run_model, m, y, ymd, out_dir) for m in models]
            for f in futs:
                print("worker done:", f.result())
