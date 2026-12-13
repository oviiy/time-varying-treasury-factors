"""Build month-end yield panels for the UK (BoE GLC nominal spot curve) and Japan (MoF JGB par yields).
Usage: python -I build_intl.py <boe_extract_dir> <jgbcme_all.csv> <jgbcme.csv> <outdir>"""
import sys, glob
from pathlib import Path
import numpy as np, pandas as pd, openpyxl

boe, jall, jcur, out = sys.argv[1:5]; out = Path(out)
# --- UK: sheet '4. spot curve', maturities in years on the row starting with 'years:'
frames = []
for f in sorted(glob.glob(str(Path(boe) / "*.xlsx"))):
    ws = openpyxl.load_workbook(f, read_only=True, data_only=True)["4. spot curve"]
    rows = list(ws.iter_rows(values_only=True))
    hdr = next(r for r in rows if r[0] == "years:")
    mats = [m for m in hdr[1:] if m is not None]
    data = [r[:1 + len(mats)] for r in rows if hasattr(r[0], "year")]
    d = pd.DataFrame(data, columns=["date"] + [round(12 * m) for m in mats])
    frames.append(d)
uk = pd.concat(frames).drop_duplicates("date").sort_values("date")
uk["date"] = pd.to_datetime(uk.date).dt.strftime("%Y-%m-%d")
keep = [6, 12, 18, 24, 30, 36, 48, 60, 72, 84, 96, 108, 120]
uk = uk[["date"] + keep]; uk[keep] = uk[keep].apply(pd.to_numeric, errors="coerce")
uk.to_csv(out / "UK_GLC_full.csv", index=False)
# 6-month spot has scattered gaps before 1991; main UK panel uses 1-10y (12 maturities), contiguous months only
k12 = [m for m in keep if m >= 12]
ok = uk[k12].notna().all(axis=1).to_numpy()
last_bad = np.where(~ok)[0].max() if (~ok).any() else -1
ukc = uk.iloc[last_bad + 1:][["date"] + k12]
ukc.to_csv(out / "UK12.csv", index=False)

# --- Japan: daily par yields 1Y..40Y; month-end = last trading day of the month
def rd(p):
    d = pd.read_csv(p, skiprows=1, na_values="-", encoding="latin-1")
    d = d[pd.to_datetime(d.Date, format="%Y/%m/%d", errors="coerce").notna()]
    d["Date"] = pd.to_datetime(d.Date, format="%Y/%m/%d"); return d
jp = pd.concat([rd(jall), rd(jcur)]).drop_duplicates("Date").sort_values("Date")
jp = jp.groupby(jp.Date.dt.to_period("M")).last().reset_index(drop=True)
jp["date"] = (jp.Date + pd.offsets.MonthEnd(0)).dt.strftime("%Y-%m-%d")
cols = [f"{k}Y" for k in range(1, 11)]
j = jp[["date"] + cols].rename(columns={f"{k}Y": 12 * k for k in range(1, 11)})
j.to_csv(out / "JP_MoF_full.csv", index=False)
j = j[j.date <= "2026-11-30"]   # drop the current, incomplete month
jc = j.dropna(); jc.to_csv(out / "JP10.csv", index=False)
for n, d in (("UK12", ukc), ("JP10", jc)):
    print(n, d.shape, d.date.iloc[0], d.date.iloc[-1], "gaps:", (pd.to_datetime(d.date).dt.to_period("M").diff().dropna() != pd.offsets.MonthEnd(1)).sum() if False else "")
    print(d.describe().loc[["mean", "min", "max"]].round(2).to_string())
