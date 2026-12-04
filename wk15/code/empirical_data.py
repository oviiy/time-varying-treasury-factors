"""Real-data samples for wk14: the wk13 samples plus two longer panels.

JKV17   Fama-Bliss unsmoothed zeros (JKV 2014 data), 17 maturities, 1970-2009
Tsy8    Treasury par yields, 8 maturities (3m..10y), 1990-2026           (as wk13)
CMT8    H.15 constant-maturity yields, same 8 maturities, 1982-2026 (new; all 8 exist from 1982-01)
GSW17   GSW Svensson zeros 12m-120m + FRED 3m/6m, 9m interpolated, 17 maturities, 1981-09..2026-08
        (new; smoothed curve, so idiosyncratic errors are fitting errors of a 6-parameter curve)
"""
from pathlib import Path
import numpy as np, pandas as pd
import os
ROOT = Path(os.environ.get("TVTF_ROOT", Path(__file__).resolve().parents[2] / "time-varying-treasury-factors"))
D = ROOT / "wk10" / "data"
M8 = (3, 6, 12, 24, 36, 60, 84, 120)


def _panel(df, cols):
    df = df[["date"] + cols].dropna()
    return df.assign(date=pd.to_datetime(df.date.astype(str)))


def panels():
    j = pd.read_csv(D / "UnsmFB_70-09.csv"); jc = [c for c in j.columns if c != "date"]
    t = pd.read_csv(D / "treasury_par_yields_monthly_1990_2026.csv")
    h = pd.read_csv(D / "treasury_cmt_h15_monthly_1962_2026.csv")
    g = pd.read_csv(D / "GSW_FRED_80-2608.csv"); gc = [c for c in g.columns if c != "date"]
    m8 = [f"m{k}" for k in M8]
    return {"JKV17": _panel(j, jc), "Tsy8": _panel(t, m8), "CMT8": _panel(h, m8), "GSW17": _panel(g, gc)}


def window(p, start, end):
    d = p[(p.date >= start) & (p.date <= end + "-12-31")]
    return d.drop(columns="date").to_numpy(float)


# name: (panel, start, end)
SAMPLES = {
    "JKV17 1970-1989": ("JKV17", "1970", "1989"),
    "JKV17 1990-2009": ("JKV17", "1990", "2009"),
    "JKV17 1970-2009": ("JKV17", "1970", "2009"),
    "JKV17 1980-1999": ("JKV17", "1980", "1999"),
    "JKV17 1985-2007": ("JKV17", "1985", "2007"),
    "Tsy8 1990-2009": ("Tsy8", "1990", "2009"),
    "Tsy8 1990-2007": ("Tsy8", "1990", "2007"),
    "Tsy8 2010-2026": ("Tsy8", "2010", "2026"),
    "Tsy8 1990-2026": ("Tsy8", "1990", "2026"),
    "CMT8 1982-1999": ("CMT8", "1982", "1999"),
    "CMT8 1990-2009": ("CMT8", "1990", "2009"),
    "CMT8 1982-2007": ("CMT8", "1982", "2007"),
    "GSW17 1990-2009": ("GSW17", "1990", "2009"),
    "GSW17 1982-2007": ("GSW17", "1982", "2007"),
    "GSW17 2010-2026": ("GSW17", "2010", "2026"),
}


def get(name):
    pan, a, b = SAMPLES[name]
    x = window(panels()[pan], a + "-01-01", b)
    return (x - x.mean(0)) / x.std(0, ddof=1)
