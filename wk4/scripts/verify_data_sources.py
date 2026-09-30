"""Re-verify, against the official websites, that each local data file is the full history the source offers.

Needs internet access. Writes wk4/results/data_verification.txt. Checks:
  1. treasury.gov par yield curve: per-year CSV row counts 1990..last full year equal the local raw files,
     and the XML feed returns nothing for years before 1990.
  2. Federal Reserve GSW (feds200628.csv): first observation and first date of each maturity.
  3. JKV: the JAE Data Archive file equals references/JKV2014-data/UnsmFB_70-09.csv.
  4. H.15 CMT: equals treasury.gov par yields on all shared month-ends.
"""
import datetime as dt
import io
import subprocess
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
UA = "Mozilla/5.0"
TSY = "https://home.treasury.gov/resource-center/data-chart-center/interest-rates"
lines = [f"Data-source verification run {dt.datetime.now():%Y-%m-%d %H:%M}", ""]


def get(url, timeout=180):
    # curl is used because the corporate TLS proxy breaks Python's certificate chain.
    return subprocess.run(["curl", "-sS", "-L", "-m", str(timeout), "-A", UA, url], check=True, capture_output=True).stdout


def log(msg):
    print(msg, flush=True)
    lines.append(msg)


# 1. Treasury par yield curve
log("1. treasury.gov Daily Treasury Par Yield Curve Rates")
for y in (1962, 1970, 1980, 1985, 1989):
    n = get(f"{TSY}/pages/xml?data=daily_treasury_yield_curve&field_tdr_date_value={y}").count(b"<m:properties>")
    log(f"   XML feed {y}: {n} daily rows")
last_full = dt.date.today().year - 1
bad = []
for y in range(1990, last_full + 1):
    raw = get(f"{TSY}/daily-treasury-rates.csv/{y}/all?type=daily_treasury_yield_curve&field_tdr_date_value={y}&page&_format=csv")
    official = len(raw.decode().strip().splitlines()) - 1
    local = len((ROOT / f"data/raw/treasury_par_yield_curve/treasury_par_yields_{y}.csv").read_text().strip().splitlines()) - 1
    if official != local:
        bad.append((y, official, local))
first = get(f"{TSY}/daily-treasury-rates.csv/1990/all?type=daily_treasury_yield_curve&field_tdr_date_value=1990&page&_format=csv")
log(f"   first official row: {first.decode().strip().splitlines()[-1][:10]}")
log(f"   per-year row counts 1990-{last_full}: " + ("all equal to local files" if not bad else f"MISMATCH {bad}"))

# 2. Federal Reserve GSW
log("2. federalreserve.gov feds200628.csv (Gurkaynak-Sack-Wright)")
txt = get("https://www.federalreserve.gov/data/yield-curve-tables/feds200628.csv").decode()
body = txt[txt.index("Date,"):]
g = pd.read_csv(io.StringIO(body))
g["Date"] = pd.to_datetime(g["Date"])
log(f"   coverage: {g.Date.min().date()} -> {g.Date.max().date()} ({len(g)} days)")
for c in ("SVENY01", "SVENY10", "SVENY20", "SVENY30"):
    s = g.loc[g[c].notna() & (g[c] > -999), "Date"]
    log(f"   {c} first: {s.min().date()}")

# 3. JKV
log("3. JAE Data Archive: Jungbacker, Koopman & van der Wel (2014)")
z = zipfile.ZipFile(io.BytesIO(get("http://qed.econ.queensu.ca/jae/2014-v29.1/jungbacker-koopman-van_der_wel/jkv-data.zip")))
o = np.loadtxt(io.StringIO(z.read("UnsmFB_70-09.txt").decode()), skiprows=1)
loc = pd.read_csv(ROOT / "references/JKV2014-data/UnsmFB_70-09.csv")
same = o.shape == loc.shape and np.array_equal(o[:, 0].astype(int), loc["date"].values) and np.abs(o[:, 1:] - loc.iloc[:, 1:].values).max() == 0
log(f"   official file {o.shape}, {int(o[0, 0])} -> {int(o[-1, 0])}; identical to local copy: {same}")

# 4. H.15 = treasury.gov
log("4. Federal Reserve H.15 CMT vs treasury.gov par yields (month-end)")
h = pd.read_csv(ROOT / "data/derived/treasury_cmt_h15_monthly_1962_2026.csv", parse_dates=["date"]).set_index("date")
t = pd.read_csv(ROOT / "data/derived/treasury_par_yields_monthly_1990_2026.csv", parse_dates=["date"]).set_index("date")
common = h.index.intersection(t.index)
diff = max(float((h.loc[common, c] - t.loc[common, c]).abs().max()) for c in ("m3", "m6", "m12", "m24", "m60", "m120"))
log(f"   shared month-ends: {len(common)}; max |difference|: {diff:.4f}")

(ROOT / "wk4/results/data_verification.txt").write_text("\n".join(lines) + "\n")
