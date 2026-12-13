import sys; sys.path.insert(0, ".")
import numpy as np, dgp
from lagsweep import means
M = dgp.read_models(); MU = means()
dgp.SCENARIOS["_tmp_null"] = (0.6, None, 0, 1.0, 0.0, 3)
for ds in ("JKV17", "Treasury8"):
    T = 480; R = []
    for rep in range(100):
        seed = 7_000_000 + 10_000 * list(dgp.SCENARIOS).index("alt_load_ar06_s1") + rep + 500_000
        y1, _ = dgp.simulate(M[ds], "alt_load_ar06_s1", T, seed); y0, _ = dgp.simulate(M[ds], "_tmp_null", T, seed)
        S = y1 - y0; X = y1 + MU[ds]
        U = np.linalg.svd(X, full_matrices=False)[0][:, :3]; F = np.sqrt(T) * U
        E = X - U @ (U.T @ X); Es = S - U @ (U.T @ S); En = E - Es
        h = T // 2
        a_s = F[:h].T @ Es[:h] / T; a_n = F[:h].T @ En[:h] / T          # first-half local score (r x N)
        # per-factor: sum over maturities (as in ssum) and l2 over maturities (as in trace)
        R.append(np.r_[np.abs(a_s.sum(1)) / (np.abs(a_n.sum(1)) + 1e-12), np.linalg.norm(a_s, axis=1) / np.linalg.norm(a_n, axis=1),
                       np.sum(Es ** 2) / np.sum(En ** 2)])
    R = np.array(R)
    print(ds, "median |sum_i| signal/noise by factor:", np.median(R[:, :3], 0).round(2),
          " l2 by factor:", np.median(R[:, 3:6], 0).round(2), " resid energy S/N:", np.median(R[:, 6]).round(3))
