"""Fast PSY statistic for several HAC lags at once (same formula as wk17 psy.py).
Z(l) = (Q - LRV_l) / (sqrt(2 nu0 h) LRV_l),  Q = eps' K_{Th} eps / T,  eps = sum_i e_it / sqrt(N)."""
import numpy as np
from psy import residuals, NU0

_K = {}


def kern(T, h):
    key = (T, round(h, 10))
    if key not in _K:
        t = np.arange(T)
        _K[key] = np.clip(1 - np.abs(t[:, None] - t[None, :]) / (T * h), 0, None)
    return _K[key]


def pa_lag(T):
    return int(np.ceil(0.75 * T ** (1 / 3)))


def andrews_lag(e):
    """Andrews (1991) AR(1) plug-in bandwidth for the Bartlett kernel."""
    rho = np.clip(e[1:] @ e[:-1] / (e[:-1] @ e[:-1]), -.97, .97)
    a = 4 * rho ** 2 / ((1 - rho) ** 2 * (1 + rho) ** 2)
    return int(np.ceil(1.1447 * (a * len(e)) ** (1 / 3)))


def nw_lag(e):
    """Newey-West (1994) automatic bandwidth, Bartlett kernel, n = 4(T/100)^{2/9}."""
    T = len(e); n = int(4 * (T / 100) ** (2 / 9))
    g = np.array([e[j:] @ e[:T - j] / T for j in range(n + 1)])
    s0 = g[0] + 2 * g[1:].sum(); s1 = 2 * (np.arange(1, n + 1) * g[1:]).sum()
    gam = 1.1447 * ((s1 / s0) ** 2) ** (1 / 3)
    return int(np.ceil(gam * T ** (1 / 3)))


def stats(X, r, lags, h=None):
    """lags: list of ints or 'pa' / 'and' / 'nw' / 'Th'. Returns array of Z and the lags used."""
    T, N = X.shape
    h = (T * N) ** (-0.2) if h is None else h
    eps = residuals(X, r).sum(1) / np.sqrt(N)
    Q = eps @ kern(T, h) @ eps / T
    g = np.array([eps[k:] @ eps[:T - k] / T for k in range(T)])
    out, used = [], []
    for l in lags:
        l = {"pa": pa_lag(T), "and": andrews_lag(eps), "nw": nw_lag(eps), "Th": int(T * h)}.get(l, l)
        l = int(min(max(l, 1), T - 1))
        k = np.arange(1, l + 1)
        v = g[0] + 2 * np.sum((1 - k / (l + 1)) * g[1:l + 1])
        out.append((Q - v) / (np.sqrt(2 * NU0 * h) * v)); used.append(l)
    return np.array(out), np.array(used)


def stats_trace(X, r, lags, h=None):
    """Per-maturity PSY ratios, averaged: Z_i(l) = (Q_i - LRV_i,l)/(sqrt(2 nu0 h) LRV_i,l), stat = mean_i Z_i.
    Each maturity keeps its own low-frequency signal, so loading changes cannot cancel across maturities."""
    T, N = X.shape
    h = (T * N) ** (-0.2) if h is None else h
    E = residuals(X, r)
    Q = np.einsum("ti,ts,si->i", E, kern(T, h), E) / T
    lmax = int(max([l for l in lags if isinstance(l, (int, np.integer))] + [pa_lag(T), int(T * h)]))
    G = np.array([np.einsum("ti,ti->i", E[k:], E[:T - k]) / T for k in range(lmax + 1)])   # (lmax+1, N)
    out = []
    for l in lags:
        l = {"pa": pa_lag(T), "Th": int(T * h)}.get(l, l)
        k = np.arange(1, l + 1)
        v = G[0] + 2 * ((1 - k / (l + 1))[:, None] * G[1:l + 1]).sum(0)
        out.append(np.mean((Q - v) / (np.sqrt(2 * NU0 * h) * v)))
    return np.array(out)


def _ratio_cols(S, h, lags):
    """PSY ratio (Q - LRV_l)/(sqrt(2 nu0 h) LRV_l) for each column of S (T x m); returns (len(lags), m)."""
    T = S.shape[0]
    Q = np.einsum("ti,ts,si->i", S, kern(T, h), S) / T
    ls = [{"pa": pa_lag(T), "Th": int(T * h)}.get(l, l) for l in lags]
    G = np.array([np.einsum("ti,ti->i", S[k:], S[:T - k]) / T for k in range(max(ls) + 1)])
    out = []
    for l in ls:
        k = np.arange(1, l + 1)
        v = G[0] + 2 * ((1 - k / (l + 1))[:, None] * G[1:l + 1]).sum(0)
        out.append((Q - v) / (np.sqrt(2 * NU0 * h) * v))
    return np.array(out)


def stats_score(X, r, lags, h=None):
    """PSY's kernel contrast applied to the score xi_ikt = f_kt e_it (local factor-residual covariance).
    Under H0 sum_t f_kt e_it = 0 and local averages are noise; a loading change makes the local average shift.
    Returns two aggregations: 'ssum' = mean_k Z(N^{-1/2} sum_i xi_ik), 'strace' = mean_{i,k} Z(xi_ik)."""
    T, N = X.shape
    h = (T * N) ** (-0.2) if h is None else h
    U, S, Vt = np.linalg.svd(X, full_matrices=False)
    F = np.sqrt(T) * U[:, :r]
    E = X - F @ (F.T @ X) / T
    XI = (F[:, :, None] * E[:, None, :])          # T x r x N
    zs = _ratio_cols(XI.sum(2) / np.sqrt(N), h, lags).mean(1)
    zt = _ratio_cols(XI.reshape(T, r * N), h, lags).mean(1)
    return np.r_[zs, zt]
