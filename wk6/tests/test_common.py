import sys, warnings
from pathlib import Path
import numpy as np
warnings.filterwarnings("ignore", category=RuntimeWarning)
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "wk5/scripts"))
sys.path.insert(0, str(ROOT / "tool"))
import su_wang_monthly as sw
from wk4_common import load_jkv, load_treasury, run_test, TSY_LONG_COLS

# kernel override is backward compatible
h0, k0, c0 = sw.kernel_matrices(240, 17)
h1, k1, c1 = sw.kernel_matrices(240, 17, None)
assert h0 == h1 and np.allclose(k0, k1)
h2, _, _ = sw.kernel_matrices(240, 17, 0.25)
assert h2 == 0.25

# JKV
d, y = load_jkv()
assert y.shape == (480, 17) and not np.isnan(y).any()
assert str(d.iloc[0].date()) == "1970-01-30" and str(d.iloc[-1].date()) == "2009-12-31"
d, y = load_jkv("1980-01-01", "2009-12-31")
assert y.shape == (360, 17)

# Treasury long panel: 8 maturities complete since 1990-01
d, y = load_treasury()
assert y.shape[1] == len(TSY_LONG_COLS) == 8
assert str(d.iloc[0].date()) == "1990-01-31" and not np.isnan(y).any()

# H.15 CMT long panel: 1981-09 .. 2026-08, identical to treasury.gov on the overlap
from wk4_common import load_treasury_cmt_long
dl, yl = load_treasury_cmt_long()
assert yl.shape == (540, 8) and str(dl.iloc[0].date()) == "1981-09-30"
d, y = load_treasury()
overlap = dl.isin(set(d))
assert overlap.sum() >= 420 and np.allclose(yl[overlap.to_numpy()], y[d.isin(set(dl)).to_numpy()])

# run_test returns the fields downstream tasks rely on
rng = np.random.default_rng(0)
obs, fitted, draws = run_test(rng.standard_normal((120, 10)), 2, reps=19, seed=1)
for key in ("J", "critical_99", "bootstrap_p_add_one", "reject_1pct", "h", "Th_months"):
    assert key in obs, key
assert draws.shape == (19,)
print("test_common OK")
