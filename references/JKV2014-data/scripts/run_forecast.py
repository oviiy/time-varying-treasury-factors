"""Expanding-window forecasting exercise of JKV (2014) Section 3.6.

Forecast origin months run from Jan 1992 (index 264) to Nov 2009 (478).
For every origin we re-estimate the model on data from Jan 1970 through the
origin, then record h-step forecast errors for h in {1,6,12,18,24} when the
target month lies in Jan 1994 .. Dec 2009 (indices 288..479).

Usage:  python run_forecast.py [dfm|sdfm|dns|fsn ...]
"""

import os
import sys
import time
import numpy as np
from concurrent.futures import ProcessPoolExecutor

os.chdir(os.path.dirname(os.path.abspath(__file__)))

from jkv_lib import (
    load_yields,
    initial_theta,
    em_fit,
    build_system,
    kalman_filter,
    h_step_forecast,
)

ORIGIN_FIRST = 264   # Jan 1992
ORIGIN_LAST = 478    # Nov 2009
TARGET_FIRST = 288   # Jan 1994
TARGET_LAST = 479    # Dec 2009
HORIZONS = [1, 6, 12, 18, 24]


def run_model(model, y, out_dir):
    """Estimate expanding windows backwards from full sample and store errors."""
    origins = np.arange(ORIGIN_FIRST, ORIGIN_LAST + 1)
    nh = len(HORIZONS)
    n_m = y.shape[1]
    err = np.full((len(origins), nh, n_m), np.nan)
    theta = None
    t_start = time.perf_counter()

    # fit the last origin (full sample) first
    th_full = None
    full_path = os.path.join(out_dir, f"fullsample_{model}.npy")
    if os.path.exists(full_path):
        th_full = np.load(full_path)

    for k in range(len(origins) - 1, -1, -1):
        o = int(origins[k])
        sample = y[: o + 1]
        if th_full is not None and o == ORIGIN_LAST:
            theta = th_full.copy()
            # polish on the identical sample is unnecessary
        else:
            th0 = theta if theta is not None else initial_theta(model, sample)
            theta, ll, iters = em_fit(
                sample,
                model,
                theta0=th0,
                max_iter=120,
                tol=1e-3,
                verbose=False,
            )
        system = build_system(theta, model)
        _, states = kalman_filter(sample, system, return_states=True)
        f_o = states[-1]
        for hi, h in enumerate(HORIZONS):
            target = o + h
            if TARGET_FIRST <= target <= TARGET_LAST:
                yhat = h_step_forecast(system, f_o, h, model)
                err[k, hi, :] = y[target] - yhat
        if (k % 20 == 0) or k == 0:
            el = time.perf_counter() - t_start
            print(
                f"[{model}] origin {o} ({len(sample)} obs) "
                f"done; elapsed {el:.0f}s",
                flush=True,
            )

    np.save(os.path.join(out_dir, f"forecast_errors_{model}.npy"), err)
    print(f"[{model}] finished in {time.perf_counter() - t_start:.0f}s")
    return model


if __name__ == "__main__":
    models = sys.argv[1:] or ["dfm", "sdfm", "dns", "fsn"]
    _, _, y = load_yields()
    out_dir = os.path.abspath(os.path.join("..", "results"))
    os.makedirs(out_dir, exist_ok=True)

    if len(models) == 1:
        run_model(models[0], y, out_dir)
    else:
        with ProcessPoolExecutor(max_workers=len(models)) as ex:
            futs = [ex.submit(run_model, m, y, out_dir) for m in models]
            for f in futs:
                print("worker done:", f.result())
