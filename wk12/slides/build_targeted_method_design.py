"""Advisor-facing, slide-ready diagram of the conditional fourth-curvature test."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch


HERE = Path(__file__).resolve().parent
OUT = HERE / "assets" / "targeted_method_design.png"
BG, NAVY, TEAL, INK, MUTED = "#F6F3EC", "#172554", "#0F766E", "#152033", "#5E6878"
MIST, PALE, WHITE, RED = "#E7ECF3", "#D8EAE7", "#FFFFFF", "#AA4D43"
plt.rcParams.update({"font.family": "Arial", "font.size": 14})


def box(ax, xy, size, color, title, body, title_color=NAVY):
    x, y = xy
    w, h = size
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.014,rounding_size=0.012",
                                linewidth=0, facecolor=color))
    ax.text(x+.018, y+h-.055, title, fontsize=16, fontweight="bold", color=title_color, va="top")
    ax.text(x+.018, y+h-.115, body, fontsize=13, color=INK, va="top", linespacing=1.5)


def arrow(ax, x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                 mutation_scale=20, linewidth=2, color=TEAL))


fig, ax = plt.subplots(figsize=(16, 9), dpi=150)
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.axis("off")

ax.text(.045, .955, "A conditional test for a new fourth curvature", fontsize=27,
        fontweight="bold", color=NAVY, va="top")
ax.text(.045, .892, "Question: after a prespecified stable period, does a new shape appear across maturities?",
        fontsize=16, color=MUTED, va="top")
ax.plot([.045, .955], [.855, .855], color=TEAL, linewidth=2)

box(ax, (.045, .565), (.272, .235), MIST, "1  Stable baseline · months 1–120",
    "Estimate the existing three yield-curve\nshapes and each tenor's AR noise.")
box(ax, (.365, .565), (.272, .235), PALE, "2  Candidate fourth shape",
    "Take an extra curvature direction\nindependent of the first three shapes.")
box(ax, (.685, .565), (.272, .235), MIST, "3  Later months · 121–240",
    "Project residuals onto that shape;\ncompare variation before/after\ncandidate dates 120, 132, …, 180.")
arrow(ax, .32, .68, .362, .68)
arrow(ax, .64, .68, .682, .68)

box(ax, (.045, .282), (.565, .215), WHITE, "4  Rebuild the no-change reference",
    "Simulate persistent AR errors under fixed three-factor loadings.\nFor each bootstrap panel, refit the baseline and repeat the full scan.")
box(ax, (.645, .282), (.312, .215), PALE, "Decision · 5% level",
    "Size = false rejection under no change.\nPower = detection when a fourth\nshape is planted. Reject if p < 0.05.")
ax.add_patch(FancyArrowPatch((.82, .56), (.55, .505), arrowstyle="-|>",
                             connectionstyle="arc3,rad=-0.22", mutation_scale=20,
                             linewidth=2, color=TEAL))
arrow(ax, .61, .389, .64, .389)

ax.add_patch(FancyBboxPatch((.045, .085), .912, .128, boxstyle="round,pad=0.012,rounding_size=0.012",
                            linewidth=1.5, edgecolor=RED, facecolor=BG))
ax.text(.065, .185, "What needs advisor judgment", fontsize=16, fontweight="bold", color=RED, va="top")
ax.text(.065, .137, "The first 120 months and the noise covariance must be stable. A noise-volatility shift alone can also trigger rejection.",
        fontsize=13.5, color=INK, va="top")

fig.savefig(OUT, dpi=150, facecolor=BG, bbox_inches="tight", pad_inches=.12)
plt.close(fig)
print(OUT)
