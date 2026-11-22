"""Illustrate the maturity loadings behind the targeted fourth-shape test."""
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "wk10"))
from bootstrap_study import read_models  # noqa: E402

model, maturities = read_models()["JKV17"]
loadings = model[4][0]
earlier = loadings[:, 2] / loadings[:, 2].max()
later = loadings[:, 3] / loadings[:, 3].max()

plt.rcParams.update({
    "font.family": "Arial", "font.size": 18,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#5E6878", "axes.labelcolor": "#172554",
    "xtick.color": "#5E6878", "ytick.color": "#5E6878",
    "figure.facecolor": "#F6F3EC", "axes.facecolor": "#F6F3EC",
})
fig, ax = plt.subplots(figsize=(7.6, 3.0))
ax.plot(maturities / 12, earlier, "o-", color="#172554", lw=3.5, ms=6,
        label="Existing curvature")
ax.plot(maturities / 12, later, "o-", color="#0F766E", lw=3.5, ms=6,
        label="Candidate fourth curvature")
ax.set_xlim(0, 10.2)
ax.set_ylim(0, 1.08)
ax.set_xlabel("Maturity (years)")
ax.set_ylabel("Loading, normalized")
ax.set_yticks([0, .5, 1])
ax.grid(alpha=.18)
ax.legend(frameon=False, loc="lower right", fontsize=15)
fig.subplots_adjust(left=.12, right=.98, bottom=.23, top=.96)
fig.savefig(Path(__file__).resolve().parent / "assets/targeted_fourth_shape.png", dpi=180)
plt.close(fig)
