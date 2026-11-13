"""Out-of-sample predictability of PCA fitted residuals across yield sources.

The PCA loading space and AR coefficients are trained on the first 70% of
months. The final 30% are held out. This is a descriptive one-step residual
forecast diagnostic, not a valid adjustment to the Su-Wang p-value.
"""
from __future__ import annotations

import hashlib
import json

import numpy as np
import pandas as pd

from compare_panels import load_common
from diagnose_residuals import HERE, MATURITIES, acf


def load_modern() -> dict[str, pd.DataFrame]:
    g = pd.read_csv(HERE / "data" / "GSW_FRED_80-2608.csv")
    g["month"] = pd.to_datetime(g.pop("date").astype(str), format="%Y%m%d").dt.to_period("M")
    t = pd.read_csv(HERE / "data" / "treasury_par_yields_monthly_1990_2026.csv", parse_dates=["date"])
    t["month"] = t.pop("date").dt.to_period("M")
    cols = [f"m{x}" for x in MATURITIES]
    out = {"GSW_FRED_mixed": g.set_index("month")[[str(x) for x in MATURITIES]],
           "Treasury_par": t.set_index("month")[cols]}
    for name, frame in out.items():
        frame.columns = MATURITIES
        out[name] = frame.loc["2006-09":"2026-08"].astype(float)
    return out


def pca_residuals(y: np.ndarray, rank: int, train_end: int) -> np.ndarray:
    mean = y[:train_end].mean(axis=0)
    sd = y[:train_end].std(axis=0, ddof=1)
    x = (y - mean) / sd
    _, _, vt = np.linalg.svd(x[:train_end], full_matrices=False)
    v = vt[:rank].T
    return x - (x @ v) @ v.T


def fit_univariate(e: np.ndarray, order: int, pooled: bool = False) -> np.ndarray:
    """Separate AR(p) OLS coefficients, or a single pooled AR(1) slope."""
    n = e.shape[1]
    if pooled:
        a = e[:-1]
        b = e[1:]
        slope = float(np.sum(a * b) / np.sum(a * a))
        return np.full((1, n), slope)
    coefs = np.zeros((order, n))
    x = np.column_stack([e[order - lag:-lag] for lag in range(1, order + 1)])
    for j in range(n):
        design = x[:, j::n]
        coefs[:, j] = np.linalg.lstsq(design, e[order:, j], rcond=None)[0]
    return coefs


def predict_univariate(e: np.ndarray, coefs: np.ndarray) -> np.ndarray:
    pred = np.zeros_like(e)
    order = len(coefs)
    for lag in range(1, order + 1):
        pred[order:] += e[order - lag:-lag] * coefs[lag - 1]
    return pred


def ridge_var(e: np.ndarray, train_end: int) -> tuple[np.ndarray, float]:
    """VAR(1), ridge penalty chosen using a chronological validation tail."""
    sd = e[:train_end].std(axis=0, ddof=1)
    z = e / sd
    valid_start = int(train_end * .75)
    x_fit, y_fit = z[:valid_start - 1], z[1:valid_start]
    x_val, y_val = z[valid_start - 1:train_end - 1], z[valid_start:train_end]
    penalties = [0., .01 * train_end, .1 * train_end, train_end, 10. * train_end]
    scores = []
    for penalty in penalties:
        coef = (np.linalg.lstsq(x_fit, y_fit, rcond=None)[0] if penalty == 0
                else np.linalg.solve(x_fit.T @ x_fit + penalty * np.eye(e.shape[1]), x_fit.T @ y_fit))
        scores.append(float(np.mean((y_val - x_val @ coef) ** 2)))
    chosen = penalties[int(np.argmin(scores))]
    x, y = z[:train_end - 1], z[1:train_end]
    coef = (np.linalg.lstsq(x, y, rcond=None)[0] if chosen == 0
            else np.linalg.solve(x.T @ x + chosen * np.eye(e.shape[1]), x.T @ y))
    pred = np.zeros_like(e)
    pred[1:] = (z[:-1] @ coef) * sd
    return pred, chosen


def run() -> None:
    panels = {("1990_2009", name): frame for name, frame in load_common().items()
              if name != "H15_CMT"}
    panels.update({("2006_2026", name): frame for name, frame in load_modern().items()})
    rows = []
    maturity_rows = []
    for (window, source), frame in panels.items():
        if len(frame) != 240 or frame.isna().any().any():
            raise ValueError(f"{window}/{source} is incomplete")
        train_end = 168
        for rank in (3, 4):
            e = pca_residuals(frame.to_numpy(), rank, train_end)
            base = e[train_end:]
            base_mse = float(np.mean(base ** 2))
            models = {"AR0": (np.zeros_like(e), None)}
            for order in (1, 2, 3):
                coef = fit_univariate(e[:train_end], order)
                models[f"AR{order}_individual"] = (predict_univariate(e, coef), coef)
            pooled = fit_univariate(e[:train_end], 1, pooled=True)
            models["AR1_pooled"] = (predict_univariate(e, pooled), pooled)
            var_pred, penalty = ridge_var(e, train_end)
            models["VAR1_ridge"] = (var_pred, penalty)
            ar1_pred = models["AR1_individual"][0]
            for i, maturity in enumerate(MATURITIES):
                base_i = base[:, i]
                innovation_i = base_i - ar1_pred[train_end:, i]
                maturity_rows.append({"window": window, "source": source, "rank": rank,
                                      "maturity_months": maturity,
                                      "train_ar1_coefficient": float(models["AR1_individual"][1][0, i]),
                                      "test_raw_rho1": float(acf(base[:, [i]], 1)[0]),
                                      "test_innovation_rho1": float(acf(innovation_i[:, None], 1)[0]),
                                      "test_mse_ratio": float(np.mean(innovation_i ** 2) /
                                                              np.mean(base_i ** 2))})
            for name, (pred, detail) in models.items():
                err = base - pred[train_end:]
                rows.append({"window": window, "source": source, "rank": rank,
                             "train_start": str(frame.index[0]),
                             "train_end": str(frame.index[train_end - 1]),
                             "test_start": str(frame.index[train_end]),
                             "test_end": str(frame.index[-1]),
                             "method": name, "test_T": len(err),
                             "test_mse_ratio_to_AR0": float(np.mean(err ** 2) / base_mse),
                             "test_median_rho1_innovation": float(np.median(acf(err, 1))),
                             "test_min_rho1_innovation": float(np.min(acf(err, 1))),
                             "test_max_rho1_innovation": float(np.max(acf(err, 1))),
                             "median_AR1_coefficient": (float(np.median(detail[0])) if isinstance(detail, np.ndarray)
                                                         else np.nan),
                             "ridge_penalty": (detail if name == "VAR1_ridge" else np.nan)})
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    df = pd.DataFrame(rows)
    df.to_csv(out / "ar_holdout_diagnostics.csv", index=False, float_format="%.6f")
    pd.DataFrame(maturity_rows).to_csv(out / "ar1_holdout_by_maturity.csv", index=False,
                                        float_format="%.6f")
    plot(df, out)
    (out / "ar_holdout_provenance.json").write_text(json.dumps({
        "input_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                         for p in (HERE / "data").glob("*.csv")},
        "train_months": 168, "holdout_months": 72,
        "pca": "train means, SD and loading space fixed; projection uses current yield",
        "AR": "coefficients train only; forecasts use observed lagged residuals; no future residual in predictors",
        "warning": "descriptive one-step residual predictability; does not validate a structural-change test"
    }, indent=2), encoding="utf-8")
    print(df[["window", "source", "rank", "method", "test_mse_ratio_to_AR0",
              "test_median_rho1_innovation", "median_AR1_coefficient"]].to_string(index=False))


def plot(df: pd.DataFrame, out) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    methods = ["AR0", "AR1_individual", "AR2_individual", "AR3_individual",
               "AR1_pooled", "VAR1_ridge"]
    short = ["AR0", "AR1", "AR2", "AR3", "pooled AR1", "ridge VAR1"]
    panels = [("1990_2009", "JKV_zero"), ("1990_2009", "Treasury_par"),
              ("2006_2026", "GSW_FRED_mixed"), ("2006_2026", "Treasury_par")]
    fig, axes = plt.subplots(2, 2, figsize=(12, 7.5), sharex=True)
    for ax, (window, source) in zip(axes.flat, panels):
        sub = df[(df.window == window) & (df.source == source) & (df["rank"] == 3)]
        sub = sub.set_index("method").loc[methods]
        ax.plot(short, sub.test_mse_ratio_to_AR0, marker="o", color="#192957", label="Holdout MSE / AR0")
        ax.plot(short, sub.test_median_rho1_innovation, marker="s", color="#bb663b",
                label="Median innovation lag-1 correlation")
        ax.set(title=f"{source}: {window.replace('_', '–')}", ylim=(-.1, 1.05))
        ax.grid(alpha=.18)
        ax.tick_params(axis="x", rotation=35)
    axes[0, 0].legend(frameon=False, loc="upper right", fontsize=8)
    fig.suptitle("Three-factor fixed train PCA: final 72-month residual diagnostics", fontsize=14)
    fig.tight_layout()
    fig.savefig(out / "ar_holdout_comparison.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    run()
