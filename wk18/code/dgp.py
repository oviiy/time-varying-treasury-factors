"""Known-truth DGP for the Claude/ pilots. Reuses wk10 NS/NSS calibration."""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import pandas as pd

import os
RAW = Path(os.environ.get("TVTF_RAW", "/mnt/project-files/wk16/data/raw"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from factor_models import calibrate, simulate_factors  # noqa: E402

MATURITIES = (3, 6, 12, 24, 36, 60, 84, 120)


def read_models():
    j = pd.read_csv(RAW / "JKV17.csv")
    yj = j.drop(columns="date").to_numpy(float)
    mj = np.array([int(c) for c in j.columns if c != "date"])
    c = pd.read_csv(RAW / "Tsy8.csv")
    c = c[c.date.between("1990-01-01", "2009-12-31")]
    yc = c[[f"m{k}" for k in MATURITIES]].to_numpy(float)
    return {"JKV17": calibrate(yj, mj), "Treasury8": calibrate(yc, np.array(MATURITIES))}


# name: (error_rho spec, alternative kind or None, strength, vol_mult_after_T/2, cross, true_rank)
SCENARIOS = {
    "null_iid":        (0.0, None, 0, 1.0, 0.0, 3),
    "null_ar03":       (0.3, None, 0, 1.0, 0.0, 3),
    "null_ar06":       (0.6, None, 0, 1.0, 0.0, 3),
    "null_hetero":     ("het", None, 0, 1.0, 0.0, 3),
    "null_vol15_ar03": (0.3, None, 0, 1.5, 0.0, 3),
    "null_cross_ar06": (0.6, None, 0, 1.0, 0.5, 3),
    "null_r4_ar06":    (0.6, None, 0, 1.0, 0.0, 4),
    "alt_load_ar03":   (0.3, "loading_shift", .5, 1.0, 0.0, 3),
    "alt_load_ar06":   (0.6, "loading_shift", .5, 1.0, 0.0, 3),
    "alt_load_ar06_s1": (0.6, "loading_shift", 1., 1.0, 0.0, 3),
    "alt_fac_ar03":    (0.3, "factor_arrival", .5, 1.0, 0.0, 3),
    "alt_fac_ar06_s1": (0.6, "factor_arrival", 1., 1.0, 0.0, 3),
    # round 2 additions
    "null_ar075":      (0.75, None, 0, 1.0, 0.0, 3),
    "null_r4_iid":     (0.0, None, 0, 1.0, 0.0, 4),
    "null_r4_hetero":  ("het", None, 0, 1.0, 0.0, 4),
    "alt_load_ar03_s1": (0.3, "loading_shift", 1., 1.0, 0.0, 3),
    "alt_load_hetero": ("het", "loading_shift", .5, 1.0, 0.0, 3),
    "alt_load_hetero_s1": ("het", "loading_shift", 1., 1.0, 0.0, 3),
    "alt_load_vol_s1": (0.3, "loading_shift", 1., 1.5, 0.0, 3),
    "alt_fac_ar03_s1": (0.3, "factor_arrival", 1., 1.0, 0.0, 3),
    # round 3: error-model misspecification (GLS-J assumes AR(1)) and power curves
    "null_ar09":       (0.9, None, 0, 1.0, 0.0, 3),
    "null_ar2":        (("ar2", .5, .25), None, 0, 1.0, 0.0, 3),
    "null_arma11":     (("arma", .8, -.4), None, 0, 1.0, 0.0, 3),
    "null_meas":       (("meas", .95, .5), None, 0, 1.0, 0.0, 3),
    "alt_load_ar06_s025": (0.6, "loading_shift", .25, 1.0, 0.0, 3),
    "alt_load_ar06_s075": (0.6, "loading_shift", .75, 1.0, 0.0, 3),
    "alt_load_hetero_s075": ("het", "loading_shift", .75, 1.0, 0.0, 3),
    "alt_load_arma11_s1": (("arma", .8, -.4), "loading_shift", 1., 1.0, 0.0, 3),
    # round 4: identification stress (error covariance changes, loadings fixed) -- the wk12 failure mode
    "null_crosschg_ar06": (0.6, None, 0, 1.0, ("switch", .5), 3),   # cross-tenor corr 0 -> Toeplitz .5 after T/2
    "null_volslope_ar03": (0.3, None, 0, "slope", 0.0, 3),          # vol x1 (short) .. x2 (long) after T/2
    "null_volslope_ar06": (0.6, None, 0, "slope", 0.0, 3),
    "alt_load_crosschg_s1": (0.6, "loading_shift", 1., 1.0, ("switch", .5), 3),
    "alt_load_iid":    (0.0, "loading_shift", .5, 1.0, 0.0, 3),
    # wk18 additions (appended so earlier seeds are unchanged)
    "alt_load_ar09_s05": (0.9, "loading_shift", .5, 1.0, 0.0, 3),
    "alt_load_ar09_s1":  (0.9, "loading_shift", 1., 1.0, 0.0, 3),
    "alt_load_meas_s1":  (("meas", .95, .5), "loading_shift", 1., 1.0, 0.0, 3),
    # identifiable loading change: the third factor's loading moves OUT of the 3-factor loading span by
    # kappa * |v| (v = NSS 4th loading used in loading_shift); strength field = kappa
    "alt_out_ar06_k05":  (0.6, "outspan", .05, 1.0, 0.0, 3),
    "alt_out_ar06_k10":  (0.6, "outspan", .10, 1.0, 0.0, 3),
    "alt_out_ar06_k20":  (0.6, "outspan", .20, 1.0, 0.0, 3),
    "alt_out_ar06_k30":  (0.6, "outspan", .30, 1.0, 0.0, 3),
    "alt_out_ar09_k20":  (0.9, "outspan", .20, 1.0, 0.0, 3),
    "alt_out_meas_k20":  (("meas", .95, .5), "outspan", .20, 1.0, 0.0, 3),
}


def simulate(model, scenario, t, seed):
    rho_spec, kind, strength, vol, cross, true_rank = SCENARIOS[scenario]
    rng = np.random.default_rng(seed)
    load3, rho3, sd3, noise_sd = model[3]
    load4, rho4, sd4, _ = model[4]
    n = load3.shape[0]
    if true_rank == 4:
        f = simulate_factors(rho4, sd4, t, rng)
        common = f @ load4.T
    else:
        f = simulate_factors(rho3, sd3, t, rng)
        common = f @ load3.T
    f4 = simulate_factors(rho4[3:], sd4[3:], t, rng)[:, 0] * (1.0 if kind == "outspan" else max(strength, 1e-12))
    after = (np.arange(t) >= t // 2).astype(float)
    if kind == "factor_arrival":
        common = common + np.outer(f4 * after, load4[:, 3])
    elif kind == "loading_shift":
        scale = np.std(f4, ddof=1) / np.std(f[:, 2], ddof=1)
        common = common + np.outer(f[:, 2] * scale * after, load4[:, 3])
    elif kind == "outspan":
        v = load4[:, 3]; P = load3 @ np.linalg.pinv(load3); w = v - P @ v
        w = strength * np.linalg.norm(v) * w / np.linalg.norm(w)
        scale = np.std(f4, ddof=1) / np.std(f[:, 2], ddof=1)
        common = common + np.outer(f[:, 2] * scale * after, w)
    z = rng.standard_normal((t + 100, n))
    if isinstance(cross, tuple):          # innovations become cross-correlated only after T/2
        L = np.linalg.cholesky(cross[1] ** np.abs(np.subtract.outer(np.arange(n), np.arange(n))))
        z[100 + t // 2:] = z[100 + t // 2:] @ L.T
    elif cross:
        z = z @ np.linalg.cholesky(cross ** np.abs(np.subtract.outer(np.arange(n), np.arange(n)))).T
    e = np.zeros_like(z)
    if isinstance(rho_spec, tuple):
        kind_e = rho_spec[0]
        if kind_e == "ar2":
            a1, a2 = rho_spec[1:]
            e[0] = z[0]; e[1] = z[1]
            for s in range(2, len(z)):
                e[s] = a1 * e[s - 1] + a2 * e[s - 2] + z[s]
        elif kind_e == "arma":
            phi, th = rho_spec[1:]
            e[0] = z[0]
            for s in range(1, len(z)):
                e[s] = phi * e[s - 1] + z[s] + th * z[s - 1]
        elif kind_e == "meas":   # persistent AR component + iid measurement noise
            phi, share = rho_spec[1:]
            w = rng.standard_normal((t + 100, n))
            a = np.zeros_like(z); a[0] = z[0]
            for s in range(1, len(z)):
                a[s] = phi * a[s - 1] + np.sqrt(1 - phi ** 2) * z[s]
            e = np.sqrt(share) * a + np.sqrt(1 - share) * w
        e = e / e[100:].std(0)            # unit marginal SD as in the AR(1) cells
    else:
        rho = np.linspace(.2, .7, n) if rho_spec == "het" else np.full(n, float(rho_spec))
        e[0] = z[0]
        for s in range(1, len(z)):
            e[s] = rho * e[s - 1] + np.sqrt(1 - rho ** 2) * z[s]
    e = e[100:] * noise_sd
    if vol == "slope":
        e *= 1.0 + np.outer(after, np.linspace(0.0, 1.0, n))
    else:
        e *= np.where(after > 0, vol, 1.0)[:, None]
    return common + e, true_rank
