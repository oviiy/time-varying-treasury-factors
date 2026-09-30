"""Su-Wang test with switchable implementation choices, to reconcile our code with the MATLAB reference.

Each switch moves one choice from our implementation (paper Section 4.6 as printed) to what
`references/matlab code-revised/main_mod_test_bootstrap.m` + `test_common_component.m` do:

  stat="matlab_sm1"   bias/variance from fixed-model residuals, variance with sum_i e_ir^2 e_is^2 (SM1)
  restandardize=True  re-standardize every bootstrap sample X* (MATLAB lines after Xstar = ...)
  cov="matlab"        Ce = cov(demeaned e_tilde) + 0.01/(N T) I, instead of S0 * 0.99^|i-j|
  h_rule="matlab"     h = 2.35/sqrt(12) T^(-1/5), without the N^(-1/10) factor
  boundary=False      no boundary renormalisation of the kernel weights
"""
from dataclasses import dataclass

import numpy as np

from wk4_common import sw


@dataclass(frozen=True)
class Config:
    stat: str = "paper"
    restandardize: bool = False
    cov: str = "paper"
    h_rule: str = "paper"
    boundary: bool = True

    def label(self):
        diffs = [k for k, v in self.__dict__.items() if v != getattr(Config(), k)]
        return "+".join(diffs) or "ours"


OURS = Config()
MATLAB = Config(stat="matlab_sm1", restandardize=True, cov="matlab", h_rule="matlab", boundary=False)


def kernel(t, n, cfg):
    h = (2.35 / np.sqrt(12)) * t**(-.2) * (1.0 if cfg.h_rule == "matlab" else n**(-.1))
    h, k, conv = sw.kernel_matrices(t, n, h)
    if not cfg.boundary:
        d = np.arange(1, t + 1)
        u = (d[:, None] - d[None, :]) / (t * h)
        k = .75 * np.maximum(1 - u * u, 0) / h
    return h, k, conv


def statistic(x, fitted, h, k, conv, cfg):
    """paper: Theorem 4.1 as printed. matlab_sm1..sm4: test_common_component.m.
    SM1/SM2 build bias and variance from the fixed factors and fixed residuals; SM3/SM4 from the local ones.
    SM1/SM3 use sum_i e_ir^2 e_is^2 in the variance; SM2/SM4 use (e_r' e_s)^2."""
    if cfg.stat == "paper":
        return sw.statistic(x, fitted, h, k, conv)["J"]
    variant = int(cfg.stat[-1])
    t, n = x.shape
    m = np.mean((fitted["common"] - fitted["fixed_common"]) ** 2)
    if variant in (1, 2):
        f, e = fitted["fixed_factors"], x - fitted["fixed_common"]
    else:
        f, e = fitted["factors"], x - fitted["common"]
    g = f @ f.T
    bias = np.sqrt(h) / (t * t * np.sqrt(n)) * np.sum(((k * g - g) ** 2) @ np.sum(e * e, axis=1))
    sig = f.T @ f / t
    inner = (e * e) @ (e * e).T if variant in (1, 3) else (e @ e.T) ** 2
    term = conv**2 * (f @ sig @ f.T) ** 2 * inner
    np.fill_diagonal(term, 0)
    var = 2 * np.sum(term) / (t * t * n * h)
    return (t * np.sqrt(n * h) * m - bias) / np.sqrt(var)

def test(x, rank, reps, seed, cfg):
    """x already standardized. Returns (J, bootstrap draws)."""
    t, n = x.shape
    h, k, conv = kernel(t, n, cfg)
    fitted = sw.fit(x, rank, k)
    j = statistic(x, fitted, h, k, conv, cfg)
    c0 = fitted["fixed_common"]
    e0 = x - c0
    if cfg.cov == "matlab":
        ec = e0 - e0.mean(0)
        cov = ec.T @ ec / (t - 1) + 0.01 / (n * t) * np.eye(n)
    else:
        cov = (e0.T @ e0 / t) * .99 ** np.abs(np.arange(n)[:, None] - np.arange(n)[None, :])
    w, v = np.linalg.eigh(cov)
    root = v @ np.diag(np.sqrt(np.maximum(w, 0)))
    rng = np.random.default_rng(seed)
    draws = np.empty(reps)
    for b in range(reps):
        xb = c0 + rng.standard_normal((t, n)) @ root.T
        if cfg.restandardize:
            xb = (xb - xb.mean(0)) / xb.std(0, ddof=1)
        draws[b] = statistic(xb, sw.fit(xb, rank, k), h, k, conv, cfg)
    return j, draws
