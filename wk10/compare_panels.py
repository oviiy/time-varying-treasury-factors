"""Week 10 descriptive robustness: three yield sources on identical grids.

Run: python wk10/compare_panels.py
Results describe fitted residuals. They are not a structural-break test.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from diagnose_residuals import (ROOT, HERE, MATURITIES, JKV_FILE, CMT_FILE,
                                acf, global_pca, fit_nss, kernel_matrices, local_fit)

TNC_FILE = ROOT / "data" / "derived" / "treasury_par_yields_monthly_1990_2026.csv"
MATS = np.array(MATURITIES)
PERIODS = {"1990_2009": ("1990-01", "2009-12"),
           "1990_1999": ("1990-01", "1999-12"),
           "2000_2009": ("2000-01", "2009-12")}


def load_common() -> dict[str, pd.DataFrame]:
    j = pd.read_csv(JKV_FILE)
    j["month"] = pd.to_datetime(j.pop("date").astype(str), format="%Y%m%d").dt.to_period("M")
    c = pd.read_csv(CMT_FILE, parse_dates=["date"])
    c["month"] = c.pop("date").dt.to_period("M")
    t = pd.read_csv(TNC_FILE, parse_dates=["date"])
    t["month"] = t.pop("date").dt.to_period("M")
    cols = [f"m{k}" for k in MATURITIES]
    panels = {"JKV_zero": j.set_index("month")[[str(k) for k in MATURITIES]],
              "H15_CMT": c.set_index("month")[cols],
              "Treasury_par": t.set_index("month")[cols]}
    for name in panels:
        panels[name].columns = MATS
        panels[name] = panels[name].loc["1990-01":"2009-12"].astype(float)
    expected = pd.period_range("1990-01", "2009-12", freq="M")
    for name, frame in panels.items():
        if not frame.index.equals(expected) or frame.isna().any().any():
            raise ValueError(f"{name}: missing or misaligned observations on common grid")
    return panels


def diagnostics(y: np.ndarray, method: str, rank: int) -> tuple[np.ndarray, float]:
    if method in ("global_PCA", "local_PCA"):
        x = (y - y.mean(axis=0)) / y.std(axis=0, ddof=1)
        if method == "global_PCA":
            resid, share = global_pca(x, rank)
            return resid, share
        _, kernel, _ = kernel_matrices(len(x), x.shape[1])
        fitted = local_fit(x, rank, kernel)["common"]
        return x - fitted, float(1 - np.sum((x - fitted) ** 2) / np.sum(x ** 2))
    lam3, f3, ls3 = fit_nss(y, 3, MATS)
    if rank == 3:
        resid = y - y.mean(axis=0) - f3 @ lam3.T
    else:
        lam4, f4, _ = fit_nss(y, 4, MATS, lam1=ls3[0])
        resid = y - y.mean(axis=0) - f4 @ lam4.T
    centered = y - y.mean(axis=0)
    share = float(1 - np.sum(resid ** 2) / np.sum(centered ** 2))
    return resid, share


def run() -> None:
    panels = load_common()
    output = HERE / "results"
    output.mkdir(exist_ok=True)
    rows: list[dict] = []
    source_rows: list[dict] = []
    for period, (start, end) in PERIODS.items():
        for source, frame in panels.items():
            y = frame.loc[start:end].to_numpy()
            for method, ranks in (("global_PCA", (3, 4, 5)),
                                  ("local_PCA", (3, 4, 5)),
                                  ("Nelson_Siegel", (3,)),
                                  ("Svensson", (4,))):
                for rank in ranks:
                    resid, share = diagnostics(y, method, rank)
                    for i, maturity in enumerate(MATURITIES):
                        rows.append({"period": period, "source": source,
                                     "method": method, "rank": rank,
                                     "T": len(y), "N": len(MATURITIES),
                                     "maturity_months": maturity,
                                     "rho1": acf(resid, 1)[i],
                                     "rho3": acf(resid, 3)[i],
                                     "rho12": acf(resid, 12)[i],
                                     "residual_sd": resid[:, i].std(ddof=1),
                                     "variance_share": share})
    for a, b in (("JKV_zero", "H15_CMT"), ("JKV_zero", "Treasury_par"),
                 ("H15_CMT", "Treasury_par")):
        diff = panels[a].to_numpy() - panels[b].to_numpy()
        for i, maturity in enumerate(MATURITIES):
            source_rows.append({"source_a": a, "source_b": b,
                                "maturity_months": maturity,
                                "mean_difference_pp": diff[:, i].mean(),
                                "rmse_difference_pp": np.sqrt(np.mean(diff[:, i] ** 2)),
                                "yield_correlation": np.corrcoef(panels[a].iloc[:, i], panels[b].iloc[:, i])[0, 1]})
    per = pd.DataFrame(rows)
    summary = (per.groupby(["period", "source", "method", "rank"], sort=False)
               .agg(T=("T", "first"), N=("N", "first"),
                    median_rho1=("rho1", "median"),
                    min_rho1=("rho1", "min"), max_rho1=("rho1", "max"),
                    positive_rho1_share=("rho1", lambda x: (x > 0).mean()),
                    median_rho3=("rho3", "median"),
                    median_rho12=("rho12", "median"),
                    variance_share=("variance_share", "first"))
               .reset_index())
    per.to_csv(output / "three_source_residuals_by_maturity.csv", index=False, float_format="%.6f")
    summary.to_csv(output / "three_source_residuals_summary.csv", index=False, float_format="%.6f")
    pd.DataFrame(source_rows).to_csv(output / "three_source_yield_comparison.csv", index=False, float_format="%.6f")
    (output / "three_source_provenance.json").write_text(json.dumps({
        "sources": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in (JKV_FILE, CMT_FILE, TNC_FILE)},
        "grid": list(MATURITIES), "periods": PERIODS,
        "units": "yield levels in annual percentage points; PCA fits standardized maturity columns; NS/NSS fits raw yield levels",
        "interpretation": "descriptive in-sample residual autocorrelations, not empirical test p-values"
    }, indent=2), encoding="utf-8")
    plot(summary, per)
    print(summary[["period", "source", "method", "rank", "T", "median_rho1", "median_rho3", "median_rho12"]].to_string(index=False))


def plot(summary: pd.DataFrame, per: pd.DataFrame) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # H.15 and Treasury par are numerically identical on this grid; draw once.
    colors = {"JKV_zero": "#192957", "Treasury_par": "#bb663b"}
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    for source, color in colors.items():
        z = summary[(summary.period == "1990_2009") & (summary.source == source) &
                    (summary.method == "global_PCA")]
        label = "JKV zero" if source == "JKV_zero" else "Treasury par (= H.15)"
        axes[0].plot(z["rank"], z.median_rho1, marker="o", lw=2, color=color, label=label)
        q = per[(per.period == "1990_2009") & (per.source == source) &
                (per.method == "global_PCA") & (per["rank"] == 3)]
        axes[1].plot(q.maturity_months / 12, q.rho1, marker="o", lw=2, color=color, label=label)
    axes[0].set(xlabel="Number of static PCA factors", ylabel="Median fitted residual lag-1 correlation",
                title="Same 1990–2009 months and 8 maturities", xticks=[3, 4, 5])
    axes[1].set(xlabel="Maturity (years)", ylabel="Fitted residual lag-1 correlation",
                title="Three-factor static PCA by maturity")
    for ax in axes:
        ax.axhline(0, color="#9ba7b7", lw=1)
        ax.grid(alpha=.18)
    axes[0].legend(frameon=False)
    fig.tight_layout()
    fig.savefig(HERE / "results" / "three_source_residual_comparison.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    run()
