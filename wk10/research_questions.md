# Questions to settle before changing the test

1. **Research null:** Is the claim “constant yield-curve loadings even if the remaining error process is serially correlated,” or is temporal whiteness part of the model being assessed? These are different questions.
2. **Diagnostic target:** Should the fitted residuals be evaluated after static PCA, after the paper's local fit, or after a dynamic state-space factor model? Those residuals are not interchangeable.
3. **Calibration gate:** At $N=8,17$ and $T\approx 480$–540, which candidate inference procedure keeps roughly 5% size under a fixed-loading, temporally dependent null **and** detects a factor/loading change with useful power?
4. **Evidence standard:** What empirical rejection, if any, can be reported before the previous question is resolved? The Week 9 AR stress test makes the current empirical rejection conditional on the serial-independence assumption.

Week 10's first diagnostic shows persistence in both JKV and CMT after matching months and maturities, and persistence remains at four factors. It does not settle whether this is an error-process feature or factor-model misspecification.
