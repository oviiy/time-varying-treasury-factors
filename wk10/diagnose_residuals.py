"""Week 10: describe temporal dependence left by alternative curve fits.

Run from any directory: python wk10/diagnose_residuals.py
This is a diagnostic only. It does not re-calibrate or validate a new bootstrap.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
W9 = next((p for p in (ROOT / "wk9" / "handover", ROOT / "handover")
           if (p / "data" / "UnsmFB_70-09.csv").exists()
           and (p / "code" / "sim_regime_break.py").exists()), None)
if W9 is None:
    raise FileNotFoundError("Week 9 handover inputs not found in wk9/handover or handover")
sys.path.insert(0, str(W9 / "code"))

from sim_regime_break import fit_nss  # noqa: E402: same NS/NSS fitting helper as Week 9
from su_wang_monthly import fit as local_fit, kernel_matrices  # noqa: E402

MATURITIES = (3, 6, 12, 24, 36, 60, 84, 120)
JKV_FILE = W9 / "data" / "UnsmFB_70-09.csv"
CMT_FILE = W9 / "data" / "treasury_cmt_h15_monthly_1962_2026.csv"


def source_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_panels() -> dict[str, tuple[pd.Series, np.ndarray, np.ndarray]]:
    jkv = pd.read_csv(JKV_FILE)
    jkv["month"] = pd.to_datetime(jkv.pop("date").astype(str), format="%Y%m%d").dt.to_period("M")
    cmt = pd.read_csv(CMT_FILE, parse_dates=["date"])
    cmt["month"] = cmt.pop("date").dt.to_period("M")
    cmt = cmt[(cmt.month >= "1981-09") & (cmt.month <= "2026-08")].copy()
    cmt_cols = [f"m{k}" for k in MATURITIES]
    if cmt[cmt_cols].isna().any().any():
        raise ValueError("The selected eight CMT maturities must have no missing observations")
    jkv_cols = [c for c in jkv.columns if c != "month"]
    panels = {
        "JKV_full_17": (jkv.month, jkv[jkv_cols].to_numpy(float), np.array([int(c) for c in jkv_cols])),
        "CMT_full_8": (cmt.month, cmt[cmt_cols].to_numpy(float), np.array(MATURITIES)),
    }
    a = jkv[(jkv.month >= "1981-09") & (jkv.month <= "2009-12")].copy()
    b = cmt[(cmt.month >= "1981-09") & (cmt.month <= "2009-12")].copy()
    aa = a.set_index("month")
    bb = b.set_index("month")
    common = aa.index.intersection(bb.index)
    expected = pd.period_range("1981-09", "2009-12", freq="M")
    if not common.equals(expected):
        raise ValueError("Matched monthly samples are not complete and aligned")
    panels["JKV_matched_8"] = (pd.Series(common), aa.loc[common, [str(k) for k in MATURITIES]].to_numpy(float), np.array(MATURITIES))
    panels["CMT_matched_8"] = (pd.Series(common), bb.loc[common, cmt_cols].to_numpy(float), np.array(MATURITIES))
    return panels


def acf(x: np.ndarray, lag: int) -> np.ndarray:
    """Column-wise Pearson correlation of lagged pairs, matching Week 9."""
    current = x[lag:] - x[lag:].mean(axis=0)
    previous = x[:-lag] - x[:-lag].mean(axis=0)
    den = np.sqrt(np.sum(current * current, axis=0) * np.sum(previous * previous, axis=0))
    return np.divide(np.sum(current * previous, axis=0), den,
                     out=np.full(x.shape[1], np.nan), where=den > 0)


def global_pca(x: np.ndarray, rank: int) -> tuple[np.ndarray, float]:
    u, s, vt = np.linalg.svd(x, full_matrices=False)
    fitted = (u[:, :rank] * s[:rank]) @ vt[:rank]
    resid = x - fitted
    share = 1 - float(np.sum(resid * resid) / np.sum(x * x))
    return resid, share


def record(rows: list[dict], panel: str, family: str, rank: int, x: np.ndarray,
           resid: np.ndarray, mats: np.ndarray, explained: float | None = None) -> None:
    r1, r3, r12 = acf(resid, 1), acf(resid, 3), acf(resid, 12)
    # Report the fitted AR(1) coefficient only as a description, not as proof
    # that an AR(1) bootstrap yields valid inference.
    for i, maturity in enumerate(mats):
        rows.append({
            "panel": panel, "fit": family, "rank": rank, "T": len(x), "N": x.shape[1],
            "maturity_months": int(maturity), "rho1": float(r1[i]),
            "rho3": float(r3[i]), "rho12": float(r12[i]),
            "residual_sd": float(np.std(resid[:, i], ddof=1)),
            "fit_variance_share": explained if explained is not None else "",
        })


def run() -> None:
    panels = load_panels()
    rows: list[dict] = []
    for name, (_, y, mats) in panels.items():
        # This is the same per-maturity standardization used by the SW test.
        x = (y - y.mean(axis=0)) / y.std(axis=0, ddof=1)
        _, kernel, _ = kernel_matrices(len(x), x.shape[1])
        for rank in (3, 4, 5):
            e, share = global_pca(x, rank)
            record(rows, name, "global_PCA_standardized", rank, x, e, mats, share)
            local = local_fit(x, rank, kernel)
            record(rows, name, "local_PCA_standardized", rank, x, x - local["common"], mats)
        lam3, f3, lambdas3 = fit_nss(y, 3, mats)
        e3 = y - y.mean(axis=0) - f3 @ lam3.T
        record(rows, name, "Nelson_Siegel_raw", 3, y, e3, mats)
        lam4, f4, _ = fit_nss(y, 4, mats, lam1=lambdas3[0])
        e4 = y - y.mean(axis=0) - f4 @ lam4.T
        record(rows, name, "Svensson_raw", 4, y, e4, mats)

    df = pd.DataFrame(rows)
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    df.to_csv(out / "residual_acf_by_maturity.csv", index=False, float_format="%.6f")
    summary = (df.groupby(["panel", "fit", "rank"], sort=False)
               .agg(T=("T", "first"), N=("N", "first"),
                    median_rho1=("rho1", "median"), min_rho1=("rho1", "min"),
                    max_rho1=("rho1", "max"), median_rho3=("rho3", "median"),
                    median_rho12=("rho12", "median"),
                    positive_rho1_share=("rho1", lambda v: float((v > 0).mean())),
                    variance_share=("fit_variance_share", "first"))
               .reset_index())
    summary.to_csv(out / "residual_acf_summary.csv", index=False, float_format="%.6f")
    (out / "provenance.json").write_text(json.dumps({
        "inputs": {str(p.relative_to(ROOT)): source_hash(p) for p in (JKV_FILE, CMT_FILE)},
        "method": "Lag-k autocorrelation of each in-sample fitted residual series; PCA inputs standardized per maturity; NS/NSS on raw yields; local PCA uses Su-Wang paper bandwidth.",
        "matched_window": ["1981-09", "2009-12"], "matched_maturities_months": MATURITIES,
    }, indent=2), encoding="utf-8")
    make_figure(summary)
    print(summary[["panel", "fit", "rank", "T", "N", "median_rho1", "variance_share"]].to_string(index=False))


def make_figure(summary: pd.DataFrame) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), sharey=True)
    colors = {"global_PCA_standardized": "#192957", "local_PCA_standardized": "#087f78",
              "Nelson_Siegel_raw": "#bc8736", "Svensson_raw": "#bd613f"}
    for ax, suffix, title in zip(axes, ("full", "matched"), ("Full available samples", "Matched months and 8 maturities")):
        sub = summary[summary.panel.str.contains(suffix)]
        for panel, linestyle in (("JKV", "-"), ("CMT", "--")):
            for fit in ("global_PCA_standardized", "local_PCA_standardized"):
                z = sub[sub.panel.str.startswith(panel) & (sub.fit == fit)]
                ax.plot(z["rank"], z.median_rho1, marker="o", lw=2, ls=linestyle,
                        color=colors[fit], label=f"{panel} {fit.split('_')[0]} PCA")
            for fit, label, rank in (("Nelson_Siegel_raw", "NS", 3), ("Svensson_raw", "NSS", 4)):
                z = sub[sub.panel.str.startswith(panel) & (sub.fit == fit)]
                ax.scatter([rank], z.median_rho1, marker="s" if panel == "JKV" else "D", s=60,
                           color=colors[fit], label=f"{panel} {label}")
        ax.axhline(0, color="#9ba7b7", lw=1)
        ax.set(xlim=(2.7, 5.3), xticks=[3, 4, 5], xlabel="Number of factors", title=title)
        ax.grid(axis="y", alpha=.18)
    axes[0].set_ylabel("Median residual lag-1 autocorrelation")
    handles, labels = axes[1].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=4, fontsize=8, bbox_to_anchor=(.5, -.04))
    fig.tight_layout(rect=(0, .12, 1, 1))
    fig.savefig(HERE / "results" / "residual_autocorrelation.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    run()
