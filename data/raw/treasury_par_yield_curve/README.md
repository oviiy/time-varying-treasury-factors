# U.S. Treasury Daily Par Yield Curve Rates

This directory contains the annual CSV downloads for 1990 through 2026 from
the U.S. Department of the Treasury's official Daily Treasury Par Yield Curve
Rates page.

- Source page: <https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve>
- Methodology: <https://home.treasury.gov/policy-issues/financing-the-government/interest-rate-statistics/treasury-yield-curve-methodology>
- Retrieved: 2026-09-16
- Raw files: `treasury_par_yields_YYYY.csv`
- Combined daily panel: `data/derived/treasury_par_yields_daily_1990_2026.csv`
- Month-end panel: `data/derived/treasury_par_yields_monthly_1990_2026.csv`
- Offline rebuild command: `python tool/build_treasury_panel.py`

The data are official par yields/Constant Maturity Treasury rates, not
zero-coupon yields. Treasury changed its curve-construction method from the
quasi-cubic Hermite spline to the monotone-convex method on 2021-12-06. The
change must be marked when interpreting estimated structural breaks.

Maturity columns do not share a common start date. In particular, the 20-year
and 30-year series contain historical gaps. Do not create a balanced panel by
silently filling missing values.
