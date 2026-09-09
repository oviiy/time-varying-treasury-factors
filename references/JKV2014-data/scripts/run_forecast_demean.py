"""Expanding-window forecasting for DFM/SDFM with demeaned likelihood."""

import os
import sys
import time
import numpy as np
from concurrent.futures import ProcessPoolExecutor

os.chdir(os.path.dirname(os.path.abspath(__file__)))

from jkv_lib import (
    load_yields,
    initial_theta,
    em_fit_demeaned,
    build_system,
    kalman_filter,
    h_step_forecast,
)

ORIGIN_FIRST = 264
ORIGIN_LAST = 478
HORIZONS = [1, 6, 12, 18, 24]


def run_model(model, y, out_dir):
    origins = np.arange(ORIGIN_FIRST, ORIGIN_LAST + 1)
    nh = len(HORIZONS)
    n_m = y.shape[1]
    err = np.full((len(origins), nh, n_m), np.nan)
    theta = None
    t_start = time.perf_counter()
    full_path = os.path.join(out_dir, f"fullsample_{model}.npy")
    th_full = np.load(full_path) if os.path.exists(full_path) else None

    for k in range(len(origins) - 1, -1, -1):
        o = int(origins[k])
        sample = y[: o + 1]
        ymean = sample.mean(0)
        if th_full is not None and o == ORIGIN_LAST:
            # re-fit demeaned full sample from scratch
            theta, _, _ = em_fit_demeaned(
                sample, model, theta0=None, max_iter=200, tol=1e-3
            )
        else:
            th0 = theta if theta is not None else initial_theta(model, sample)
            theta, _, _ = em_fit_demeaned(
                sample, model, theta0=th0, max_iter=250, tol=1e-3
            )
        system = build_system(theta, model)
        system["mu"] = np.zeros(n_m)
        _, states = kalman_filter(sample - ymean, system, return_states=True)
        f_o = states[-1]
        for hi, h in enumerate(HORIZONS):
            target = o + h
            if 288 <= target <= 479:
                yhat = ymean + h_step_forecast(system, f_o, h, model)
                err[k, hi, :] = y[target] - yhat
        if (k % 25 == 0) or k == 0:
            print(
                f"[{model}] origin {o} done; elapsed {time.perf_counter()-t_start:.0f}s",
                flush=True,
            )
    np.save(os.path.join(out_dir, f"forecast_errors_{model}_d.npy"), err)
    print(f"[{model}] finished in {time.perf_counter()-t_start:.0f}s")
    return model


if __name__ == "__main__":
    models = sys.argv[1:] or ["dfm", "sdfm"]
    _, _, y = load_yields()
    out_dir = os.path.abspath(os.path.join("..", "results"))
    os.makedirs(out_dir, exist_ok=True)
    if len(models) == 1:
        run_model(models[0], y, out_dir)
    else:
        with ProcessPoolExecutor(max_workers=len(models)) as ex:
            for f in [ex.submit(run_model, m, y, out_dir) for m in models]:
                print("worker done:", f.result())
