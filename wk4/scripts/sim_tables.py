"""Format small-N size (Table 3) and power (Table 4) replicas from sim_size_power.csv."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from wk4_common import WK4

NULL = ["1", "2", "3"]
df = pd.read_csv(WK4 / "results/sim_size_power.csv", dtype={"dgp": str})
g = (df.groupby(["dgp", "N", "T"])[["rej01", "rej05", "rej10"]].mean() * 100).round(1)
g["reps"] = df.groupby(["dgp", "N", "T"]).size()
g["J_median"] = df.groupby(["dgp", "N", "T"])["J"].median().round(2)
g = g.reset_index()
g["mc_se_5pct"] = (100 * np.sqrt(0.05 * 0.95 / g["reps"])).round(1)
size, power = g[g.dgp.isin(NULL)], g[~g.dgp.isin(NULL)]


def wide(t, col):
    w = t.pivot_table(index=["dgp", "T"], columns="N", values=col)
    w.columns = [f"N={c}" for c in w.columns]
    return w.reset_index()


for name, t in (("table3_size_smallN", size), ("table4_power_smallN", power)):
    t.to_csv(WK4 / f"results/{name}.csv", index=False)
    lines = [f"# {name} (rejection %, 500 replications, B=199, true R=2)", ""]
    for col, label in (("rej05", "5% level"), ("rej10", "10% level"), ("rej01", "1% level")):
        w = wide(t, col)
        lines += [f"## {label}", "", "| " + " | ".join(w.columns) + " |",
                  "|" + "---|" * len(w.columns)]
        lines += ["| " + " | ".join(str(v) for v in row) + " |" for row in w.itertuples(index=False)]
        lines.append("")
    (WK4 / f"results/{name}.md").write_text("\n".join(lines))

fig, axes = plt.subplots(1, 2, figsize=(11, 3.6), sharey=True)
for ax, T in zip(axes, (100, 200)):
    for dgp in NULL:
        s = size[(size.dgp == dgp) & (size["T"] == T) & (size.N <= 20)].sort_values("N")
        ax.plot(s.N, s.rej05, marker="o", label=f"DGP {dgp}")
    ax.axhline(5, color="k", ls="--", lw=1)
    se = 100 * np.sqrt(0.05 * 0.95 / 500)
    ax.axhspan(5 - 2 * se, 5 + 2 * se, color="grey", alpha=.15)
    ax.set(title=f"Empirical size at 5%, T={T}", xlabel="N (cross-section)")
axes[0].set_ylabel("rejection rate (%)")
axes[0].legend(frameon=False)
fig.tight_layout()
fig.savefig(WK4 / "figures/size_vs_N.png", dpi=150)
print(size.to_string(index=False))
print(power.to_string(index=False))
