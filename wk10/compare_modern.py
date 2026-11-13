"""Auxiliary same-date comparison: mixed GSW/FRED versus Treasury par rates.

Run: python wk10/compare_modern.py
The mixed series is not a homogeneous zero-coupon panel; see data/README.md.
"""
from __future__ import annotations

import hashlib
import json

import numpy as np
import pandas as pd

from compare_panels import diagnostics
from diagnose_residuals import ROOT, HERE, MATURITIES, CMT_FILE, acf

GSW_FILE = ROOT / "references" / "JKV2014-data" / "GSW_FRED_80-2608.csv"
TNC_FILE = ROOT / "data" / "derived" / "treasury_par_yields_monthly_1990_2026.csv"
PERIODS = {"2006_2026": ("2006-09", "2026-08"),
           "2006_2016": ("2006-09", "2016-08"),
           "2016_2026": ("2016-09", "2026-08")}


def run() -> None:
    g = pd.read_csv(GSW_FILE)
    g["month"] = pd.to_datetime(g.pop("date").astype(str), format="%Y%m%d").dt.to_period("M")
    c = pd.read_csv(CMT_FILE, parse_dates=["date"])
    c["month"] = c.pop("date").dt.to_period("M")
    t = pd.read_csv(TNC_FILE, parse_dates=["date"])
    t["month"] = t.pop("date").dt.to_period("M")
    cols = [f"m{k}" for k in MATURITIES]
    panels = {"GSW_FRED_mixed": g.set_index("month")[[str(k) for k in MATURITIES]],
              "H15_CMT": c.set_index("month")[cols],
              "Treasury_par": t.set_index("month")[cols]}
    expected = pd.period_range("2006-09", "2026-08", freq="M")
    for source, frame in panels.items():
        frame.columns = MATURITIES
        frame = frame.loc["2006-09":"2026-08"].astype(float)
        if not frame.index.equals(expected) or frame.isna().any().any():
            raise ValueError(f"{source}: missing or misaligned modern panel")
        panels[source] = frame
    rows = []
    for period, (start, end) in PERIODS.items():
        for source, frame in panels.items():
            y = frame.loc[start:end].to_numpy()
            for method, ranks in (("global_PCA", (3, 4, 5)),
                                  ("local_PCA", (3, 4, 5)),
                                  ("Nelson_Siegel", (3,)),
                                  ("Svensson", (4,))):
                for rank in ranks:
                    resid, share = diagnostics(y, method, rank)
                    for i, maturity in enumerate(MATURITIES):
                        rows.append({"period": period, "source": source,
                                     "method": method, "rank": rank, "T": len(y),
                                     "maturity_months": maturity, "rho1": acf(resid, 1)[i],
                                     "rho3": acf(resid, 3)[i], "rho12": acf(resid, 12)[i],
                                     "variance_share": share})
    per = pd.DataFrame(rows)
    summary = (per.groupby(["period", "source", "method", "rank"], sort=False)
               .agg(T=("T", "first"), median_rho1=("rho1", "median"),
                    min_rho1=("rho1", "min"), max_rho1=("rho1", "max"),
                    median_rho3=("rho3", "median"), median_rho12=("rho12", "median"),
                    variance_share=("variance_share", "first"))
               .reset_index())
    diffs = []
    for a, b in (("GSW_FRED_mixed", "H15_CMT"),
                 ("H15_CMT", "Treasury_par")):
        delta = panels[a].to_numpy() - panels[b].to_numpy()
        for i, maturity in enumerate(MATURITIES):
            diffs.append({"source_a": a, "source_b": b, "maturity_months": maturity,
                          "mean_difference_pp": delta[:, i].mean(),
                          "rmse_difference_pp": np.sqrt(np.mean(delta[:, i] ** 2)),
                          "yield_correlation": np.corrcoef(panels[a].iloc[:, i], panels[b].iloc[:, i])[0, 1]})
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    per.to_csv(out / "modern_residuals_by_maturity.csv", index=False, float_format="%.6f")
    summary.to_csv(out / "modern_residuals_summary.csv", index=False, float_format="%.6f")
    pd.DataFrame(diffs).to_csv(out / "modern_yield_comparison.csv", index=False, float_format="%.6f")
    (out / "modern_provenance.json").write_text(json.dumps({
        "sources": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in (GSW_FILE, CMT_FILE, TNC_FILE)},
        "grid": list(MATURITIES), "periods": PERIODS,
        "caution": "GSW/FRED mixes short-end constant-maturity yields with fitted zero yields; descriptive sensitivity only"
    }, indent=2), encoding="utf-8")
    print(summary[["period", "source", "method", "rank", "median_rho1", "median_rho3", "median_rho12"]].to_string(index=False))


if __name__ == "__main__":
    run()
