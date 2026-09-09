"""Build the supervisor-prescribed 240-month GSW + FRED panel from raw CSVs.

No JKV fitted parameters, forecasts, or spliced yield observations are used.
The JKV maturity grid and supervisor's short-end construction are retained.
"""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MATURITIES = np.array([3, 6, 9, 12, 15, 18, 21, 24, 30, 36, 48, 60, 72, 84, 96, 108, 120])
START, END = "2006-09", "2026-08"


def svensson(parameters, years):
    tau = np.asarray(years)[None, :]
    b0, b1, b2, b3, t1, t2 = [parameters[c].to_numpy()[:, None] for c in
        ["BETA0", "BETA1", "BETA2", "BETA3", "TAU1", "TAU2"]]
    x1, x2 = tau / t1, tau / t2
    a1, a2 = -np.expm1(-x1) / x1, -np.expm1(-x2) / x2
    return b0 + b1*a1 + b2*(a1-np.exp(-x1)) + b3*(a2-np.exp(-x2))


def build():
    raw = ROOT / "data/raw"
    g = pd.read_csv(raw / "feds200628.csv", skiprows=9, parse_dates=["Date"])
    pars = ["BETA0", "BETA1", "BETA2", "BETA3", "TAU1", "TAU2"]
    g = g.dropna(subset=pars).sort_values("Date")
    g["month"] = g.Date.dt.to_period("M")
    g = g[g.month.between(pd.Period(START), pd.Period(END))]
    # Tail chooses one actual row, avoiding column-specific last-nonmissing dates.
    me = g.groupby("month", sort=True).tail(1).reset_index(drop=True)
    expected = pd.period_range(START, END, freq="M")
    assert list(me.month) == list(expected) and len(me) == 240
    assert (me["TAU1"] > 0).all() and (me["TAU2"] > 0).all()
    panel = svensson(me, MATURITIES / 12)
    annual = svensson(me, np.arange(1, 11))
    published = me[[f"SVENY{i:02d}" for i in range(1, 11)]].to_numpy()
    max_error = float(np.nanmax(np.abs(annual-published)))
    assert max_error <= 0.000051, max_error
    audit = me[["month", "Date"]].copy()
    audit.columns = ["month", "gsw_date"]
    for maturity, series_id in [(3, "DGS3MO"), (6, "DGS6MO")]:
        f = pd.read_csv(raw / f"dgs{maturity}mo.csv", parse_dates=["observation_date"])
        f[series_id] = pd.to_numeric(f[series_id], errors="coerce")
        f = f.dropna().sort_values("observation_date")
        chosen = pd.merge_asof(me[["Date"]], f, left_on="Date", right_on="observation_date", direction="backward")
        assert chosen.observation_date.dt.to_period("M").tolist() == list(expected)
        assert (chosen.observation_date <= chosen.Date).all()
        panel[:, np.where(MATURITIES == maturity)[0][0]] = chosen[series_id]
        audit[f"fred_{maturity}m_date"] = chosen.observation_date
        audit[f"fred_{maturity}m_value"] = chosen[series_id]
    panel[:, 2] = (panel[:, 1] + panel[:, 3]) / 2
    assert np.isfinite(panel).all()
    result = pd.DataFrame(panel, columns=[f"m{m}" for m in MATURITIES])
    result.insert(0, "date", me.Date.dt.strftime("%Y-%m-%d"))
    out = ROOT / "data/derived"
    out.mkdir(parents=True, exist_ok=True)
    target = out / "monthly_yields_2006_2026.csv"
    result.to_csv(target, index=False, float_format="%.10f")
    audit.to_csv(out / "monthly_source_dates.csv", index=False)
    summary = {
        "start_month": START, "end_month": END, "T": 240, "N": 17,
        "first_observation_date": result.date.iloc[0], "last_observation_date": result.date.iloc[-1],
        "maturity_months": MATURITIES.tolist(), "units": "percentage points per annum, mixed published conventions",
        "short_end_rule": "3M=DGS3MO; 6M=DGS6MO; 9M=(6M+GSW 12M)/2, throughout the sample",
        "long_end_rule": "12M+ continuously compounded Svensson zero yields",
        "month_end_rule": "last available GSW parameter row in each month; FRED same date or latest earlier date in same month",
        "gsw_max_annual_validation_error_pp": max_error,
        "fred_prior_date_counts": {str(m): int((audit[f"fred_{m}m_date"] != audit.gsw_date).sum()) for m in (3,6)},
        "missing_yields": int(np.isnan(panel).sum()),
        "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
        "construction_note": "Standalone panel: no 2009/2010 splice; 2010 in JKV refers to the start of its extension, not the start of this short-end rule."
    }
    (out / "panel_metadata.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return result


if __name__ == "__main__":
    build()
