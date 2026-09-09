# Replication of JKV (2014), "Smooth Dynamic Factor Analysis"

Replicates the empirical results of Jungbacker, Koopman and van der Wel
(JAE 2014, 29(1), 65-90) for the U.S. term structure panel, with emphasis on
the **SDFM results in Section 3.6** (forecasting study, Tables V and VI).

## Data

`UnsmFB_70-09.txt` / `UnsmFB_70-09.csv` is the archive copy from the JAE data archive
(`jungbacker001`), identical to the file included with the paper: monthly
unsmoothed Fama-Bliss zero yields, 1970:01-2009:12, 17 maturities
(3-120 months).  `jkv-data.zip` and `readme.jkv.txt` are the original archive
files downloaded from `http://qed.econ.queensu.ca/jae/datasets/jungbacker001/`.
CSV versions (`UnsmFB_70-09.csv` and `UnsmFB_GSW_70-2608.csv`) are standard
comma-separated files with a `date` column (YYYYMMDD) followed by the 17
maturity columns.

The authors do not publish estimation code; the archive contains data only.

## Models and estimation

`scripts/jkv_lib.py` implements, from scratch:

- DFM / SDFM in state space form (1)-(3) with r=3 VAR(1) factors and the
  identification restrictions (14) of the paper.
- SDFM loadings as natural cubic splines.  A key detail recovered from the
  published Table II is that the spline is evaluated over the maturity **row
  index** 1..17 (not maturity in months): that convention reproduces every
  interpolated loading in Table II to within 0.001.  The LR knot sets of
  Table II (5+8+7 = 20 free loading parameters) are hard-coded.
- DNS in state space form with Nelson-Siegel loadings and VAR(1) intercept;
- FSN (Bowsher-Meeks type) with the signal as a natural cubic spline through
  knot yields at 3, 30 and 120 months (spline over maturity in months; this
  reproduces the paper's FSN log-likelihood).
- Gaussian log-likelihood via the Kalman filter and EM maximum likelihood.

## Validation (in-sample, Tables II-IV)

`python scripts/run_fullsample.py` fits all models on 1970-2009 and stores
estimates in `results/`.  `python scripts/compare_params.py` prints the
loadings, Phi and Q against the published tables.

Result: DFM logL 6134.86 (paper 6135.2), SDFM-LR 6110.12 (6110.4),
DNS 5658.35 (5658.6, lambda = 0.0547), FSN 5093.13 (5093.5); loadings match
Table II to <= 0.004 and transition/variance matrices match Table III.

## Section 3.6 forecasting

`python scripts/run_forecast.py [dfm|sdfm|dns|fsn]` re-estimates each model on
every expanding window whose final month is an origin between 1992:01 and
2009:11 (215 windows), records 1/6/12/18/24-month-ahead forecast errors for
target months 1994:01-2009:12 and saves them in `results/forecast_errors_*.npy`.

`python scripts/run_forecast_demean.py [dfm|sdfm]` re-runs the DFM/SDFM
forecast exercise with the sample-mean-concentrated (demeaned) likelihood.

`python scripts/write_final_tables.py` renders `results/sdfm_replication_tables.md`
with the paper's Tables V and VI next to our values.

`python scripts/compute_tables.py` prints all RMSFE and DM tables.

## Notes on remaining differences

The in-sample results reproduce the paper almost exactly.  The out-of-sample
RMSFEs are close: at h = 1-6 months they match to ~0.001-0.03 (percentage
points), while at h = 18-24 the joint-intercept variant is ~3-7% smaller than
the paper and the demeaned variant is ~1-6% larger (the published numbers lie
between the two).  The qualitative ranking in Table V and the sign pattern of
the Diebold-Mariano tests in Table VI are reproduced by the joint-intercept
variant.  The residual gap is attributable to the exact numerical optimizer /
initialisation choices of the authors' Ox implementation (the paper reports
BFGS with analytic scores), which are not published.

## Extension to August 2026 ("Forecasting Yield Curve" report)

`scripts/build_extended_data.py` downloads/uses the Federal Reserve Board's
nominal yield-curve CSV (`feds200628.csv`, daily Svensson parameters through
2026-08-28) and appends month-end zero yields at the same 17 maturities to the
Fama-Bliss panel, producing `UnsmFB_GSW_70-2608.txt` (1970:01-2026:08,
680 observations).

For 2010:01 onward the short end of the extension is corrected: the 3- and
6-month yields are the actual Treasury constant-maturity rates from FRED
(`dgs3mo.csv`, `dgs6mo.csv`, month-end observations) instead of the
GSW/Svensson sub-one-year extrapolation, and the 9-month yield is the linear
interpolation of the FRED 6-month and the GSW 1-year yields.  Maturities of
one year and longer remain GSW/Svensson.

- `scripts/fullsample_ext.py` fits DFM/SDFM/DNS/FSN on the extended panel.
- `scripts/forecast_ext.py` re-estimates all models on every expanding window
  (1992:01-2026:07) and stores forecast errors in `results/ext/`.
- `scripts/compute_ext_tables.py` computes RMSFE/DM tables.
- `scripts/make_report_tex.py` generates `report/Forecasting_Yield_Curve.tex`
  (plus input tables, bibliography and figure); compile with
  `pdflatex -> bibtex -> pdflatex x2` to obtain the PDF.

## Independent GSW + FRED month-end curve panel (1980:01-2026:08)

`scripts/build_gsw_fred_panel.py` constructs a *new* monthly end-of-month
nominal yield-curve panel, `GSW_FRED_80-2608.csv` / `.txt`, on the same
17-maturity grid as the JKV2014 Fama-Bliss file (3, 6, 9, 12, ..., 120
months), 1980:01-2026:08 (560 observations):

- 12M and longer maturities are Federal Reserve Board nominal Treasury
  yield-curve estimates (Gurkaynak-Sack-Wright / Svensson), evaluated at the
  month-end (last available Fed estimate) date from the daily BETA/TAU
  parameters in `feds200628.csv`; the evaluation reproduces the file's
  published annual-maturity yields to <= 0.00005 pp;
- 3M and 6M are the actual Treasury constant-maturity rates, FRED DGS3MO /
  DGS6MO, taken on the same month-end date;
- 9M = 0.5 x (FRED 6M + GSW 1Y).

Notes on conventions and coverage:

- DGS3MO/DGS6MO begin 1981-09-01, so the 3M/6M/9M entries are missing for
  1980:01-1981:08 (the 12M+ part of the panel is complete from 1980:01).
- The Fed parameter file contains a few calendar dates with no estimates
  (NaN parameters, e.g. 1992-12-31, 1993-04-30, 1999-05-28); those rows are
  dropped and the month-end date is the last day of the month with an
  estimate.  As of the current download the latest GSW estimate is
  2026-08-28, which is therefore the August 2026 observation.
- FRED series are sampled on the row date (always available for 1981:09
  onward); holiday rows with no quote are ignored.

`scripts/compare_gsw_fred_vs_fb.py` compares the new panel with the JKV2014
CRSP Fama-Bliss data over 1980:01-2009:12 and writes
`results/gswfred_vs_fb_1980-2009.md` / `.csv` (per-maturity statistics),
`results/gswfred_minus_fb_monthly_1980-2009.csv` (monthly differences) and
`results/gswfred_vs_fb_1980-2009.png` (levels and difference plots).
