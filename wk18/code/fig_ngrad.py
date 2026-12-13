import pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = ["WenQuanYi Zen Hei"]; plt.rcParams["axes.unicode_minus"] = False
s = pd.read_csv("/mnt/project-files/wk18/results/ngrad_summary.csv")
C = {0.0: "#257de0", 0.6: "#f47230", 0.9: "#00b894"}
fig, ax = plt.subplots(2, 2, figsize=(9, 6.4), sharey=True, sharex=True)
for i, d in enumerate(("generic", "yield")):
    for j, T in enumerate((240, 480)):
        a = ax[i, j]
        a.axhline(5, color="#666666", lw=1, ls="--"); a.text(7.3, 6.5, "5%", color="#666666", fontsize=8)
        for rho, c in C.items():
            g = s[(s.design == d) & (s["T"] == T) & (s.rho == rho)].sort_values("N")
            a.plot(g.N, g.rej_sim, color=c, lw=2, marker="o", ms=5, label=f"AR({rho:g})" if rho else "iid")
            a.text(g.N.iloc[-1] * 1.12, g.rej_sim.iloc[-1], "iid" if rho == 0 else f"AR({rho:g})", color="#191919", fontsize=8, va="center")
        a.set_xscale("log"); a.set_xticks([8, 17, 30, 50, 100, 200]); a.set_xticklabels([8, 17, 30, 50, 100, 200])
        a.set_xlim(7, 400); a.set_ylim(0, 100); a.grid(axis="y", color="#e6e6e6", lw=.8)
        for sp in ("top", "right"): a.spines[sp].set_visible(False)
        a.set_title({"generic": "通用因子模型", "yield": "美债校准（NS 载荷）"}[d] + f"，T={T}", fontsize=10)
        if j == 0: a.set_ylabel("size（%，名义 5%）")
        if i == 1: a.set_xlabel("N（横截面个数，对数刻度）")

fig.suptitle("PSY 原版的 size 随 N 的变化：误差越持久，N 越大反而越差", fontsize=11)
fig.tight_layout(); fig.savefig("/mnt/project-files/wk18/figures/fig18_ngrad.png", dpi=150)
