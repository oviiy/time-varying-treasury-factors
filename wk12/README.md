# Week 12 — What can the yield curves actually identify?

This folder is an independent research workstream, not a revision of the Week 11 slides. For a short, advisor-facing explanation start with [ADVISOR_BRIEF_ZH.md](ADVISOR_BRIEF_ZH.md); [RESEARCH_LOG_ZH.md](RESEARCH_LOG_ZH.md) contains the design, completed results, and limitations. The target is to separate three questions:

The current advisor presentation is the [18-slide English research update](slides/Week12_Research_Update_EN_Final.pptx), with project context, the advisor's bandwidth question, AR diagnostics and inference experiments, equations, figures, literature, and the conditional targeted candidate. The [size-simulation audit](SIZE_SIMULATION_AUDIT.md) spells out differences from the published Su–Wang study and authors' MATLAB; see [slides/README.md](slides/README.md) for deck scope and sources.

1. Is a fixed **three-factor** representation adequate?
2. Conditional on a fixed factor count, do the **loadings** change?
3. How much serial and cross-maturity dependence may the **measurement error** have under the null?

The Week 9 alternative “a fourth factor appears at month 120” can be represented algebraically as a fixed four-column loading matrix with a fourth factor that is zero before month 120. It is therefore a rank-adequacy experiment, not automatically evidence that a fixed four-factor loading matrix fails. The fixed-rank loading-shift experiment is kept separate.

## Evidence already available before this folder

- Week 9: the Su–Wang-style full-sample test has near-nominal size under independent-month errors, with strong power for a sufficiently strong planted fourth factor.
- Week 10: under a no-change AR(0.3) error null, the original independent-month bootstrap over-rejects; AR-aware bootstrap lowers size but weak-change power is low. `wk10/results/intrinsic_statistic_power.csv` shows that the same statistic, even when given a known-DGP empirical 5% cutoff, has only 35% JKV and 24% Treasury power for the half-strength factor arrival. That cutoff is diagnostic, not an implementable test.
- Week 11: reducing the local bandwidth makes fitted residuals less persistent but worsens original-bootstrap size. Blocked CV often selects the widest grid value, including when there is a planted change.

## Prespecified evaluation rule

All candidate tests report the **whole-pipeline** false rejection frequency under no-change nulls and detection frequency under alternatives, on independent final seeds. Primary nulls: fixed 3 and 4 factors with independent errors, homogeneous AR(0.3), and maturity-heterogeneous AR. Primary alternatives: fixed-three-factor loading shift and 3-to-4 factor arrival, with weak and moderate strengths. The nominal level is 5%. A candidate is only provisionally useful if its 5% null rejection is compatible with 5% Monte Carlo uncertainty across the primary nulls, and it improves power at comparable size on both alternatives. No method will be declared successful from one DGP cell or a tuning set.

## Initial experiments

`targeted_variance_benchmark.py` asks whether the simulated fourth-factor signal is intrinsically detectable by a test tailored to its *known* direction. It uses the true simulation loading and noise scale, so it is **not a feasible test for real yields**. If this benchmark also has low power, increasing complexity in an estimated method is unlikely to recover the signal. If it has high power, construct a feasible direction with training-only information, then bootstrap the complete selection and testing procedure. Results go in `results/`.

The completed scripts compare dynamic-factor prediction with residual AR(0)–AR(3), whole-curve VAR, and several bootstrap models for a new factor–residual change statistic. The `results/` directory contains row-level Monte Carlo draws as well as aggregate tables and provenance. A fixed-rank loading shift and a fourth-factor arrival are simulated separately. AR(0.6), changing volatility, and cross-maturity correlation are explicit stress tests because real residual persistence and covariance are substantial. Neither a white-looking PCA residual nor a favorable forecast score is sufficient to license a real-data p-value.

**Current decision:** the refined Nelson–Siegel shape test has useful size and power only for a *prespecified unchanged early baseline and stable error covariance*. Its ordinary variance version rejects 93–99% of panels with no loading change but a 1.5-fold post-baseline noise-volatility increase. The correlation version is less sensitive to that scale change, yet a change in cross-maturity noise correlation alone can trigger rejection. The latter is a genuine identification limit, not an AR-order tuning problem. The work therefore documents a conditional candidate, not a validated real-data break test.

| Start here | Purpose |
|---|---|
| `ADVISOR_BRIEF_ZH.md` | One clear presentation narrative: question, failure, simple repair, identification limit, advisor decision |
| `key_results.py`, `results/advisor_key_results.csv` | Short, reproducible scorecard of size, power, and failure stress tests |
| `RESEARCH_LOG_ZH.md` | Question, causal interpretation, methods, results, failed attempts, and next decisions |
| `joint_forecast_fit.py`, `joint_dynamic_grid.py`, `real_ar_diagnostic.py`, `real_covariance_diagnostic.py` | Out-of-sample dynamic fit and descriptive real-data residual persistence/covariance |
| `crosscov_ar_bootstrap.py`, `rank4_null_audit.py`, `ar06_stress.py` | Whole-pipeline size/power experiments and stronger persistence audit |
| `ns_shape_bootstrap.py`, `ns_shape_refined.py` | Nelson–Siegel fourth-shape experiments; refined variance and correlation versions assume an unchanged early baseline and test narrower questions |
| `simple_subspace_pilot.py` | Intuitive pre/post PCA direction check; retained as a failed pilot because of high null rejection and volatility sensitivity |
| `targeted_variance_benchmark.py`, `subspace_variance_pilot.py` | Diagnostic known-direction and alternative-statistic benchmarks; not real-data tests |
| `baseline_bootstrap_pilot.py`, `score_multiplier_bootstrap.py` | Retained failed pilots, with stopping reasons in the research log |
| `results/size_power_comparison.png`, `results/ns_shape_size_power.png`, `results/joint_forecast_comparison.png` | Compact visual summaries; refer to CSV for exact rates and uncertainty |
