"""Su & Wang (2017) Section 5.1 DGPs 1-7, paper numbering. R = 2 factors.

F1t = 0.6 F1,t-1 + u1t, u1t ~ N(0, 1-0.36); F2t = 0.3 F2,t-1 + u2t, u2t ~ N(0, 1-0.09).
Loadings (and sigma_i) are drawn once per cell and held fixed across replications.
G(z; kappa, gamma) = 1 / (1 + exp(-kappa * prod_l (z - gamma_l))).
"""
from dataclasses import dataclass

import numpy as np

DGPS = ("1", "2", "3", "4b1", "4b2", "5b1", "5b2", "6b1", "6b2", "7b1", "7b2")
NULL_DGPS = ("1", "2", "3")


@dataclass
class Cell:
    dgp: str
    N: int
    T: int
    lam: np.ndarray             # (T, N, 2)
    sigma: np.ndarray           # (N,) error scale
    sigma_e: np.ndarray = None  # (N, N) error covariance for DGP 3, else None


def logistic(z, kappa, gammas):
    z = np.asarray(z, float)[..., None]
    return 1.0 / (1.0 + np.exp(-kappa * np.prod(z - np.asarray(gammas, float), axis=-1)))


def make_cell(dgp, N, T, cell_seed):
    rng = np.random.default_rng(cell_seed)
    base, b = dgp[0], (float(dgp[2:]) if "b" in dgp else 0.0)
    t1 = np.arange(1, T + 1)  # 1-indexed time as in the paper
    sigma, sigma_e = np.ones(N), None
    if base in "123":
        lam = np.broadcast_to(rng.standard_normal((N, 2)), (T, N, 2)).copy()
        if base == "2":
            sigma = rng.uniform(0.5, 1.5, N)
        if base == "3":
            idx = np.arange(N)
            sigma_e = 0.5 ** np.abs(idx[:, None] - idx[None, :])
    elif base == "4":
        lam0 = rng.normal(1.0, 1.0, (N, 2))
        lam = np.broadcast_to(lam0, (T, N, 2)).copy()
        lam[t1 > T / 2] += b
        sigma = rng.uniform(0.5, 1.5, N)
    elif base == "5":
        lam0 = np.column_stack([rng.normal(1.0, 1.0, N), rng.standard_normal(N)])
        lam = np.broadcast_to(lam0, (T, N, 2)).copy()
        lam[(t1 > 0.2 * T) & (t1 <= 0.4 * T), :, 0] -= 0.5 * b
        lam[(t1 > 0.6 * T) & (t1 <= 0.8 * T), :, 0] += 0.5 * b
    elif base == "6":
        lam1 = rng.standard_normal(N)
        i1 = np.arange(1, N + 1)
        # G(z; 2, gamma_i) with a single location gamma_i = 5i/N + 2 is the ordinary logistic.
        lam2 = b / (1.0 + np.exp(-2.0 * ((10 * t1 / T)[:, None] - (5 * i1 / N + 2)[None, :])))
        lam = np.stack([np.broadcast_to(lam1, (T, N)), lam2], axis=-1)
    elif base == "7":
        mu = rng.standard_normal(N)
        lam2 = rng.standard_normal(N)
        g = logistic(10 * t1 / T, 0.1, [2, 4, 6, 8])[:, None]
        lam = np.stack([mu[None, :] + b * g, np.broadcast_to(lam2, (T, N))], axis=-1)
    else:
        raise ValueError(dgp)
    return Cell(dgp, N, T, lam, sigma, sigma_e)


def _factors(T, rng, burn=200):
    rho = np.array([0.6, 0.3])
    u = rng.standard_normal((T + burn, 2)) * np.sqrt(1 - rho**2)
    f = np.zeros((T + burn, 2))
    for t in range(1, T + burn):
        f[t] = rho * f[t - 1] + u[t]
    return f[burn:]


def simulate(cell, rng):
    f = _factors(cell.T, rng)
    common = np.einsum("tir,tr->ti", cell.lam, f)
    if cell.sigma_e is not None:
        e = rng.standard_normal((cell.T, cell.N)) @ np.linalg.cholesky(cell.sigma_e).T
    else:
        e = rng.standard_normal((cell.T, cell.N)) * cell.sigma
    return common + e
