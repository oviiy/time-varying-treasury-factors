"""Core routines to replicate JKV (2014) JAE 29(1), 65-90.

Models implemented:
  * DFM     - unrestricted dynamic factor model, r=3, VAR(1) factors,
              observation intercept mu, diagonal measurement variance H.
  * SDFM-LR - same as DFM but loadings are natural cubic splines in the
              maturity-row index, with the LR knot set of the published
              Table II (used for Section 3.6 forecasting).
  * DNS     - dynamic Nelson-Siegel in state space form: y = Lambda(lam) f + e,
              f_{t+1} = mu_dyn + Phi f_t + eta.
  * FSN     - functional signal plus noise (spline signal at knots 3/30/120):
              y = W f + e, same VAR(1) with intercept.

The natural cubic spline is evaluated over the maturity-row grid 1..17.  We
verified that this convention reproduces every 'interpolated' entry in Table II
to within rounding (<= 0.001) for the published knot values.
"""

from __future__ import annotations

import os
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.linalg import solve_discrete_lyapunov, cho_factor, cho_solve


DATA_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "UnsmFB_70-09.csv"
)
EXT_DATA_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "UnsmFB_GSW_70-2608.csv",
)

MATURITIES = np.array(
    [3, 6, 9, 12, 15, 18, 21, 24, 30, 36, 48, 60, 72, 84, 96, 108, 120],
    dtype=float,
)
N = len(MATURITIES)
R_FACTORS = 3

# Identification restrictions (14): rows for maturities 3, 30 and 120 months.
FIXED_ROW_0 = np.array([0, 8, 16], dtype=int)
FIXED_VALUES = np.array(
    [
        [1.0, 1.0, 0.0],
        [1.0, 0.5, 1.0],
        [1.0, 0.0, 0.0],
    ]
)

# LR knot set recovered from Table II (SDFM columns). 0-based row indices.
LR_KNOTS = {
    0: np.array([0, 2, 3, 6, 8, 9, 11, 16], dtype=int),   # factor 1 (level)
    1: np.array([0, 3, 5, 6, 7, 8, 9, 10, 11, 14, 16], dtype=int),  # slope
    2: np.array([0, 3, 4, 7, 8, 11, 12, 14, 15, 16], dtype=int),    # curvature
}

# Fixed knot positions (restrictions (14)) within each factor's knot vector.
FIXED_KNOT_ROW0 = np.array([0, 8, 16], dtype=int)


def load_yields(path=DATA_PATH):
    """Return (maturities, yearmonth list, Y matrix n x N)."""
    delimiter = "," if str(path).lower().endswith(".csv") else None
    raw = np.loadtxt(path, skiprows=1, delimiter=delimiter)
    dates = raw[:, 0].astype(int)
    y = raw[:, 1:]
    ymd = dates // 100  # YYYYMM
    return MATURITIES, ymd, y


def natural_spline_matrix(n_points=17, knot_rows_0=None):
    """Weights mapping knot coefficients to all grid rows.

    M[j, m] = value at grid row j of the natural cubic spline that equals the
    m-th unit vector at the knots.  Grid is the equally spaced row index.
    """
    x_all = np.arange(1, n_points + 1, dtype=float)
    knot_rows_0 = np.asarray(knot_rows_0)
    x_knot = knot_rows_0.astype(float) + 1.0
    k = len(x_knot)
    M = np.zeros((n_points, k))
    for m in range(k):
        e = np.zeros(k)
        e[m] = 1.0
        cs = CubicSpline(x_knot, e, bc_type="natural")
        M[:, m] = cs(x_all)
    return M


def natural_spline_matrix_on_grid(x_all, x_knots):
    """Same basis as natural_spline_matrix but on an arbitrary x-grid."""
    x_all = np.asarray(x_all, dtype=float)
    x_knots = np.asarray(x_knots, dtype=float)
    k = len(x_knots)
    M = np.zeros((len(x_all), k))
    for m in range(k):
        e = np.zeros(k)
        e[m] = 1.0
        cs = CubicSpline(x_knots, e, bc_type="natural")
        M[:, m] = cs(x_all)
    return M


def _sdfm_lambda_structure():
    """Return full knot rows, fixed values and free parameter bookkeeping."""
    knot_rows = {}
    fixed_val_by_factor = {}
    free_list = []  # (factor, position within knot vector)
    for j in range(R_FACTORS):
        krows = np.asarray(LR_KNOTS[j], dtype=int)
        knot_rows[j] = krows
        vals = np.zeros(len(krows))
        fixed_vals = FIXED_VALUES[:, j]
        fixed_pos = []
        for fp, fr in enumerate(FIXED_ROW_0):
            pos = np.where(krows == fr)[0]
            assert len(pos) == 1, (j, fr, krows)
            fixed_pos.append(int(pos[0]))
            vals[pos[0]] = fixed_vals[fp]
        fixed_val_by_factor[j] = (fixed_pos, vals)
        for pos in range(len(krows)):
            if pos in fixed_pos:
                continue
            free_list.append((j, pos))
    return knot_rows, fixed_val_by_factor, free_list


KNOT_ROWS, FIXED_VAL_BY_FACTOR, SDFM_FREE_LIST = _sdfm_lambda_structure()

# 0-based rows that are fixed for the unrestricted DFM.
DFM_FREE_CELLS = [
    (i, j)
    for j in range(R_FACTORS)
    for i in range(N)
    if i not in set(FIXED_ROW_0.tolist())
]


def _q_from_chol_params(qpar):
    """6 free parameters -> 3x3 PSD Q."""
    L = np.zeros((3, 3))
    L[0, 0] = np.exp(qpar[0])
    L[1, 0] = qpar[1]
    L[1, 1] = np.exp(qpar[2])
    L[2, 0] = qpar[3]
    L[2, 1] = qpar[4]
    L[2, 2] = np.exp(qpar[5])
    return L @ L.T


def _q_to_chol_params(Q):
    L = np.linalg.cholesky(Q)
    return np.array(
        [
            np.log(L[0, 0]),
            L[1, 0],
            np.log(L[1, 1]),
            L[2, 0],
            L[2, 1],
            np.log(L[2, 2]),
        ]
    )


def param_counts(model):
    if model == "dfm":
        return 17 + 42 + 17 + 9 + 6
    if model == "sdfm":
        return 17 + 20 + 17 + 9 + 6
    if model == "dns":
        return 3 + 17 + 9 + 6 + 1
    if model == "fsn":
        return 3 + 17 + 9 + 6
    raise ValueError(model)


def build_system(theta, model, knot_rows=None):
    """Translate the free parameter vector into system matrices."""
    r = R_FACTORS
    if model in ("dfm", "sdfm"):
        mu = theta[:N]
        nlam = 42 if model == "dfm" else 20
        lam = theta[N : N + nlam]
        lh = theta[N + nlam : N + nlam + N]
        phi = theta[N + nlam + N : N + nlam + N + 9].reshape(3, 3)
        qpar = theta[N + nlam + N + 9 :]
        h = np.exp(lh)
        Q = _q_from_chol_params(qpar)
        if model == "dfm":
            Lambda = np.zeros((N, r))
            Lambda[FIXED_ROW_0, :] = FIXED_VALUES
            k = 0
            for (i, j) in DFM_FREE_CELLS:
                Lambda[i, j] = lam[k]
                k += 1
            assert k == len(lam)
        else:
            Lambda = build_sdfm_lambda(lam)
        return {
            "mu": mu,
            "Lambda": Lambda,
            "h": h,
            "Phi": phi,
            "Q": Q,
            "mu_dyn": np.zeros(r),
        }
    if model == "dns":
        mu_dyn = theta[:r]
        lh = theta[r : r + N]
        phi = theta[r + N : r + N + 9].reshape(3, 3)
        qpar = theta[r + N + 9 : r + N + 9 + 6]
        lam_ns = theta[-1]
        h = np.exp(lh)
        Q = _q_from_chol_params(qpar)
        tau = MATURITIES
        l_slope = (1.0 - np.exp(-lam_ns * tau)) / (lam_ns * tau)
        l_curv = l_slope - np.exp(-lam_ns * tau)
        Lambda = np.column_stack([np.ones(N), l_slope, l_curv])
        return {
            "mu": np.zeros(N),
            "Lambda": Lambda,
            "h": h,
            "Phi": phi,
            "Q": Q,
            "mu_dyn": mu_dyn,
        }
    if model == "fsn":
        mu_dyn = theta[:r]
        lh = theta[r : r + N]
        phi = theta[r + N : r + N + 9].reshape(3, 3)
        qpar = theta[r + N + 9 :]
        h = np.exp(lh)
        Q = _q_from_chol_params(qpar)
        M = natural_spline_matrix_on_grid(
            MATURITIES, np.array([3.0, 30.0, 120.0])
        )
        return {
            "mu": np.zeros(N),
            "Lambda": M,
            "h": h,
            "Phi": phi,
            "Q": Q,
            "mu_dyn": mu_dyn,
        }
    raise ValueError(model)


def build_sdfm_lambda(lam):
    """lam: 20 free knot coefficients -> full N x 3 loading matrix."""
    Lambda = np.zeros((N, R_FACTORS))
    k = 0
    for j in range(R_FACTORS):
        krows = KNOT_ROWS[j]
        vals = np.zeros(len(krows))
        fixed_pos, fixed_vals = FIXED_VAL_BY_FACTOR[j]
        vals[fixed_pos] = fixed_vals[fixed_pos]
        free_pos = [p for p in range(len(krows)) if p not in fixed_pos]
        for pos in free_pos:
            vals[pos] = lam[k]
            k += 1
        M = natural_spline_matrix(N, krows)
        Lambda[:, j] = M @ vals
    assert k == len(lam)
    return Lambda


def _stationary_init(Phi, Q, mu_dyn=None):
    """Initial state mean/variance of the stationary VAR(1)."""
    Phi = np.asarray(Phi, dtype=float)
    r = Phi.shape[0]
    try:
        P0 = solve_discrete_lyapunov(Phi, Q)
    except Exception:
        return None
    if not np.all(np.isfinite(P0)):
        return None
    if mu_dyn is None:
        m0 = np.zeros(r)
    else:
        m0 = np.linalg.solve(np.eye(r) - Phi, mu_dyn)
    return m0, P0


def kalman_filter(y, system, return_states=False, require_stable=True):
    """Gaussian log-likelihood via the standard Kalman filter.

    Observation: y_t = mu + Lambda f_t + e_t,  e_t ~ N(0, diag(h))
    Transition : f_{t+1} = mu_dyn + Phi f_t + eta_t, eta_t ~ N(0, Q)
    """
    mu = system["mu"]
    Lambda = system["Lambda"]
    h = system["h"]
    Phi = system["Phi"]
    Q = system["Q"]
    mu_dyn = system.get("mu_dyn", np.zeros(3))
    n, Nn = y.shape
    r = Phi.shape[0]

    init = _stationary_init(Phi, Q, mu_dyn)
    if init is None:
        return -np.inf
    a, P = init

    # Cholesky factorisation of P is not required; direct Riccati is fine here.
    ldet_h = np.sum(np.log(h))
    loglik = 0.0
    states = np.zeros((n, r))
    cov_pred = np.zeros((n, r, r))
    try:
        for t in range(n):
            yt = y[t]
            v = yt - mu - Lambda @ a
            F = Lambda @ P @ Lambda.T + np.diag(h)
            c, low = cho_factor(F)
            quad = float(v @ cho_solve((c, low), v))
            loglik += -0.5 * (
                Nn * np.log(2.0 * np.pi) + 2.0 * np.sum(np.log(np.diag(c))) + quad
            )
            K = P @ Lambda.T @ cho_solve((c, low), np.eye(Nn))
            a_f = a + K @ v
            P_f = P - K @ (Lambda @ P)
            states[t] = a_f
            cov_pred[t] = P
            a = mu_dyn + Phi @ a_f
            P = Phi @ P_f @ Phi.T + Q
    except (np.linalg.LinAlgError, ValueError, FloatingPointError):
        if return_states:
            return -np.inf, states
        return -np.inf
    if return_states:
        return loglik, states
    return loglik


def kalman_records(y, system):
    """Run KF and return pre-filter (minus) and filtered (plus) moments."""
    mu = system["mu"]
    Lambda = system["Lambda"]
    h = system["h"]
    Phi = system["Phi"]
    Q = system["Q"]
    mu_dyn = system.get("mu_dyn", np.zeros(3))
    n, _ = y.shape
    r = Phi.shape[0]
    init = _stationary_init(Phi, Q, mu_dyn)
    if init is None:
        return None
    a, P = init
    a_minus = np.zeros((n, r))
    P_minus = np.zeros((n, r, r))
    a_plus = np.zeros((n, r))
    P_plus = np.zeros((n, r, r))
    try:
        for t in range(n):
            yt = y[t]
            v = yt - mu - Lambda @ a
            F = Lambda @ P @ Lambda.T + np.diag(h)
            c, low = cho_factor(F)
            K = P @ Lambda.T @ cho_solve((c, low), np.eye(Lambda.shape[0]))
            a_minus[t] = a
            P_minus[t] = P
            a_f = a + K @ v
            P_f = P - K @ (Lambda @ P)
            a_plus[t] = a_f
            P_plus[t] = P_f
            a = mu_dyn + Phi @ a_f
            P = Phi @ P_f @ Phi.T + Q
    except (np.linalg.LinAlgError, ValueError, FloatingPointError):
        return None
    return a_minus, P_minus, a_plus, P_plus


def kalman_smoother_moments(y, system):
    """Smoothed moments: a_s, V_s, and lag-one covariances Cov(f_{t+1}, f_t)."""
    mu = system["mu"]
    Lambda = system["Lambda"]
    h = system["h"]
    Phi = system["Phi"]
    Q = system["Q"]
    mu_dyn = system.get("mu_dyn", np.zeros(3))
    n, _ = y.shape
    r = Phi.shape[0]
    rec = kalman_records(y, system)
    if rec is None:
        return None
    a_minus, P_minus, a_plus, P_plus = rec

    a_s = np.zeros((n, r))
    V_s = np.zeros((n, r, r))
    a_s[-1] = a_plus[-1]
    V_s[-1] = P_plus[-1]

    # J_t for t = 0 .. n-2
    try:
        J = np.zeros((max(n - 1, 1), r, r))
        for t in range(n - 1):
            J[t] = P_plus[t] @ Phi.T @ np.linalg.inv(P_minus[t + 1])

        for t in range(n - 2, -1, -1):
            if t == n - 1:
                continue
            a_next_pred = mu_dyn + Phi @ a_plus[t]
            a_s[t] = a_plus[t] + J[t] @ (a_s[t + 1] - a_next_pred)
            V_s[t] = P_plus[t] + J[t] @ (V_s[t + 1] - P_minus[t + 1]) @ J[t].T

        # Lag-one covariances L[t] = Cov(f_{t+1}, f_t | Y), t = 0..n-2
        L = np.zeros((n - 1, r, r))
        if n > 1:
            L[n - 2] = P_plus[-1] @ np.linalg.inv(P_minus[-1]) @ Phi @ P_plus[-2]
            for s in range(n - 2, 0, -1):
                L[s - 1] = (
                    P_plus[s] @ J[s - 1].T
                    + J[s] @ (L[s] - Phi @ P_plus[s]) @ J[s - 1].T
                )
    except (np.linalg.LinAlgError, ValueError, FloatingPointError):
        return None
    return a_s, V_s, L




def ns_loadings(theta_lam, tau=None):
    tau = MATURITIES if tau is None else tau
    l_slope = (1.0 - np.exp(-theta_lam * tau)) / (theta_lam * tau)
    l_curv = l_slope - np.exp(-theta_lam * tau)
    return np.column_stack([np.ones(len(tau)), l_slope, l_curv])


def nll(theta, y, model):
    """Negative log-likelihood for scipy optimization."""
    system = build_system(np.asarray(theta, dtype=float), model)
    ll = kalman_filter(y, system)
    if not np.isfinite(ll):
        return 1e12
    return -ll


def h_step_forecast(system, f_origin, h, model):
    """Point forecast of the full yield curve h months ahead from origin state."""
    Phi = system["Phi"]
    if model in ("dfm", "sdfm"):
        f_h = np.linalg.matrix_power(Phi, h) @ f_origin
        return system["mu"] + system["Lambda"] @ f_h
    mu_dyn = system["mu_dyn"]
    # f_{o+h|o} = Phi^h f_o + sum_{k=0}^{h-1} Phi^k mu_dyn
    f_h = np.linalg.matrix_power(Phi, h) @ f_origin
    acc = np.zeros(3)
    Phi_pow = np.eye(3)
    for _ in range(h):
        acc += Phi_pow @ mu_dyn
        Phi_pow = Phi_pow @ Phi
    return system["Lambda"] @ (f_h + acc)


def initial_theta(model, y, seed=0):
    """PCA-based / OLS-based starting values."""
    rng = np.random.default_rng(seed)
    ym = y - y.mean(0)
    cov = np.cov(ym, rowvar=False)
    evals, evecs = np.linalg.eigh(cov)
    order = np.argsort(evals)[::-1][:R_FACTORS]
    B = evecs[:, order]  # N x 3 PCA loadings
    # rotate so fixed rows equal FIXED_VALUES
    Bf = B[FIXED_ROW_0, :]
    Mrot = np.linalg.solve(Bf, FIXED_VALUES)
    Lambda0 = B @ Mrot
    scores = ym @ Lambda0 @ np.linalg.inv(Lambda0.T @ Lambda0)

    if model == "dfm":
        lam_free = np.array([Lambda0[i, j] for (i, j) in DFM_FREE_CELLS])
    elif model == "sdfm":
        lam_free = []
        for (j, pos) in SDFM_FREE_LIST:
            lam_free.append(Lambda0[KNOT_ROWS[j][pos], j])
        lam_free = np.array(lam_free)
    elif model in ("dns", "fsn"):
        lam_free = np.array([])
    else:
        raise ValueError(model)

    # factors and residual scale for the specific model
    if model == "dfm" or model == "sdfm":
        f = scores
        Luse = Lambda0
    else:
        if model == "dns":
            from scipy.optimize import minimize_scalar

            def obj(th):
                Ld = ns_loadings(th)
                fhat = y @ Ld @ np.linalg.inv(Ld.T @ Ld)
                return np.sum((y - fhat @ Ld.T) ** 2)

            res = minimize_scalar(obj, bounds=(0.005, 0.5), method="bounded")
            Luse = ns_loadings(res.x)
            f = y @ Luse @ np.linalg.inv(Luse.T @ Luse)
            theta_lam_start = res.x
        else:
            Luse = natural_spline_matrix_on_grid(
                MATURITIES, np.array([3.0, 30.0, 120.0])
            )
            f = y @ Luse @ np.linalg.inv(Luse.T @ Luse)
    if model in ("dfm", "sdfm"):
        resid = (y - y.mean(0)) - f @ Luse.T
    else:
        resid = y - f @ Luse.T
    h0 = np.clip(np.mean(resid**2, axis=0), 1e-4, None)
    logh = np.log(h0)

    if model in ("dfm", "sdfm"):
        mu0 = y.mean(0) - Luse @ f.mean(0)
        # VAR(1) on factors with zero mean
        fp = f[1:]
        fl = f[:-1]
        flc = fl - fl.mean(0)
        fpc = fp - fp.mean(0)
        Phi0 = np.linalg.solve(flc.T @ flc, flc.T @ fpc).T
        eta = fp - fl @ Phi0.T
        Q0 = np.cov(eta, rowvar=False)
        Q0 = 0.5 * (Q0 + Q0.T) + 1e-4 * np.eye(3)
        theta = np.concatenate([mu0, lam_free, logh, Phi0.ravel(), _q_to_chol_params(Q0)])
        return theta

    fmean = f.mean(0)
    fc = f - fmean
    Phi0 = np.linalg.solve(fc[:-1].T @ fc[:-1], fc[:-1].T @ fc[1:]).T
    mu_dyn0 = fmean - Phi0 @ fmean
    eta = f[1:] - mu_dyn0 - f[:-1] @ Phi0.T
    Q0 = np.cov(eta, rowvar=False)
    Q0 = 0.5 * (Q0 + Q0.T) + 1e-4 * np.eye(3)
    theta = np.concatenate([mu_dyn0, logh, Phi0.ravel(), _q_to_chol_params(Q0)])
    if model == "dns":
        theta = np.concatenate([theta, np.array([theta_lam_start])])
    return theta


# ---------------------------------------------------------------------------
# EM estimation
# ---------------------------------------------------------------------------


def _obs_sufficient_stats(y, system, a_s, V_s):
    """Unrestricted observation-block sufficient statistics.

    Returns Aainv (r x r) and S (N x r) such that the unrestricted row-MLE
    loading is Aainv @ S[i].
    """
    n, Nn = y.shape
    r = a_s.shape[1]
    a_bar = a_s.mean(0)
    Aa = np.zeros((r, r))
    for t in range(n):
        d = a_s[t] - a_bar
        Aa += V_s[t] + np.outer(d, d)
    Aainv = np.linalg.inv(Aa)
    S = np.zeros((Nn, r))
    for i in range(Nn):
        yi = y[:, i]
        S[i] = np.sum((a_s - a_bar) * (yi - yi.mean())[:, None], axis=0)
    return Aainv, S, a_bar


def _sdfm_design_stack():
    """Matrix D (N*r x K) mapping free knot coefficients to vec(Lambda)."""
    r = R_FACTORS
    D = np.zeros((N * r, len(SDFM_FREE_LIST)))
    lam0 = np.zeros((N, r))
    for j in range(r):
        krows = KNOT_ROWS[j]
        M = natural_spline_matrix(N, krows)
        fixed_pos, fixed_vals = FIXED_VAL_BY_FACTOR[j]
        lam0[:, j] = M @ fixed_vals
        for c, (fj, pos) in enumerate(SDFM_FREE_LIST):
            if fj == j:
                D[np.arange(N) * r + j, c] = M[:, pos]
    return D, lam0


SDFM_DESIGN, SDFM_LAM0 = _sdfm_design_stack()


def _obs_mstep(y, system, a_s, V_s, model):
    """M-step for (mu, Lambda, H) for DFM / SDFM."""
    n, Nn = y.shape
    h_old = system["h"]
    w = 1.0 / h_old
    Aainv, S, a_bar = _obs_sufficient_stats(y, system, a_s, V_s)
    Aa = np.linalg.inv(Aainv)
    r = a_s.shape[1]

    U = np.stack([Aainv @ S[i] for i in range(Nn)])  # N x r unrestricted rows
    if model == "dfm":
        Lambda_new = U.copy()
        for fp, row in enumerate(FIXED_ROW_0):
            Lambda_new[row] = FIXED_VALUES[fp]
    else:
        uvec = U.ravel()
        X = SDFM_DESIGN
        # W = kron(diag(w), Aa)
        WA = np.zeros((Nn * r, Nn * r))
        for i in range(Nn):
            WA[i * r : (i + 1) * r, i * r : (i + 1) * r] = w[i] * Aa
        XWX = X.T @ WA @ X
        XWy = X.T @ WA @ (uvec - SDFM_LAM0.ravel())
        lam_free = np.linalg.solve(XWX + 1e-10 * np.eye(X.shape[1]), XWy)
        lam_vec = SDFM_LAM0.ravel() + X @ lam_free
        Lambda_new = lam_vec.reshape(Nn, r)

    mu_new = np.zeros(Nn)
    h_new = np.zeros(Nn)
    for i in range(Nn):
        yi = y[:, i]
        lam_i = Lambda_new[i]
        mu_new[i] = yi.mean() - lam_i @ a_bar
        r_it = yi - mu_new[i] - a_s @ lam_i
        quad = np.einsum("i,tij,j->t", lam_i, V_s, lam_i)
        h_new[i] = np.mean(r_it**2 + quad)
    h_new = np.clip(h_new, 1e-6, None)
    return mu_new, Lambda_new, h_new


def _obs_mstep_demeaned(y, system, a_s, V_s, model):
    """M-step for (Lambda, H) with observation intercept fixed at zero.

    Data are centred so the observation mean is exactly zero.  Returns
    (Lambda_new, h_new); no intercept is estimated.
    """
    n, Nn = y.shape
    h_old = system["h"]
    w = 1.0 / h_old
    r = a_s.shape[1]

    # A0 = sum_t (a_t a_t' + V_t)
    A0 = np.zeros((r, r))
    for t in range(n):
        A0 += V_s[t] + np.outer(a_s[t], a_s[t])
    A0inv = np.linalg.inv(A0)
    S0 = np.zeros((Nn, r))
    for i in range(Nn):
        S0[i] = np.sum(a_s * y[:, i][:, None], axis=0)

    U = np.stack([A0inv @ S0[i] for i in range(Nn)])
    if model == "dfm":
        Lambda_new = U.copy()
        for fp, row in enumerate(FIXED_ROW_0):
            Lambda_new[row] = FIXED_VALUES[fp]
    else:
        X = SDFM_DESIGN
        WA = np.zeros((Nn * r, Nn * r))
        for i in range(Nn):
            WA[i * r : (i + 1) * r, i * r : (i + 1) * r] = w[i] * A0
        uvec = U.ravel()
        XWX = X.T @ WA @ X
        XWy = X.T @ WA @ (uvec - SDFM_LAM0.ravel())
        lam_free = np.linalg.solve(XWX + 1e-10 * np.eye(X.shape[1]), XWy)
        lam_vec = SDFM_LAM0.ravel() + X @ lam_free
        Lambda_new = lam_vec.reshape(Nn, r)

    h_new = np.zeros(Nn)
    for i in range(Nn):
        lam_i = Lambda_new[i]
        r_it = y[:, i] - a_s @ lam_i
        quad = np.einsum("i,tij,j->t", lam_i, V_s, lam_i)
        h_new[i] = np.mean(r_it**2 + quad)
    return Lambda_new, np.clip(h_new, 1e-6, None)


def em_fit_demeaned(y_raw, model, theta0=None, max_iter=400, tol=1e-4, verbose=False):
    """EM for DFM/SDFM on data centred by the sample mean.

    The observation intercept is fixed at the sample mean of the fitting
    window (concentrated likelihood); factors follow a zero-mean VAR(1).
    """
    if model not in ("dfm", "sdfm"):
        raise ValueError("demeaned EM is only for dfm/sdfm")
    ymean = y_raw.mean(0)
    y = y_raw - ymean
    if theta0 is None:
        theta0 = initial_theta(model, y)
    theta = np.array(theta0, dtype=float)
    system = build_system(theta, model)
    system["mu"] = np.zeros(N)  # centre removes the intercept
    ll = kalman_filter(y, system)
    best = (theta.copy(), ll)
    n = len(y)
    for it in range(max_iter):
        moments = kalman_smoother_moments(y, system)
        if moments is None:
            break
        a_s, V_s, L = moments
        Lambda_new, h_new = _obs_mstep_demeaned(y, system, a_s, V_s, model)
        Phi_new = _em_transition_zero_mean(a_s, V_s, L, n)
        if Phi_new is None:
            Phi_new = system["Phi"]
        Q_new = _em_Q_zero_mean(system, a_s, V_s, L, Phi_new, n)
        Q_new = 0.5 * (Q_new + Q_new.T) + 1e-8 * np.eye(3)
        lam_new = np.array(
            [Lambda_new[i, j] for (i, j) in DFM_FREE_CELLS]
            if model == "dfm"
            else [Lambda_new[KNOT_ROWS[j][pos], j] for (j, pos) in SDFM_FREE_LIST]
        )
        theta = np.concatenate(
            [
                np.zeros(N),
                lam_new,
                np.log(h_new),
                np.asarray(Phi_new).ravel(),
                _q_to_chol_params(Q_new),
            ]
        )
        system = build_system(theta, model)
        system["mu"] = np.zeros(N)
        ll_new = kalman_filter(y, system)
        if not np.isfinite(ll_new):
            break
        if ll_new > best[1]:
            best = (theta.copy(), ll_new)
        if verbose and (it % 25 == 0 or abs(ll_new - ll) < tol * 10):
            print(f"  EMd iter {it:4d} ll {ll_new:12.4f} dll {ll_new - ll:+.4f}")
        if abs(ll_new - ll) < tol:
            ll = ll_new
            break
        ll = ll_new
    return best[0], best[1], it + 1


def _em_transition_zero_mean(a_s, V_s, L, n):
    r = a_s.shape[1]
    C = np.zeros((r, r))
    D = np.zeros((r, r))
    for t in range(n - 1):
        Ef_t_ft = np.outer(a_s[t], a_s[t]) + V_s[t]
        Ef_tp1_ft = np.outer(a_s[t + 1], a_s[t]) + L[t]
        C += Ef_t_ft
        D += Ef_tp1_ft
    try:
        Phi = D @ np.linalg.inv(C + 1e-10 * np.eye(r))
    except Exception:
        return None
    return Phi


def _em_Q_zero_mean(system, a_s, V_s, L, Phi, n):
    r = a_s.shape[1]
    Q = np.zeros((r, r))
    for t in range(n - 1):
        E_tt = np.outer(a_s[t], a_s[t]) + V_s[t]
        E_t1t = np.outer(a_s[t + 1], a_s[t]) + L[t]
        E_t1t1 = np.outer(a_s[t + 1], a_s[t + 1]) + V_s[t + 1]
        Q += E_t1t1 - Phi @ E_t1t.T - E_t1t @ Phi.T + Phi @ E_tt @ Phi.T
    return Q / (n - 1)


def _em_transition_intercept(a_s, V_s, L, n):
    r = a_s.shape[1]
    C = np.zeros((r + 1, r + 1))
    D = np.zeros((r, r + 1))
    for t in range(n - 1):
        E_tt = np.outer(a_s[t], a_s[t]) + V_s[t]
        E_t1t = np.outer(a_s[t + 1], a_s[t]) + L[t]
        xt = np.concatenate([[1.0], a_s[t]])
        C += np.outer(xt, xt)
        C[1:, 1:] += V_s[t]
        D[:, 0] += a_s[t + 1]
        D[:, 1:] += E_t1t
    try:
        B = D @ np.linalg.inv(C + 1e-10 * np.eye(r + 1))
    except Exception:
        return None, None
    Q = np.zeros((r, r))
    for t in range(n - 1):
        E_t1t1 = np.outer(a_s[t + 1], a_s[t + 1]) + V_s[t + 1]
        E_t1t = np.outer(a_s[t + 1], a_s[t]) + L[t]
        E_tt = np.outer(a_s[t], a_s[t]) + V_s[t]
        xt = np.concatenate([[1.0], a_s[t]])
        Exx = np.outer(xt, xt)
        Exx[1:, 1:] += V_s[t]
        Ex1x = np.column_stack([a_s[t + 1], E_t1t])  # E[f_{t+1} x']
        Ex1x1 = E_t1t1
        Q += (
            Ex1x1
            - Ex1x @ B.T
            - B @ Ex1x.T
            + B @ Exx @ B.T
        )
    return B, Q / (n - 1)


def em_fit(y, model, theta0=None, max_iter=400, tol=1e-4, verbose=False):
    """EM maximum likelihood.  Returns (theta, loglik, n_iterations)."""
    if theta0 is None:
        theta0 = initial_theta(model, y)
    theta = np.array(theta0, dtype=float)
    system = build_system(theta, model)
    ll = kalman_filter(y, system)
    if not np.isfinite(ll):
        ll = -np.inf
    best = (theta.copy(), ll)
    n = len(y)

    for it in range(max_iter):
        moments = kalman_smoother_moments(y, system)
        if moments is None:
            # shrink Phi toward a stable matrix and retry once
            if it == 0:
                break
            break
        a_s, V_s, L = moments

        if model in ("dfm", "sdfm"):
            mu_new, Lambda_new, h_new = _obs_mstep(y, system, a_s, V_s, model)
            Phi_new = _em_transition_zero_mean(a_s, V_s, L, n)
            if Phi_new is None:
                Phi_new = system["Phi"]
            Q_new = _em_Q_zero_mean(system, a_s, V_s, L, Phi_new, n)
            Q_new = 0.5 * (Q_new + Q_new.T) + 1e-8 * np.eye(3)
            lam_new = np.array(
                [Lambda_new[i, j] for (i, j) in DFM_FREE_CELLS]
                if model == "dfm"
                else [Lambda_new[KNOT_ROWS[j][pos], j] for (j, pos) in SDFM_FREE_LIST]
            )
            theta = np.concatenate(
                [
                    mu_new,
                    lam_new,
                    np.log(h_new),
                    np.asarray(Phi_new).ravel(),
                    _q_to_chol_params(Q_new),
                ]
            )
        else:
            Lambda = system["Lambda"]
            h_new = np.zeros(N)
            for i in range(N):
                lam_i = Lambda[i]
                r_it = y[:, i] - a_s @ lam_i
                quad = np.einsum("i,tij,j->t", lam_i, V_s, lam_i)
                h_new[i] = np.mean(r_it**2 + quad)
            B, Q_new = _em_transition_intercept(a_s, V_s, L, n)
            if B is None:
                B = np.column_stack([system["mu_dyn"], system["Phi"]])
                Q_new = system["Q"]
            Q_new = 0.5 * (Q_new + Q_new.T) + 1e-8 * np.eye(3)
            parts = [
                B[:, 0],
                np.log(np.clip(h_new, 1e-8, None)),
                np.asarray(B[:, 1:]).ravel(),
                _q_to_chol_params(Q_new),
            ]
            if model == "dns":
                from scipy.optimize import minimize_scalar

                def negll(th_lam):
                    tt = np.concatenate(parts + [np.array([th_lam])])
                    return -kalman_filter(y, build_system(tt, "dns"))

                res = minimize_scalar(
                    negll,
                    bounds=(0.005, 0.30),
                    method="bounded",
                    options={"xatol": 1e-4},
                )
                parts.append(np.array([res.x]))
            theta = np.concatenate(parts)

        system = build_system(theta, model)
        ll_new = kalman_filter(y, system)
        if not np.isfinite(ll_new):
            theta, system, ll_new = best[0], build_system(best[0], model), best[1]
            break
        if ll_new > best[1]:
            best = (theta.copy(), ll_new)
        if verbose and (it % 25 == 0 or abs(ll_new - ll) < tol * 10):
            print(f"  EM iter {it:4d}  ll {ll_new:12.4f}  dll {ll_new - ll:+.4f}")
        if abs(ll_new - ll) < tol:
            ll = ll_new
            break
        ll = ll_new

    return best[0], best[1], it + 1
