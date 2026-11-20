"""Visual comparison of three post-baseline Nelson–Siegel shape statistics."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parent / "results"
METHODS = (
    ("Variance", "ns_shape_refined_summary_start1000.csv", "#c15f3e"),
    ("Relative variance", "ns_shape_refined_relative_factor_summary_start1000.csv", "#3b6d87"),
    ("Correlation", "ns_shape_refined_correlation_factor_summary_start1000.csv", "#168576"),
)


def main() -> None:
    tables = [(label, pd.read_csv(OUT / filename), color)
              for label, filename, color in METHODS]
    scenarios = (("null_iid", "null_ar03", "null_ar06", "null_hetero"),
                 ("factor_ar03", "factor_ar06", "factor_hetero"))
    labels = (("Independent", "AR(0.3)", "AR(0.6)", "Heterogeneous AR"),
              ("AR(0.3)", "AR(0.6)", "Heterogeneous AR"))
    fig, axes = plt.subplots(2, 2, figsize=(12, 8), constrained_layout=True)
    for row, dataset in enumerate(("JKV17", "Treasury8")):
        for col in range(2):
            ax = axes[row, col]
            x = np.arange(len(scenarios[col]))
            for name, frame, color in tables:
                subset = frame[frame.dataset == dataset].set_index("scenario")
                values = [100*subset.loc[s, "rejection_rate"] for s in scenarios[col]]
                ax.plot(x, values, marker="o", linewidth=2, color=color, label=name)
            if col == 0:
                ax.axhline(5, color="black", linestyle="--", linewidth=1, label="Nominal 5%")
                ax.set_ylim(0, 12)
                ax.set_title(f"{dataset}: no-change false rejections")
            else:
                ax.set_ylim(0, 100)
                ax.set_title(f"{dataset}: half-strength new curvature")
            ax.set_xticks(x, labels[col], rotation=12, ha="right")
            ax.set_ylabel("Rejection frequency (%)")
            ax.grid(axis="y", alpha=.25)
            if row == col == 0:
                ax.legend(frameon=False, fontsize=9)
    fig.suptitle("Prespecified 120-month baseline; T=240, 500 panels per cell, B=199", fontsize=14)
    fig.savefig(OUT / "ns_shape_size_power.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    main()
