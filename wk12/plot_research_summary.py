"""Plot size and power from completed 500-repetition experiments."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
METHODS = {"tenor_ar": "Tenor AR(1)", "subspace_var2": "Residual VAR(2)",
           "adaptive_ar": "Adaptive AR"}
COLORS = {"tenor_ar": "#c15f3e", "subspace_var2": "#3b6d87", "adaptive_ar": "#168576"}


def main() -> None:
    tables = {}
    for method in METHODS:
        suffix = "_start1000" if method == "adaptive_ar" else ""
        path = RESULTS / f"crosscov_{method}_summary{suffix}.csv"
        if path.exists():
            tables[method] = pd.read_csv(path)
    scenarios = (("null_iid", "null_ar03", "null_hetero"),
                 ("factor_ar03", "loading_ar03", "factor_hetero", "loading_hetero"))
    labels = (("Independent", "AR(0.3)", "Heterogeneous AR"),
              ("New factor, AR", "Loading shift, AR", "New factor, heterogeneous", "Loading shift, heterogeneous"))
    fig, axes = plt.subplots(2, 2, figsize=(12, 8), constrained_layout=True)
    for row, dataset in enumerate(("JKV17", "Treasury8")):
        for col in range(2):
            ax = axes[row, col]
            cats = scenarios[col]
            x = np.arange(len(cats))
            for i, (method, frame) in enumerate(tables.items()):
                indexed = frame[frame.dataset == dataset].set_index("scenario")
                vals = [indexed.loc[s, "rejection_rate"]*100 if s in indexed.index else np.nan for s in cats]
                ax.plot(x, vals, marker="o", lw=2, color=COLORS[method], label=METHODS[method])
            if col == 0:
                ax.axhline(5, color="black", linestyle="--", lw=1, label="Nominal 5%")
                ax.set_ylim(0, 13)
                ax.set_title(f"{dataset}: false rejections under no change")
            else:
                ax.set_ylim(0, 70)
                ax.set_title(f"{dataset}: detection of half-strength changes")
            ax.set_xticks(x, labels[col], rotation=18, ha="right")
            ax.set_ylabel("Rejection frequency (%)")
            ax.grid(axis="y", alpha=.25)
            if row == 0 and col == 0:
                ax.legend(frameon=False, fontsize=9)
    fig.suptitle("Exploratory calibration and detection; T=240, 500 panels per cell", fontsize=15)
    fig.savefig(RESULTS / "size_power_comparison.png", dpi=180)
    plt.close(fig)

    weak_path = RESULTS / "crosscov_adaptive_ar_summary_start1000.csv"
    strong_path = RESULTS / "crosscov_adaptive_ar_summary_strength1_start2000.csv"
    stress_path = RESULTS / "adaptive_ar06_stress_summary.csv"
    if all(p.exists() for p in (weak_path, strong_path, stress_path)):
        weak = pd.concat((pd.read_csv(weak_path), pd.read_csv(stress_path)), ignore_index=True)
        strong = pd.read_csv(strong_path)
        fig, axes = plt.subplots(2, 2, figsize=(11, 7), constrained_layout=True)
        for row, dataset in enumerate(("JKV17", "Treasury8")):
            for col, kind in enumerate(("factor", "loading")):
                ax = axes[row, col]
                cats = (f"{kind}_ar03", f"{kind}_ar06", f"{kind}_hetero")
                for frame, label, color in ((weak, "Half strength", "#c15f3e"),
                                            (strong, "Full strength", "#168576")):
                    selected = frame[frame.dataset == dataset].set_index("scenario")
                    vals = [selected.loc[s, "rejection_rate"]*100 for s in cats]
                    ax.plot(np.arange(3), vals, marker="o", lw=2, color=color, label=label)
                ax.set_xticks(np.arange(3), ("AR(0.3)", "AR(0.6)", "Heterogeneous AR"))
                ax.set_ylim(0, 100)
                ax.set_ylabel("Detection frequency (%)")
                ax.set_title(f"{dataset}: {'factor arrival' if kind == 'factor' else 'loading shift'}")
                ax.grid(axis="y", alpha=.25)
                if row == col == 0:
                    ax.legend(frameon=False)
        fig.suptitle("Signal strength and serial error both change power", fontsize=15)
        fig.savefig(RESULTS / "power_strength_and_ar.png", dpi=180)
        plt.close(fig)


if __name__ == "__main__":
    main()
