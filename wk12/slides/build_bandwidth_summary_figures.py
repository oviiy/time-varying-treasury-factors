"""Render the bandwidth evidence and kernel schematic for the five-slide deck.

Run from the repository root. Values are read from the saved Week 11 grid.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
ASSETS = Path(__file__).resolve().parent / "assets"
GRID = pd.read_csv(ROOT / "wk11/results/bandwidth_real_grid.csv")
NAVY, TEAL, MUTED, PAPER = "#172554", "#0F766E", "#5E6878", "#F6F3EC"

plt.rcParams.update({
    "font.family": "Arial",
    "font.size": 17,
    "mathtext.fontset": "custom",
    "mathtext.rm": "Arial",
    "mathtext.it": "Arial:italic",
    "mathtext.bf": "Arial:bold",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": MUTED,
    "axes.labelcolor": NAVY,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "figure.facecolor": PAPER,
    "axes.facecolor": PAPER,
})

fig, axes = plt.subplots(1, 2, figsize=(17.0, 4.0), sharey=True)
for ax, panel, title in zip(
    axes, ["JKV_full_17", "CMT_full_8"], ["JKV · 17 maturities", "Treasury CMT · 8 maturities"]
):
    for rank, color in [(3, NAVY), (4, TEAL)]:
        rows = GRID[(GRID.panel == panel) & (GRID["rank"] == rank) & (GRID.scale > 0)]
        ax.plot(rows.scale, rows.median_rho1, "o-", lw=3.4, ms=8, color=color, label=f"{rank} factors")
    ax.axvline(1, color="#C65B3A", lw=2, ls="--")
    ax.set_title(title, color=NAVY, weight="bold", fontsize=22, pad=12)
    ax.set_xticks([0.25, 0.5, 0.75, 1, 1.5, 2, 3])
    ax.set_xticklabels([".25", ".5", ".75", "1", "1.5", "2", "3"], fontsize=18)
    ax.set_xlim(0.17, 3.06)
    ax.set_ylim(0.1, 0.79)
    ax.grid(alpha=0.2)
    ax.set_xlabel(r"$c=h/h_0$")
axes[0].set_ylabel("Median residual lag-1 correlation")
axes[0].legend(frameon=False, loc="upper left", fontsize=18)
fig.subplots_adjust(left=0.072, right=0.99, bottom=0.23, top=0.82, wspace=0.11)
fig.savefig(ASSETS / "bandwidth_grid_short.png", dpi=180)
plt.close(fig)

plt.rcParams.update({"font.size": 20})
lags = np.linspace(-95, 95, 381)
fig, ax = plt.subplots(figsize=(6.7, 4.2))
for half_window, color, label in [
    (71.4, NAVY, "Original h: ±71 months"),
    (35.7, TEAL, "0.5 × h: ±36 months"),
]:
    weight = 0.75 / half_window * np.maximum(1 - (lags / half_window) ** 2, 0)
    ax.plot(lags, weight, color=color, lw=3.2, label=label)
ax.axvline(0, color=MUTED, alpha=0.45, lw=1)
ax.set_xlim(-95, 95)
ax.set_ylim(0, 0.024)
ax.set_title("Kernel weights near month t", color=NAVY, weight="bold", fontsize=20, pad=12)
ax.set_xlabel("Months from t (JKV example)")
ax.set_ylabel("Kernel weight")
ax.set_yticks([])
ax.legend(frameon=False, loc="upper right", fontsize=17)
fig.subplots_adjust(left=0.09, right=0.99, bottom=0.23, top=0.84)
fig.savefig(ASSETS / "bandwidth_kernel_short.png", dpi=180)
plt.close(fig)

fig, ax = plt.subplots(figsize=(5.0, 1.5))
for half_window, color in [(71.4, NAVY), (35.7, TEAL)]:
    weight = 0.75 / half_window * np.maximum(1 - (lags / half_window) ** 2, 0)
    ax.plot(lags, weight, color=color, lw=4)
ax.set_xlim(-85, 85)
ax.set_ylim(0, 0.024)
ax.axis("off")
fig.subplots_adjust(left=0, right=1, bottom=0.01, top=0.99)
fig.savefig(ASSETS / "bandwidth_kernel_mini.png", dpi=180, transparent=True, pad_inches=0)
plt.close(fig)

def equation(text: str, name: str, width: float) -> None:
    """Render all three slide equations in one sans-serif math style."""
    fig, ax = plt.subplots(figsize=(width, 0.7))
    ax.axis("off")
    ax.text(0, 0.5, text, color=NAVY, fontsize=24, va="center")
    fig.savefig(ASSETS / name, dpi=180, transparent=True,
                bbox_inches="tight", pad_inches=0.015)
    plt.close(fig)


equation(r"$h_{0}=\frac{2.35}{\sqrt{12}}T^{-1/5}N^{-1/10}$",
         "bandwidth_original_eq_short.png", 7.5)
equation(r"$u_{it}=\rho u_{i,t-1}+\sqrt{1-\rho^2}\,\nu_{it}$",
         "dgp_error_eq_short.png", 7.5)
equation(r"$\hat e_{it}=\phi_i\hat e_{i,t-1}+\nu_{it}$",
         "ar_eq_short.png", 6.0)
