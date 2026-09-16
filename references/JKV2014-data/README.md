# JKV and long-run yield panels retained for the current study

Only the two panels directly required by the current paper are retained here.

## `UnsmFB_70-09.csv`

The JKV (2014) monthly CRSP unsmoothed Fama–Bliss zero-yield panel:

- January 1970 through December 2009;
- 480 monthly observations;
- 17 maturities: 3, 6, 9, 12, 15, 18, 21, 24, 30, 36, 48, 60, 72, 84,
  96, 108, and 120 months;
- no missing yields.

The data were supplied with Jungbacker, Koopman, and van der Wel (2014),
"Smooth Dynamic Factor Analysis with Application to the U.S. Term Structure
of Interest Rates," *Journal of Applied Econometrics* 29(1), 65–90. The
underlying yields were constructed from the CRSP Monthly Treasury
Cross-Sectional File; CRSP retains copyright in the raw data.

## `GSW_FRED_80-2608.csv`

The long-run monthly GSW + FRED comparison panel:

- January 1980 through August 2026;
- the same 17-maturity grid;
- 12 months and longer are generated from Federal Reserve Board GSW/Svensson
  parameters;
- 3 and 6 months use FRED Treasury constant-maturity rates;
- 9 months is the midpoint of 6 months and 12 months;
- 3M/6M/9M are missing from January 1980 through August 1981 because the
  relevant FRED series had not begun.

This panel is retained for the time-span robustness exercise. It is not an
official U.S. Treasury par-yield panel; the separate Treasury data live under
`data/`.
