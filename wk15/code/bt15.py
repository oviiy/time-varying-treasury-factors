"""wk15: BT-GLS J with a finite-sample (leverage) centering correction.

Same estimator as wk14 (bt14.test with factors="bt_wp", prep="std"): BT two-step GLS
(PC start -> per-series AR(p) quasi-differenced OLS loadings -> 1/omega_i^2-weighted
cross-section factors), then the GLS-form Su-Wang statistic

    M = sum_i || C^i v_i ||^2 ,   C^i_ts = z_it'(A_it^-1 k_st - A_i^-1) z_is ,
    J  = (M - tr D) / sqrt(2 sum_{s!=r} D_sr^2),   D_sr = sum_i W^i_sr v_is v_ir,  W^i = C^i'C^i.

wk15 finding: tr D uses squared *residuals* v_hat (from the global GLS fit and from the
estimated AR filter), whose expectation is smaller than that of the innovations.  Under
homoskedastic m.d.s. innovations

    E[M - tr D] ~= sum_i { sum_s W^i_ss P^i_X,ss  -  tr(W^i P^i_E) } ,

with P_X the hat matrix of the regressors [z_i, e_i,-1..-p] and P_E that of the AR lags.
The term is O(N^{1/2} T^{-1} h^{-1/2}) relative to the standard deviation: negligible only if
N/(T^2 h) -> 0, and visibly non-zero in Su-Wang's designs (about +0.3..0.6 at N = T = 100..200).
The corrected statistic subtracts its plug-in estimate:

    J_c = (M - B_c) / sqrt(V),   B_c = sum_i [ sum_s W^i_ss v_is^2 / (1 - P^i_X,ss) - s_i^2 tr(W^i P^i_E) ],

s_i^2 = sum_s v_is^2/(T-p-r-p).  Everything else (factor step, bootstrap) is unchanged.
"""
from __future__ import annotations
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import numpy as np
from scipy.stats import norm
import bt14
import serial_suwang as ss

ALPHA = .05


def lagmat(e, p):
    """(T-p, N, p) matrix of lags e_{t-1..t-p} aligned with quasi_diff rows."""
    t = e.shape[0]
    return np.stack([e[p - j - 1:t - j - 1] for j in range(p)], axis=-1)


def stat(x, f, coef, k, ehat):
    """Returns J (wk14, uncorrected) and Jc (leverage-centred). f: (T, r) factors."""
    n = x.shape[1]
    p = coef.shape[1]
    xt = ss.quasi_diff(x, coef)
    z = ss.quasi_diff(np.repeat(f[:, None, :], n, axis=1), coef)          # (T', N, r)
    zz = np.einsum("tir,tiq->tirq", z, z)
    A = zz.sum(0)
    lam_g = np.linalg.solve(A, np.einsum("tir,ti->ir", z, xt)[..., None])[..., 0]
    u = xt - np.einsum("tir,ir->ti", z, lam_g)
    tp = u.shape[0]
    omega2 = np.mean(u ** 2, 0)
    A_loc = np.einsum("st,sirq->tirq", k, zz)
    P = np.linalg.solve(A_loc, z[..., None])[..., 0]
    Q = np.linalg.solve(A[None], z[..., None])[..., 0]
    C = (np.einsum("tir,sir->its", P, z) * k.T[None] - np.einsum("tir,sir->its", Q, z))   # (N, T', T')
    v = u / np.sqrt(omega2)
    Cv = C * v.T[:, None, :]
    M = float(np.sum(Cv.sum(2) ** 2))
    M2 = Cv.reshape(-1, tp)
    D = M2.T @ M2
    trD = float(np.trace(D))
    np.fill_diagonal(D, 0.)
    V = 2. * float(np.sum(D ** 2))
    # ---- leverage centring
    Wd = np.einsum("its,its->is", C, C)                                   # W^i_ss  (N, T')
    E = lagmat(ehat, p)                                                    # (T', N, p)
    X = np.concatenate([z, E], axis=2)                                     # (T', N, r+p)
    XtX = np.einsum("tik,til->ikl", X, X)
    hX = np.einsum("tik,tik->ti", X, np.linalg.solve(XtX[None], X[..., None])[..., 0])   # P_X,ss
    EtE = np.einsum("tik,til->ikl", E, E)
    L = np.linalg.cholesky(np.linalg.inv(EtE))                             # (N, p, p): E L orthonormal cols
    Et = np.einsum("tik,ikl->til", E, L)                                   # (T', N, p)
    CE = np.einsum("its,sil->itl", C, Et)                                  # C^i Etilde_i
    trWPE = np.einsum("itl,itl->i", CE, CE)
    dof = tp - z.shape[2] - 2 * p
    s2 = np.sum(v ** 2, 0) / max(dof, 1)
    Bc = float(np.sum(Wd * v.T ** 2 / np.clip(1 - hX.T, .05, 1)) - np.sum(s2 * trWPE))
    return {"J": (M - trD) / np.sqrt(V), "Jc": (M - Bc) / np.sqrt(V), "u": u,
            "M": M, "trD": trD, "Bc": Bc, "V": V}


def _J(x, rank, p, k):
    fs = bt14.factor_step(x, rank, p, "bt_wp", 1)
    ehat = x - fs["f"] @ fs["lam_lv"].T
    return fs, stat(x, fs["f"], fs["coef"], k, ehat)


def test(x, rank, boot=199, seed=1, p="aic", pmax=6, hmult=2., early=True, prep="std",
         which=("J", "Jc"), return_draws=False):
    """Final method. x: (T, N) panel already demeaned/standardised like the data (prep is
    applied again inside every bootstrap draw).  Returns stats, N(0,1) p-values and wild sieve
    bootstrap p-values for J (wk14) and Jc (wk15)."""
    t, n = x.shape
    if p in ("aic", "bic"):
        f0, l0 = ss.pca_factors(x, rank)
        p = ss.select_ar_order(x - f0 @ l0.T, pmax=pmax, crit=p)
    k = bt14.kernel(t, p, n, hmult)
    fs, S = _J(x, rank, p, k)
    res = {"p_ar": int(p)}
    for w in which:
        res[w] = float(S[w]); res["pasy_" + w] = float(norm.sf(S[w]))
    if boot <= 0:
        return res
    coef = fs["coef"]
    common = fs["f"] @ fs["lam_lv"].T
    e0 = (x - common)[:p]
    u = S["u"] - S["u"].mean(0)
    rng = np.random.default_rng(seed)
    exceed = {w: 0 for w in which}; used = 0; draws = {w: [] for w in which}
    for _ in range(boot):
        wt = rng.choice((-1., 1.), size=t - p)
        us = u * wt[:, None]
        es = np.empty((t, n)); es[:p] = e0
        for s in range(p, t):
            es[s] = us[s - p] + sum(coef[:, j] * es[s - j - 1] for j in range(p))
        xb = common + es
        if prep in ("demean", "std"):
            xb = xb - xb.mean(0)
        if prep == "std":
            xb = xb / xb.std(0, ddof=1)
        Sb = _J(xb, rank, p, k)[1]
        used += 1
        for w in which:
            draws[w].append(Sb[w]); exceed[w] += Sb[w] >= S[w]
        if early and all((exceed[w] + 1) / (boot + 1) >= ALPHA for w in which):
            break
    for w in which:
        res["pboot_" + w] = (exceed[w] + 1) / (boot + 1)
        res["rej_" + w] = res["pboot_" + w] < ALPHA
    res["draws"] = used
    if return_draws:
        res["boot"] = {w: np.array(d) for w, d in draws.items()}
    return res


if __name__ == "__main__":
    # self-check: J equals wk14's bt14 statistic exactly
    rng = np.random.default_rng(0)
    T, N, r = 240, 17, 3
    F = np.cumsum(rng.standard_normal((T, r)), 0) * .1
    x = F @ rng.standard_normal((N, r)).T + rng.standard_normal((T, N)) * .3
    x = (x - x.mean(0)) / x.std(0, ddof=1)
    a = bt14.test(x, r, 0, 1, factors="bt_wp", asymptotic=True)
    b = test(x, r, 0)
    print("wk14 J", a["stat"], " wk15 J", b["J"], " Jc", b["Jc"], " equal:", abs(a["stat"] - b["J"]) < 1e-10)
