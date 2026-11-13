"""Compact size/power comparison from the cached Week 10 Monte Carlo table."""
from __future__ import annotations

import numpy as np
import pandas as pd

from diagnose_residuals import HERE


def run() -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    df = pd.read_csv(HERE / "results" / "bootstrap_study_summary.csv")
    methods = ["paper_iid", "ar1_global", "ar1_local", "ar1_pooled",
               "ar1_oracle_rho", "prewhiten_pooled"]
    labels = {"paper_iid": "Paper IID", "ar1_global": "AR1 global",
              "ar1_local": "AR1 local", "ar1_pooled": "AR1 pooled",
              "ar1_oracle_rho": "AR1 true rho", "prewhiten_pooled": "Common prewhiten"}
    colors = {"paper_iid": "#b45241", "ar1_global": "#192957",
              "ar1_local": "#087f78", "ar1_pooled": "#708bb0",
              "ar1_oracle_rho": "#a77e32", "prewhiten_pooled": "#714e89"}
    fig, axes = plt.subplots(2, 2, figsize=(12, 8), sharex=True, sharey=True)
    for row, dataset in enumerate(("JKV17", "Treasury8")):
        for col, (prefix, title) in enumerate((("null", "Size, fixed loadings"),
                                                ("alt", "Power, 3→4 factor at T/2"))):
            ax = axes[row, col]
            for method in methods:
                sub = df[(df.dataset == dataset) & (df.method == method) &
                         (df.scenario.isin([f"{prefix}_iid", f"{prefix}_ar03", f"{prefix}_ar06"]))]
                if len(sub) != 3:
                    continue
                sub = sub.sort_values("true_error_rho")
                ax.errorbar(sub.true_error_rho, sub.rejection_rate, yerr=1.96 * sub.mc_se,
                            marker="o", lw=1.7, capsize=2, color=colors[method], label=labels[method])
            if col == 0:
                ax.axhline(.05, color="black", ls="--", lw=1, alpha=.6)
            ax.set(title=f"{dataset} · {title}", ylim=(-.06, 1.06),
                   xticks=[0, .3, .6], xlabel="True error AR(1) coefficient")
            ax.grid(alpha=.16)
    axes[0, 0].set_ylabel("Rejection frequency")
    axes[1, 0].set_ylabel("Rejection frequency")
    handles, labs = axes[0, 1].get_legend_handles_labels()
    fig.legend(handles, labs, loc="lower center", ncol=3, frameon=False,
               bbox_to_anchor=(.5, -.02))
    fig.tight_layout(rect=(0, .07, 1, 1))
    fig.savefig(HERE / "results" / "bootstrap_size_power.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    # Fixed-rank loading shift: same null rows, distinct alternative from 3→4.
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharex=True, sharey=True)
    for ax, dataset in zip(axes, ("JKV17", "Treasury8")):
        for method in methods:
            sub = df[(df.dataset == dataset) & (df.method == method) &
                     (df.scenario.isin(("alt_loading_iid", "alt_loading_ar03", "alt_loading_ar06")))]
            if len(sub) != 3:
                continue
            sub = sub.sort_values("true_error_rho")
            ax.errorbar(sub.true_error_rho, sub.rejection_rate, yerr=1.96 * sub.mc_se,
                        marker="o", lw=1.7, capsize=2, color=colors[method], label=labels[method])
        ax.set(title=dataset, xlabel="True error AR(1) coefficient",
               xticks=[0, .3, .6], ylim=(-.06, 1.06))
        ax.grid(alpha=.16)
    axes[0].set_ylabel("Rejection frequency: loading shift")
    handles, labs = axes[0].get_legend_handles_labels()
    fig.legend(handles, labs, loc="lower center", ncol=3, frameon=False,
               bbox_to_anchor=(.5, -.08))
    fig.suptitle("Fixed factor count; third-factor loading changes at T/2")
    fig.tight_layout(rect=(0, .12, 1, .94))
    fig.savefig(HERE / "results" / "bootstrap_loading_power.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    # A direct size/power pairing under extra dependence structures.
    robust_methods = ("paper_iid", "ar1_global", "ar1_local",
                      "ar1_pooled", "ar1_oracle_rho", "prewhiten_pooled")
    pairs = (("null_ar03_cross", "alt_ar03_cross", "Cross-maturity innovation correlation"),
             ("null_ar_hetero", "alt_ar_hetero", "Different AR coefficients by maturity"))
    fig, axes = plt.subplots(2, 2, figsize=(11, 8), sharex=True)
    yy = np.arange(len(robust_methods))
    for row, dataset in enumerate(("JKV17", "Treasury8")):
        for col, (null, alt, title) in enumerate(pairs):
            ax = axes[row, col]
            a = df[(df.dataset == dataset) & (df.scenario == null)].set_index("method")
            b = df[(df.dataset == dataset) & (df.scenario == alt)].set_index("method")
            if all(m in a.index and m in b.index for m in robust_methods):
                ax.barh(yy - .18, a.loc[list(robust_methods), "rejection_rate"],
                        height=.33, color="#a6b4c9", label="Null size")
                ax.barh(yy + .18, b.loc[list(robust_methods), "rejection_rate"],
                        height=.33, color="#276980", label="3→4 power")
            ax.axvline(.05, ls="--", lw=1, color="#974b3f")
            ax.set(yticks=yy, yticklabels=[labels[m] for m in robust_methods],
                   xlim=(0, 1.03), title=f"{dataset}: {title}", xlabel="Rejection frequency")
            ax.invert_yaxis()
            ax.grid(axis="x", alpha=.16)
    handles, labs = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labs, loc="lower center", ncol=2, frameon=False,
               bbox_to_anchor=(.5, -.02))
    fig.tight_layout(rect=(0, .05, 1, 1))
    fig.savefig(HERE / "results" / "bootstrap_robustness.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    run()
