import sys, warnings
from pathlib import Path
import numpy as np
warnings.filterwarnings("ignore", category=RuntimeWarning)
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "wk4/scripts"))
from sw_variants import Config, OURS, MATLAB, test, kernel, statistic
from wk4_common import sw

rng = np.random.default_rng(5)
x = rng.standard_normal((120, 12)); x = (x - x.mean(0)) / x.std(0, ddof=1)

# "ours" config must reproduce the production implementation exactly
h, k, c = sw.kernel_matrices(120, 12)
obs, _, draws = sw.bootstrap(x, 2, h, k, c, 9, seed=3, verbose=False)
j, d = test(x, 2, 9, 3, OURS)
assert np.isclose(j, obs["J"]) and np.allclose(d, draws), "OURS config differs from sw.bootstrap"

# MATLAB bandwidth drops the N^(-1/10) factor; no-boundary kernel differs only near the edges
h_m, k_m, _ = kernel(120, 12, Config(h_rule="matlab"))
assert np.isclose(h_m, 2.35 / np.sqrt(12) * 120 ** -.2)
_, k_nb, _ = kernel(120, 12, Config(boundary=False))
assert np.allclose(k_nb[:, 60], k[:, 60]) and not np.allclose(k_nb[:, 0], k[:, 0])

# MATLAB SM1 statistic is finite and differs from the paper statistic
f = sw.fit(x, 2, k)
assert np.isfinite(statistic(x, f, h, k, c, Config(stat="matlab_sm1")))
j_m, d_m = test(x, 2, 5, 3, MATLAB)
assert np.isfinite(j_m) and np.isfinite(d_m).all()
assert MATLAB.label() == "stat+restandardize+cov+h_rule+boundary" and OURS.label() == "ours"
print("test_sw_variants OK")
