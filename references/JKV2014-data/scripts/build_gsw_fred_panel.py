"""Build a monthly end-of-month nominal zero-yield curve panel, 1980:01-2026:08.

Construction (maturity grid matches the JKV2014 / CRSP Fama-Bliss panel:
3, 6, 9, 12, ..., 120 months):
  * maturities >= 1y: Federal Reserve Board nominal Treasury yield-curve
    estimates (Gurkaynak-Sack-Wright, Svensson methodology), evaluated on the
    month-end (last business day) date;
  * 3M and 6M: actual Treasury constant-maturity rates, FRED DGS3MO and
    DGS6MO, taken on the same date (month-end values);
  * 9M: linear interpolation between the FRED 6M and the GSW 1Y yield.

Note: DGS3MO / DGS6MO begin 1981-09-01, so the 3M/6M/9M entries are missing
for 1980:01-1981:08 by design (strict adherence to the prescribed sources).
"""

import os

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MATURITIES = np.array(
    [3, 6, 9, 12, 15, 18, 21, 24, 30, 36, 48, 60, 72, 84, 96, 108, 120],
    dtype=int,
)

START_YM, END_YM = 198001, 202608

GSW_FILE = os.path.join(ROOT, "feds200628.csv")
FRED_FILES = {
    3: os.path.join(ROOT, "dgs3mo.csv"),
    6: os.path.join(ROOT, "dgs6mo.csv"),
}
OUT_CSV = os.path.join(ROOT, "GSW_FRED_80-2608.csv")
OUT_TXT = os.path.join(ROOT, "GSW_FRED_80-2608.txt")


def month_list(start_ym, end_ym):
    """Sequential YYYYMM labels between start_ym and end_ym."""
    y, m = start_ym // 100, start_ym % 100
    y_end, m_end = end_ym // 100, end_ym % 100
    out = []
    while (y, m) <= (y_end, m_end):
        out.append(y * 100 + m)
        m += 1
        if m == 13:
            y += 1
            m = 1
    return out


def sven_matrix(df, tau_years):
    """Svensson zero yields (percent, continuously compounded) at tau_years.

    Evaluated for every parameter row of df.  Returns ndarray (n_rows, K).
    """
    tau = np.maximum(np.asarray(tau_years, dtype=float)[None, :], 1e-8)
    b0 = df["BETA0"].to_numpy()[:, None]
    b1 = df["BETA1"].to_numpy()[:, None]
    b2 = df["BETA2"].to_numpy()[:, None]
    b3 = df["BETA3"].to_numpy()[:, None]
    t1 = df["TAU1"].to_numpy()[:, None]
    t2 = df["TAU2"].to_numpy()[:, None]
    e1 = np.exp(-tau / t1)
    e2 = np.exp(-tau / t2)
    lam1 = (1.0 - e1) / (tau / t1)
    lam2 = (1.0 - e2) / (tau / t2)
    return b0 + b1 * lam1 + b2 * (lam1 - e1) + b3 * (lam2 - e2)


def load_gsw():
    raw = pd.read_csv(GSW_FILE, comment="#", skiprows=8)
    keep = ["Date", "BETA0", "BETA1", "BETA2", "BETA3", "TAU1", "TAU2"]
    pub = [f"SVENY{i:02d}" for i in range(1, 11)]
    raw = raw[keep + pub].copy()
    raw["Date"] = pd.to_datetime(raw["Date"], errors="coerce")
    for c in keep[1:] + pub:
        raw[c] = pd.to_numeric(raw[c], errors="coerce")
    raw = raw.dropna(subset=keep).sort_values("Date").reset_index(drop=True)

    lo = pd.Timestamp(START_YM // 100, START_YM % 100, 1)
    hi = pd.Timestamp(END_YM // 100, END_YM % 100, 28) + pd.offsets.MonthEnd(0)
    raw = raw[(raw["Date"] >= lo) & (raw["Date"] <= hi)].reset_index(drop=True)

    raw["ym"] = raw["Date"].dt.year * 100 + raw["Date"].dt.month
    me = raw.groupby("ym", as_index=False).last().reset_index(drop=True)

    # evaluate the Svensson curve at the 17 Fama-Bliss grid maturities
    ymat = sven_matrix(me, MATURITIES / 12.0)
    for i, m in enumerate(MATURITIES):
        me[f"m{m}"] = ymat[:, i]

    # validation against the published annual-maturity yields
    for j, tau_m in enumerate(range(12, 121, 12)):
        col = f"SVENY{j + 1:02d}"
        dif = (me[f"m{tau_m}"] - me[col]).abs()
        print(
            f"GSW validation m{tau_m:3d}: max |eval - published| = "
            f"{dif.max():.6f} pp"
        )
    return raw, me


def load_fred_daily(path, col):
    df = pd.read_csv(path, parse_dates=["observation_date"])
    df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=[col]).sort_values("observation_date")
    return df.set_index("observation_date")[col]


def fred_on_or_before(series, target):
    """Last FRED observation <= target that falls in the same calendar month."""
    vals = series[series.index <= target]
    if vals.empty:
        return np.nan
    last = vals.index[-1]
    if (last.year, last.month) != (target.year, target.month):
        return np.nan
    return float(vals.iloc[-1])


def main():
    gsw_daily, gsw_me = load_gsw()
    print(
        "GSW daily:", gsw_daily["Date"].min().date(), "->",
        gsw_daily["Date"].max().date(), "rows =", len(gsw_daily),
    )
    print(
        "GSW monthly rows:", gsw_me["ym"].iloc[0], "->",
        gsw_me["ym"].iloc[-1], "n =", len(gsw_me),
    )

    fred = {
        m: load_fred_daily(path, {3: "DGS3MO", 6: "DGS6MO"}[m])
        for m, path in FRED_FILES.items()
    }
    for m, s in fred.items():
        print(
            f"FRED {m}M daily: {s.index.min().date()} -> {s.index.max().date()}, "
            f"rows = {len(s)}"
        )

    months = month_list(START_YM, END_YM)
    expected_months = gsw_me["ym"].tolist()
    missing = [ym for ym in months if ym not in expected_months]
    extra = [ym for ym in expected_months if ym not in months]
    if missing or extra:
        raise ValueError(f"month grid mismatch: missing {missing}, extra {extra}")

    rows = []
    n_short_missing = 0
    n_fred_prior_day = 0
    for ym in months:
        g = gsw_me[gsw_me["ym"] == ym].iloc[0]
        row_date = g["Date"]
        d3 = fred_on_or_before(fred[3], row_date)
        d6 = fred_on_or_before(fred[6], row_date)
        y12 = float(g["m12"])

        if np.isnan(d3) or np.isnan(d6):
            m3, m6, m9 = np.nan, np.nan, np.nan
            n_short_missing += 1
        else:
            m3, m6 = d3, d6
            m9 = 0.5 * (d6 + y12)
            # check whether FRED was sampled on the row date itself
            last3 = fred[3][fred[3].index <= row_date]
            last6 = fred[6][fred[6].index <= row_date]
            if (
                last3.index[-1].date() != row_date.date()
                or last6.index[-1].date() != row_date.date()
            ):
                n_fred_prior_day += 1

        vals = [int(row_date.strftime("%Y%m%d"))]
        for m in MATURITIES:
            if m in (3, 6, 9):
                v = {"3": m3, "6": m6, "9": m9}[str(m)]
            else:
                v = float(g[f"m{m}"])
            vals.append(v)
        rows.append(vals)

    panel = pd.DataFrame(
        rows, columns=["date"] + [str(int(m)) for m in MATURITIES]
    )
    panel["date"] = panel["date"].astype(int)
    panel = panel[panel["date"] // 100 <= END_YM].reset_index(drop=True)

    n_nan_short = panel[["3", "6", "9"]].isna().all(axis=1).sum()
    print(f"months with missing 3M/6M/9M (all three): {n_nan_short}")
    print(
        f"months where FRED had to fall back to an earlier business day: "
        f"{n_fred_prior_day}"
    )
    print("monthly rows:", panel["date"].iloc[0], "->", panel["date"].iloc[-1],
          "n =", len(panel))

    # CSV (mirrors the archive format: date + 17 maturity columns)
    panel.to_csv(OUT_CSV, index=False, float_format="%.6f", na_rep="")
    print("wrote", OUT_CSV)

    with open(OUT_TXT, "w", newline="") as fh:
        fh.write("\t".join([""] + [str(int(m)) for m in MATURITIES]) + "\n")
        for _, row in panel.iterrows():
            vals = "\t".join(
                "" if pd.isna(row[str(int(m))]) else f"{row[str(int(m))]:.6f}"
                for m in MATURITIES
            )
            fh.write(f"{int(row['date'])}\t{vals}\n")
    print("wrote", OUT_TXT)

    return panel


if __name__ == "__main__":
    panel = main()
