"""Layered extensions of the Peng-Su-Yan (2025) test.

PSY0   original: global PCA residuals, cross-sectional sum, Bartlett HAC with l = ceil(.75 T^{1/3}).
PSY-l  same, HAC lag matched to the smoothing window: l = floor(T h).
PSY-G  GLS (Breitung-Tenhofen style) residuals: per-series AR(p_i) fitted to the PCA residual,
       series and factors quasi-differenced with rho_i(L), then OLS of x~_i on F~_i -> v_i (~ white under H0).
       Statistic on the cross-sectional sum s_t = sum_i v_it with finite-sample centering/scaling:
         Q = s'As,  A = K_h/T',  E Q ~ tr(A M) 1'S1,  Var Q ~ 2 tr((A M)^2) (1'S1)^2,
       M = I - P_F (projection on the filtered factors, common approximation), S = V'V/(T'-r-p).
PSY-GT GLS residuals, trace aggregation (sum over maturities of own quadratic forms):
         Q = sum_i v_i'A v_i,  E Q ~ tr(A M) tr(S),  Var Q ~ 2 tr((A M)^2) ||S||_F^2.
       Each maturity keeps its own signal, so loading changes that cancel in sum_i do not vanish.
"""
import numpy as np
from psy import bartlett, residuals, lrv_bartlett, NU0


def kern(T, h):
    t = np.arange(T)
    return bartlett((t[:, None] - t[None, :]) / (T * h))


def pca(X, r):
    T = X.shape[0]
    U, S, Vt = np.linalg.svd(X, full_matrices=False)
    F = np.sqrt(T) * U[:, :r]
    return F, X.T @ F / T


def psy_l(X, r, h=None, l="pa"):
    T, N = X.shape
    h = (T * N) ** (-0.2) if h is None else h
    l = int(np.ceil(0.75 * T ** (1 / 3))) if l == "pa" else max(1, int(T * h))
    eps = residuals(X, r).sum(1) / np.sqrt(N)
    Q = eps @ kern(T, h) @ eps / T
    v = lrv_bartlett(eps, l)
    return (Q - v) / (np.sqrt(2 * NU0 * h) * v)


BIAS_CORRECT = True


def bc(c, T):
    """Small-sample AR bias correction: Kendall (1954) for AR(1); Shaman-Stine (1988) for AR(2)."""
    if len(c) == 1:
        return np.array([min(c[0] + (1 + 3 * c[0]) / T, .995)])
    if len(c) == 2:
        return np.array([c[0] + (1 + c[0] + c[1]) / T, c[1] + (2 + 4 * c[1]) / T])
    return c


def ar_bic(e, pmax):
    T = len(e); best = (np.log(e @ e / T), 0, np.zeros(0))
    for p in range(1, pmax + 1):
        Y = e[pmax:]; Z = np.column_stack([e[pmax - j:T - j] for j in range(1, p + 1)])
        c = np.linalg.lstsq(Z, Y, rcond=None)[0]; u = Y - Z @ c
        b = np.log(u @ u / len(Y)) + p * np.log(len(Y)) / len(Y)
        if b < best[0]:
            best = (b, p, c)
    return bc(best[2], T) if BIAS_CORRECT else best[2]


def qdiff(a, c, pmax):
    T = a.shape[0]; out = a[pmax:].copy()
    for j, cj in enumerate(c, 1):
        out -= cj * a[pmax - j:T - j]
    return out


def gls_resid(X, r, pmax=4):
    T, N = X.shape
    F, L = pca(X, r)
    E = X - F @ L.T
    V = np.empty((T - pmax, N)); ps = []
    for i in range(N):
        c = ar_bic(E[:, i], pmax); ps.append(len(c))
        xt = qdiff(X[:, i], c, pmax); Ft = qdiff(F, c, pmax)
        b = np.linalg.lstsq(Ft, xt, rcond=None)[0]
        V[:, i] = xt - Ft @ b
    Fq = F[pmax:]
    return V, Fq, np.mean(ps)


def psy_gls(X, r, h=None, pmax=4, agg="sum"):
    """Statistic uses B = K_h - W_l (PSY's own contrast) on GLS residuals, centred by tr(BM) S."""
    T, N = X.shape
    h = (T * N) ** (-0.2) if h is None else h
    V, Fq, pbar = gls_resid(X, r, pmax)
    Tq = V.shape[0]
    l = int(np.ceil(0.75 * Tq ** (1 / 3)))
    t = np.arange(Tq); W = np.clip(1 - np.abs(t[:, None] - t[None, :]) / (l + 1), 0, None)
    A = (kern(Tq, h) - W) / Tq          # PSY contrast: long-window kernel form minus short-lag HAC
    M = np.eye(Tq) - Fq @ np.linalg.solve(Fq.T @ Fq, Fq.T)
    AM = A @ M; trAM = np.trace(AM); trAM2 = np.sum(AM * AM.T)
    S = V.T @ V / (Tq - r - pbar)
    if agg == "sum":
        s = V.sum(1); w = S.sum()
        return (s @ A @ s - trAM * w) / (np.sqrt(2 * trAM2) * w)
    q = np.einsum("ti,ts,si->", V, A, V)
    return (q - trAM * np.trace(S)) / (np.sqrt(2 * trAM2) * np.sqrt(np.sum(S * S)))


def all_stats(X, r):
    return dict(PSY0=psy_l(X, r, l="pa"), PSYl=psy_l(X, r, l="match"),
                PSYG=psy_gls(X, r, agg="sum"), PSYGT=psy_gls(X, r, agg="trace"))
