"""Germany: Bundesbank zero-coupon (Svensson) curve on listed Federal securities, monthly, 1-10y.
Usage: python -I build_de.py <dir with R01.csv..R10.csv> <outdir>"""
import sys
from pathlib import Path
import pandas as pd
src, out = Path(sys.argv[1]), Path(sys.argv[2])
cols = {}
for k in range(1, 11):
    d = pd.read_csv(src / f"R{k:02d}.csv", sep=";", header=None, skiprows=9, usecols=[0, 1], names=["m", "v"],
                    encoding="utf-8-sig", dtype=str)
    d = d[d.m.str.match(r"^\d{4}-\d{2}$", na=False)]
    cols[12 * k] = pd.Series(pd.to_numeric(d.v.str.replace(",", "."), errors="coerce").values, index=d.m.values)
de = pd.DataFrame(cols)
de.index = (pd.PeriodIndex(de.index, freq="M").to_timestamp(how="end")).strftime("%Y-%m-%d")
de = de.dropna(); de.index.name = "date"
de.to_csv(out / "DE10.csv")
print(de.shape, de.index[0], de.index[-1]); print(de.describe().loc[["mean", "min", "max"]].round(2).to_string())
