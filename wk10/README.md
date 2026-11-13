# Week 10 — residual dependence and the full-sample test

**Main document:** [WEEK10_RESEARCH_PLAN_AND_EVIDENCE.md](WEEK10_RESEARCH_PLAN_AND_EVIDENCE.md). This one file consolidates the 12 November meeting's research priorities, new cross-dataset results, causal analysis, source and literature review, and the next simulation gates. The earlier separate reading list and question note have been incorporated there.

The 12 November meeting shifted the priority to the validity of the **full-sample** Su–Wang test. The exploratory break-date scans are on hold. This folder starts with a reproducible residual diagnostic and a targeted literature review; it does not announce a corrected test or a historical break.

## Meeting decisions and open questions

The source is the supplied 12 November meeting transcript. These are research directions from the discussion, not instructions embedded in the transcript.

| Time | Agreed point or proposal | Week 10 treatment |
| --- | --- | --- |
| 06:25–06:50 | The full-sample rejection is the core result; dating can wait. | No new scan tuning. |
| 09:33–10:22 | Su–Wang A.7(i) invokes a martingale-difference condition; the actual bootstrap generates independent months. The supervisor asked to think about the error process explicitly. | Separate the theoretical restriction, bootstrap design and observed fitted residuals. |
| 15:25–16:31 | Serially persistent residuals may signal a misspecified factor model, not merely an inconvenient bootstrap. | Compare factor ranks and fitting families before modifying inference. |
| 17:47–18:56 | Extending diagnostics to the Treasury panel and four factors was proposed; the supervisor expected persistence might remain. | Compare JKV and CMT on their full samples and on aligned months/maturities. |
| 20:04–20:41 | Both will think further; a literature review of residual serial dependence in yield-curve factor models was proposed. | See the consolidated [research document](WEEK10_RESEARCH_PLAN_AND_EVIDENCE.md). |

## First diagnostic completed

Run `python wk10/diagnose_residuals.py` from the repository root. It reads the existing Week 9 input CSVs without modifying them. Outputs are in [`results/`](results/): [summary](results/residual_acf_summary.csv), [per-maturity values](results/residual_acf_by_maturity.csv), [figure](results/residual_autocorrelation.png), and input hashes in [provenance.json](results/provenance.json). Python needs NumPy, pandas, SciPy and Matplotlib (`python -m pip install numpy pandas scipy matplotlib`).

The main measure is the **median lag-one autocorrelation of fitted residuals across maturities**. Global and local PCA use the same per-maturity standardization as the Week 9 test. Nelson–Siegel and Svensson fits use the existing Week 9 fitting helper on raw yields. Autocorrelation of each maturity's residual is scale-invariant, but the fitting objective and sample differ across model families.

| Panel and sample | Global PCA, 3 factors | Global PCA, 4 factors | Global PCA, 5 factors | Local PCA, 4 factors | Svensson, 4 factors |
| --- | ---: | ---: | ---: | ---: | ---: |
| JKV, 1970–2009, 17 maturities | 0.627 | 0.493 | 0.386 | 0.331 | 0.522 |
| CMT, 1981–2026 Aug, 8 maturities | 0.731 | 0.550 | 0.473 | 0.474 | 0.634 |
| JKV, matched 1981 Sep–2009 Dec, 8 maturities | 0.643 | 0.373 | 0.361 | 0.270 | 0.440 |
| CMT, same matched window and 8 maturities | 0.653 | 0.416 | 0.453 | 0.329 | 0.517 |

**What this establishes:** the persistence is present in both panels even after aligning months and maturities. The matched window ends in 2009, before the later CMT methodology change, so that change alone cannot explain this comparison. Adding a fourth factor reduces persistence substantially, but does not make these fitted residuals serially uncorrelated. The fifth factor does not uniformly improve it. Local fits also reduce it, although local flexibility can absorb persistent noise as well as genuine loading changes.

**What it does not establish:** fitted residuals are not observed structural shocks. Their autocorrelation cannot tell us by itself whether the cause is time-varying loadings, an omitted dynamic factor, a persistent measurement error, or curve construction. Similar JKV and CMT results weaken a JKV-only explanation; they do not prove that construction plays no role. High variance explained by PCA (over 99.9% for three factors in these panels) does not guarantee temporally white residuals. No corrected bootstrap or valid empirical p-value follows from this table.

## Next research gate

1. **Specify the null clearly.** Does “stable loadings” permit serially correlated idiosyncratic errors? If yes, the original SW test/bootstrap is not the final inference procedure for these panels.
2. **Separate two mechanisms in simulation.** Hold loadings fixed while giving errors temporal dependence; then allow a loading/factor-structure change while retaining the same error dependence. Compare size and power at $N=8,17$ and the observed sample lengths.
3. **Choose a principled method.** Evaluate a bootstrap that preserves temporal and cross-maturity dependence, or a test whose theory permits it, against both mechanisms. The Week 9 global- and local-residual AR(1) bootstrap variants are diagnostic failures, not adopted fixes.
4. **Return to the real data only after the null is calibrated.** Revisit full-sample rejection first. Dating scans remain secondary.

The working questions, new cross-source analysis and literature review are in the consolidated [research document](WEEK10_RESEARCH_PLAN_AND_EVIDENCE.md). The earlier Week 9 findings remain in `wk9/handover`; nothing there was overwritten.
