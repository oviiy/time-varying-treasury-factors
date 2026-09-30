import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "wk4/scripts"))
from sim_dgp import make_cell, simulate, DGPS

assert set(DGPS) == {"1", "2", "3", "4b1", "4b2", "5b1", "5b2", "6b1", "6b2", "7b1", "7b2"}
for name in DGPS:
    c = make_cell(name, N=17, T=200, cell_seed=7)
    assert c.lam.shape == (200, 17, 2), name
    x = simulate(c, np.random.default_rng(1))
    assert x.shape == (200, 17) and np.isfinite(x).all(), name

# Null DGPs: loadings constant over time
for name in ("1", "2", "3"):
    lam = make_cell(name, 17, 200, 7).lam
    assert np.allclose(lam, lam[0]), name

# DGP4: single break of size b at T/2 in both loadings
lam = make_cell("4b2", 17, 200, 7).lam
assert np.allclose(lam[:100], lam[0]) and np.allclose(lam[100:], lam[0] + 2)

# DGP5: -0.5b on (0.2T, 0.4T], +0.5b on (0.6T, 0.8T], factor 2 fixed (1-indexed t)
lam = make_cell("5b2", 17, 100, 7).lam
base = lam[0, :, 0]
assert np.allclose(lam[20:40, :, 0], base - 1) and np.allclose(lam[60:80, :, 0], base + 1)
assert np.allclose(lam[40:60, :, 0], base) and np.allclose(lam[:, :, 1], lam[0, :, 1])

# Loadings fixed across replications, data differ
c = make_cell("1", 17, 100, 7)
assert np.allclose(c.lam, make_cell("1", 17, 100, 7).lam)
assert not np.allclose(simulate(c, np.random.default_rng(1)), simulate(c, np.random.default_rng(2)))

# DGP3 error covariance 0.5^|i-j|
c = make_cell("3", 5, 100, 7)
assert np.isclose(c.sigma_e[0, 2], 0.25)
print("test_sim_dgp OK")
