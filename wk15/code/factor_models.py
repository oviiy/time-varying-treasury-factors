"""Week 10 self-contained NS/NSS fits and simulation calibration.

The NS/NSS optimization and continuous-factor-path DGP follow the Week 9
handover implementation. This module contains only the parts required here.
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import minimize


def ns_loadings(maturities: np.ndarray, decay: np.ndarray) -> np.ndarray:
    tau = np.asarray(maturities, float)
    l1 = decay[0] * tau
    slope = -np.expm1(-l1) / l1
    cols = [np.ones_like(tau), slope, slope - np.exp(-l1)]
    if len(decay) == 2:
        l2 = decay[1] * tau
        cols.append(-np.expm1(-l2) / l2 - np.exp(-l2))
    return np.column_stack(cols)


def fit_nss(y: np.ndarray, rank: int, maturities: np.ndarray,
            lam1: float | None = None) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Cross-sectional least squares; same starts/bounds as Week 9."""
    x = y - y.mean(axis=0)

    def sse(log_decay: np.ndarray) -> float:
        decay = np.exp(log_decay)
        if lam1 is not None:
            decay = np.array([lam1, decay[0]])
        if decay.min() < .01 or decay.max() > 1 or (rank == 4 and abs(decay[0] - decay[1]) < .005):
            return 1e12
        load = ns_loadings(maturities, decay)
        beta = np.linalg.lstsq(load, x.T, rcond=None)[0]
        return float(np.sum((x.T - load @ beta) ** 2))

    if lam1 is not None:
        starts = [np.log([v]) for v in (.01, .03, .12, .3)]
    elif rank == 3:
        starts = [np.log([.06])]
    else:
        starts = [np.log([a, b]) for a in (.03, .06, .12)
                  for b in (.01, .2, .4) if a != b]
    best = min((minimize(sse, v, method="Nelder-Mead",
                         options={"xatol": 1e-4, "fatol": 1e-8, "maxiter": 600})
                for v in starts), key=lambda z: z.fun)
    decay = np.array([lam1, *np.exp(best.x)]) if lam1 is not None else np.exp(best.x)
    load = ns_loadings(maturities, decay)
    factors = np.linalg.lstsq(load, x.T, rcond=None)[0].T
    return load, factors - factors.mean(axis=0), decay


def ar1_params(factors: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    rho, sd = np.zeros(factors.shape[1]), np.zeros(factors.shape[1])
    for j in range(factors.shape[1]):
        a, b = factors[:-1, j], factors[1:, j]
        rho[j] = np.cov(a, b)[0, 1] / np.var(a, ddof=1)
        sd[j] = np.std(b - b.mean() - rho[j] * (a - a.mean()), ddof=2)
    return rho, sd


def calibrate(y: np.ndarray, maturities: np.ndarray) -> dict[int, tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]]:
    """Return rank -> (loadings, factor AR1, factor innovation SD, residual SD)."""
    out = {}
    lam1 = None
    for rank in (3, 4):
        load, f, decay = fit_nss(y, rank, maturities, lam1=lam1)
        if rank == 3:
            lam1 = float(decay[0])
        rho, sd = ar1_params(f)
        residual_sd = (y - y.mean(axis=0) - f @ load.T).std(axis=0, ddof=1)
        out[rank] = (load, rho, sd, residual_sd)
    return out


def simulate_factors(rho: np.ndarray, sd: np.ndarray, t: int,
                     rng: np.random.Generator, burn: int = 200) -> np.ndarray:
    innovations = rng.standard_normal((t + burn, len(rho))) * sd
    f = np.zeros_like(innovations)
    for s in range(1, t + burn):
        f[s] = rho * f[s - 1] + innovations[s]
    return f[burn:]


def simulate_panel(model: dict, t: int, seed: int, error_rho: float | np.ndarray,
                   alternative: bool, strength: float = .5,
                   change_at: int | None = None,
                   alternative_kind: str = "factor_arrival",
                   error_cross: float = 0.) -> np.ndarray:
    """Stable 3 factors plus optional fourth factor arriving at a known month.

    Error AR1 innovations are rescaled so marginal error variance is fixed
    across rho values. The same error scale is used before/after the change.
    """
    rng = np.random.default_rng(seed)
    load3, rho3, sd3, noise_sd = model[3]
    load4, rho4, sd4, _ = model[4]
    factors = simulate_factors(rho3, sd3, t, rng)
    common = factors @ load3.T
    f4 = simulate_factors(rho4[3:], sd4[3:], t, rng)[:, 0] * strength
    if alternative:
        tau = t // 2 if change_at is None else change_at
        if alternative_kind == "factor_arrival":
            common = common + np.outer(f4 * (np.arange(t) >= tau), load4[:, 3])
        elif alternative_kind == "loading_shift":
            # The third existing factor gets a new maturity loading after tau;
            # r stays three on both sides. Match the added signal's typical
            # amplitude to the separate fourth-factor experiment.
            scale = np.std(f4, ddof=1) / np.std(factors[:, 2], ddof=1)
            common = common + np.outer(factors[:, 2] * scale * (np.arange(t) >= tau), load4[:, 3])
        else:
            raise ValueError(f"unknown alternative kind: {alternative_kind}")
    n = load3.shape[0]
    err = rng.standard_normal((t, n))
    if error_cross:
        covariance = error_cross ** np.abs(np.arange(n)[:, None] - np.arange(n)[None, :])
        err = err @ np.linalg.cholesky(covariance).T
    if np.any(error_rho):
        for s in range(1, t):
            err[s] = error_rho * err[s - 1] + np.sqrt(1 - error_rho ** 2) * err[s]
    return common + err * noise_sd
