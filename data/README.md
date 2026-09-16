# Monthly yield panel

This directory now contains two distinct data families:

1. the mixed GSW + FRED zero/constant-maturity panel described below; and
2. official U.S. Treasury par yield curves in
   `derived/treasury_par_yields_daily_1990_2026.csv` and
   `derived/treasury_par_yields_monthly_1990_2026.csv`.

They use different yield definitions and maturity grids and must not be
silently pooled. The Treasury raw annual downloads and source note are in
`raw/treasury_par_yield_curve/`.

## Sample and observation rule

The standalone panel covers September 2006 through August 2026, inclusive:
240 consecutive months and 17 maturities. It contains **monthly end-of-month
observations**, not monthly averages. Each month is represented by the last
available GSW parameter observation. FRED short yields are sampled on that
date (or the last available earlier date in the same month if necessary).
In the retained panel every FRED date matches the GSW date exactly.

First observation: 2006-09-29. Last observation: 2026-08-31.

The seventeen maturity columns are months to maturity:
`m3,m6,m9,m12,m15,m18,m21,m24,m30,m36,m48,m60,m72,m84,m96,m108,m120`.

## Construction following the supervisor's Word note

| Maturity | Construction | Published convention |
|---|---|---|
| 3M | FRED DGS3MO | Treasury constant-maturity yield, investment basis |
| 6M | FRED DGS6MO | Treasury constant-maturity yield, investment basis |
| 9M | Mean of 6M and GSW 12M | Prescribed interpolation of the mixed sources |
| 12M–120M | Evaluate GSW Svensson parameters | Continuously compounded zero yields |

All yields are stored in annual percentage points, without an unrequested
compounding conversion. The panel is therefore named GSW + FRED, not a
homogeneous collection of security-level zero yields.

The short-end correction is applied to the **entire** sample. The JKV example
starts its extension in January 2010 because its original Fama–Bliss data end
in 2009; that date is not a theoretical start date for correcting the short
end. The new panel is generated from raw daily parameters and short rates,
without splicing the old Fama–Bliss panel. The pre/post-1980 model distinction
in the Word note lies outside this sample.

## Sources and reproducibility

- [GSW/Svensson documentation](https://www.federalreserve.gov/data/nominal-yield-curve.htm)
- [DGS3MO](https://fred.stlouisfed.org/series/DGS3MO)
- [DGS6MO](https://fred.stlouisfed.org/series/DGS6MO)
- Local supervisor note: `references/关于收益率曲线数据.docx`
- Local maturity-grid example: `references/JKV2014-data/`

The raw CSVs were downloaded on 2026-09-09 UTC and frozen for this study.
The three files, source URLs and hashes are in `raw/manifest.json`. Later
source revisions should be treated as a new data vintage, not silently
substituted into this result.

`tool/build_monthly_panel.py` rebuilds the final CSV without network access.
`derived/monthly_source_dates.csv` records the exact GSW/FRED dates and short
rates. `derived/panel_metadata.json` records the sample and validation results.
The Svensson evaluation matches published annual zero yields within
0.000051 percentage points, consistent with the source's reporting precision.

For estimation, each maturity is centered and divided by its sample standard
deviation across these 240 observations. There is no filtering, differencing,
weekly aggregation, forward fill across months, or appended forecast sample.
