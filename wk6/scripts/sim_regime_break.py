"""Fake yield curves with one change in the number of factors (advisor, 2026-10-06).

Loadings come from a PCA of the real panel (3 factors for the first regime, 4 for the second), factors are AR(1)
with coefficients and innovation variances estimated from the real PCA factors, and the curve is loadings x factors.
The advisor asked for NO extra residual (`--resid none`), but then each regime is exactly rank 3 / rank 4, the
fitted residuals are rounding error (MSE ~1e-31) and the test statistic is numerical noise, so the scan rejects
even inside a pure three-factor regime. `--resid real` (default) adds i.i.d. N(0, s_i^2) noise per maturity, with
s_i the real-data residual s.d. of that regime's PCA fit. The same segmented scan used on the real data is then run
at the chosen ranks.

Setups: "break" (3 factors, then 4 at `--break-frac`), "null3" (3 throughout), "null4" (4 throughout).
Usage: python3 wk6/scripts/sim_regime_break.py --dataset jkv --setup break --reps 100 --ranks 3 4
"""
import argparse
import json
from concurrent.futures import ProcessPoolExecutor

from wk4_common import WK4, load_jkv, load_treasury_cmt_long  # first: pins BLAS to one thread before numpy loads
import numpy as np
from run_multibreak import WindowTester
from segmented_scan import segmented_scan


def fit_pca(y, d):
    """Loadings (N, d) and factors (T, d) of the demeaned panel; factors carry the scale (loadings are unit norm)."""
    x = y - y.mean(0)
    u, s, vt = np.linalg.svd(x, full_matrices=False)
    return vt[:d].T, u[:, :d] * s[:d]


def ar1_params(f):
    """Per-factor AR(1) coefficient and innovation s.d. (OLS with intercept)."""
    rho, sd = np.zeros(f.shape[1]), np.zeros(f.shape[1])
    for j in range(f.shape[1]):
        a, b = f[:-1, j], f[1:, j]
        rho[j] = np.cov(a, b)[0, 1] / np.var(a, ddof=1)
        sd[j] = np.std(b - b.mean() - rho[j] * (a - a.mean()), ddof=2)
    return rho, sd


def simulate_factors(rho, sd, T, rng, burn=200):
    u = rng.standard_normal((T + burn, len(rho))) * sd
    f = np.zeros_like(u)
    for t in range(1, T + burn):
        f[t] = rho * f[t - 1] + u[t]
    return f[burn:]


def make_model(y):
    """Real-data parameters for both regimes (full-sample PCA, fitted once)."""
    model = {}
    for d in (3, 4):
        lam, f = fit_pca(y, d)
        resid_sd = (y - y.mean(0) - f @ lam.T).std(0, ddof=1)
        model[d] = (lam, *ar1_params(f), resid_sd)
    return model


def simulate_curve(model, T, setup, break_month, rng, resid="real"):
    """Returns (T, N) fake yields (demeaned scale; the test standardizes within each window) and the true break."""
    def regime(d, n):
        lam, rho, sd, resid_sd = model[d]
        y = simulate_factors(rho, sd, n, rng) @ lam.T
        if resid == "same4":  # both regimes get the four-factor residual s.d.: no change in noise variance at the break
            resid_sd = model[4][3]
        return y + rng.standard_normal(y.shape) * resid_sd if resid in ("real", "same4") else y
    if setup == "null3":
        return regime(3, T), None
    if setup == "null4":
        return regime(4, T), None
    return np.vstack([regime(3, break_month), regime(4, T - break_month)]), break_month


def one_rep(args):
    y_model, T, setup, break_month, ranks, min_window, restart, alpha, quick, resid, run_k, seed = args
    rng = np.random.default_rng(seed)
    y, true_break = simulate_curve(y_model, T, setup, break_month, rng, resid)
    reps = {"screen_reps": 199, "confirm_reps": 0} if quick else {}
    out = {"seed": seed, "true_break": true_break}
    for d in ranks:
        segs = segmented_scan(T, WindowTester(y, d, alpha=alpha, **reps), min_window, restart_min_window=restart,
                              run_k=run_k)
        out[f"d{d}"] = [g["break_month"] for g in segs if g["break_month"] is not None]
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dataset", choices=["jkv", "treasury_cmt"], default="jkv")
    p.add_argument("--setup", choices=["break", "null3", "null4"], default="break")
    p.add_argument("--T", type=int, default=480)
    p.add_argument("--break-frac", type=float, default=0.5)
    p.add_argument("--ranks", type=int, nargs="+", default=[3, 4])
    p.add_argument("--min-window", type=int, default=60)
    p.add_argument("--restart-min-window", type=int, default=60)
    p.add_argument("--alpha", type=float, default=0.01)
    p.add_argument("--reps", type=int, default=100)
    p.add_argument("--jobs", type=int, default=8)
    p.add_argument("--quick", action="store_true")
    p.add_argument("--run-k", type=int, default=1, help="consecutive rejections needed for a break (1 = original rule)")
    p.add_argument("--resid", choices=["real", "none", "same4"], default="real",
                   help="none = advisor's original spec (degenerate test, see module docstring); same4 = the "
                        "four-factor residual s.d. in both regimes (isolates the factor change from a noise change)")
    a = p.parse_args()
    _, y = {"jkv": load_jkv, "treasury_cmt": load_treasury_cmt_long}[a.dataset]()
    model = make_model(y)
    bm = int(round(a.T * a.break_frac))
    tag = f"{a.dataset}_{a.setup}_f{a.break_frac:g}_mw{a.min_window}_restart{a.restart_min_window}"
    tag += {"none": "_noresid", "same4": "_same4", "real": ""}[a.resid] + (f"_k{a.run_k}" if a.run_k != 1 else "")
    tag += "_quick" if a.quick else ""
    (WK4 / "results").mkdir(exist_ok=True)
    # each finished replication is appended here, so an interrupted run resumes where it stopped
    partial = WK4 / f"results/simreg_{tag}.partial.jsonl"
    done = [json.loads(l) for l in partial.read_text().splitlines()] if partial.exists() else []
    seen = {r["seed"] for r in done}
    jobs = [(model, a.T, a.setup, bm, a.ranks, a.min_window, a.restart_min_window, a.alpha, a.quick, a.resid, a.run_k, 7_000 + i)
            for i in range(a.reps) if 7_000 + i not in seen]
    # one process per replication; the window tests inside each scan run serially
    with ProcessPoolExecutor(a.jobs) as pool, partial.open("a") as fh:
        for r in pool.map(one_rep, jobs):
            fh.write(json.dumps(r) + "\n")
            fh.flush()
            done.append(r)
    res = sorted(done, key=lambda r: r["seed"])[:a.reps]
    spec = {k: v for k, v in vars(a).items()}
    (WK4 / f"results/simreg_{tag}.json").write_text(json.dumps({"spec": spec, "true_break": bm, "reps": res}, indent=1))
    for d in a.ranks:
        n = [len(r[f"d{d}"]) for r in res]
        line = f"d={d}: mean #breaks {np.mean(n):.2f}; P(any break) {np.mean([x > 0 for x in n]):.2f}"
        if a.setup == "break":
            # a forward-growing scan dates a break only once enough post-break months make the test reject,
            # so report the lag of the first break at or after (truth - 12) rather than a symmetric window
            pre = np.mean([any(b < bm - 12 for b in r[f"d{d}"]) for r in res])
            lags = [min((b - bm for b in r[f"d{d}"] if b >= bm - 12), default=None) for r in res]
            hit = [x for x in lags if x is not None and x <= 36]
            line += (f"; P(false break before truth-12) {pre:.2f}; P(first break after truth within 36m) "
                     f"{len(hit) / len(res):.2f}; median lag {np.median(hit) if hit else float('nan'):.0f}m")
        print(line)


if __name__ == "__main__":
    main()
