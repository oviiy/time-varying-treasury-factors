"""Build updated monthly yield panels in TXT and CSV formats:
Fama-Bliss 1970:01-2009:12 plus GSW/Svensson nominal zero-coupon yields
2010:01-2026:08 at the same 17 maturities (3..120 months)."""

import os
import numpy as np
import pandas as pd

os.chdir(os.path.dirname(os.path.abspath(__file__)))

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MATURITIES = np.array(
    [3, 6, 9, 12, 15, 18, 21, 24, 30, 36, 48, 60, 72, 84, 96, 108, 120],
    dtype=float,
)

# ---- read the original Fama-Bliss panel ----
fb = pd.read_csv(
    os.path.join(root, "UnsmFB_70-09.txt"),
    sep=r"\s+",
    skiprows=1,
    header=None,
)
fb.columns = ["date"] + [f"m{m}" for m in MATURITIES.astype(int)]
fb["ym"] = (fb["date"] // 100).astype(int)
fb["date"] = fb["date"].astype(int)
print("FB months:", fb["ym"].iloc[0], "->", fb["ym"].iloc[-1], "n =", len(fb))

# ---- parse the Fed GSW CSV (daily Svensson parameters) ----
raw = pd.read_csv(
    os.path.join(root, "feds200628.csv"),
    comment="#",
    skiprows=8,
)
raw["Date"] = pd.to_datetime(raw["Date"])
raw = raw[["Date", "BETA0", "BETA1", "BETA2", "BETA3", "TAU1", "TAU2"]].copy()
for c in ["BETA0", "BETA1", "BETA2", "BETA3", "TAU1", "TAU2"]:
    raw[c] = pd.to_numeric(raw[c], errors="coerce")
raw = raw.dropna().sort_values("Date").reset_index(drop=True)
print("GSW daily:", raw["Date"].iloc[0].date(), "->", raw["Date"].iloc[-1].date(),
      "rows =", len(raw))


def sven_yield(row, tau_years):
    """Svensson zero-coupon yield (percent) at maturity tau_years."""
    b0, b1, b2, b3, t1, t2 = row[["BETA0", "BETA1", "BETA2", "BETA3", "TAU1", "TAU2"]]
    tau = np.asarray(tau_years, dtype=float)
    tau = np.maximum(tau, 1e-8)
    e1 = np.exp(-tau / t1)
    lam1 = (1.0 - e1) / (tau / t1)
    lam2 = (1.0 - np.exp(-tau / t2)) / (tau / t2)
    return b0 + b1 * lam1 + b2 * (lam1 - e1) + b3 * (lam2 - np.exp(-tau / t2))


tau_months = MATURITIES
tau_years = tau_months / 12.0

# month-end observation: last available trading day of each calendar month
raw["ym"] = raw["Date"].dt.year * 100 + raw["Date"].dt.month
gsw_monthly_all = raw.groupby("ym", as_index=False).last().copy()
for i, m in enumerate(MATURITIES.astype(int)):
    gsw_monthly_all[f"m{m}"] = gsw_monthly_all.apply(
        lambda r: sven_yield(r, tau_years[i]), axis=1
    )
gsw_monthly = gsw_monthly_all[gsw_monthly_all["ym"] >= 201001].copy()
gsw_monthly["date"] = gsw_monthly["Date"].dt.strftime("%Y%m%d").astype(int)
print("GSW monthly:", gsw_monthly["ym"].iloc[0], "->", gsw_monthly["ym"].iloc[-1],
      "n =", len(gsw_monthly))

# ---- short end correction for 2010+ (FRED constant-maturity bill rates) ----
# DGS3MO / DGS6MO are actual Treasury bill market rates; the GSW/Svensson
# curve is fitted to coupon securities only and its <1y extrapolation is
# unreliable at the zero-lower-bound period. 9M is a linear interpolation
# between the FRED 6M and the GSW 1Y yield.
def load_fred_monthend(path, col):
    df = pd.read_csv(path, parse_dates=["observation_date"])
    df["ym"] = df["observation_date"].dt.year * 100 + df["observation_date"].dt.month
    df = df.dropna(subset=[col]).sort_values("observation_date")
    # last valid observation of each month
    out = df.groupby("ym").last()[col]
    return out


fred_paths = {
    3: os.path.join(root, "dgs3mo.csv"),
    6: os.path.join(root, "dgs6mo.csv"),
}
fred_corr = {}
for m, path in fred_paths.items():
    if os.path.exists(path):
        fred_corr[m] = load_fred_monthend(path, {3: "DGS3MO", 6: "DGS6MO"}[m])
        print(f"FRED month-end {m}M series ready")
    else:
        raise FileNotFoundError(f"missing {path}")

for idx in gsw_monthly.index:
    ym = gsw_monthly.at[idx, "ym"]
    y3 = fred_corr[3].get(ym, np.nan)
    y6 = fred_corr[6].get(ym, np.nan)
    y12 = gsw_monthly.at[idx, "m12"]
    if np.isnan(y3) or np.isnan(y6):
        raise ValueError(f"no FRED rate for {ym}")
    gsw_monthly.at[idx, "m3"] = y3
    gsw_monthly.at[idx, "m6"] = y6
    gsw_monthly.at[idx, "m9"] = 0.5 * (y6 + y12)
print("short end corrected with FRED DGS3MO/DGS6MO and interpolated 9M")

# ---- splice ----
cols = ["date", "ym"] + [f"m{m}" for m in MATURITIES.astype(int)]
ext = pd.concat(
    [fb[cols], gsw_monthly[cols]], ignore_index=True
)
ext = ext.sort_values("ym").reset_index(drop=True)
print("extended months:", ext["ym"].iloc[0], "->", ext["ym"].iloc[-1], "n =", len(ext))

# overlap check (2009:12 FB vs 2009:12 GSW, both available)
overlap = ext[(ext["ym"] == 200912)].iloc[0]
g09 = gsw_monthly_all[gsw_monthly_all["ym"] == 200912].iloc[0]
diff = np.array([overlap[f"m{m}"] - g09[f"m{m}"] for m in MATURITIES.astype(int)])
print("FB-GSW overlap 2009:12 diff (bp):", np.round(diff * 100, 1))

# TXT (original archive format: date YYYYMMDD followed by 17 yields)
out_txt = os.path.join(root, "UnsmFB_GSW_70-2608.txt")
with open(out_txt, "w") as fh:
    fh.write("\t".join([""] + [str(int(m)) for m in MATURITIES]) + "\n")
    for _, row in ext.iterrows():
        vals = "\t".join(f"{row[f'm{m}']:.6f}" for m in MATURITIES.astype(int))
        fh.write(f"{int(row['date'])}\t{vals}\n")
print("wrote", out_txt)

# CSV (standard format with a date column and 17 maturity columns)
out_csv = os.path.join(root, "UnsmFB_GSW_70-2608.csv")
with open(out_csv, "w", newline="") as fh:
    fh.write("date," + ",".join(str(int(m)) for m in MATURITIES) + "\n")
    for _, row in ext.iterrows():
        vals = ",".join(f"{row[f'm{m}']:.6f}" for m in MATURITIES.astype(int))
        fh.write(f"{int(row['date'])},{vals}\n")
print("wrote", out_csv)

# CSV of the original Fama-Bliss panel only
out_fb = os.path.join(root, "UnsmFB_70-09.csv")
with open(out_fb, "w", newline="") as fh:
    fh.write("date," + ",".join(str(int(m)) for m in MATURITIES) + "\n")
    for _, row in fb.iterrows():
        vals = ",".join(f"{row[f'm{m}']:.6f}" for m in MATURITIES.astype(int))
        fh.write(f"{int(row['date'])},{vals}\n")
print("wrote", out_fb)
