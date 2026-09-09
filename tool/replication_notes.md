# Su–Wang equation mapping and interpretation

Source: Su and Wang (2017), *On time-varying factor models: Estimation and
testing*, Journal of Econometrics 198, 84–101, retained as
`references/JoE2017_Su_Wang.pdf`. This is a new implementation from the
printed equations; author code has not been supplied or independently matched.

## Estimation

`fit()` implements Section 3.1, pp. 86–87. With T by N matrix X and
evaluation date t, the weighted data are diag(sqrt(k_st)) X. Their right
singular vectors V_t give the same loadings as the paper's T by T left
eigenvector procedure. If s_t denotes the retained singular values,

```text
Lambda_t = V_t diag(s_t / sqrt(T))
F_t      = diag(sqrt(T) / s_t) V_t' X_t
C_t      = Lambda_t F_t = V_t V_t' X_t
```

The local covariance is computed as X' diag(k_st) X / T, without additional
local centering. Maturities were already standardized across the full sample.
The global model has F_tilde' F_tilde / T = I. The local loading columns
use the same factor normalization as equation (3.5), not the alternative
normalization used only in the paper's factor-selection section. Signs are
fixed by the first maturity row as recommended on p. 87. No date-dependent
Procrustes rotation is inserted into the test statistic.

The kernel is Epanechnikov, with h = (2.35/sqrt(12)) T^(-1/5) N^(-1/10).
`kernel_matrices()` implements the page-87 boundary normalization using
the continuous kernel integral. The covariance's scalar normalization does
not change its projector, but does affect loading and factor scales; it is
therefore retained when computing the feasible statistic.

## Feasible statistic

The raw discrepancy M is equation (4.4), but **M alone is not the reported
test statistic**. On p. 92 the paper defines

```text
J = [T sqrt(Nh) M - B_hat] / sqrt(V1_hat)
B_hat = sqrt(h) / (T^2 sqrt(N)) * sum_i,t,s
        (k_st Fhat_s' Fhat_t - Ftilde_s' Ftilde_t)^2 * ehat_is^2
V1_hat = 2 / (T^2 N h) * sum_(s != r)
         Kbar((s-r)/(Th))^2
         * (Fhat_s' SigmaF_hat Fhat_r)^2 * (ehat_r' ehat_s)^2
```

Here `ehat = X - Chat` uses **local**, not null, residuals. The plug-in
second moment is `SigmaF_hat = Fhat.T @ Fhat / T`. The Epanechnikov
convolution Kbar(v) is `(3/5 - 3v^2/4 + 3|v|^3/8 - 3|v|^5/160)` on
[-2,2], and zero outside. Both ordered off-diagonal pairs enter V1_hat,
with the leading factor 2 as printed. `statistic()` follows these sums.
`check_replication.py` independently calculates them with explicit loops.

## Bootstrap

Section 4.6, pp. 93–94:

```text
e_tilde = X - C_tilde
S0 = e_tilde' e_tilde / T
S_ij = S0_ij (1 - epsilon)^|i-j|, epsilon = 0.01
e*_t = S^(1/2) z_t, z_t ~ iid N(0,I_N)
X*_t = C_tilde_t + e*_t
```

The code uses a valid spectral square-root factor. It re-estimates the null,
local estimator and feasible J for every draw. Bootstrap data remain in
the original standardized coordinates: no new sample-standardization is
inserted in the middle of the algorithm. Cross-sectional covariance is
retained approximately through S; serial residual dependence is not retained.

The code stores the strict-tail proportion of the paper and the add-one
probability reported in the documents. The add-one calculation uses >=, and
the separately retained paper proportion uses >. There are 9,999 draws per rank,
with seeds 20170003, 20170004 and 20170005. Earlier pilot results are archived.
Zero exceedances imply the reported Monte Carlo lower resolution 1/10000,
not an exactly zero tail probability. More draws do not correct model error.

All primary decisions now use the add-one p-value and alpha=0.01. The empirical
99th percentile is also reported. At ranks 3, 4 and 5 the p-values are 0.0001,
0.0001 and 0.0842. The Question 2 intersection-union rule uses max(p4,p5),
so it does not reject. Its size-control argument requires valid component
p-values, and does not establish bootstrap validity for this panel.

## What A.9 and Theorem 4.4 do and do not say

The literal acronym “CIRM” does not appear in the supplied paper's searchable
text. The supervisor discussion is interpreted through the closest explicit
passage: Assumption A.9 and Theorem 4.4, Section 4.5, p. 93, and the
rank-by-rank exercise in Section 6, Table 7, p. 99. No invented acronym is
used in the proposal or paper.

A.9 states that, for the specified rank, the probability limit of the best
fixed-loading approximation error to the **true** common component is bounded
below by a positive constant. Theorem 4.4 gives consistency under A.9 and
other assumptions. This implication cannot be reversed to prove A.9 from a
finite-sample rejection. In particular, the theorem's A.9 at R=3 does not
automatically exclude fixed rank 4 or 5.

The published Table 7 repeats its test with **matching** fixed/local ranks
1 through 5; our focused application uses 3 through 5. This is not a direct
test of local rank 3 against fixed rank 5. To make the approximation issue
explicit, `fixed_approximation()` also takes the singular values of the
estimated local rank-three common-component matrix and sums their squared
tail after q=3,4,5. The resulting gaps are descriptive, with no invented
p-values or critical values. They are not estimates of an asymptotic
constant with proved consistency in this N=17 setting.

An exact counterexample in the validation script constructs
`C_t = A F_t + b u_t F_3t`. It has time-varying three-factor loadings,
but belongs to a fixed four-factor space `[A,b]`. This illustrates why the
second empirical question is necessary before making a stronger claim.

## Inference limits and validation scope

The original theory takes N and T large. Its Assumption A.7(i) imposes
martingale-difference residuals, not unrestricted serial dependence. The
monthly level residuals at R=3 and R=4 are materially autocorrelated. The
paper's bootstrap is implemented rather than silently replaced with a block
bootstrap, but its nominal size is not thereby established for these yields.

Checks cover arithmetic, normalization, data provenance, the constant-space
example and the larger-fixed-space counterexample. They are not a Monte
Carlo size/power experiment, a replication of the original macroeconomic
Table 7 values, or proof of valid Treasury inference. The main documents
state these limitations without expanding the project to unrelated methods.
