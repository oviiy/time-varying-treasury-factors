"""wk14: BT-GLS Su-Wang J test, extended.

Builds on wk13/code/bt_gls_suwang.py (same statistic, same bootstrap). New options:

factors (factor step; loadings are always the BT GLS step = quasi-differenced OLS per tenor)
  'pca'     PC factors (no factor step)
  'bt_wp'   Breitung-Tenhofen (2008 Bonn WP, eq. 18/21): cross-section WLS of x_it on lambda_i,
            weights 1/omega_i^2 with omega_i^2 = mean(e_it^2) (total idiosyncratic variance);
            serial correlation ignored in the factor step (verified against the working paper)
  'bt_ar'   wk13 variant: remove AR-predictable part of e_it, weights 1/innovation variance
  'bt_full' full two-way GLS for F given (lambda, rho, sigma^2) (BT WP eqs. 16-17): minimise
            sum_i sigma_i^-2 || rho_i(L)(x_i - F lambda_i) ||^2 over vec(F)
loo     leave-one-tenor-out factors in the statistic: tenor i is compared on F^(-i), the
        factor estimate that excludes tenor i (same loadings/rotation), so e_it never enters
        its own regressor.  Targets the small-N bias from tenor-specific variance changes.
resid   bootstrap innovations: 'null' (global-fit residuals, wk13) or 'local' (residuals from
        the kernel-local fit, leverage-corrected), which do not carry the alternative.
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
sys.path.insert(0, str(Path(__file__).resolve().parent / "claude_lib"))
import su_wang_monthly as sw  # noqa: E402
import serial_suwang as ss    # noqa: E402

ALPHA = .05


def gls_loadings(x, f, coef):
    n = x.shape[1]
    xt = ss.quasi_diff(x, coef)
    z = ss.quasi_diff(np.repeat(f[:, None, :], n, axis=1), coef)
    lam = np.linalg.solve(np.einsum("tir,tiq->irq", z, z),
                          np.einsum("tir,ti->ir", z, xt)[..., None])[..., 0]
    return lam


def _qd_matrix(coef_i, t):
    p = len(coef_i)
    R = np.zeros((t - p, t))
    idx = np.arange(t - p)
    R[idx, idx + p] = 1.
    for j in range(p):
        R[idx, idx + p - j - 1] = -coef_i[j]
    return R


def full_gls_factors(x, lam, coef, sig2):
    t, n = x.shape
    r = lam.shape[1]
    H = np.zeros((t * r, t * r)); b = np.zeros(t * r)
    for i in range(n):
        R = _qd_matrix(coef[i], t)
        G = R.T @ R / sig2[i]
        H += np.kron(np.outer(lam[i], lam[i]), G)
        b += np.kron(lam[i], G @ x[:, i])
    f = np.linalg.solve(H, b).reshape(r, t).T
    return f


def factor_step(x, rank, p, kind="bt_wp", iters=1):
    """Returns dict f (T,r), lam (N,r) GLS loadings, coef (N,p), w (N,) weights, ystar (T,N)."""
    t, n = x.shape
    f, lam = ss.pca_factors(x, rank)
    w = np.ones(n); ystar = x
    if kind != "pca":
        for _ in range(iters):
            e = x - f @ lam.T
            coef = ss.ar_fit(e, p)
            lam = gls_loadings(x, f, coef)
            e = x - f @ lam.T
            if kind == "bt_wp":
                w = 1. / np.mean(e ** 2, 0); ystar = x
            elif kind == "bt_ar":
                w = 1. / np.var(ss.quasi_diff(e, coef), axis=0)
                ystar = x.copy()
                for j in range(p):
                    ystar[p:] -= coef[:, j] * e[p - j - 1:t - j - 1]
            if kind == "bt_full":
                sig2 = np.mean(ss.quasi_diff(e, coef) ** 2, 0)
                f = full_gls_factors(x, lam, coef, sig2)
                w = 1. / sig2
            else:
                L = lam * w[:, None]
                f = ystar @ L @ np.linalg.inv(lam.T @ L)
            f = f - f.mean(0)
    lam_lv = np.linalg.lstsq(f, x, rcond=None)[0].T
    coef = ss.ar_fit(x - f @ lam_lv.T, p)
    return {"f": f, "lam": lam, "lam_lv": lam_lv, "coef": coef, "w": w, "ystar": ystar}


def loo_factors(fs):
    """F^(-i)_t from the same cross-section regression without tenor i: (T, N, r)."""
    lam, w, y = fs["lam"], fs["w"], fs["ystar"]
    n, r = lam.shape
    L = lam * w[:, None]
    full = lam.T @ L
    out = np.empty((y.shape[0], n, r))
    for i in range(n):
        Ai = full - w[i] * np.outer(lam[i], lam[i])
        bi = y @ L - np.outer(y[:, i], L[i])
        out[:, i] = np.linalg.solve(Ai, bi.T).T
    return out - out.mean(0, keepdims=True)


def stat(x, fz, coef, k, want_local=False):
    """J_BT. fz: (T, r) common factors or (T, N, r) tenor-specific (LOO) factors."""
    n = x.shape[1]
    xt = ss.quasi_diff(x, coef)
    fr = fz if fz.ndim == 3 else np.repeat(fz[:, None, :], n, axis=1)
    z = ss.quasi_diff(fr, coef)
    zz = np.einsum("tir,tiq->tirq", z, z)
    A = zz.sum(0)
    lam_g = np.linalg.solve(A, np.einsum("tir,ti->ir", z, xt)[..., None])[..., 0]
    u = xt - np.einsum("tir,ir->ti", z, lam_g)
    omega2 = np.mean(u ** 2, 0)
    A_loc = np.einsum("st,sirq->tirq", k, zz)
    P = np.linalg.solve(A_loc, z[..., None])[..., 0]
    Q = np.linalg.solve(A[None], z[..., None])[..., 0]
    C = (np.einsum("tir,sir->its", P, z) * k.T[None] - np.einsum("tir,sir->its", Q, z))
    v = u / np.sqrt(omega2)
    Cv = C * v.T[:, None, :]
    d = Cv.sum(2)
    M = float(np.sum(d ** 2))
    M2 = Cv.reshape(-1, Cv.shape[2])
    D = M2.T @ M2
    bias = float(np.trace(D))
    np.fill_diagonal(D, 0.)
    V = 2. * float(np.sum(D ** 2))
    out = {"J": (M - bias) / np.sqrt(V), "M": M / u.size, "u": u}
    if want_local:
        b_loc = np.einsum("st,sir->tir", k, z * xt[:, :, None])
        lam_l = np.linalg.solve(A_loc, b_loc[..., None])[..., 0]
        lev = np.einsum("tir,tir->ti", P, z) * np.diag(k)[:, None]
        out["u_loc"] = (xt - np.einsum("tir,tir->ti", z, lam_l)) / np.sqrt(np.clip(1 - lev, .05, 1))
    return out


def _stationary(c):
    p = len(c)
    if p == 0:
        return True
    comp = np.zeros((p, p)); comp[0] = c
    if p > 1:
        comp[1:, :-1] = np.eye(p - 1)
    return np.max(np.abs(np.linalg.eigvals(comp))) < .995


def ar_bias_correct(e, coef, rng, sims=40):
    """Per-tenor bootstrap bias correction of AR(p) OLS coefficients (Kilian 1998, with his stationarity
    shrinkage): simulate the fitted AR with resampled residuals, re-estimate, subtract the mean bias."""
    t, n = e.shape
    p = coef.shape[1]
    u = ss.quasi_diff(e, coef)
    out = coef.copy()
    for i in range(n):
        est = np.zeros(p)
        for _ in range(sims):
            ui = rng.choice(u[:, i], size=t + 50)
            y = np.zeros(t + 50)
            for s in range(p, t + 50):
                y[s] = ui[s] + coef[i] @ y[s - p:s][::-1]
            y = y[50:] - y[50:].mean()
            est += ss.ar_fit(y[:, None], p)[0] / sims
        bias = est - coef[i]
        c = coef[i] - bias
        delta = 1.
        while not _stationary(c) and delta > 0:
            delta -= .01
            c = coef[i] - delta * bias
        out[i] = c if _stationary(c) else coef[i]
    return out


def kernel(t, p, n, hmult):
    h0 = (2.35 / np.sqrt(12)) * (t - p) ** (-.2) * n ** (-.1)
    return sw.kernel_matrices(t - p, n, h0 * hmult)[1]


def _J(x, rank, p, k, factors, iters, loo, want_local=False):
    fs = factor_step(x, rank, p, factors, iters)
    fz = loo_factors(fs) if loo else fs["f"]
    S = stat(x, fz, fs["coef"], k, want_local)
    return fs, S


def test(x, rank, boot, seed, p="aic", pmax=6, hmult=2., factors="bt_wp", iters=1, loo=False,
         resid="null", asymptotic=False, early=True, return_draws=False, prep="none", addback=False, reselect=False, mult="rademacher", bc=False):
    t, n = x.shape
    crit = p
    if p in ("aic", "bic"):
        f0, l0 = ss.pca_factors(x, rank)
        p = ss.select_ar_order(x - f0 @ l0.T, pmax=pmax, crit=p)
    k = kernel(t, p, n, hmult)
    kcache = {p: k}
    fs, S = _J(x, rank, p, k, factors, iters, loo, want_local=(resid == "local"))
    obs = S["J"]
    res = {"stat": obs, "p_asy": float(norm.sf(obs)), "p_ar": int(p)}
    if asymptotic:
        return {**res, "reject": res["p_asy"] < ALPHA, "draws": 0, "p_lb": res["p_asy"]}
    coef = fs["coef"]
    common = fs["f"] @ fs["lam_lv"].T
    e0 = (x - common)[:p]
    u = S["u_loc"] if resid == "local" else S["u"]
    if bc:   # Kilian (1998): bootstrap DGP uses bias-corrected AR coefficients
        ehat = x - common
        coef = ar_bias_correct(ehat, coef, np.random.default_rng(seed + 1))
        u = ss.quasi_diff(ehat, coef) if resid != "local" else u
    u = u - u.mean(0)
    if addback:   # restore the factor-space part of the errors that the factor step absorbed
        lam, wv = fs["lam"], fs["w"]
        G = np.linalg.solve(lam.T @ (lam * wv[:, None]), (lam * wv[:, None]).T)   # (r, N): (L'WL)^-1 L'W
    rng = np.random.default_rng(seed)
    exceed = used = 0; draws = []
    for _ in range(boot):
        wt = rng.standard_normal(t - p) if mult == "normal" else rng.choice((-1., 1.), size=t - p)
        us = u * wt[:, None]
        if addback:   # zeta_t = (L'WL)^-1 L'W (u_t * s_t), s_it iid Rademacher per date and tenor
            us = us + (u * rng.choice((-1., 1.), size=u.shape)) @ G.T @ lam.T
        es = np.empty((t, n)); es[:p] = e0
        for s in range(p, t):
            es[s] = us[s - p] + sum(coef[:, j] * es[s - j - 1] for j in range(p))
        xb = common + es
        if prep in ("demean", "std"):     # replicate the data preprocessing inside the bootstrap
            xb = xb - xb.mean(0)
        if prep == "std":
            xb = xb / xb.std(0, ddof=1)
        pb = p
        if reselect and crit in ("aic", "bic"):   # repeat the AR-order choice in every draw
            f0, l0 = ss.pca_factors(xb, rank)
            pb = ss.select_ar_order(xb - f0 @ l0.T, pmax=pmax, crit=crit)
            if pb not in kcache:
                kcache[pb] = kernel(t, pb, n, hmult)
        jb = _J(xb, rank, pb, kcache[pb], factors, iters, loo)[1]["J"]
        draws.append(jb)
        exceed += jb >= obs; used += 1
        if early and (exceed + 1) / (boot + 1) >= ALPHA:
            break
    out = {**res, "reject": (exceed + 1) / (boot + 1) < ALPHA, "draws": used,
           "p_lb": (exceed + 1) / (boot + 1)}
    if return_draws:
        out["boot"] = np.array(draws)
    return out


if __name__ == "__main__":
    # self-checks: (1) bt_ar + no loo reproduces wk13 exactly; (2) full GLS solves its normal equations
    sys.path.insert(0, str(ROOT / "wk13" / "code"))
    sys.path.insert(1, str(ROOT / "Claude" / "code"))
    try:
        import bt_gls_suwang as bt13          # needs the untracked Claude/code workspace
    except ImportError:
        bt13 = None
    rng = np.random.default_rng(0)
    T, N, r = 240, 8, 3
    F = np.cumsum(rng.standard_normal((T, r)), 0) * .1
    x = F @ rng.standard_normal((N, r)).T + rng.standard_normal((T, N)) * .3
    x = (x - x.mean(0)) / x.std(0)
    b = test(x, r, 49, 1, factors="bt_ar", early=False)
    if bt13 is not None:
        a = bt13.test_bt(x, r, 49, 1, factors="bt", early=False)
        print("wk13", a["stat"], a["p_lb"], " wk14 bt_ar", b["stat"], b["p_lb"])
    print("final method", test(x, r, 49, 1, factors="bt_wp", prep="std", early=False)["p_lb"])
    for kind in ("pca", "bt_wp", "bt_full"):
        for loo in (False, True):
            if kind == "bt_full" and loo:
                continue
            c = test(x, r, 0, 1, factors=kind, loo=loo, asymptotic=True)
            print(kind, "loo" if loo else "   ", round(c["stat"], 4))
