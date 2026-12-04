// wk15 OVERALL deck: the full storyline of the new paper (model → proofs → Monte Carlo → yield application).
// Run: PPTX_SKILL=<pptx skill dir> NODE_PATH=/home/user/deckbuild/node_modules node build_overall15.js
const L = require("./lib15.js");
const { K, D } = L;
const deck = L.newDeck("Su–Wang test with serially correlated errors — full storyline (wk15)");
const P = "Paper: wk15/paper/main.pdf";

// ================================================================== OPENING
{
  const s = L.titleSlide(deck, "Opening", "FULL STORYLINE · WEEK 15 · 3 DECEMBER 2026",
    "Testing for time-varying factor loadings when the idiosyncratic errors are serially correlated",
    "A GLS version of the Su–Wang (2017) test, built with Breitung–Tenhofen (2011) GLS · model, proofs, Monte Carlo and a Treasury yield-curve application");
  const parts = [["1", "Model", "Su–Wang's model, AR errors"], ["2", "Proofs", "Prop. 1, Theorems 1–4"], ["3", "Monte Carlo", "≈ 43,000 replications"], ["4", "Application", "15 Treasury samples"]];
  parts.forEach((p, k) => {
    const x = 0.75 + k * 2.98, y = 4.3;
    s.addShape("rect", { x, y, w: 2.8, h: 1.35, fill: { color: "1F3170" }, line: { color: "2C3F80", width: 0.75 }, objectName: "part " + p[0] });
    s.addText([{ text: p[0] + "  " + p[1], options: { bold: true, fontSize: 18, color: K.WHITE, breakLine: true } }, { text: p[2], options: { fontSize: 13.5, color: K.SOFT } }],
      { isTextBox: true, x: x + 0.2, y: y + 0.2, w: 2.45, h: 1.0, valign: "top", margin: 0 });
  });
  s.addText("Companion to the pitch deck. Draft paper (30 pp.), code and every result: wk15/", { isTextBox: true, x: 0.75, y: 6.85, w: 11.8, h: 0.3, fontSize: 11, color: K.SOFT, margin: 0 });
}
{
  const s = L.content(deck, "EXECUTIVE SUMMARY", "The paper in five points", "", P + " — Abstract and Section 1");
  const pts = [
    ["Problem: Su–Wang's test is not robust to serially correlated errors.", "With persistent factors and errors its statistic diverges under H₀ (Prop. 1); in its own designs it rejects a true null 99.8–100% of the time with AR errors."],
    ["Idea: keep Su–Wang's model, change only the error assumption, and use Breitung–Tenhofen GLS.", "Errors follow heterogeneous AR(pᵢ) with m.d.s. innovations; the test compares local and global GLS loadings on quasi-differenced data."],
    ["Theory: the GLS statistic is N(0,1) under H₀, has power at Su–Wang's local rate, is consistent, and its wild sieve bootstrap is valid.", "A leverage-corrected centring removes a finite-sample bias of order (N/(T²h))^½."],
    ["Monte Carlo: size 2.4–7.4% (asymptotic) and 3–6.5% (bootstrap) in Su–Wang's designs; near 5% in yield-calibrated designs.", "With AR errors the GLS test has far more size-adjusted power against breaks than Su–Wang's test."],
    ["Application: Treasury loadings change across monetary regimes; within 1990–2009 the evidence is not robust.", "Su–Wang rejects everywhere (Ĵ = 13–166), but residual autocorrelation is 0.45–0.84."],
  ];
  pts.forEach((p, k) => L.point(s, 0.75, 1.55 + k * 1.0, 11.8, k + 1, p[0], p[1], { hs: 16.5, bs: 14, h: 0.95 }));
}
{
  const s = L.content(deck, "ROADMAP", "Four parts, as proposed: model, proofs, Monte Carlo, application",
    "Each part maps to a section of the draft", P);
  const rows = [["Part", "What it delivers", "Where in the paper", "Slides", "Status"],
    ["1  Model and test", "Su–Wang's model with AR errors; BT whitening; exact quadratic-form statistic; leverage-corrected centring; wild sieve bootstrap", "Section 2", "5–12", { t: "Done", o: { color: K.TEAL, bold: true } }],
    ["2  Rewritten proofs", "Prop. 1 (Su–Wang fails); Thm 1 null; Thm 2 local power; Thm 3 consistency; Thm 4 bootstrap; Lemmas A.1–A.6", "Section 3, App. A", "14–18", { t: "Done; 3 steps cite SW", o: { color: K.AMBER, bold: true } }],
    ["3  Monte Carlo", "Su–Wang DGPs 1–6 × 9 error processes × 4 sizes; Prop. 1 check; bootstraps; power; yield-calibrated DGPs", "Section 4", "20–28", { t: "Done", o: { color: K.TEAL, bold: true } }],
    ["4  Application", "15 Treasury samples (JKV, H.15 CMT, Treasury par, GSW), R = 3 and 4, B = 999, lag and bandwidth sensitivity", "Section 5", "30–33", { t: "Done", o: { color: K.TEAL, bold: true } }],
  ];
  L.table(s, rows, { y: 1.9, colW: [2.3, 5.6, 1.6, 0.9, 1.4], fs: 14, rowH: 0.8, left: [1] });
  L.takeaway(s, "Read slides 2 and 35–39 for the short version; the rest documents each step.");
}

// ================================================================== PART 1: MOTIVATION + MODEL + TEST
L.divider(deck, "1", "Model and test", "Why Su–Wang needs fixing, what we keep, what we change, and how the new statistic is built.");
{
  const s = L.content(deck, "1 · SU–WANG (2017) IN ONE SLIDE", "Su–Wang compare local and global fits of the common component",
    "If the loadings are constant, kernel-local loadings and full-sample loadings should agree", "Su and Wang (2017, JoE), Sections 2–4; Su and Wang (2020, ET) for the regression form");
  L.eq(s, "model", 0.75, 1.9, 0.95);
  L.card(s, 0.75, 2.65, 3.75, 3.35, "Local fit", "At each date t, principal components in a kernel window of width h around t give local loadings λ̂ᵢ(t/T).", { bs: 14 });
  L.card(s, 4.77, 2.65, 3.75, 3.35, "Global fit", "Principal components on the whole sample give constant loadings λ̂ᵢ. Under H₀ both estimate the same common component.", { bs: 14 });
  L.card(s, 8.8, 2.65, 3.75, 3.35, "Statistic", "The squared distance between the two fits, centred by a bias term and scaled by its standard deviation, is N(0,1) under H₀. Their bootstrap draws errors independently over time.", { bs: 14 });
  L.takeaway(s, "Their N(0,1) theory assumes martingale-difference errors (A.7(i)): no serial correlation.");
}
{
  const s = L.content(deck, "1 · MOTIVATION", "Yield residuals are persistent, and Su–Wang rejects everywhere",
    "First-order autocorrelation of residuals from a three-factor model, and Su–Wang Ĵ, by sample (R = 3)",
    "results/empirical15.csv (rho1_med = average first-order autocorrelation across maturities; SW_J = Su–Wang statistic). 5% critical value of Ĵ: 1.64.");
  const smp = ["JKV17 1970-1989", "JKV17 1990-2009", "JKV17 1970-2009", "CMT8 1982-2007", "CMT8 1990-2009", "GSW17 1982-2007", "GSW17 1990-2009", "Tsy8 2010-2026", "GSW17 2010-2026"];
  const lab = smp.map((x) => x.replace("-", "–"));
  s.addChart("bar", [{ name: "Residual autocorrelation", labels: lab, values: smp.map((k) => L.emp(k, 3).rho1_med) }],
    Object.assign({}, L.AX, { x: 0.75, y: 1.8, w: 6.6, h: 4.25, barDir: "bar", chartColors: [K.NAVY], showValue: true, dataLabelFormatCode: "0.00", dataLabelPosition: "outEnd",
      valAxisMinVal: 0, valAxisMaxVal: 1, valAxisMajorUnit: 0.2, showLegend: false, showTitle: true, title: "Residual first-order autocorrelation", titleFontSize: 13, titleColor: K.NAVY, catAxisLabelFontSize: 11, catAxisOrientation: "maxMin" }));
  s.addChart("bar", [{ name: "Su–Wang Ĵ", labels: lab, values: smp.map((k) => L.emp(k, 3).SW_J) }],
    Object.assign({}, L.AX, { x: 7.55, y: 1.8, w: 5.0, h: 4.25, barDir: "bar", chartColors: [K.RED], showValue: true, dataLabelFormatCode: "0", dataLabelPosition: "outEnd",
      valAxisMinVal: 0, valAxisMaxVal: 200, valAxisMajorUnit: 50, showLegend: false, showTitle: true, title: "Su–Wang Ĵ (critical value 1.64)", titleFontSize: 13, titleColor: K.NAVY, catAxisLabelFontSize: 11, catAxisOrientation: "maxMin" }));
  L.takeaway(s, "Every sample 'rejects' by a wide margin, but these rejections are what Su–Wang's test produces under persistent errors alone.");
}
{
  const s = L.content(deck, "1 · MODEL AND ASSUMPTIONS", "Su–Wang's model with one assumption replaced",
    "Assumptions A (Su–Wang's, kept), B (errors, changed), C (rates)", P + " — Section 2.2");
  L.eq(s, "model", 0.75, 1.85, 0.9);
  L.card(s, 0.75, 2.5, 3.75, 3.55, "A · Kept from Su–Wang", ["Su–Wang A.1, A.3(i), A.3(ii*), A.4: factors, loadings, kernel, bandwidth and rates", "These already allow some weak dependence in eᵢₜ (their A.1(v)–(vii))", "Errors may be heteroskedastic and cross-sectionally dependent"], { bs: 13.5 });
  L.card(s, 4.77, 2.5, 3.75, 3.55, "B · Errors (changed)", "", { bs: 13.5, rule: K.RED });
  L.eq(s, "ar", 4.92, 2.95, 0.68);
  L.txt(s, ["Roots of ρᵢ(z) outside the unit circle, uniformly in i; pᵢ ≤ p̄", "Innovations εᵢₜ: Su–Wang's A.7 (m.d.s., mixing, moments, cross-dependence) imposed on ε instead of e", "GARCH-type and series-specific variance changes allowed"].map((t, i, a) => ({ text: t, options: { bullet: { indent: 14 }, breakLine: i < a.length - 1 } })),
    { x: 4.92, y: 3.55, w: 3.45, h: 2.4, fontSize: 13, paraSpaceAfter: 4 });
  L.card(s, 8.8, 2.5, 3.75, 3.55, "C · Rates", ["Su–Wang's A.3(ii*): implies Nh → ∞, with Th/N → 0", "Added: N/(T²h) = O(1), so together Th ≪ N ≲ T²h", "The leverage correction removes the bias of order (N/(T²h))^½"], { bs: 13.5 });
  L.takeaway(s, "When all ρᵢ = 0, Assumptions A–C reduce to Su–Wang's, and the GLS test reduces to their regression-form test.");
}
{
  const s = L.content(deck, "1 · STEP 1: WHITEN", "Breitung–Tenhofen GLS removes the persistence series by series",
    "Two-step GLS of Breitung and Tenhofen (2011): AR filter per series, then weighted factor estimation", P + " — Section 2.3; BT (2011) eqs. (14), (18), (21); code bt15.py");
  L.eq(s, "qd", 6.65, 1.85, 1.15, { center: true });
  const st = [
    ["a  Initial factors", "Principal components on the standardised panel give F̂ and residuals êᵢₜ."],
    ["b  AR filter", "Fit AR(pᵢ) to each êᵢ; order by pooled AIC (p̄ = 6); quasi-difference xᵢₜ and F̂ₜ with ρ̂ᵢ(L)."],
    ["c  GLS loadings", "OLS of ρ̂ᵢ(L)xᵢₜ on ρ̂ᵢ(L)F̂ₜ (BT eq. 14), locally with kernel weights and globally."],
    ["d  GLS factors", "Cross-section regressions weighted by 1/ω̂ᵢ² (BT eqs. 18, 21): noisy maturities get less weight."],
  ];
  st.forEach((c, k) => L.card(s, 0.75 + k * 2.99, 2.6, 2.82, 3.4, c[0], c[1], { bs: 14 }));
  L.takeaway(s, "Step d matters for yields: without it, maturity-specific volatility changes produce 26–30% false alarms (slide 28).");
}
{
  const s = L.content(deck, "1 · STEP 2: COMPARE", "The local–global distance is an exact quadratic form in the residuals",
    "This identity is what makes the centring and the variance computable", P + " — Section 2.4, identity for d_it");
  L.eq(s, "identity", 6.65, 1.9, 0.82, { center: true });
  L.eq(s, "M", 6.65, 2.75, 0.85, { center: true });
  L.card(s, 0.75, 3.75, 3.75, 2.25, "What C and W are", "Cⁱ maps the residuals of series i into the local-minus-global fit; Wⁱ = Cⁱ′Cⁱ is known given the regressors.", { bs: 14 });
  L.card(s, 4.77, 3.75, 3.75, 2.25, "Diagonal part", "The terms with s = r, Σₛ Wⁱₛₛ v̂ᵢₛ²: their mean is the bias. They are removed, not tested.", { bs: 14 });
  L.card(s, 8.8, 3.75, 3.75, 2.25, "Off-diagonal part", "The terms with s ≠ r, Wⁱₛᵣ v̂ᵢₛ v̂ᵢᵣ: a degenerate U-statistic in the innovations; this part carries the CLT.", { bs: 14 });
  L.takeaway(s, "After whitening, the innovations are m.d.s., so Su–Wang's martingale CLT applies to the off-diagonal part.");
}
{
  const s = L.content(deck, "1 · STEP 3: CENTRE AND SCALE", "Leverage-corrected centring and a self-normalising variance",
    "Statistic, centring term and variance estimator", P + " — Section 2.4; Lemmas A.4 and A.6");
  L.eq(s, "J", 1.5, 1.95, 1.2, { center: true });
  L.eq(s, "B", 3.0, 2.0, 0.95);
  L.eq(s, "V", 3.0, 3.0, 0.9);
  L.card(s, 0.75, 3.95, 5.8, 2.1, "Centring B̂ (new)", "πₛ = leverage of observation s in the quasi-differenced regression on [z, lagged ê]; Pᴇ projects on the AR lags. Without the correction the centring is too small because E v̂² ≈ (1 − πₛ)σ².", { bs: 13.5 });
  L.card(s, 6.75, 3.95, 5.8, 2.1, "Variance V̂", "Plug-in of the exact variance of the off-diagonal quadratic form. Adapts to cross-sectional dependence and to changing volatility without a model for either.", { bs: 13.5 });
  L.takeaway(s, "Uncorrected version Ĵ₀ (week 14) has mean bias ≍ (N/(T²h))^½: 0.2–0.7 in Su–Wang's designs (slide 23).");
}
{
  const s = L.content(deck, "1 · CALIBRATION", "Wild sieve bootstrap: rebuild the data with the AR filter, redo every step",
    "Recommended when Nh is small (yield panels: Nh ≈ 3–6)", P + " — Section 2.5; Theorem 4; code bt15.py::test");
  L.eq(s, "boot", 6.65, 1.9, 0.82, { center: true });
  const st = [
    ["1", "Estimate under H₀", "Global GLS fit: common component, ρ̂ᵢ, innovations ε̂ᵢₜ"],
    ["2", "Draw", "One Rademacher sign ηₜ per date, common to all series: keeps cross-correlation and volatility changes"],
    ["3", "Rebuild", "AR recursion gives e*ᵢₜ; x*ᵢₜ = common component + e*ᵢₜ"],
    ["4", "Repeat everything", "Re-standardise, re-select lags, re-estimate factors and loadings, recompute Ĵ*"],
    ["5", "p-value", "Share of Ĵ* ≥ Ĵ; B = 199 in simulations, 999 in the application"],
  ];
  st.forEach((c, k) => {
    const x = 0.75 + k * 2.39;
    L.card(s, x, 2.7, 2.25, 3.3, c[0] + "  " + c[1], c[2], { bs: 14.5 });
  });
  L.takeaway(s, "Re-standardising inside each draw matters: skipping it made the week-13 bootstrap too conservative.");
}
{
  const s = L.content(deck, "1 · TUNING", "All tuning choices are fixed before looking at the results",
    "Same settings in the simulations and in the application", P + " — Section 4.1 and Appendix B");
  const rows = [["Choice", "Setting", "Why"],
    ["Bandwidth h", "2 × Su–Wang rule of thumb, (2.35/√12)·T^(−1/5)·N^(−1/10)", "Su–Wang's rule is tuned for large N; ×2 stabilises size for N = 8–17"],
    ["Kernel", "Epanechnikov; convolution K̄ with K̄(0) = 0.6", "As in Su–Wang"],
    ["AR order pᵢ", "Pooled AIC, p̄ = 6", "BIC and p̄ = 12 as sensitivity checks (slide 32)"],
    ["Factors R", "R = 3 and R = 4 in the application", "Understated R causes over-rejection; R = 4 is the robustness check"],
    ["Bootstrap draws B", "199 (simulations, early stopping), 999 (application)", "499 for the sensitivity runs"],
    ["Preprocessing", "Standardise each series; repeated in every bootstrap draw", "Fixes the week-13 bootstrap bug"],
  ];
  L.table(s, rows, { y: 1.85, colW: [2.2, 5.2, 4.4], fs: 13.5, rowH: 0.5, left: [1, 2] });
  L.takeaway(s, "Sensitivity to the lag rule and bandwidth is reported for the application (slide 32).");
}

// ================================================================== PART 2: THEORY
L.divider(deck, "2", "Rewritten proofs", "Why Su–Wang's test fails, and the four theorems for the GLS test. Full proofs in Appendix A of the draft.");
{
  const s = L.content(deck, "2 · PROPOSITION 1", "Why Su–Wang's test fails: a mean shift that grows with the sample",
    "Su–Wang's statistic under H₀ with AR errors and autocorrelated factors", P + " — Proposition 1; proof in Appendix A");
  L.eq(s, "prop1", 6.65, 1.9, 1.0, { center: true });
  L.eq(s, "theta", 6.65, 2.65, 0.95, { center: true });
  L.card(s, 0.75, 3.7, 3.75, 2.35, "Mean", "The numerator has mean 2K̄(0)ϑ(N/h)^½: Su–Wang's bias term uses the variance of eᵢₜ, while the kernel fit responds to the long-run variance.", { bs: 13.5 });
  L.card(s, 4.77, 3.7, 3.75, 2.35, "Variance", "V̂ grows only like V₁ + (N/(Th))ν, not enough to offset the mean. So Ĵ_SW diverges at rate min{T^½, (N/h)^½}.", { bs: 13.5 });
  L.card(s, 8.8, 3.7, 3.75, 2.35, "Who is affected", "ϑ ≠ 0 needs both autocorrelated factors (Γ_F(ℓ) ≠ 0) and autocorrelated errors (γᵢ(ℓ) ≠ 0): the normal case for yields.", { bs: 13.5 });
  L.takeaway(s, "Monte Carlo check (slide 24): with i.i.d. factors the distortion falls sharply and shrinks with N, T, as predicted.");
}
{
  const s = L.content(deck, "2 · THEOREM 1", "Under H₀ the GLS statistic is standard normal",
    "Assumptions A–C", P + " — Theorem 1; proof in Appendix A (Lemmas A.1–A.6)");
  L.eq(s, "thm1", 6.65, 1.95, 1.2, { center: true });
  const st = [
    ["Decompose", "M̂ − B̂ = U + (a) + (b) + (c): U is the off-diagonal quadratic form in the innovations εᵢₜ."],
    ["CLT for U", "U is a sum of martingale differences (Lemma A.3); Hall–Heyde's Lyapunov and conditional-variance conditions as in Su–Wang's Theorem 4.1."],
    ["Remainders", "(a) leverage correction, (b) AR-filter estimation, (c) factor estimation are o_p(V^½) under N/(T²h) = O(1)."],
    ["Variance", "V̂/V → 1 (Lemma A.6); the plug-in adapts to cross-dependence and heteroskedasticity."],
  ];
  st.forEach((c, k) => L.card(s, 0.75 + k * 2.99, 2.75, 2.82, 3.3, c[0], c[1], { bs: 13.5 }));
  L.takeaway(s, "Theorem 1(ii): without the leverage correction the limit is N(0,1) only if N/(T²h) → 0.");
}
{
  const s = L.content(deck, "2 · THEOREMS 2 AND 3", "Power at Su–Wang's local rate, and consistency",
    "Local alternatives shrink at T^(−1/2) N^(−1/4) h^(−1/4); fixed alternatives are detected with probability → 1", P + " — Theorems 2–3; proofs in Appendix A");
  L.eq(s, "thm2", 0.75, 1.9, 0.82);
  L.eq(s, "thm3", 0.75, 2.5, 0.82);
  L.card(s, 0.75, 3.15, 5.4, 2.9, "Where GLS gains", "", { bs: 13.5 });
  L.eq(s, "ratio", 1.0, 3.6, 1.35);
  L.txt(s, "Noncentrality ratio for AR(1) errors (ρ) and AR(1) factors (φ). GLS gains when the errors are more persistent than the factors (ρ > φ) and loses when the factors are more persistent.",
    { x: 1.0, y: 4.55, w: 5.0, h: 1.4, fontSize: 13.5 });
  const phis = [0, 0.3, 0.6, 0.9], rhos = [0.3, 0.6, 0.9];
  const rows = [["Error ρ \\ factor φ", ...phis.map((p) => "φ = " + p)]];
  rhos.forEach((r) => rows.push(["ρ = " + r, ...phis.map((f) => { const v = (1 + r * r - 2 * r * f) / (1 - r * r); return { t: v.toFixed(2), o: { color: v >= 1 ? K.TEAL : K.RED, bold: true } }; })]));
  L.table(s, rows, { x: 6.45, y: 3.25, w: 6.1, colW: [2.1, 1.0, 1.0, 1.0, 1.0], fs: 14, rowH: 0.45 });
  L.txt(s, "Ratio μ_GLS / μ_OLS; teal: GLS more powerful.", { x: 6.45, y: 5.15, w: 6.1, h: 0.35, fontSize: 12, color: K.GRAY });
  L.takeaway(s, "The Monte Carlo confirms it: with AR(0.6) errors GLS power is often higher than with i.i.d. errors (slide 27).");
}
{
  const s = L.content(deck, "2 · THEOREM 4", "The wild sieve bootstrap is asymptotically valid",
    "Bootstrap distribution of Ĵ* converges to N(0,1) in probability, under H₀ and under alternatives", P + " — Theorem 4; proof in Appendix A");
  L.eq(s, "thm4", 6.65, 1.95, 1.15, { center: true });
  L.card(s, 0.75, 2.85, 3.75, 3.2, "Why a common sign ηₜ", "Drawing one Rademacher sign per date for all series keeps the cross-sectional covariance and any time-varying volatility of the innovations.", { bs: 13.5 });
  L.card(s, 4.77, 2.85, 3.75, 3.2, "Why the AR recursion", "Bootstrap errors inherit the estimated persistence, so the bootstrap reproduces the finite-sample centring bias as well; this is why Ĵ₀ and Ĵ give the same bootstrap decisions.", { bs: 13.5 });
  L.card(s, 8.8, 2.85, 3.75, 3.2, "Why redo every step", "Lag selection, standardisation and factor estimation all move the statistic in small samples; the bootstrap must repeat them.", { bs: 13.5 });
  L.takeaway(s, "In practice: N(0,1) for large N (Su–Wang designs); the bootstrap for yield panels with N = 8–17.");
}
{
  const s = L.content(deck, "2 · PROOF ARCHITECTURE", "How the proofs fit together, and what is still cited",
    "Appendix A: six lemmas feed four theorems and the proposition", P + " — Appendix A, including 'What is and is not fully proved'");
  const lem = [["A.1", "BT estimators", "AR filter and GLS loadings: uniform rates"], ["A.2", "Kernel matrices", "W^i ≈ W^i₀ with series-specific kernels"], ["A.3", "CLT, leading term", "martingale CLT for the off-diagonal U"],
    ["A.4", "Centring", "leverage + AR-filter terms"], ["A.5", "Factor estimation", "BT factor error in kernel sums"], ["A.6", "Variance estimator", "V̂ / V → 1"]];
  lem.forEach((c, k) => {
    const x = 0.75 + (k % 3) * 2.62, y = 1.85 + Math.floor(k / 3) * 1.35;
    s.addShape("rect", { x, y, w: 2.45, h: 1.2, fill: { color: K.WHITE }, line: { color: K.LINE, width: 0.75 }, objectName: "lemma " + c[0] });
    L.txt(s, [{ text: "Lemma " + c[0] + " · " + c[1], options: { bold: true, color: K.NAVY, fontSize: 13.5, breakLine: true } }, { text: c[2], options: { fontSize: 12.5, color: K.GRAY } }], { x: x + 0.12, y: y + 0.12, w: 2.25, h: 1.0 });
  });
  s.addShape("rightArrow", { x: 8.65, y: 2.55, w: 0.55, h: 0.55, fill: { color: K.TEAL }, line: { color: K.TEAL }, objectName: "arrow" });
  const res = ["Prop. 1 · Su–Wang fails", "Thm 1 · N(0,1)", "Thm 2 · local power", "Thm 3 · consistency", "Thm 4 · bootstrap"];
  res.forEach((r, k) => {
    s.addShape("rect", { x: 9.35, y: 1.85 + k * 0.53, w: 3.2, h: 0.45, fill: { color: k === 0 ? K.RED : K.TEAL }, line: { color: k === 0 ? K.RED : K.TEAL }, objectName: "result " + k });
    L.txt(s, r, { x: 9.45, y: 1.85 + k * 0.53, w: 3.0, h: 0.45, fontSize: 13.5, bold: true, color: K.WHITE, valign: "middle" });
  });
  L.card(s, 0.75, 4.65, 11.8, 1.4, "Cited rather than re-derived (to do before submission)",
    ["(1) Conditional-variance condition and decoupling in the CLT: adapted from Su–Wang's supplement to series-specific kernels", "(2) Uniform bound on BT factor error in kernel-weighted sums: pointwise BT rates plus Bai-type uniform bounds", "(3) Prop. 1 takes the remainder of Su–Wang's expansion as a high-level condition"],
    { bs: 12.5, rule: K.AMBER });
  L.takeaway(s, "None of the three changes the structure of the argument; each is supported by the simulations.", 6.25);
}

// ================================================================== PART 3: MONTE CARLO
L.divider(deck, "3", "Monte Carlo", "Su–Wang's own designs with serially correlated errors, a check of Proposition 1, bootstraps, power, and designs calibrated to Treasury yields.");
{
  const s = L.content(deck, "3 · DESIGNS", "Five experiments, about 43,000 replications",
    "All with fixed seeds; every replication stored (results/*.jsonl)", P + " — Section 4; code sim15.py, sim_yield15.py, swdgp.py");
  const rows = [["Experiment", "Data-generating process", "Sizes (N, T)", "Replications", "Slides"],
    ["Size", "Su–Wang DGPs 1–3 (R = 2, AR(0.6)/(0.3) factors) × 9 error processes", "100/200 × 100/200", "500 per cell", "21–23"],
    ["Prop. 1 check", "Same, with i.i.d. factors (ϑ = 0); i.i.d., AR(0.6), AR(0.9) errors", "(100,100), (200,200)", "300 per cell", "24"],
    ["Bootstrap", "Su–Wang's bootstrap vs wild sieve bootstrap, B = 199", "(100,100), (200,200)", "50–200 per cell", "25"],
    ["Power", "Su–Wang DGPs 4–6 (single break, multiple breaks, smooth change), small b", "100/200", "300 per cell", "26–27"],
    ["Yield-calibrated", "3 persistent Nelson–Siegel factors calibrated to JKV17 / Treasury8, 9 scenarios", "N = 17, 8; T = 240", "200, B = 199", "28"],
  ];
  L.table(s, rows, { y: 1.85, colW: [1.9, 5.5, 1.9, 1.6, 0.9], fs: 13.5, rowH: 0.62, left: [1] });
  L.txt(s, "Error processes: i.i.d.; AR(1) with ρ = 0.3, 0.6, 0.9; heterogeneous AR (ρᵢ ~ U(0, 0.8), σᵢ ~ U(0.5, 1.5)); AR(0.6) with Toeplitz(0.5) cross-sectional dependence; AR(2) (0.5, 0.2); AR(0.6) + GARCH(1,1); ARMA(1,1) (0.6, 0.3).",
    { x: 0.75, y: 5.6, w: 11.8, h: 0.6, fontSize: 12.5, color: K.GRAY });
  L.takeaway(s, "Statistics compared: Su–Wang Ĵ_SW, our week-14 Ĵ₀ (no leverage correction), and the final Ĵ.", 6.3);
}
{
  const s = L.content(deck, "3 · SIZE", "Su–Wang rejects up to 100% with AR errors; the GLS test stays near 5%",
    "Rejections of a TRUE null at 5% (%), N = T = 200, 500 replications, N(0,1) critical values", "Paper Table 1; results/summary15_size.csv");
  const g = L.ERR.map((e) => L.size(200, 200, e));
  s.addChart("bar", [
    { name: "Su–Wang Ĵ_SW", labels: L.ERR.map((e) => L.ERRS[e]), values: g.map((r) => r.SW) },
    { name: "Week-14 Ĵ₀", labels: L.ERR.map((e) => L.ERRS[e]), values: g.map((r) => r.J0) },
    { name: "Final GLS Ĵ", labels: L.ERR.map((e) => L.ERRS[e]), values: g.map((r) => r.Jc) },
  ], Object.assign({}, L.AX, { x: 0.75, y: 1.8, w: 11.8, h: 4.25, barDir: "col", barGrouping: "clustered", chartColors: [K.RED, "8A9BB0", K.TEAL],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0", dataLabelColor: K.INK, valAxisMaxVal: 110, valAxisMinVal: 0, valAxisMajorUnit: 20,
    showLegend: true, legendPos: "t", barGapWidthPct: 50 }));
  L.takeaway(s, "Final Ĵ: 1.2–6.0% here; Su–Wang: 100% in every autocorrelated design and 12% with i.i.d. errors.");
}
{
  const s = L.content(deck, "3 · SIZE, ALL SAMPLE SIZES", "Size of the final GLS test across all sample sizes and error processes",
    "Rejections of a TRUE null at 5% (%), 500 replications, N(0,1) critical values; Su–Wang in brackets", "Paper Table 1. Teal: 2–8.5%; amber: outside; red: > 10% or < 1%.");
  const sizes = [[100, 100], [100, 200], [200, 100], [200, 200]];
  const rows = [["Errors", ...sizes.map(([n, t]) => `N = ${n}, T = ${t}`)]];
  L.ERR.forEach((e) => rows.push([L.ERRL[e], ...sizes.map(([n, t]) => { const r = L.size(n, t, e); const c = L.sizeCell(r.Jc); c.t = c.t + "  (" + r.SW.toFixed(0) + ")"; return c; })]));
  L.table(s, rows, { y: 1.85, colW: [4.2, 1.9, 1.9, 1.9, 1.9], fs: 13.5, rowH: 0.36 });
  L.txt(s, "Conservative for AR(0.9) and ARMA: the AR filter is estimated with downward bias near a unit root or with an MA part, so the second term of B̂ over-corrects. The bootstrap removes this (slide 25).",
    { x: 0.75, y: 5.6, w: 11.8, h: 0.6, fontSize: 13 });
  L.takeaway(s, "2.4–7.4% in 7 of 9 designs at every sample size; in those designs the mean is within about 0.2 of 0 and the s.d. within 0.1 of 1.", 6.3);
}
{
  const s = L.content(deck, "3 · FINITE-SAMPLE CENTRING", "Why we added the leverage correction",
    "Mean of the statistic under H₀ (should be 0), N = 200, T = 100, 500 replications", "Paper Table 1 and Theorem 1(ii); results/summary15_size.csv");
  const c = D.center;
  s.addChart("bar", [{ name: "Week-14 Ĵ₀ (no correction)", labels: c.labels, values: c.J0_mean }, { name: "Final Ĵ (leverage-corrected)", labels: c.labels, values: c.Jc_mean }],
    Object.assign({}, L.AX, { x: 0.75, y: 1.8, w: 7.4, h: 4.25, barDir: "col", barGrouping: "clustered", chartColors: ["8A9BB0", K.TEAL], showValue: true, dataLabelFormatCode: "0.0", dataLabelPosition: "outEnd",
      valAxisMinVal: -1, valAxisMaxVal: 1, valAxisMajorUnit: 0.5, showLegend: true, legendPos: "t", catAxisLabelFontSize: 10.5 }));
  L.card(s, 8.4, 1.85, 4.15, 4.2, "Reading", "", { bs: 13.5 });
  L.eq(s, "bias", 8.6, 2.3, 1.0);
  L.txt(s, ["Ĵ₀ is centred too low because E v̂² ≈ (1 − πₛ)σ²: bias 0.2–0.7 s.d., size 7–17%", "Largest at (N, T) = (200, 100), where N/(T²h) is largest, as Theorem 1(ii) predicts", "With 1/(1 − πₛ) and the AR-projection term the mean is within ±0.2 except AR(0.9)/ARMA"].map((t, i, a) => ({ text: t, options: { bullet: { indent: 14 }, breakLine: i < a.length - 1 } })),
    { x: 8.6, y: 2.85, w: 3.8, h: 3.1, fontSize: 13, paraSpaceAfter: 5 });
  L.takeaway(s, "The correction matters for the N(0,1) version; bootstrap decisions are unchanged because the bootstrap copies the bias.");
}
{
  const s = L.content(deck, "3 · PROPOSITION 1 CHECK", "With i.i.d. factors, Su–Wang's distortion shrinks as Prop. 1 predicts",
    "Su–Wang Ĵ_SW under H₀: mean and rejection rate (%), autocorrelated vs i.i.d. factors; N(0,1) critical values", "Paper Table 2; results/faciid_rows.jsonl (300 replications) and summary15_size.csv (500).");
  const rows = [["Errors", "N = T", "Mean Ĵ_SW, AR factors", "Mean Ĵ_SW, i.i.d. factors", "Su–Wang rejects, AR factors", "Su–Wang rejects, i.i.d. factors", "GLS Ĵ rejects, i.i.d. factors"]];
  D.prop1.forEach((r) => rows.push([r.error === "iid" ? "i.i.d." : r.error === "ar06" ? "AR(0.6)" : "AR(0.9)", String(r.N), r.SW_mean_far.toFixed(1), { t: r.SW_mean_fiid.toFixed(1), o: { bold: true } },
    L.sizeCell(r.SW_rej_far), L.sizeCell(r.SW_rej_fiid), L.sizeCell(r.Jc_rej_fiid)]));
  L.table(s, rows, { y: 1.85, colW: [1.4, 0.9, 1.9, 2.0, 1.85, 1.9, 1.85], fs: 13.5, rowH: 0.42 });
  L.txt(s, "With AR(0.6) errors the mean of Ĵ_SW falls from about 12 to 3.5 (N = T = 100) and 2.2 (N = T = 200) when the factors are i.i.d., and it keeps falling as the sample grows; with AR factors it does not fall. What is left are lower-order terms, still large at these sample sizes.",
    { x: 0.75, y: 5.0, w: 11.8, h: 1.0, fontSize: 13.5 });
  L.takeaway(s, "Consistent with Prop. 1: the divergent term needs both; in practice Su–Wang should not be used with persistent errors at all.");
}
{
  const s = L.content(deck, "3 · BOOTSTRAP", "Su–Wang's bootstrap cannot fix serial correlation; ours can",
    "Rejections of a TRUE null at 5% (%), B = 199", "Paper Table 3. Su–Wang bootstrap: 100 (i.i.d.) / 50 (AR) replications; GLS bootstrap: 200 (N = T = 100), 100 (N = T = 200). – = not run.");
  const rows = [["Errors", "Su–Wang bootstrap, N = T = 100", "GLS Ĵ₀ bootstrap, N = T = 100", "GLS Ĵ bootstrap, N = T = 100", "GLS Ĵ bootstrap, N = T = 200"]];
  L.ERR.forEach((e) => { const b = L.boot(e); rows.push([L.ERRL[e], L.sizeCell(b.n_sw > 0 ? b.SW_boot_100 : -1), L.sizeCell(b.J0_boot_100), L.sizeCell(b.Jc_boot_100), L.sizeCell(b.n200 > 0 ? b.Jc_boot_200 : -1)]); });
  L.table(s, rows, { y: 1.85, colW: [4.0, 2.0, 1.95, 1.95, 1.9], hl: [3, 4], fs: 13.5, rowH: 0.36 });
  L.txt(s, "Power against a single break (N = T = 100): bootstrap 15.5 / 64.0% (i.i.d., b = 0.1 / 0.2) and 22.0 / 85.0% (AR(0.6)), the same as the asymptotic test.",
    { x: 0.75, y: 5.6, w: 11.8, h: 0.55, fontSize: 13 });
  L.takeaway(s, "The sieve bootstrap: 3–6.5% in all nine designs, including AR(0.9) and ARMA where the N(0,1) test is conservative.", 6.3);
}
{
  const s = L.content(deck, "3 · POWER, i.i.d. ERRORS", "With i.i.d. errors the ranking depends on the alternative",
    "Size-adjusted power (%) at 5%, 300 replications", "Paper Table 4; results/summary15_power.csv. Size adjustment: 95% quantile of the same statistic in the matching null design.");
  const mk = (e) => {
    const rows = [["Alternative (b)", "N = T", "Su–Wang", "GLS Ĵ"]];
    [["break", "Single break", [0.1, 0.2]], ["multi", "Multiple breaks", [0.4, 0.8]], ["smooth", "Smooth change", [0.5]]].forEach(([a, lab, bs]) =>
      bs.forEach((b) => [100, 200].forEach((n) => { const r = L.pow(a, e, b, n); const sw = r.SW_sa, jc = r.Jc_sa;
        rows.push([`${lab} (${b})`, String(n), { t: L.f1(sw), o: { bold: sw > jc + 2, color: sw > jc + 2 ? K.RED : K.INK } }, { t: L.f1(jc), o: { bold: jc > sw + 2, color: jc > sw + 2 ? K.TEAL : K.INK } }]); })));
    return rows;
  };
  L.table(s, mk("iid"), { x: 0.75, y: 1.85, w: 6.6, colW: [3.0, 1.0, 1.3, 1.3], fs: 13, rowH: 0.33 });
  L.card(s, 7.6, 1.85, 4.95, 4.15, "Reading", ["Single break: GLS better (66 vs 39 at b = 0.2, N = T = 100)", "Multiple breaks: similar", "Smooth change (DGP 6): Su–Wang clearly better (100 vs 38 at N = T = 100)", "Su–Wang's local PCA re-estimates the factors in each window; our comparison conditions on global factors and gives up some power for robustness"], { bs: 13.5 });
  L.takeaway(s, "Robustness has a price against smooth changes when the errors really are i.i.d.", 6.3);
}
{
  const s = L.content(deck, "3 · POWER, AR(0.6) ERRORS", "With persistent errors the GLS test dominates against breaks",
    "Raw and size-adjusted power (%) at 5%, 300 replications", "Paper Table 4. Su–Wang's size adjustment is infeasible in practice: it needs the null distribution under the true error process.");
  const rows = [["Alternative (b)", "Errors", "N = T", "Su–Wang raw", "Su–Wang size-adj.", "GLS raw", "GLS size-adj."]];
  [["break", "Single break", [0.1, 0.2]], ["multi", "Multiple breaks", [0.4, 0.8]], ["smooth", "Smooth change", [0.5]]].forEach(([a, lab, bs]) =>
    bs.forEach((b) => ["ar06", "hetar"].forEach((e) => { const r = L.pow(a, e, b, 200);
      rows.push([`${lab} (${b})`, e === "ar06" ? "AR(0.6)" : "het. AR", "200", L.f1(r.SW_raw), { t: L.f1(r.SW_sa), o: { bold: true } }, L.f1(r.Jc_raw), { t: L.f1(r.Jc_sa), o: { bold: true } }]); })));
  L.table(s, rows, { y: 1.8, colW: [2.9, 1.3, 0.9, 1.6, 1.9, 1.4, 1.8], hl: [5, 6], fs: 12.5, rowH: 0.3 });
  L.txt(s, "Su–Wang always rejects, but its serial-correlation bias varies across samples by more than the signal, so its size-adjusted power is low. GLS power with AR(0.6) errors is often higher than with i.i.d. errors (b = 0.1 break, N = T = 100: 34 vs 16): Theorem 2's efficiency gain.",
    { x: 0.75, y: 5.55, w: 11.8, h: 0.7, fontSize: 13 });
  L.takeaway(s, "Only against smooth changes does Su–Wang keep an advantage, and that advantage cannot be used.", 6.3);
}
{
  const s = L.content(deck, "3 · YIELD-CALIBRATED DESIGNS", "Designs calibrated to Treasury yields: size near 5% with the bootstrap",
    "Three persistent Nelson–Siegel factors, T = 240; % rejections at 5%, 200 replications, B = 199", "Paper Table 5; results/summary15_yield.csv. PC factors: wk14, 100 replications. Week-14 Ĵ₀ re-run with identical seeds: reproduced replication by replication.");
  const sc = [["null_iid", "Size · i.i.d. errors"], ["null_ar06", "Size · AR(0.6)"], ["null_ar09", "Size · AR(0.9)"], ["null_hetero", "Size · heterogeneous AR"], ["null_volslope_ar06", "Size · volatility change by maturity"],
    ["null_arma11", "Size · ARMA(1,1)"], ["null_meas", "Size · persistent + measurement error"], ["alt_load_ar06", "Power · loading shift 0.5×"], ["alt_load_ar06_s075", "Power · loading shift 0.75×"]];
  const rows = [["Design", "JKV17: PC fac.", "JKV17: Ĵ boot", "JKV17: Ĵ N(0,1)", "Tsy8: PC fac.", "Tsy8: Ĵ boot", "Tsy8: Ĵ N(0,1)"]];
  sc.forEach(([k, lab]) => { const a = L.yld(k, "JKV17"), b = L.yld(k, "Treasury8"); const isP = k.startsWith("alt");
    const c = (x) => (isP ? { t: L.f1(x), o: { bold: true } } : L.sizeCell(x, 1.5, 8.5));
    rows.push([lab, c(a.pca_wk14 ?? -1), c(a.Jc_boot), c(a.Jc_asy), c(b.pca_wk14 ?? -1), c(b.Jc_boot), c(b.Jc_asy)]); });
  L.table(s, rows, { y: 1.85, colW: [3.7, 1.35, 1.35, 1.4, 1.3, 1.3, 1.4], hl: [2, 5], fs: 13, rowH: 0.34 });
  L.txt(s, "Over-rejection remains for non-AR error dynamics (ARMA, measurement error: 8.5–17%), for N = 8 with maturity-specific volatility changes (15%), and when R is understated (12–25%, wk14).",
    { x: 0.75, y: 5.45, w: 11.8, h: 0.7, fontSize: 13 });
  L.takeaway(s, "Empirical rule: count p < 0.01 as robust evidence and report R = 3 and R = 4.", 6.3);
}

// ================================================================== PART 4: APPLICATION
L.divider(deck, "4", "Yield-curve application", "Four Treasury data sets, fifteen samples, three and four factors, bootstrap p-values with B = 999.");
{
  const s = L.content(deck, "4 · DATA", "Four Treasury data sets, monthly, standardised by maturity",
    "Samples chosen to separate monetary regimes; all tests on standardised yields", P + " — Section 5.1; code empirical_data.py, empirical15.py");
  const rows = [["Data set", "Source", "Maturities", "Coverage", "Samples used"],
    ["JKV17", "Fama–Bliss unsmoothed zero yields (Jungbacker–Koopman–van der Wel data)", "17 (3m–10y)", "1970–2009", "1970–89, 1980–99, 1985–2007, 1990–2009, 1970–2009"],
    ["CMT8", "Federal Reserve H.15 constant-maturity yields", "8 (3m–10y)", "1982–2026", "1982–99, 1982–2007, 1990–2009"],
    ["Tsy8", "U.S. Treasury par yield curve", "8 (3m–10y)", "1990–2026", "1990–2007, 1990–2009, 2010–2026, 1990–2026"],
    ["GSW17", "Gürkaynak–Sack–Wright Svensson zeros + FRED 3m/6m", "17 (3m–10y)", "1981–2026", "1982–2007, 1990–2009, 2010–2026"],
  ];
  L.table(s, rows, { y: 1.85, colW: [1.3, 4.3, 1.5, 1.5, 3.2], fs: 13.5, rowH: 0.7, left: [1, 4] });
  L.txt(s, "GSW17 is a fitted (smoothed) curve, so its idiosyncratic errors are fitting errors of a six-parameter curve. Tsy8 and CMT8 coincide over 1990–2009. R = 3 (level, slope, curvature) and R = 4.",
    { x: 0.75, y: 5.5, w: 11.8, h: 0.65, fontSize: 13 });
  L.takeaway(s, "Main comparison: long samples that cross monetary regimes vs samples inside the Great Moderation.", 6.3);
}
{
  const s = L.content(deck, "4 · RESULTS", "Loadings change across regimes, not robustly within 1990–2009",
    "Bootstrap p-values of the GLS test (B = 999; pooled AIC lags, p̄ = 6; h = 2 × rule of thumb) and Su–Wang Ĵ", "Paper Table 6; results/empirical15.csv. Teal: p < 0.01; amber: 0.01–0.05; grey: ≥ 0.05.");
  const smp = ["JKV17 1970-2009", "JKV17 1970-1989", "JKV17 1980-1999", "JKV17 1985-2007", "CMT8 1982-1999", "CMT8 1982-2007", "GSW17 1982-2007", "JKV17 1990-2009", "CMT8 1990-2009", "Tsy8 1990-2007", "GSW17 1990-2009", "Tsy8 2010-2026", "GSW17 2010-2026", "Tsy8 1990-2026"];
  const rows = [["Sample", "T", "Su–Wang Ĵ, R = 3", "p, R = 3", "p, R = 4"]];
  smp.forEach((k) => { const a = L.emp(k, 3), b = L.emp(k, 4); rows.push([k.replace("-", "–") + (k === "CMT8 1990-2009" ? " (= Tsy8)" : ""), String(a.T), { t: a.SW_J.toFixed(0), o: { color: K.RED } }, L.pCell(a.pboot_Jc), L.pCell(b.pboot_Jc)]); });
  L.table(s, rows, { x: 0.75, y: 1.8, w: 7.3, colW: [2.9, 0.8, 1.5, 1.05, 1.05], hl: [3, 4], fs: 12, rowH: 0.29 });
  L.card(s, 8.3, 1.85, 4.25, 4.2, "Reading", ["Long samples 1970–2009 and 1982–2007: p < 0.01 at R = 3 and 4 in all data sets", "JKV 1970–89: p ≈ 0.01; shorter windows 1980–99, 1982–99, 1985–2007: mixed across R", "1990–2009: JKV not rejected; CMT8/Tsy8 only at 5% with R = 3; GSW only with R = 4", "2010–2026: R = 3 rejected; R = 4 mixed", "Su–Wang's Ĵ is 13–166 in every sample"], { bs: 13 });
  L.takeaway(s, "The robust evidence is for regime change; the instability Su–Wang reports within 1990–2009 is mostly serial correlation.", 6.3);
}
{
  const s = L.content(deck, "4 · SENSITIVITY", "The headline results survive other lag rules and bandwidths",
    "Bootstrap p-values under alternative AR-order rules and bandwidths (R = 3 and 4); B = 499 for the alternatives", "Paper Table 7; results/empirical15.csv. AIC/BIC with p̄ = 12; h × 1 and h × 3 relative to the baseline h × 2.");
  const smp = Array.from(new Set(D.emp.filter((x) => x.lag === "aic12").map((x) => x.sample)));
  const rows = [["Sample", "R", "Baseline (AIC 6, h×2)", "AIC 12", "BIC 12", "h × 1", "h × 3"]];
  smp.forEach((k) => [3, 4].forEach((r) => {
    const g = (lag, h) => { const x = L.emp(k, r, lag, h); return x ? L.pCell(x.pboot_Jc, x.B) : { t: "–", o: { color: K.GRAY } }; };
    rows.push([k.replace("-", "–"), String(r), g("aic6", 2), g("aic12", 2), g("bic12", 2), g("aic6", 1), g("aic6", 3)]);
  }));
  L.table(s, rows, { y: 1.8, colW: [3.0, 0.7, 2.3, 1.45, 1.45, 1.45, 1.45], fs: 12.5, rowH: 0.3 });
  L.takeaway(s, "The long-sample rejections (1970–2009, 1982–2007) hold under every rule; 1990–2009 stays mixed.", 6.3);
}
{
  const s = L.content(deck, "4 · INTERPRETATION", "What the application says about the Treasury curve",
    "Three findings and one caveat", P + " — Section 5.3");
  L.point(s, 0.75, 1.85, 11.8, 1, "Loadings shift across monetary regimes.", "The long samples 1970–2009 (JKV) and 1982–2007 (CMT8, GSW) reject at R = 3 and 4, under every lag rule and bandwidth tried (p ≤ 0.01).", { h: 0.95 });
  L.point(s, 0.75, 2.9, 11.8, 2, "Within the Great Moderation the evidence is weak.", "JKV17 1990–2009: p = 0.20 / 0.39. The 8-maturity panels reject only at 5% and only with R = 3.", { h: 0.95 });
  L.point(s, 0.75, 3.95, 11.8, 3, "After 2010 (zero lower bound), three factors are not enough.", "R = 3 is rejected everywhere; with R = 4 Treasury par is not rejected (p = 0.12), GSW is (p = 0.001).", { h: 0.95 });
  L.point(s, 0.75, 5.0, 11.8, "!", "Caveat: power is moderate in yield-sized panels.", "41–63% against a loading shift of half the calibrated size (slide 28): non-rejection is not proof of constancy.", { h: 0.95, color: K.AMBER });
  L.takeaway(s, "The yield application illustrates the method: Su–Wang's test would have reported instability everywhere.", 6.2);
}

// ================================================================== CONCLUSION
L.divider(deck, "5", "Literature, contributions and next steps", "How the paper relates to Peng–Su–Yan (2025) and Fu–Hong–Wang (2023), what it adds, what is still open, and the questions for feedback.");
L.relatedWork(deck, "5 · RELATED WORK");
L.positioning(deck, "5 · HOW WE DIFFER");
{
  const s = L.content(deck, "CONTRIBUTIONS", "What the paper adds", "", P + " — Sections 1 and 6");
  const pts = [
    ["A negative result for Su–Wang (Prop. 1)", "Characterises the mean shift that makes Su–Wang's test diverge under persistent factors and errors, and confirms it in their own designs."],
    ["A GLS version under Su–Wang's assumptions with AR errors (Thms 1–4)", "N(0,1) under H₀, local power at Su–Wang's rate with a GLS efficiency gain, consistency, and a valid wild sieve bootstrap."],
    ["A finite-sample centring correction", "Leverage-corrected centring removes a bias of order (N/(T²h))^½ that made the uncorrected version over-reject."],
    ["Simulation evidence in two settings", "Su–Wang's designs (large N) and yield-calibrated designs (N = 8–17), including the failure cases."],
    ["An application to the Treasury curve", "Regime-level loading changes are robust; Great-Moderation instability is not."],
  ];
  pts.forEach((p, k) => L.point(s, 0.75, 1.55 + k * 1.0, 11.8, k + 1, p[0], p[1], { h: 0.95, bs: 14 }));
}
{
  const s = L.content(deck, "OPEN ISSUES", "What is still open, in order of priority", "", "wk15/PAPER_NOTES_ZH.md Section 5; paper Appendix A");
  const rows = [["Issue", "Why it matters", "Plan"],
    ["Three proof steps cite Su–Wang's supplement / BT rates", "Needed for a top-journal submission", "Re-derive the conditional variance and decoupling with series-specific kernels; uniform BT factor bound in kernel sums"],
    ["Over-rejection with ARMA / measurement error (8.5–17%)", "Main remaining size problem on yields", "Sieve version with p → ∞ (Kreiss-type rates)"],
    ["Conservative N(0,1) test for AR(0.9) / ARMA", "Asymptotic test only; bootstrap is fine", "Bias-corrected AR estimates (Kendall-type)"],
    ["Power against smooth change with i.i.d. errors", "Su–Wang's local PCA is better there", "Combine both statistics, or local factors in the GLS step"],
    ["Choice of R changes post-1990 verdicts", "Interpretation of 1990–2009 and 2010–2026", "Report R = 3, 4; consider a min-p over R with adjustment"],
    ["Literature comparison", "Positioning", "Mikkelsen–Hillebrand–Urga (2019) GLS-LM test; BT JASA version of eqs. (18), (21)"],
  ];
  L.table(s, rows, { y: 1.55, colW: [3.9, 3.2, 4.7], fs: 13, rowH: 0.62, left: [1, 2] });
}
{
  const s = L.content(deck, "QUESTIONS FOR FEEDBACK", "Where your feedback would help most", "", P);
  const qs = [
    ["Framing and outlet", "Is this best as an econometrics paper (JoE / JBES / ET) with the yield curve as the application?"],
    ["Level of proof", "Is citing Su–Wang's supplement for the CLT steps acceptable in a first draft, or should these be re-derived before circulating?"],
    ["Error model", "Keep finite AR(p) as the main assumption, or move to a sieve (p → ∞) that covers ARMA and measurement error?"],
    ["Power trade-off", "Under i.i.d. errors Su–Wang is better against smooth changes. Worth a combined test?"],
    ["Application", "R = 3 vs R = 4 changes the post-1990 verdict. Present both, or select R formally?"],
  ];
  qs.forEach((q, k) => L.point(s, 0.75, 1.55 + k * 1.0, 11.8, k + 1, q[0], q[1], { color: K.NAVY, h: 0.95, bs: 14.5 }));
}

// ================================================================== APPENDIX
L.divider(deck, "A", "Appendix", "Full power table, what changed since week 14, and where everything is.");
{
  const s = L.content(deck, "APPENDIX · POWER, ALL CELLS", "Size-adjusted power in every design (%)",
    "300 replications; size adjustment with the 95% null quantile of the same statistic and design", "Paper Table 4; results/summary15_power.csv. SW = Su–Wang, GLS = final Ĵ.");
  const rows = [["Alternative (b)", "N", "i.i.d.: SW", "i.i.d.: GLS", "AR(0.6): SW", "AR(0.6): GLS", "het. AR: SW", "het. AR: GLS"]];
  [["break", "Single break", [0.1, 0.2]], ["multi", "Multiple breaks", [0.4, 0.8]], ["smooth", "Smooth change", [0.5, 1.0]]].forEach(([a, lab, bs]) =>
    bs.forEach((b) => [100, 200].forEach((n) => { const r = (e) => L.pow(a, e, b, n);
      rows.push([`${lab} (${b})`, String(n), L.f1(r("iid").SW_sa), L.f1(r("iid").Jc_sa), L.f1(r("ar06").SW_sa), L.f1(r("ar06").Jc_sa), L.f1(r("hetar").SW_sa), L.f1(r("hetar").Jc_sa)]); })));
  L.table(s, rows, { y: 1.8, colW: [2.8, 0.7, 1.35, 1.4, 1.35, 1.4, 1.35, 1.45], hl: [3, 5, 7], fs: 12, rowH: 0.31 });
}
{
  const s = L.content(deck, "APPENDIX · WHAT CHANGED SINCE WEEK 14", "From an applied yield-curve study to an econometrics paper",
    "", "wk14/BT_GLS_SUWANG_FINAL_ZH.md vs wk15/PAPER_NOTES_ZH.md");
  L.card(s, 0.75, 1.55, 5.8, 4.5, "Week 14: Su–Wang on Treasury yields", ["Question: are Treasury loadings time-varying?", "Fixes tried one by one; BT-GLS J adopted", "Theory sketch, bootstrap-based inference", "Evidence only in yield-calibrated designs"], { bs: 14.5, rule: "8A9BB0" });
  L.card(s, 6.75, 1.55, 5.8, 4.5, "Week 15: the econometrics paper", ["Question: how to test Su–Wang's null when errors are serially correlated?", "Su–Wang's assumptions kept; error assumption replaced", "Prop. 1 + Thms 1–4 with proofs; leverage-corrected centring", "Su–Wang's own designs + yield designs; yields as the application", "Week-14 statistics reproduced replication by replication"], { bs: 14.5 });
  L.takeaway(s, "Same data and code base; new statistic, new theory, new experiments, new framing.");
}
{
  const s = L.content(deck, "APPENDIX · WHERE EVERYTHING IS", "Files in wk15/",
    "All numbers in both decks are read from these files", "Rebuild: cd wk15/code && python3 make_tables15.py && python3 deck_data.py; slides: node build_pitch15.js / build_overall15.js");
  const rows = [["Item", "Path"],
    ["Paper (30 pp.)", "paper/main.pdf (LaTeX in paper/*.tex; tables in paper/tables/)"],
    ["Chinese notes and README", "PAPER_NOTES_ZH.md, README.md"],
    ["Pitch deck / overall deck", "slides/Pitch_SuWang_BT_GLS_wk15.pptx, slides/Overall_SuWang_BT_GLS_wk15.pptx"],
    ["Test (final statistic, bootstrap)", "code/bt15.py"],
    ["Simulations", "code/sim15.py (Su–Wang designs), code/swdgp.py (DGPs), code/sim_yield15.py (yield designs)"],
    ["Application", "code/empirical15.py, code/empirical_data.py"],
    ["Replication-level results", "results/*_rows.jsonl; summaries results/summary15_*.csv; results/empirical15.csv"],
  ];
  L.table(s, rows, { y: 1.85, colW: [3.3, 8.5], fs: 13.5, rowH: 0.5, left: [1] });
}

L.finish(deck, "Overall_SuWang_BT_GLS_wk15.pptx");
