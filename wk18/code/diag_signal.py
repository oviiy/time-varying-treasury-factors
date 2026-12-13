"""Where does the loading-change signal go? For the yield-calibrated loading_shift designs, split the panel
into common + signal + error, run the global PCA on the full panel (raw levels), and measure the share of the
signal that survives in the residuals, and the size of that surviving signal relative to the error residual."""
import sys; sys.path.insert(0, ".")
import numpy as np, dgp
from lagsweep import means
M = dgp.read_models(); MU = means()
for ds in ("JKV17", "Treasury8"):
    load3, rho3, sd3, nsd = M[ds][3]; load4 = M[ds][4][0]
    v = load4[:, 3]; P = load3 @ np.linalg.pinv(load3)
    print(f"\n{ds}: N={len(v)}, |v outside span(load3)|^2/|v|^2 = {np.sum((v - P @ v)**2)/np.sum(v**2):.3f}, "
          f"sum(v)/(sqrt N |v|) = {v.sum()/np.sqrt(len(v))/np.linalg.norm(v):.3f}, factor AR = {np.round(rho3,3)}, "
          f"resid sd med = {np.median(nsd):.3f}")
    for T in (240, 480):
        out = []
        for rep in range(100):
            seed = 7_000_000 + 10_000 * list(dgp.SCENARIOS).index("alt_load_ar06_s1") + rep + (0 if T == 240 else 500_000)
            y1, _ = dgp.simulate(M[ds], "alt_load_ar06_s1", T, seed)
            y0, _ = dgp.simulate(M[ds], "null_ar06", T, seed)   # same draws except the signal? (different scenario index -> different seed)
            # rebuild signal exactly: rerun simulate with the same seed but strength->0 is not exposed, so use difference of
            # two runs with identical seeds and kinds: alt minus the same seed with a 'null' copy of the scenario
            dgp.SCENARIOS["_tmp_null"] = (0.6, None, 0, 1.0, 0.0, 3)
            rng_y, _ = dgp.simulate(M[ds], "_tmp_null", T, seed)
            S = y1 - rng_y                       # signal only (same rng stream up to f4 scaling, which only enters via S)
            X = y1 + MU[ds]
            U = np.linalg.svd(X, full_matrices=False)[0][:, :3]
            E = X - U @ (U.T @ X); Es = S - U @ (U.T @ S); En = E - Es
            xi_s = (U * np.sqrt(T)).T @ Es / T; xi_n = (U * np.sqrt(T)).T @ En / T
            # late-minus-early local score (signal) vs same for noise
            h = T // 2
            ls = np.abs(((U[:h] * np.sqrt(T)).T @ Es[:h] - (U[h:] * np.sqrt(T)).T @ Es[h:]) / T).sum()
            ln = np.abs(((U[:h] * np.sqrt(T)).T @ En[:h] - (U[h:] * np.sqrt(T)).T @ En[h:]) / T).sum()
            out.append([np.sum(Es**2) / np.sum(S**2), np.sum(Es**2) / np.sum(En**2), ls / ln])
        print(f"  T={T}: signal kept in resid {np.mean(out,0)[0]:.2f}, resid signal/noise energy {np.mean(out,0)[1]:.3f}, "
              f"half-split score signal/noise {np.median(np.array(out)[:,2]):.2f}")
