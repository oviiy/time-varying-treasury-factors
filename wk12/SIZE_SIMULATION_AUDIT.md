# What the serial-error size simulation does (and does not) reproduce

## Answer to the advisor-facing question

This is **not an exact replication of Su and Wang's published size table or supplied MATLAB program**. It uses their full-sample fixed-versus-local loading idea and a Gaussian null bootstrap with same-month cross-maturity covariance, implemented from the paper's equations in Python. Our yield-calibrated DGP and the serial-error stress test are new. The safe description is **“a Su–Wang-style Python implementation under a Treasury-calibrated AR-error null.”** Do not claim that the paper's original MATLAB code has a 95% false-rejection rate under AR(0.3) until a same-input numerical comparison is completed.

| Component | Su–Wang (2017), §4.6 and §5 | Our AR-size experiment |
|---|---|---|
| Question | Full-sample rejection frequency under fixed loadings | Same question; no break-date scan |
| Factor DGP | Two factors with AR coefficients 0.6 and 0.3; N,T mainly 100 or 200 | Three or four NS/NSS factors calibrated to yields; N=17 JKV or N=8 Treasury, T=240 in the comparable AR grid |
| Loading DGP | Random, fixed under size null | Yield-calibrated, fixed under size null |
| Error DGP | IID across time; may be heteroskedastic or correlated across units within a month | Baseline IID across time; stress sets error AR(0.3/0.6) while retaining the same marginal variance and fixed loadings |
| Bootstrap | Gaussian shocks independent across months, with shrunk same-month covariance | Same temporal independence in the reference Python bootstrap; per-tenor AR bootstrap is our extension |
| Code | Supplied MATLAB computes several `SM` variants | `wk10/su_wang_monthly.py` computes one equation-based `J`; it is not line-by-line MATLAB equivalent |

The attached MATLAB and our Python differ in boundary-kernel handling, statistic/bias-variance combinations, covariance construction, bootstrap restandardization, and the active bandwidth expression in the MATLAB bootstrap main file. The earlier static comparison is in [`wk3/SU_WANG_CODE_AND_DATA_PRELIMINARY_AUDIT.md`](../wk3/SU_WANG_CODE_AND_DATA_PRELIMINARY_AUDIT.md). A same-matrix MATLAB–Python regression check remains open.

## Checks of the high false-rejection rate within our implementation

The size null fixes loadings and factor count. Only the simulated **error time persistence** changes between the IID and AR cells; the AR innovation is multiplied by `sqrt(1-rho^2)` to keep the marginal error variance fixed. This isolates persistence at the DGP level, although separate Monte Carlo seeds mean the individual panels are not paired. `wk10/factor_models.py` constructs the data; `wk10/bootstrap_study.py` and `wk11/bandwidth_size_power.py` run the full-sample test.

| JKV17; T=240; nominal 5%; 200 panels | IID error | AR(0.3) error | AR(0.6) error |
|---|---:|---:|---:|
| IID-month bootstrap false rejection | 3.5% | 95.0% | 100% |
| Median observed `J` | 1.03 | 7.43 | 19.63 |
| AR(1) bootstrap, true error parameters available to simulation only | 2.5% | 1.0% | 0.5% |

The IID control near 5%, the large shift of the observed statistic under AR, and the sharp reduction under an AR-aware null show that missing time dependence is a major driver **in this implementation**. A correctly specified three-factor count with AR(0.3) errors still leaves fitted residual correlation (about 0.22–0.23 at the paper bandwidth in the separate 60-panel mechanism experiment), so omitted factors are not a necessary cause. With **true rank four and fitted rank four**, the AR(0.3) null also over-rejects: JKV 91% and Treasury 49% at `c=1` in the 200-panel fixed-h experiment. Narrowing bandwidth from `c=1` to `c=0.5` reduces fitted residual correlation but raises JKV three-factor AR(0.3) false rejection from 92.0% to 98.5%. This demonstrates that a whiter fitted residual does not validate the bootstrap.

These controls **do not** eliminate every possible contributor: small N, persistent factor paths, curve calibration, the chosen statistic, and Python/MATLAB differences can affect the magnitude. The next direct implementation check is to compute the authors' `SM1`–`SM4` and our `J` on the same fixed matrix, compare intermediate terms, then repeat the IID/AR null grid under the matched code path. Until then, report the 95–100% as a result of our tested implementation, not as a proven property of the authors' program.

## Primary sources and result files

- [Su and Wang (2017), §§4.6–5 and Assumption A.7](https://ink.library.smu.edu.sg/context/soe_research/article/2778/viewcontent/Time_VaryingFactorModels_JoE2017_Su_Wang.pdf); local copy: `references/JoE2017_Su_Wang.pdf`.
- Supplied code: `references/matlab code-revised/main_mod_test_bootstrap.m` and `test_common_component.m`.
- [`wk10/results/bootstrap_study_summary.csv`](../wk10/results/bootstrap_study_summary.csv), [`wk10/results/bootstrap_panel_results.jsonl`](../wk10/results/bootstrap_panel_results.jsonl), and [`wk11/results/bandwidth_test_summary.csv`](../wk11/results/bandwidth_test_summary.csv).
