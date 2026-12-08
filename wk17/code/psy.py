"""Peng, Su and Yan (2025, JoE) residual-based test for constant factor loadings.

Statistic: global PCA (no demeaning) with r factors, residuals E (T x N),
cross-sectional sum s_t = sum_i e_it, eps_t = s_t / sqrt(N).
    Q   = T^{-1} sum_{t,s} K((t-s)/(T h)) eps_t eps_s      (= T N h * L_NT)
    LRV = Bartlett HAC of eps_t, lag l = ceil(0.75 T^{1/3})
    Z   = (Q - LRV) / (sqrt(2 nu0 h) * LRV)                 -> N(0,1) under H0
K is the Bartlett kernel (nu0 = 2/3); h = (T N)^{-1/5} by default.
Critical values: N(0,1) or simulated (PSY Section 3.5): x*_it = lam*_i' f*_t + e*_it,
all iid N(0,1), same (T, N, r, h, l).
"""
import numpy as np

NU0 = 2.0 / 3.0


def bartlett(u):
    return np.clip(1.0 - np.abs(u), 0.0, None)


def residuals(X, r, demean=False):
    X = np.asarray(X, float)
    if demean:
        X = X - X.mean(0)
    T = X.shape[0]
    if r == 0:
        return X
    # eigenvectors of X X' (T x T) scaled so F'F/T = I
    U, S, Vt = np.linalg.svd(X, full_matrices=False)
    F = np.sqrt(T) * U[:, :r]
    return X - F @ (F.T @ X) / T


def lrv_bartlett(e, l):
    T = len(e)
    v = e @ e / T
    for k in range(1, l + 1):
        v += 2 * (1 - k / (l + 1)) * (e[k:] @ e[:-k]) / T
    return v


def psy_stat(X, r, h=None, l=None, demean=False):
    T, N = X.shape
    h = (T * N) ** (-0.2) if h is None else h
    l = int(np.ceil(0.75 * T ** (1 / 3))) if l is None else l
    E = residuals(X, r, demean)
    eps = E.sum(1) / np.sqrt(N)
    t = np.arange(T)
    K = bartlett((t[:, None] - t[None, :]) / (T * h))
    Q = eps @ K @ eps / T
    lrv = lrv_bartlett(eps, l)
    return (Q - lrv) / (np.sqrt(2 * NU0 * h) * lrv)


def simulated_cv(T, N, r, B=999, h=None, l=None, alpha=(0.10, 0.05, 0.01), seed=0, demean=False):
    rng = np.random.default_rng(seed)
    z = np.empty(B)
    for b in range(B):
        X = rng.standard_normal((T, r)) @ rng.standard_normal((r, N)) + rng.standard_normal((T, N))
        z[b] = psy_stat(X, r, h, l, demean)
    return z


def psy_test(X, r, B=999, h=None, l=None, seed=0, demean=False, null_draws=None):
    T, N = X.shape
    z = psy_stat(X, r, h, l, demean)
    if null_draws is None:
        null_draws = simulated_cv(T, N, r, B, h, l, seed=seed, demean=demean)
    from scipy.stats import norm
    return dict(stat=z, p_norm=1 - norm.cdf(z), p_sim=(1 + np.sum(null_draws >= z)) / (1 + len(null_draws)))
