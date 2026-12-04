import os
for _v in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(_v,"1")
"""Su-Wang (2017, JoE) Section 5.1 DGPs with serially correlated idiosyncratic errors.

X_it = lambda_it' F_t + e_it,  R = 2 factors: F1 = .6 F1(-1) + u1, F2 = .3 F2(-1) + u2 (unit variance).
Error designs keep Su-Wang's innovation structure (iid / heteroskedastic / cross-sectionally
dependent) and add an AR filter:  rho_i(L) e_it = eps_it, with eps_it scaled so Var(e_it) = sigma_i^2.
Loadings are drawn once (fixed seed) and held fixed across replications, as in Su-Wang.
"""
import numpy as np

BURN = 200

# error designs: name -> dict(ar=(...) or 'het', sigma: bool, cross: float, garch: bool, ma: float)
ERRORS = {
    "iid":      dict(ar=()),
    "ar03":     dict(ar=(.3,)),
    "ar06":     dict(ar=(.6,)),
    "ar09":     dict(ar=(.9,)),
    "hetar":    dict(ar="het", sigma=True),          # rho_i ~ U(0, .8), sigma_i ~ U(.5, 1.5)  (DGP2 analogue)
    "ar06x":    dict(ar=(.6,), cross=.5),            # AR(.6) + Toeplitz .5^|i-j| innovations (DGP3 analogue)
    "ar2":      dict(ar=(.5, .2)),
    "garch":    dict(ar=(.6,), garch=True),          # AR(.6) with GARCH(1,1) m.d.s. innovations
    "arma":     dict(ar=(.6,), ma=.3),               # ARMA(1,1): AR(p) only approximates (sieve)
}
# extra designs (not part of the main size grid): serially uncorrelated factors (Proposition 1: theta = 0)
ERRORS_EXTRA = {
    "iid_fiid":  dict(ar=(), fac_iid=True),
    "ar06_fiid": dict(ar=(.6,), fac_iid=True),
    "ar09_fiid": dict(ar=(.9,), fac_iid=True),
}


def loadings(n, kind, seed=20171):
    rng = np.random.default_rng(seed)
    mean = 1. if kind in ("break", "multi") else 0.
    lam = rng.normal(mean, 1., (n, 2))
    sig = rng.uniform(.5, 1.5, n)
    rho = rng.uniform(0., .8, n)
    return lam, sig, rho


def logistic(z, kappa, gam):
    gam = np.atleast_1d(gam)
    return 1. / (1. + np.exp(-kappa * np.prod(z[..., None] - gam, axis=-1)))


def simulate(n, t, error, alt=None, b=0., seed=0):
    """alt in {None, 'break' (DGP4), 'multi' (DGP5), 'smooth' (DGP6), 'smooth2' (DGP7)}."""
    spec = ERRORS[error] if error in ERRORS else ERRORS_EXTRA[error]
    lam0, sig, rho_het = loadings(n, alt or "null")
    rng = np.random.default_rng(seed)
    tt = t + BURN
    f = np.zeros((tt, 2))
    a = np.zeros(2) if spec.get("fac_iid") else np.array([.6, .3])
    u = rng.standard_normal((tt, 2)) * np.sqrt(1 - a ** 2)
    for s in range(1, tt):
        f[s] = a * f[s - 1] + u[s]
    v = rng.standard_normal((tt, n))
    if spec.get("cross"):
        c = spec["cross"] ** np.abs(np.subtract.outer(np.arange(n), np.arange(n)))
        v = v @ np.linalg.cholesky(c).T
    if spec.get("garch"):                       # sigma2_t = .05 + .1 v_{t-1}^2 + .85 sigma2_{t-1}, unit unconditional var
        s2 = np.ones(n); out = np.empty_like(v)
        for s in range(tt):
            out[s] = np.sqrt(s2) * v[s]
            s2 = .05 + .1 * out[s] ** 2 + .85 * s2
        v = out
    if spec.get("ma"):
        v = v.copy(); v[1:] = v[1:] + spec["ma"] * v[:-1]
    ar = spec["ar"]
    e = np.zeros((tt, n))
    if ar == "het":
        for s in range(1, tt):
            e[s] = rho_het * e[s - 1] + v[s]
        e = e[BURN:]
    else:
        p = len(ar)
        for s in range(p, tt):
            e[s] = v[s] + sum(ar[j] * e[s - j - 1] for j in range(p))
        e = e[BURN:]
    e = e / e.std(0) if t > 1 else e            # unit variance per series (Su-Wang scale), then sigma_i
    if spec.get("sigma") or alt == "break":
        e = e * sig
    f = f[BURN:]
    z = np.arange(1, t + 1) / t
    if alt is None or b == 0:
        lam = np.broadcast_to(lam0, (t, n, 2))
    else:
        lam = np.repeat(lam0[None], t, 0).copy()
        if alt == "break":                      # DGP4
            lam[z > .5] += b
        elif alt == "multi":                    # DGP5
            lam[(z > .6) & (z <= .8), :, 0] += .5 * b
            lam[(z > .2) & (z <= .4), :, 0] -= .5 * b
        elif alt == "smooth":                   # DGP6: lambda_it,2 = b G(10 t/T; 2, 5i/N + 2)
            gam = 5 * np.arange(1, n + 1) / n + 2
            lam[:, :, 1] = b * 1. / (1 + np.exp(-2 * (10 * z[:, None] - gam[None, :])))
        elif alt == "smooth2":                  # DGP7
            lam[:, :, 0] += b * logistic(10 * z, .1, (2, 4, 6, 8))[:, None]
    x = np.einsum("tir,tr->ti", lam, f) + e
    return x
