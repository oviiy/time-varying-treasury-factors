"""Compare full-sample size/power across bandwidth and bootstrap rules."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
iid = pd.read_csv(HERE / "results" / "bandwidth_test_summary.csv")
ar = pd.read_csv(HERE / "results" / "bandwidth_ar_test_summary.csv")
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(2, 2, figsize=(11, 7), sharex=True, sharey="col", constrained_layout=True)
for row, (dataset, title) in enumerate([("JKV17", "JKV · 17 maturities"), ("Treasury8", "Treasury · 8 maturities")]):
    for method, data, color, linestyle in [
        ("Original iid bootstrap", iid, "#C65D3A", "-"),
        ("Per-maturity AR bootstrap", ar, "#0F766E", "--"),
    ]:
        for col, scenario in enumerate(["null3_ar03", "alt3to4_ar03"]):
            d = data[(data.dataset == dataset) & (data.scenario == scenario)].sort_values("scale")
            ax[row, col].plot(d.scale, 100 * d.reject_rate, marker="o", color=color, ls=linestyle, lw=2,
                              label=method)
    ax[row, 0].axhline(5, color="#172554", lw=1, ls=":", label="Nominal 5%")
    for col in range(2):
        ax[row, col].set_title(title + (" · no change (size)" if col == 0 else " · half-strength 3→4 (power)"))
        ax[row, col].set_ylim(-2, 105)
        ax[row, col].grid(axis="y", alpha=.2)
        ax[row, col].set_xlabel("Bandwidth multiplier c")
    ax[row, 0].set_ylabel("Rejection rate (%)")
fig.suptitle("Narrowing h whitens fitted residuals, but does not repair iid-bootstrap size", fontsize=14,
             fontweight="bold", color="#172554")
handles, labels = ax[0, 0].get_legend_handles_labels()
fig.legend(handles, labels, loc="lower center", ncol=3, bbox_to_anchor=(.5, -.035), frameon=False)
out = HERE / "results" / "bandwidth_inference_tradeoff.png"
fig.savefig(out, dpi=180, bbox_inches="tight", facecolor="white")
print(out)
