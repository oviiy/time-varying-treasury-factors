"""Breitung-Tenhofen (2011, JASA) GLS version of the Su-Wang loading-stability test.

wk13 (2026-11-26). Builds on Claude/code/serial_suwang.py (sieve-AR GLS-J, the current
main method). That method already uses the BT *loading* step (tenor-specific AR(p)
quasi-differencing of each time-series regression). Two BT ingredients were missing:

  1. BT factor step.  Factors are re-estimated by GLS in the cross-section:
         x_it - sum_j c_ij e_i,t-j  =  lambda_i' F_t + u_it,   Var(u_it) = omega_i^2,
     i.e. a weighted regression on lambda_i with weights 1/omega_i^2 (innovation, not
     total, variance) after removing the predictable part of the AR error. Iterating
     the PC -> AR -> GLS(lambda) -> GLS(F) cycle is the BT two-step / iterated estimator.

  2. Su-Wang centring and standardisation in GLS form.  After the BT transform the
     innovations u_t are (close to) m.d.s., which is exactly Su-Wang's A.7(i).  Writing
     the local-minus-global fitted difference as a linear map of the innovations,
         d_it = (lambda_i(t) - lambda_i)' z_it = sum_s C^i_ts u_is ,
         C^i_ts = z_it' (A_it^{-1} k_st - A_i^{-1}) z_is ,
     (exact: C^i annihilates z, so u can be replaced by the GLS residual u_hat), the GLS
     analogue of Su-Wang's M-hat is  M = sum_i sum_t d_it^2 / omega_i^2 = sum_{s,r} D_sr
     with  D_sr = sum_i W^i_sr v_is v_ir,  W^i = C^i'C^i,  v = u_hat/omega.
     Dropping the s=r (bias) terms leaves a degenerate U-statistic, standardised by the
     Su-Wang/White-type variance  V = 2 sum_{s!=r} D_sr^2:
         J_BT = (M - tr D) / sqrt(V)   ->  N(0,1) under H0 (one-sided, reject for large J).
     V uses products of residuals across tenors, so it is robust to cross-tenor
     correlation and to time-varying (also tenor-specific) innovation variances.

Tests: asymptotic N(0,1) p-value, or wild bootstrap of J_BT (Rademacher on u, shared
across tenors, rebuilt through the AR(p) recursion, full re-estimation each draw).
"""
from __future__ import annotations
import os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
from pathlib import Path
import numpy as np
from scipy.stats import norm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "wk10"))
sys.path.insert(0, str(ROOT / "Claude" / "code"))
import su_wang_monthly as sw  # noqa: E402
import serial_suwang as ss    # noqa: E402

ALPHA = .05


# ---------------------------------------------------------------- BT two-step factors
def bt_factors(x, rank, p, iters=1):
    """PC start, then `iters` rounds of BT GLS: AR(p) per tenor, GLS loadings from the
    quasi-differenced time-series regressions, GLS factors from the cross-section
    regression with the AR-predictable error removed and weights 1/omega_i^2."""
    t, n = x.shape
    f, lam = ss.pca_factors(x, rank)
    for _ in range(iters):
        e = x - f @ lam.T
        coef = ss.ar_fit(e, p)
        xt = ss.quasi_diff(x, coef)
        z = ss.quasi_diff(np.repeat(f[:, None, :], n, axis=1), coef)
        lam = np.linalg.solve(np.einsum("tir,tiq->irq", z, z),
                              np.einsum("tir,ti->ir", z, xt)[..., None])[..., 0]
        e = x - f @ lam.T
        omega2 = np.var(ss.quasi_diff(e, coef), axis=0)
        w = lam / omega2[:, None]                         # (N, r)
        proj = np.linalg.solve(lam.T @ w, w.T)            # (r, N): (L'W L)^-1 L'W
        ystar = x.copy()
        for j in range(p):                                # remove predictable AR part
            ystar[p:] -= coef[:, j] * e[p - j - 1:t - j - 1]
        f = ystar @ proj.T
        f = f - f.mean(0)
    return f


# ---------------------------------------------------------------- statistic
def bt_stat(x, f, coef, k):
    """J_BT and its pieces for given factors f (T x r) and AR coefficients coef (N x p)."""
    n = x.shape[1]
    xt = ss.quasi_diff(x, coef)                                   # (T', N)
    z = ss.quasi_diff(np.repeat(f[:, None, :], n, axis=1), coef)  # (T', N, r)
    zz = np.einsum("tir,tiq->tirq", z, z)
    A = zz.sum(0)                                                 # (N, r, r)
    lam_g = np.linalg.solve(A, np.einsum("tir,ti->ir", z, xt)[..., None])[..., 0]
    u = xt - np.einsum("tir,ir->ti", z, lam_g)
    omega2 = np.mean(u ** 2, 0)
    A_loc = np.einsum("st,sirq->tirq", k, zz)                     # A_t = sum_s k[s,t] z_s z_s'
    P = np.linalg.solve(A_loc, z[..., None])[..., 0]              # A_t^{-1} z_t   (T', N, r)
    Q = np.linalg.solve(A[None], z[..., None])[..., 0]            # A^{-1} z_t
    C = (np.einsum("tir,sir->its", P, z) * k.T[None]
         - np.einsum("tir,sir->its", Q, z))                      # (N, T', T')
    v = u / np.sqrt(omega2)
    Cv = C * v.T[:, None, :]                                     # C^i_ts v_is
    d = Cv.sum(2)                                                # (N, T') = d_it / omega_i
    M = float(np.sum(d ** 2))
    M2 = Cv.reshape(-1, Cv.shape[2])                             # rows (i,t), cols s
    D = M2.T @ M2                                                # sum_i W^i_sr v_is v_ir
    bias = float(np.trace(D))
    np.fill_diagonal(D, 0.)
    V = 2. * float(np.sum(D ** 2))
    J = (M - bias) / np.sqrt(V)
    return {"J": J, "M": M / u.size, "u": u, "lam_g": lam_g}


def _kernel(t, p, n, hmult):
    h0 = (2.35 / np.sqrt(12)) * (t - p) ** (-.2) * n ** (-.1)
    return sw.kernel_matrices(t - p, n, h0 * hmult)[1]


def _prepare(x, rank, p, factors, iters):
    f = ss.pca_factors(x, rank)[0] if factors == "pca" else bt_factors(x, rank, p, iters)
    lam = np.linalg.lstsq(f, x, rcond=None)[0].T
    coef = ss.ar_fit(x - f @ lam.T, p)
    return f, coef


def test_bt(x, rank, boot, seed, p="aic", pmax=6, hmult=2., factors="bt", iters=1,
            asymptotic=False, early=True):
    """factors: 'pca' (PC factors, BT loading step only) or 'bt' (BT GLS factors)."""
    t, n = x.shape
    if p in ("aic", "bic"):
        f0, l0 = ss.pca_factors(x, rank)
        p = ss.select_ar_order(x - f0 @ l0.T, pmax=pmax, crit=p)
    k = _kernel(t, p, n, hmult)
    f, coef = _prepare(x, rank, p, factors, iters)
    S = bt_stat(x, f, coef, k)
    obs = S["J"]
    if asymptotic:
        pv = float(norm.sf(obs))
        return {"stat": obs, "reject": pv < ALPHA, "draws": 0, "p_lb": pv, "p_ar": int(p)}
    # null DGP: global fit in levels + AR(p) errors driven by wild-bootstrapped innovations
    lam_lv = np.linalg.lstsq(f, x, rcond=None)[0].T
    common = f @ lam_lv.T
    e0 = (x - common)[:p]
    u = S["u"] - S["u"].mean(0)
    rng = np.random.default_rng(seed)
    exceed = used = 0
    for _ in range(boot):
        us = u * rng.choice((-1., 1.), size=t - p)[:, None]
        es = np.empty((t, n)); es[:p] = e0
        for s in range(p, t):
            es[s] = us[s - p] + sum(coef[:, j] * es[s - j - 1] for j in range(p))
        xb = common + es
        fb, cb = _prepare(xb, rank, p, factors, iters)
        jb = bt_stat(xb, fb, cb, k)["J"]
        exceed += jb >= obs; used += 1
        if early and (exceed + 1) / (boot + 1) >= ALPHA:
            break
    return {"stat": obs, "reject": (exceed + 1) / (boot + 1) < ALPHA, "draws": used,
            "p_lb": (exceed + 1) / (boot + 1), "p_ar": int(p)}


if __name__ == "__main__":   # self-check: M equals the existing GLS-J statistic for PC factors
    rng = np.random.default_rng(0)
    T, N, r = 240, 8, 3
    F = np.cumsum(rng.standard_normal((T, r)), 0) * .1
    x = F @ rng.standard_normal((N, r)).T + rng.standard_normal((T, N)) * .3
    x = (x - x.mean(0)) / x.std(0)
    k = _kernel(T, 1, N, 2.)
    old = ss.gls_parts2(x, r, k, p=1)["stat"]
    f = ss.pca_factors(x, r)[0]
    new = bt_stat(x, f, old_coef := ss.ar_fit(x - f @ ss.pca_factors(x, r)[1].T, 1), k)
    print("existing GLS-J stat", old, " BT M (pca factors)", new["M"], " J", new["J"])
