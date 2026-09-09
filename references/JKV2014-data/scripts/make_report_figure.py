import os
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

os.chdir(os.path.dirname(os.path.abspath(__file__)))
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

mats = np.array(
    [3, 6, 9, 12, 15, 18, 21, 24, 30, 36, 48, 60, 72, 84, 96, 108, 120],
    dtype=float,
)

ext = pd.read_csv(os.path.join(root, "UnsmFB_GSW_70-2608.csv"))
ymd = (ext["date"] // 100).values.astype(int)
y = ext[[str(int(m)) for m in mats]].values

fig, axes = plt.subplots(1, 2, figsize=(11, 3.7))

# left: yields at selected maturities over time
for i, (lab, m) in enumerate([("3m", 0), ("3y", 9), ("10y", 16)]):
    axes[0].plot(ymd, y[:, m], lw=1.1, label=lab)
axes[0].set_title("US zero-coupon yields, 1970:01--2026:08")
axes[0].set_xlabel("Year")
axes[0].set_ylabel("Yield (\\%)")
axes[0].legend(loc="upper right", ncol=1, fontsize=8)

# right: August 2026 curve
tau_all = np.linspace(3, 360, 400)
gsw = pd.read_csv(
    os.path.join(root, "feds200628.csv"), comment="#", skiprows=8
)
gsw["Date"] = pd.to_datetime(gsw["Date"])
gsw = gsw[gsw["Date"] == gsw["Date"].max()].iloc[0]
b0, b1, b2, b3, t1, t2 = (
    gsw["BETA0"], gsw["BETA1"], gsw["BETA2"], gsw["BETA3"],
    gsw["TAU1"], gsw["TAU2"],
)
tau_y = tau_all / 12.0
e1 = np.exp(-tau_y / t1)
lam1 = (1 - e1) / (tau_y / t1)
e2 = np.exp(-tau_y / t2)
lam2 = (1 - e2) / (tau_y / t2)
curve = b0 + b1 * lam1 + b2 * (lam1 - e1) + b3 * (lam2 - e2)
axes[1].plot(tau_all, curve, lw=1.4, color="tab:blue", label="GSW daily (2026-08-28)")
last = y[-1]
axes[1].plot(mats, last, "o", ms=4, color="tab:red",
             label="Monthly panel (2026:08)")
axes[1].set_title("Yield curve, August 2026")
axes[1].set_xlabel("Maturity (months)")
axes[1].set_ylabel("Yield (\\%)")
axes[1].legend(fontsize=8)
axes[1].set_xlim(0, 360)
fig.tight_layout()
outdir = os.path.join(root, "report")
os.makedirs(outdir, exist_ok=True)
fig.savefig(os.path.join(outdir, "figure_data.pdf"))
print("figure saved")
