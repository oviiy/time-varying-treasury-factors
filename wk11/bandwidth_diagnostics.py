"""Local-PCA bandwidth diagnostics, with factor count fixed at 3 or 4.

Run from the repository root: python wk11/bandwidth_diagnostics.py
Blocked CV excludes each six-month validation block and a six-month buffer
from the local covariance fit. The held-out month's factor score is still
projected from its own cross section; this tests loading reconstruction,
not forecasting the yield curve. CV does not validate a structural test.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
SOURCE_DATA = HERE.parent / "wk10" / "data"
sys.path.insert(0, str(HERE.parent / "wk10"))

from diagnose_residuals import MATURITIES, acf, global_pca, load_panels
from su_wang_monthly import fit, kernel_matrices

SCALES = (0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0)
BLOCK = 6
GAP = 6


def panels() -> dict[str, np.ndarray]:
    out = {key: y for key, (_, y, _) in load_panels().items()}
    g = pd.read_csv(SOURCE_DATA / "GSW_FRED_80-2608.csv")
    g["month"] = pd.to_datetime(g.pop("date").astype(str), format="%Y%m%d").dt.to_period("M")
    p = pd.read_csv(SOURCE_DATA / "treasury_par_yields_monthly_1990_2026.csv", parse_dates=["date"])
    p["month"] = p.pop("date").dt.to_period("M")
    monthly = pd.period_range("2006-09", "2026-08", freq="M")
    for name, frame, cols in (
        ("GSW_modern_8", g, [str(m) for m in MATURITIES]),
        ("Treasury_modern_8", p, [f"m{m}" for m in MATURITIES]),
    ):
        frame = frame.set_index("month").loc[monthly, cols]
        if frame.isna().any().any() or len(frame) != 240:
            raise ValueError(f"{name}: incomplete modern panel")
        out[name] = frame.to_numpy(float)
    return out


def blocked_cv(x: np.ndarray, kernel: np.ndarray) -> dict[int, tuple[float, float, float]]:
    """Rank-specific held-out reconstruction, with no held-out loadings."""
    t, n = x.shape
    errors = {3: np.full((t, n), np.nan), 4: np.full((t, n), np.nan)}
    effective = np.full(t, np.nan)
    for month in range(t):
        first = (month // BLOCK) * BLOCK
        last = min(first + BLOCK, t)
        excluded = slice(max(0, first - GAP), min(t, last + GAP))
        weight = kernel[:, month].copy()
        weight[excluded] = 0.0
        positive = np.count_nonzero(weight > 0)
        total = weight.sum()
        if positive < 9 or total <= 0:
            continue
        effective[month] = total * total / np.sum(weight * weight)
        if effective[month] < 9:
            continue
        covariance = (x.T * weight) @ x / total
        eig, vectors = np.linalg.eigh(covariance)
        vectors = vectors[:, ::-1]
        if eig[-4] <= 1e-12:
            continue
        for rank in (3, 4):
            basis = vectors[:, :rank]
            errors[rank][month] = x[month] - basis @ (basis.T @ x[month])
    median_effective = float(np.nanmedian(effective)) if np.isfinite(effective).any() else np.nan
    return {
        rank: (float(np.nanmean(e * e)) if np.isfinite(e).any() else np.nan,
               float(np.isfinite(e[:, 0]).mean()), median_effective)
        for rank, e in errors.items()
    }


def run() -> None:
    rows = []
    selected = []
    source = panels()
    for name, y in source.items():
        x = (y - y.mean(axis=0)) / y.std(axis=0, ddof=1)
        t, n = x.shape
        h0, _, _ = kernel_matrices(t, n)
        print(f"{name}: T={t}, N={n}, paper half-window={t*h0:.1f} months", flush=True)
        for rank in (3, 4):
            residual, _ = global_pca(x, rank)
            rows.append({"panel": name, "rank": rank, "scale": 0.0,
                         "h": 0.0, "half_window_months": 0.0,
                         "median_rho1": float(np.median(acf(residual, 1))),
                         "median_rho3": float(np.median(acf(residual, 3))),
                         "mse": float(np.mean(residual * residual)),
                         "cv_mse": np.nan, "cv_coverage": np.nan,
                         "cv_effective_n_median": np.nan})
        for scale in SCALES:
            h = h0 * scale
            _, kernel, _ = kernel_matrices(t, n, h)
            cv = blocked_cv(x, kernel)
            for rank in (3, 4):
                fitted = fit(x, rank, kernel)
                residual = x - fitted["common"]
                rows.append({"panel": name, "rank": rank, "scale": scale,
                             "h": h, "half_window_months": t * h,
                             "median_rho1": float(np.median(acf(residual, 1))),
                             "median_rho3": float(np.median(acf(residual, 3))),
                             "mse": float(np.mean(residual * residual)),
                             "cv_mse": cv[rank][0], "cv_coverage": cv[rank][1],
                             "cv_effective_n_median": cv[rank][2]})
    result = pd.DataFrame(rows)
    for (name, rank), group in result.groupby(["panel", "rank"]):
        eligible = group[(group.scale >= 0.5) & (group.cv_coverage >= 0.9)]
        if len(eligible):
            chosen = eligible.loc[eligible.cv_mse.idxmin()]
            selected.append({"panel": name, "rank": rank,
                             "cv_scale": chosen.scale, "cv_mse": chosen.cv_mse,
                             "cv_coverage": chosen.cv_coverage,
                             "paper_cv_mse": float(group[group.scale == 1].cv_mse.iloc[0]),
                             "median_rho1_at_cv": chosen.median_rho1,
                             "paper_median_rho1": float(group[group.scale == 1].median_rho1.iloc[0])})
    out = HERE / "results"
    result.to_csv(out / "bandwidth_real_grid.csv", index=False, float_format="%.6f")
    pd.DataFrame(selected).to_csv(out / "bandwidth_cv_selection.csv", index=False, float_format="%.6f")
    (out / "bandwidth_provenance.json").write_text(json.dumps({
        "data_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                        for p in SOURCE_DATA.glob("*.csv")},
        "scales": SCALES, "validation_block_months": BLOCK, "gap_months": GAP,
        "standardization": "full-window, per maturity, ddof=1, as in the SW test",
        "selection": "minimum blocked-CV cross-sectional reconstruction MSE among c>=0.5 with >=90% eligible months",
        "limitation": "CV selects loading reconstruction only; factor score uses held-out cross section; h selection is not repeated in a test bootstrap",
    }, indent=2), encoding="utf-8")
    plot(result)
    print(pd.DataFrame(selected).to_string(index=False), flush=True)


def plot(df: pd.DataFrame) -> None:
    labels = (("JKV_full_17", "JKV 1970–2009"),
              ("CMT_full_8", "CMT 1981–2026"),
              ("JKV_matched_8", "JKV 1981–2009, 8 maturities"),
              ("CMT_matched_8", "CMT same months"),
              ("GSW_modern_8", "GSW/FRED 2006–2026"),
              ("Treasury_modern_8", "Treasury par same months"))
    fig, axes = plt.subplots(3, 2, figsize=(11, 10), sharex=True, sharey=True)
    for ax, (name, title) in zip(axes.flat, labels):
        for rank, color in ((3, "#192957"), (4, "#087f78")):
            part = df[(df["panel"] == name) & (df["rank"] == rank) & (df["scale"] > 0)]
            ax.plot(part.scale, part.median_rho1, marker="o", lw=1.8,
                    color=color, label=f"{rank} factors")
        ax.axvline(1, color="#bd613f", ls="--", lw=1)
        ax.set(title=title, ylim=(-0.1, 1), xticks=SCALES)
        ax.grid(alpha=.18)
    for ax in axes[-1]:
        ax.set_xlabel("Bandwidth multiplier c (paper rule = 1)")
    for ax in axes[:, 0]:
        ax.set_ylabel("Median local-residual lag-1 correlation")
    axes[0, 0].legend(frameon=False)
    fig.tight_layout()
    fig.savefig(HERE / "results" / "bandwidth_residual_acf.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    fig, axes = plt.subplots(3, 2, figsize=(11, 10), sharex=True)
    for ax, (name, title) in zip(axes.flat, labels):
        for rank, color in ((3, "#192957"), (4, "#087f78")):
            part = df[(df["panel"] == name) & (df["rank"] == rank) & (df["scale"] > 0)]
            ax.plot(part.scale, part.cv_mse, marker="o", lw=1.8,
                    color=color, label=f"{rank} factors")
        ax.axvline(1, color="#bd613f", ls="--", lw=1)
        ax.set(title=title, xticks=SCALES)
        ax.grid(alpha=.18)
    for ax in axes[-1]:
        ax.set_xlabel("Bandwidth multiplier c (paper rule = 1)")
    for ax in axes[:, 0]:
        ax.set_ylabel("Blocked CV reconstruction MSE")
    axes[0, 0].legend(frameon=False)
    fig.tight_layout()
    fig.savefig(HERE / "results" / "bandwidth_block_cv.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    run()
