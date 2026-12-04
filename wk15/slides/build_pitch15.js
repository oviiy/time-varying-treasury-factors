// wk15 PITCH deck for the mentor: the new econometrics paper (Su–Wang + Breitung–Tenhofen, serially correlated errors).
// Run: PPTX_SKILL=<pptx skill dir> NODE_PATH=/home/user/deckbuild/node_modules node build_pitch15.js
const L = require("./lib15.js");
const { K, D } = L;
const deck = L.newDeck("Su–Wang test with serially correlated errors — paper pitch (wk15)");
const SRC = "Paper: wk15/paper/main.pdf";

// 1 ------------------------------------------------------------------ title
{
  const s = L.titleSlide(deck, "Pitch", "PAPER PITCH · 3 DECEMBER 2026",
    "Testing for time-varying factor loadings when the idiosyncratic errors are serially correlated",
    "A GLS version of the Su–Wang (2017) test, built with Breitung–Tenhofen (2011) GLS, applied to the U.S. Treasury yield curve");
  const items = [
    ["Su–Wang's test breaks down when factors and errors are both persistent.", "In its own simulation designs with AR(0.6) errors it rejects a true null 100% of the time."],
    ["The GLS version keeps Su–Wang's theory: N(0,1), same local power rate, valid bootstrap.", "Size 2.4–7.4% (asymptotic) and 3–6.5% (bootstrap) in Su–Wang's designs with AR, GARCH and cross-correlated errors."],
    ["Treasury loadings change across monetary regimes, not robustly within 1990–2009.", "Su–Wang rejects in every sample (Ĵ = 13–166), but residual autocorrelation is 0.45–0.84."],
  ];
  items.forEach((it, k) => {
    const y = 3.85 + k * 0.98;
    L.numDot(s, 0.75, y + 0.03, k + 1, K.TEAL, 0.42);
    s.addText([{ text: it[0], options: { bold: true, fontSize: 17, color: K.WHITE, breakLine: true } }, { text: it[1], options: { fontSize: 14, color: K.SOFT } }],
      { isTextBox: true, x: 1.35, y: y - 0.02, w: 11.2, h: 0.9, valign: "top", margin: 0 });
  });
  s.addText("Full draft (30 pp.), code and every result: wk15/", { isTextBox: true, x: 0.75, y: 6.85, w: 11.8, h: 0.3, fontSize: 11, color: K.SOFT, margin: 0 });
  s.addNotes("One-sentence pitch: Su–Wang's L2 test for time-varying loadings assumes m.d.s. errors; we keep everything else, allow AR errors, rebuild the statistic with Breitung–Tenhofen GLS, prove the asymptotics, show it works in Su–Wang's own designs and in yield-calibrated designs, and apply it to Treasury yields.");
}

// 2 ------------------------------------------------------------------ the plan
L.section(deck, "Plan");
{
  const s = L.content(deck, "THE PROPOSAL", "The plan we agreed on, and where each part stands",
    "Four promised parts, all in the draft", SRC + " — Sections 2–5 and Appendix A");
  s.addShape("rect", { x: 0.75, y: 1.85, w: 11.8, h: 1.25, fill: { color: K.WHITE }, line: { color: K.LINE, width: 0.75 }, objectName: "quote box" });
  s.addShape("rect", { x: 0.75, y: 1.85, w: 0.07, h: 1.25, fill: { color: K.NAVY }, line: { color: K.NAVY }, objectName: "quote bar" });
  s.addText([
    { text: "“我们可以写一篇计量论文，把 SuWang 和 BT 结合起来，解决 SuWang 检验在残差有序列相关性时的 size 问题。基本保留 SuWang 的模型假设，只是把残差的假设改为具有序列相关性。在此基础上，重写理论证明，做 Monte Carlo 实验，最后用 Yield curve 数据做 empirical application。”", options: { fontSize: 14.5, color: K.INK, fontFace: "Microsoft YaHei", breakLine: true } },
    { text: "Proposal for the paper", options: { fontSize: 11.5, color: K.GRAY, italic: true } },
  ], { isTextBox: true, x: 1.05, y: 1.95, w: 11.3, h: 1.05, valign: "middle", margin: 0 });
  const steps = [
    ["1  Model", "Keep Su–Wang's model and null; the only change is the error assumption: AR(pᵢ) errors with m.d.s. innovations.", "Section 2"],
    ["2  Rewritten proofs", "Why Su–Wang fails (Prop. 1); new test: N(0,1) under H₀, local power, consistency, bootstrap (Thms 1–4).", "Section 3 · App. A"],
    ["3  Monte Carlo", "Su–Wang's own designs with 9 error processes and 4 sample sizes, yield-calibrated designs, bootstraps: about 43,000 replications.", "Section 4"],
    ["4  Yield-curve application", "15 Treasury samples from 4 data sets (JKV, H.15 CMT, Treasury par, GSW), 3 and 4 factors, B = 999.", "Section 5"],
  ];
  steps.forEach((st, k) => {
    const x = 0.75 + k * 2.99, y = 3.35;
    L.card(s, x, y, 2.82, 2.6, st[0], st[1], { bs: 13.5, hs: 16.5 });
    L.chip(s, x + 0.18, y + 2.15, "DONE", K.TEAL, 0.8);
    s.addText(st[2], { isTextBox: true, x: x + 1.05, y: y + 2.15, w: 1.65, h: 0.28, fontSize: 11, color: K.GRAY, valign: "middle", margin: 0 });
  });
  L.takeaway(s, "All four parts are drafted. Three proof steps still cite Su–Wang's supplement instead of being re-derived (slide 8).");
}

// 3 ------------------------------------------------------------------ the problem
L.section(deck, "Problem");
{
  const s = L.content(deck, "THE PROBLEM", "Su–Wang's test rejects a true null when the errors are persistent",
    "Su and Wang (2017, JoE) assume martingale-difference errors (their A.7(i)); yield residuals are far from that",
    "Su–Wang share: paper Table 1 (Su–Wang DGPs 1–3, AR(1) errors, 500 replications). Autocorrelation and Ĵ: paper Table 6 (15 Treasury samples, R = 3).");
  L.stat(s, 0.75, 1.85, 3.7, "100%", "of samples in which Su–Wang's test rejects a TRUE null in its own designs once errors are AR(0.6) (5% level)");
  L.stat(s, 4.85, 1.85, 3.7, "0.45–0.84", "first-order autocorrelation of the residuals of a three-factor model in our Treasury samples", K.NAVY);
  L.stat(s, 8.95, 1.85, 3.6, "13–166", "Su–Wang Ĵ on the Treasury samples; the 5% critical value is 1.64");
  s.addShape("line", { x: 0.75, y: 3.95, w: 11.8, h: 0, line: { color: K.LINE, width: 0.75 } });
  L.txt(s, [
    { text: "Why it happens (our Proposition 1). ", options: { bold: true } },
    { text: "Su–Wang's bias correction uses only the variance of eᵢₜ. With autocorrelated errors the local kernel fit picks up the long-run variance instead; weighted by the autocorrelation of the factors this adds a mean shift that grows with N and T, so Ĵ → ∞ under H₀.", options: { breakLine: true } },
    { text: "Su and Wang saw it coming: ", options: { bold: true } },
    { text: "serial dependence “will substantially complicate the asymptotic analysis”, and they are “not sure how to estimate the asymptotic variance”.", options: { italic: true } },
  ], { x: 0.75, y: 4.15, w: 11.8, h: 1.8, fontSize: 15.5, paraSpaceAfter: 8 });
  L.takeaway(s, "On yields, a Su–Wang rejection says nothing about the loadings: we need a version that allows serially correlated errors.");
}

// 3b ----------------------------------------------------------------- related work (new)
L.section(deck, "Literature");
L.relatedWork(deck, "RELATED WORK");
L.positioning(deck, "OUR CONTRIBUTION RELATIVE TO THE LITERATURE");

// 4 ------------------------------------------------------------------ model
L.section(deck, "Model");
{
  const s = L.content(deck, "PART 1 · MODEL", "Keep Su–Wang's model; change only the error assumption",
    "Same factor model, same null hypothesis, same kernel comparison; one assumption replaced", SRC + " — Section 2.2, Assumptions A–C");
  L.eq(s, "model", 6.65, 1.85, 1.0, { center: true });
  L.card(s, 0.75, 2.55, 5.7, 3.45, "Kept from Su–Wang (2017)", [
    "Factor model with R factors and loadings λᵢ(t/T); H₀: constant loadings",
    "Local (kernel) vs global estimates of the common component, bandwidth h",
    "Their moment, mixing and rate conditions on factors and loadings",
    "Errors may be heteroskedastic and cross-sectionally dependent",
  ], { bs: 14 });
  L.card(s, 6.85, 2.55, 5.7, 3.45, "Changed: the error assumption", "", { bs: 14, rule: K.RED });
  L.txt(s, "Su–Wang:", { x: 7.03, y: 3.05, w: 1.6, h: 0.3, fontSize: 13, color: K.GRAY, bold: true });
  L.eq(s, "sw_ass", 7.03, 3.35, 0.82);
  L.txt(s, "This paper:", { x: 7.03, y: 3.85, w: 1.6, h: 0.3, fontSize: 13, color: K.TEAL, bold: true });
  L.eq(s, "ar", 7.03, 4.15, 0.82);
  L.txt(s, "Heterogeneous AR(pᵢ); innovations m.d.s., may be GARCH-type and cross-sectionally dependent.", { x: 7.03, y: 4.95, w: 5.35, h: 0.9, fontSize: 13.5 });
  L.takeaway(s, "With ρᵢ = 0 the model is exactly Su–Wang's, so the new test nests theirs.");
}

// 5 ------------------------------------------------------------------ test
{
  const s = L.content(deck, "PART 1 · THE TEST", "Whiten as Breitung–Tenhofen, compare as Su–Wang, then centre",
    "Three steps; every step is repeated inside the bootstrap", SRC + " — Sections 2.3–2.5; code wk15/code/bt15.py");
  const cols = [
    ["1  Whiten (Breitung–Tenhofen)", "AR(pᵢ) fitted per series (pooled AIC); quasi-differencing removes the persistence; factors from weighted cross-section regressions (weights 1/ω̂ᵢ²)."],
    ["2  Compare (Su–Wang)", "Local kernel loadings vs global loadings on the whitened data; the distance is an exact quadratic form in the residuals."],
    ["3  Centre and scale", "Diagonal part removed with a leverage correction (new); variance from the off-diagonal part, robust to cross-correlation."],
  ];
  const eqs = [["qd"], ["M"], ["J", "B"]];
  cols.forEach((c, k) => {
    const x = 0.75 + k * 3.99;
    L.card(s, x, 1.85, 3.82, 4.15, c[0], c[1], { bs: 13.5 });
  });
  L.eq(s, "qd", 0.75 + 1.91, 4.0, 1.0, { center: true });
  L.eq(s, "M", 4.74 + 1.91, 3.95, 0.72, { center: true });
  L.eq(s, "J", 8.73 + 1.91, 3.55, 1.0, { center: true });
  L.eq(s, "B", 8.73 + 1.91, 4.6, 0.8, { center: true });
  L.takeaway(s, "New this round: the leverage term 1/(1 − πₛ) removes a bias of order (N/(T²h))^½ that made the earlier version over-reject (7–17%).");
}

// 6 ------------------------------------------------------------------ theory
L.section(deck, "Theory");
{
  const s = L.content(deck, "PART 2 · REWRITTEN PROOFS", "Five results: why Su–Wang fails, and why the GLS test works",
    "Under Su–Wang's assumptions with AR errors (Assumptions A–C)", SRC + " — Section 3; proofs in Appendix A (Lemmas A.1–A.6)");
  // left: Prop 1
  L.card(s, 0.75, 1.85, 5.0, 3.75, "Proposition 1 · Su–Wang fails", "", { rule: K.RED });
  L.eq(s, "prop1", 0.95, 2.35, 0.8);
  L.eq(s, "theta", 0.95, 3.0, 0.8);
  L.txt(s, "ϑ ≠ 0 needs autocorrelated factors and autocorrelated errors. Then Ĵ_SW diverges under H₀, and its variance estimator is inflated only by N/(Th).", { x: 0.95, y: 3.95, w: 4.6, h: 1.6, fontSize: 13.5 });
  // right: Theorems
  const th = [
    ["Thm 1 · Null", "thm1", "Leading term is a martingale-difference quadratic form in the innovations"],
    ["Thm 2 · Local power", "thm2", "Su–Wang's rate; GLS gains when errors are more persistent than factors"],
    ["Thm 3 · Consistency", "thm3", "Diverges at rate T N^½ h^½ under fixed alternatives"],
    ["Thm 4 · Bootstrap", "thm4", "Wild sieve bootstrap with a common Rademacher weight"],
  ];
  th.forEach((t, k) => {
    const y = 1.85 + k * 0.95;
    s.addShape("rect", { x: 6.0, y, w: 6.55, h: 0.86, fill: { color: K.WHITE }, line: { color: K.LINE, width: 0.75 }, objectName: "thm " + k });
    L.txt(s, t[0], { x: 6.15, y: y + 0.08, w: 2.0, h: 0.3, fontSize: 13.5, bold: true, color: K.TEAL });
    L.eq(s, t[1], 8.25, y + 0.07, 0.72);
    L.txt(s, t[2], { x: 6.15, y: y + 0.48, w: 6.3, h: 0.32, fontSize: 12.5, color: K.GRAY });
  });
  s.addShape("rect", { x: 0.75, y: 5.72, w: 11.8, h: 0.36, fill: { color: K.LIGHT }, line: { color: K.LIGHT }, objectName: "status strip" });
  L.txt(s, [{ text: "Proof status: ", options: { bold: true, color: K.NAVY } },
    { text: "all proofs written; three steps cite Su–Wang's supplement / BT's rates instead of re-deriving them: (1) CLT conditional variance and decoupling, (2) uniform BT factor error in kernel sums, (3) the remainder in Prop. 1." }],
    { x: 0.9, y: 5.74, w: 11.6, h: 0.32, fontSize: 12, valign: "middle" });
  L.takeaway(s, "With AR errors the GLS test keeps every property Su–Wang prove, at their rate.", 6.25);
}

// 7 ------------------------------------------------------------------ MC size
L.section(deck, "Monte Carlo");
{
  const s = L.content(deck, "PART 3 · MONTE CARLO · SIZE", "Su–Wang's own designs: Su–Wang up to 100%, the GLS test near 5%",
    "Rejections of a TRUE null at the 5% level (%), N = T = 200, 500 replications, N(0,1) critical values",
    "Paper Table 1. Su–Wang DGPs 1–3 (R = 2, AR factors) with the i.i.d. errors replaced; results/summary15_size.csv.");
  const g = L.ERR.map((e) => L.size(200, 200, e));
  s.addChart("bar", [
    { name: "Su–Wang Ĵ", labels: L.ERR.map((e) => L.ERRS[e]), values: g.map((r) => r.SW) },
    { name: "GLS Ĵ (this paper)", labels: L.ERR.map((e) => L.ERRS[e]), values: g.map((r) => r.Jc) },
  ], Object.assign({}, L.AX, { x: 0.75, y: 1.8, w: 7.6, h: 4.25, barDir: "col", barGrouping: "clustered", chartColors: [K.RED, K.TEAL],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0", dataLabelColor: K.INK, valAxisMaxVal: 110, valAxisMinVal: 0, valAxisMajorUnit: 20,
    showLegend: true, legendPos: "t", catAxisLabelFontSize: 10.5, barGapWidthPct: 60 }));
  L.card(s, 8.6, 1.85, 3.95, 4.15, "Across all four sample sizes", [
    "GLS Ĵ: 2.4–7.4% in 7 of 9 error designs",
    "Conservative for AR(0.9) and ARMA (0.4–2%); the bootstrap fixes this (next slide)",
    "Su–Wang: 99.8–100% whenever errors are autocorrelated; already 12–35% with i.i.d. errors",
    "GARCH and cross-correlated innovations need no special treatment",
  ], { bs: 13.5 });
  L.takeaway(s, "The size problem the paper set out to solve is solved in Su–Wang's own simulation designs.");
}

// 8 ------------------------------------------------------------------ bootstrap
{
  const s = L.content(deck, "PART 3 · MONTE CARLO · BOOTSTRAP", "Su–Wang's own bootstrap cannot fix it; the wild sieve bootstrap can",
    "Rejections of a TRUE null at the 5% level (%), N = T = 100; bootstrap B = 199",
    "Paper Tables 1 and 3. Su–Wang bootstrap: 100 replications (i.i.d.), 50 (AR cells). GLS: 500 (asymptotic) and 200 (bootstrap) replications. – = not run.");
  const rows = [["Errors", "Su–Wang, N(0,1)", "Su–Wang, own bootstrap", "GLS Ĵ, N(0,1)", "GLS Ĵ, wild sieve bootstrap"]];
  L.ERR.forEach((e) => {
    const a = L.size(100, 100, e), b = L.boot(e);
    rows.push([L.ERRL[e], L.sizeCell(a.SW), L.sizeCell(b.n_sw > 0 ? b.SW_boot_100 : -1), L.sizeCell(a.Jc), L.sizeCell(b.Jc_boot_100)]);
  });
  L.table(s, rows, { y: 1.85, colW: [4.0, 1.85, 2.2, 1.75, 2.0], hl: [4], fs: 13.5, rowH: 0.34 });
  L.txt(s, "Teal: 2–8.5%. Amber: slightly outside. Red: above 10% or below 1%.  At N = T = 200 (100 replications) the bootstrap gives 9.0 / 2.0 / 6.0% for i.i.d. / AR(0.6) / heterogeneous AR.",
    { x: 0.75, y: 5.62, w: 11.8, h: 0.5, fontSize: 12.5, color: K.GRAY });
  L.takeaway(s, "Resampling errors independently over time cannot mimic serial correlation; the sieve bootstrap keeps size 3–6.5% in all nine designs.");
}

// 9 ------------------------------------------------------------------ power
{
  const s = L.content(deck, "PART 3 · MONTE CARLO · POWER", "Power: with AR errors, the GLS test sees breaks Su–Wang misses",
    "Rejections (%) at the 5% level, N = T = 100 and 200, 300 replications; size-adjusted = 95% null quantile of the same statistic",
    "Paper Table 4. Su–Wang DGPs 4 (single break), 5 (multiple breaks), 6 (smooth change); b = size of the change. Su–Wang's size adjustment is infeasible under AR errors.");
  const rows = [["Alternative", "Errors", "N = T", "Su–Wang raw", "Su–Wang size-adj.", "GLS raw", "GLS size-adj."]];
  const add = (alt, lab, e, b, N) => {
    const r = L.pow(alt, e, b, N);
    rows.push([lab, e === "iid" ? "i.i.d." : "AR(0.6)", String(N), L.f1(r.SW_raw), { t: L.f1(r.SW_sa), o: { bold: true } }, L.f1(r.Jc_raw), { t: L.f1(r.Jc_sa), o: { bold: true } }]);
  };
  add("break", "Single break, b = 0.1", "iid", 0.1, 100); add("break", "Single break, b = 0.1", "ar06", 0.1, 100);
  add("break", "Single break, b = 0.2", "iid", 0.2, 200); add("break", "Single break, b = 0.2", "ar06", 0.2, 200);
  add("multi", "Multiple breaks, b = 0.4", "iid", 0.4, 200); add("multi", "Multiple breaks, b = 0.4", "ar06", 0.4, 200);
  add("smooth", "Smooth change, b = 0.5", "iid", 0.5, 100); add("smooth", "Smooth change, b = 0.5", "ar06", 0.5, 100);
  L.table(s, rows, { y: 1.85, colW: [3.3, 1.2, 0.9, 1.55, 1.85, 1.3, 1.7], hl: [5, 6], fs: 13.5, rowH: 0.34 });
  L.txt(s, "With AR errors Su–Wang rejects in every sample, but after size adjustment it has little power against breaks: its serial-correlation bias swamps the signal. GLS power is often higher with AR(0.6) errors than with i.i.d. errors (Theorem 2). Under i.i.d. errors, Su–Wang's local PCA is better against smooth changes.",
    { x: 0.75, y: 5.3, w: 11.8, h: 0.85, fontSize: 13.5 });
  L.takeaway(s, "Robustness costs some power against smooth changes when errors are i.i.d.; with persistent errors the GLS test wins.");
}

// 10 ----------------------------------------------------------------- yield designs
{
  const s = L.content(deck, "PART 3 · MONTE CARLO · YIELD-CURVE DESIGNS", "Yield-calibrated designs: bootstrap + BT factors keep size ≈ 5%",
    "Three persistent Nelson–Siegel factors, T = 240; % rejections at 5%; 200 replications, B = 199",
    "Paper Table 5. PC factors = same test with principal-component factors instead of BT's weighted step (wk14, 100 replications). Seeds identical to wk14; the earlier statistic is reproduced replication by replication.");
  const sc = [["null_ar06", "Size · AR(0.6) errors"], ["null_ar09", "Size · AR(0.9) errors"], ["null_hetero", "Size · heterogeneous AR"],
    ["null_volslope_ar06", "Size · volatility change by maturity"], ["null_arma11", "Size · ARMA(1,1) errors"], ["null_meas", "Size · persistent + measurement error"],
    ["alt_load_ar06", "Power · loading shift, 0.5 × calibrated"], ["alt_load_ar06_s075", "Power · loading shift, 0.75 × calibrated"]];
  const rows = [["Design", "JKV17: PC factors", "JKV17: GLS Ĵ, bootstrap", "Treasury8: PC factors", "Treasury8: GLS Ĵ, bootstrap"]];
  sc.forEach(([k, lab]) => {
    const a = L.yld(k, "JKV17"), b = L.yld(k, "Treasury8"); const isP = k.startsWith("alt");
    const c = (x) => (isP ? { t: L.f1(x), o: { bold: true } } : L.sizeCell(x, 1.5, 8.5));
    rows.push([lab, c(a.pca_wk14 ?? -1), c(a.Jc_boot), c(b.pca_wk14 ?? -1), c(b.Jc_boot)]);
  });
  L.table(s, rows, { y: 1.85, colW: [4.3, 1.75, 2.05, 1.75, 1.95], hl: [2, 4], fs: 13.5, rowH: 0.34 });
  L.txt(s, "N = 17 or 8 and Nh ≈ 3–6, so the N(0,1) approximation is rough: use the bootstrap. Remaining over-rejection comes from non-AR error dynamics (ARMA, measurement error) and, for N = 8, maturity-specific volatility changes.",
    { x: 0.75, y: 5.4, w: 11.8, h: 0.75, fontSize: 13.5 });
  L.takeaway(s, "Hence the empirical rule: count p < 0.01 as robust evidence, and report R = 3 and R = 4.");
}

// 11 ----------------------------------------------------------------- application
L.section(deck, "Application");
{
  const s = L.content(deck, "PART 4 · YIELD-CURVE APPLICATION", "Treasury loadings shift across regimes, not robustly within 1990–2009",
    "Bootstrap p-values of the GLS test (B = 999, standardised yields, pooled AIC lags); Su–Wang Ĵ for comparison",
    "Paper Tables 6–7; results/empirical15.csv. Teal: p < 0.01 (robust); amber: 0.01–0.05; grey: ≥ 0.05. Tsy8 and CMT8 coincide for 1990–2009.");
  const smp = [["JKV17 1970-2009", "JKV17 1970–2009 (spans Volcker)"], ["CMT8 1982-2007", "CMT8 1982–2007"], ["GSW17 1982-2007", "GSW17 1982–2007"],
    ["JKV17 1970-1989", "JKV17 1970–1989"], ["JKV17 1990-2009", "JKV17 1990–2009"], ["CMT8 1990-2009", "CMT8 / Tsy8 1990–2009"], ["GSW17 1990-2009", "GSW17 1990–2009"],
    ["Tsy8 2010-2026", "Tsy8 2010–2026 (zero lower bound)"], ["GSW17 2010-2026", "GSW17 2010–2026"]];
  const rows = [["Sample", "Residual autocorr. (R = 3)", "Su–Wang Ĵ (R = 3)", "GLS p-value, R = 3", "GLS p-value, R = 4"]];
  smp.forEach(([k, lab]) => {
    const a = L.emp(k, 3), b = L.emp(k, 4);
    rows.push([lab, a.rho1_med.toFixed(2), { t: a.SW_J.toFixed(0), o: { color: K.RED } }, L.pCell(a.pboot_Jc), L.pCell(b.pboot_Jc)]);
  });
  L.table(s, rows, { y: 1.85, colW: [4.0, 2.2, 1.9, 1.85, 1.85], hl: [3, 4], fs: 13.5, rowH: 0.33 });
  L.txt(s, "Robust rejections (p ≤ 0.01) for the long samples 1970–2009 and 1982–2007, at R = 3 and 4 and under every lag rule and bandwidth. Within 1990–2009 the evidence depends on the data set and R; after 2010 R = 3 is rejected, R = 4 is mixed.",
    { x: 0.75, y: 5.5, w: 11.8, h: 0.7, fontSize: 13.5 });
  L.takeaway(s, "Most of the instability Su–Wang's test reports inside the Great Moderation comes from serial correlation, not from the loadings.", 6.3);
}

// 12 ----------------------------------------------------------------- conclusion (flow)
L.section(deck, "Conclusion");
{
  const s = L.content(deck, "CONCLUSION", "From a broken test to a robust one, and what it says about yields",
    "The argument of the paper in four steps", SRC + " — Sections 1 and 6");
  const steps = [
    ["Problem", "Su–Wang's test assumes martingale-difference errors. With persistent factors and errors its statistic diverges under H₀ (Prop. 1).", K.RED],
    ["Fix", "Keep Su–Wang's model; whiten each series with Breitung–Tenhofen GLS; centre with a leverage correction; calibrate by N(0,1) or a wild sieve bootstrap (Thms 1–4).", K.NAVY],
    ["Evidence", "Size 2.4–7.4% (asymptotic) and 3–6.5% (bootstrap) where Su–Wang rejects 100%; more power against breaks under AR errors.", K.TEAL],
    ["Application", "Treasury loadings shift across monetary regimes (1970–2009, 1982–2007); within 1990–2009 the evidence is not robust.", K.TEAL],
  ];
  steps.forEach((st, k) => {
    const x = 0.75 + k * 3.0;
    s.addShape("rect", { x, y: 1.85, w: 2.75, h: 0.5, fill: { color: st[2] }, line: { color: st[2] }, objectName: "step " + st[0] });
    L.txt(s, (k + 1) + "  " + st[0], { x: x + 0.15, y: 1.85, w: 2.5, h: 0.5, fontSize: 16, bold: true, color: K.WHITE, valign: "middle" });
    s.addShape("rect", { x, y: 2.35, w: 2.75, h: 2.55, fill: { color: K.WHITE }, line: { color: K.LINE, width: 0.75 }, objectName: "step body " + k });
    L.txt(s, st[1], { x: x + 0.15, y: 2.5, w: 2.45, h: 2.3, fontSize: 14 });
    if (k < 3) s.addShape("rightArrow", { x: x + 2.77, y: 3.4, w: 0.21, h: 0.35, fill: { color: K.GRAY }, line: { color: K.GRAY }, objectName: "arrow " + k });
  });
  s.addShape("rect", { x: 0.75, y: 5.1, w: 11.8, h: 0.95, fill: { color: K.LIGHT }, line: { color: K.LIGHT }, objectName: "positioning strip" });
  L.txt(s, [{ text: "Relative to the literature: ", options: { bold: true, color: K.NAVY } },
    { text: "Peng–Su–Yan (2025) and Fu–Hong–Wang (2023) are the closest tests. We differ by extending Su–Wang directly, by modelling the persistence (a GLS power gain instead of HAC robustness), by small-N bootstrap inference, and by the yield-curve application." }],
    { x: 0.9, y: 5.15, w: 11.55, h: 0.85, fontSize: 13.5, valign: "middle" });
  L.takeaway(s, "One sentence: a Su–Wang test that stays valid, and gains power, when yield errors are persistent.", 6.25);
}
// 13 ----------------------------------------------------------------- next steps + feedback
{
  const s = L.content(deck, "NEXT STEPS AND QUESTIONS", "What we are doing next, and where your feedback would help most", "", SRC + " — open items in Appendix A and wk15/PAPER_NOTES_ZH.md");
  L.card(s, 0.75, 1.55, 5.7, 4.45, "Next steps (under way)", [
    "Add Peng–Su–Yan, a Breitung–Eickmeier-type test and prewhitened Su–Wang to the Monte Carlo",
    "1,000+ replications in every bootstrap cell; size at the 1% level",
    "Same bandwidth for Su–Wang and the GLS test in the power comparison",
    "Close the two remaining proof steps; a section on small-N panels",
    "Sieve or bias-corrected AR filter for ARMA and near-unit-root errors",
  ], { bs: 14 });
  L.card(s, 6.85, 1.55, 5.7, 4.45, "Questions for you", "", { rule: K.NAVY });
  const qs = [
    "Positioning: is \"modelling vs robustifying\" (vs Peng–Su–Yan) the right way to sell it?",
    "Framing: an econometrics paper (JoE / JBES / ET) with yields as the application?",
    "Proofs: is citing Su–Wang's supplement for the CLT steps acceptable in a first draft?",
    "Errors: keep finite AR(p), or a sieve (p → ∞) to cover ARMA and measurement error?",
    "Application: R = 3 vs 4 changes the post-1990 verdict. How to present it?",
  ];
  qs.forEach((q, k) => {
    L.numDot(s, 7.05, 2.07 + k * 0.76, k + 1, K.NAVY, 0.36);
    L.txt(s, q, { x: 7.55, y: 2.03 + k * 0.76, w: 4.85, h: 0.7, fontSize: 13.5 });
  });
  L.takeaway(s, "Draft, code and all results are in wk15/.", 6.2);
}

L.finish(deck, "Pitch_SuWang_BT_GLS_wk15.pptx");
