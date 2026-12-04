// wk15 consolidated 6-slide mentor pitch: problem -> fix -> evidence -> application (+ literature).
const L = require("./lib15.js");
const { K } = L;
const deck = L.newDeck("Su–Wang test with serially correlated errors — 6-slide pitch (wk15)");
const SRC = "Paper: wk15/paper/main.pdf";

// 1 ---------------------------------------------------------------- idea + four parts done
L.section(deck, "Plan");
{
  const s = L.titleSlide(deck, "Pitch", "MENTOR PITCH · DECEMBER 2026",
    "A GLS version of the Su–Wang test for time-varying loadings, valid when errors are serially correlated",
    "Su–Wang (2017) + Breitung–Tenhofen (2011): keep Su–Wang's model, let the errors be serially correlated, fix the size problem with GLS");
  const items = [
    ["1  Model", "Su–Wang's model and null; errors become heterogeneous AR(pᵢ)  (Section 2)"],
    ["2  Rewritten proofs", "Prop. 1 (why Su–Wang fails) + Theorems 1–4  (Section 3, App. A)"],
    ["3  Monte Carlo", "Su–Wang's own designs, 9 error types, yield-calibrated designs  (Section 4)"],
    ["4  Yield-curve application", "15 Treasury samples, 4 data sets, bootstrap B = 999  (Section 5)"],
  ];
  items.forEach((it, k) => {
    const y = 3.85 + k * 0.72;
    L.chip(s, 0.75, y + 0.06, "DONE", K.TEAL, 0.8);
    s.addText([{ text: it[0] + "   ", options: { bold: true, fontSize: 17, color: K.WHITE } }, { text: it[1], options: { fontSize: 14, color: K.SOFT } }],
      { isTextBox: true, x: 1.75, y, w: 10.8, h: 0.4, valign: "middle", margin: 0 });
  });
  s.addText("All four promised parts are in a 29-page draft. Code and every result: wk15/", { isTextBox: true, x: 0.75, y: 6.85, w: 11.8, h: 0.3, fontSize: 11, color: K.SOFT, margin: 0 });
}

// 2 ---------------------------------------------------------------- problem
L.section(deck, "Problem");
{
  const s = L.content(deck, "1 · THE PROBLEM", "Su–Wang's test rejects a true null 100% of the time under AR(0.6) errors",
    "Su and Wang (2017, JoE) assume martingale-difference errors; yield residuals are far from that",
    "Paper Table 1 (Su–Wang DGPs 1–3, N = T = 200, 500 reps); Table 6 (15 Treasury samples, R = 3); Proposition 1, proof in App. A.");
  L.stat(s, 0.75, 1.8, 3.7, "100%", "Su–Wang rejection rate of a TRUE null in its own designs with AR(0.6) errors (5% level)");
  L.stat(s, 4.85, 1.8, 3.7, "0.45–0.84", "first-order autocorrelation of three-factor residuals in our Treasury samples", K.NAVY);
  L.stat(s, 8.95, 1.8, 3.6, "13–166", "Su–Wang Ĵ on Treasury samples; 5% critical value is 1.64");
  L.card(s, 0.75, 3.85, 11.8, 2.2, "Proposition 1 · why it fails", "", { rule: K.RED });
  L.eq(s, "prop1", 0.95, 4.3, 0.95);
  L.eq(s, "theta", 0.95, 5.05, 0.95);
  L.txt(s, "Su–Wang's bias correction uses only Var(eᵢₜ). With autocorrelated errors AND autocorrelated factors, the kernel fit picks up an extra term ϑ ≠ 0 that grows with N and T, so Ĵ_SW → ∞ under H₀.",
    { x: 6.6, y: 4.35, w: 5.8, h: 1.6, fontSize: 14 });
  L.takeaway(s, "On yields, a Su–Wang rejection says nothing about the loadings.");
}

// 3 ---------------------------------------------------------------- why GLS fixes it
L.section(deck, "Method");
{
  const s = L.content(deck, "2 · THE FIX", "The fix: GLS-whiten first, then Su–Wang's comparison",
    "GLS removes the persistence that breaks Su–Wang, and the same step raises power",
    SRC + " — Sections 2–3 (Prop. 1, Theorems 1–4), Appendix A; code wk15/code/bt15.py");
  const steps = [
    ["1  Whiten (BT GLS)", "Fit AR(pᵢ) per series, quasi-difference, GLS factors"],
    ["2  Compare (Su–Wang)", "Local kernel vs global loadings on whitened data"],
    ["3  Centre & scale", "Leverage-corrected bias, robust variance → N(0,1)"],
  ];
  steps.forEach((st, k) => {
    const x = 0.75 + k * 4.0;
    s.addShape("rect", { x, y: 1.8, w: 3.8, h: 0.42, fill: { color: K.NAVY }, line: { color: K.NAVY }, objectName: "step " + k });
    L.txt(s, st[0], { x: x + 0.12, y: 1.8, w: 3.6, h: 0.42, fontSize: 14.5, bold: true, color: K.WHITE, valign: "middle" });
    s.addShape("rect", { x, y: 2.22, w: 3.8, h: 0.5, fill: { color: K.WHITE }, line: { color: K.LINE, width: 0.75 }, objectName: "stepb " + k });
    L.txt(s, st[1], { x: x + 0.12, y: 2.27, w: 3.6, h: 0.42, fontSize: 12.5, valign: "middle" });
    if (k < 2) s.addShape("rightArrow", { x: x + 3.81, y: 2.0, w: 0.18, h: 0.3, fill: { color: K.GRAY }, line: { color: K.GRAY }, objectName: "arr " + k });
  });
  L.card(s, 0.75, 2.95, 5.8, 2.15, "Why it fixes size", [
    "Su–Wang's bias term ϑ (Prop. 1) exists only because errors AND factors are autocorrelated",
    "After quasi-differencing, errors are ≈ m.d.s.: ϑ = 0, Su–Wang's own centring is valid again",
    "Thm 1: Ĵ → N(0,1) under H₀;  Thm 4: wild sieve bootstrap is valid",
  ], { bs: 13 });
  L.card(s, 6.75, 2.95, 5.8, 2.15, "Why it gains power", [
    "Whitening strips predictable noise, so a loading change stands out more",
    "Thm 2: same local rate as Su–Wang, noncentrality × (1+ρ²−2ρφ)/(1−ρ²)",
    "≈ ×2.1 for AR(0.6) errors, serially uncorrelated factors;  Thm 3: consistent",
  ], { bs: 13 });
  s.addShape("rect", { x: 0.75, y: 5.25, w: 11.8, h: 0.8, fill: { color: K.LIGHT }, line: { color: K.LIGHT }, objectName: "gain eq" });
  L.eq(s, "ratio", 3.4, 5.3, 0.95, { center: true });
  L.txt(s, [{ text: "Nests Su–Wang: ", options: { bold: true, color: K.NAVY } }, { text: "with ρᵢ = 0 the GLS step does nothing and the test is exactly Su–Wang's." }],
    { x: 6.4, y: 5.3, w: 6.0, h: 0.7, fontSize: 13, valign: "middle" });
  L.takeaway(s, "One step, two gains: the bias that breaks Su–Wang disappears, and power goes up.", 6.2);
}

// 4 ---------------------------------------------------------------- experiments we ran
L.section(deck, "Experiments");
{
  const s = L.content(deck, "3 · WHAT WE RAN", "Four Monte Carlo experiments, ~43,000 replications",
    "All start from Su–Wang's own DGPs (or yield-calibrated ones) and change only the errors",
    "Paper Section 4, Tables 1–5; results/summary15_*.csv; code wk15/code/sim15.py, sim_yield15.py.");
  const B = (t) => ({ t, o: { bold: true, color: K.TEAL } }), Rr = (t) => ({ t, o: { bold: true, color: K.RED } });
  L.table(s, [["Experiment", "Design", "Question", "Headline result"],
    ["A  Size, asymptotic", "Su–Wang DGPs 1–3; 9 error types (i.i.d., AR .3/.6/.9, het. AR, cross-corr., AR(2), GARCH, ARMA); N, T ∈ {100, 200}; 500 reps", "Does Ĵ hold 5% under H₀?", B("GLS 2.4–7.4%; Su–Wang 99.8–100%")],
    ["B  Size, bootstrap", "Same designs, N = T = 100, B = 199, 200 reps; Su–Wang's own bootstrap for comparison", "Can resampling rescue Su–Wang?", B("GLS boot 3–6.5%; Su–Wang boot 88–100%")],
    ["C  Power", "Su–Wang DGPs 4–6: single break, multiple breaks, smooth change; i.i.d. vs AR(0.6); size-adjusted; 300 reps", "Does GLS gain power?", B("AR(0.6), break b = 0.2: GLS 90% vs SW 9%")],
    ["D  Yield-calibrated", "3 Nelson–Siegel factors, N = 17 / 8, T = 240; AR, ARMA, measurement error, vol. shifts; 200 reps", "Does it work on yield-like panels?", B("Bootstrap size 1.5–6.5% for AR errors")]],
    { y: 1.8, colW: [2.2, 5.0, 2.1, 2.5], fs: 11.5, rowH: 0.66, left: [1, 2, 3], hl: [3] });
  L.txt(s, [{ text: "Limits: ", options: { bold: true, color: K.RED } }, { text: "ARMA and measurement-error designs over-reject (8.5–17%), since we model finite AR. Under i.i.d. errors Su–Wang is stronger against smooth change." }],
    { x: 0.75, y: 5.72, w: 11.8, h: 0.4, fontSize: 12 });
  L.takeaway(s, "Every experiment asks one question: does GLS keep size and gain power when errors are persistent?", 6.2);
}

// 5 ---------------------------------------------------------------- evidence
L.section(deck, "Evidence");
{
  const s = L.content(deck, "4 · EVIDENCE", "GLS solves the size problem: ≈ 5% where Su–Wang rejects up to 100%",
    "% rejections of a TRUE null at 5%, Su–Wang's own DGPs 1–3 with the i.i.d. errors replaced",
    "Paper Tables 1 and 3; results/summary15_size.csv, summary15_boot.csv. Chart: N = T = 200, 500 reps. Bootstrap: N = T = 100, B = 199, 200 reps (Su–Wang boot: 50 reps).");
  const g = L.ERR.map((e) => L.size(200, 200, e));
  s.addChart("bar", [
    { name: "Su–Wang Ĵ", labels: L.ERR.map((e) => L.ERRS[e]), values: g.map((r) => r.SW) },
    { name: "GLS Ĵ (ours)", labels: L.ERR.map((e) => L.ERRS[e]), values: g.map((r) => r.Jc) },
  ], Object.assign({}, L.AX, { x: 0.75, y: 1.75, w: 7.4, h: 4.35, barDir: "col", barGrouping: "clustered", chartColors: [K.RED, K.TEAL],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0", dataLabelColor: K.INK, valAxisMaxVal: 115, valAxisMinVal: 0, valAxisMajorUnit: 20,
    showLegend: true, legendPos: "t", catAxisLabelFontSize: 10, barGapWidthPct: 60 }));
  const box = (y, big, lab, col) => {
    s.addShape("rect", { x: 8.45, y, w: 4.1, h: 1.38, fill: { color: K.WHITE }, line: { color: K.LINE, width: 0.75 }, objectName: "box " + big });
    s.addShape("rect", { x: 8.45, y, w: 0.06, h: 1.38, fill: { color: col }, line: { color: col }, objectName: "boxbar" });
    L.txt(s, big, { x: 8.65, y: y + 0.08, w: 3.8, h: 0.6, fontSize: 30, bold: true, color: col });
    L.txt(s, lab, { x: 8.65, y: y + 0.7, w: 3.8, h: 0.65, fontSize: 12.5 });
  };
  box(1.8, "2.4–7.4%", "GLS Ĵ, asymptotic N(0,1): size in 7 of 9 error designs, all 4 sample sizes", K.TEAL);
  box(3.28, "3–6.5%", "GLS Ĵ, wild sieve bootstrap, all 9 designs; Su–Wang's own bootstrap: 88–100%", K.TEAL);
  box(4.76, "90% vs 9%", "Power, AR(0.6) errors, break b = 0.2, N = T = 100, size-adjusted: GLS vs Su–Wang", K.NAVY);
  L.takeaway(s, "The size problem is solved in Su–Wang's own designs; with AR errors GLS also has more power against breaks.", 6.2);
}

// 6 ---------------------------------------------------------------- application + next + questions
L.section(deck, "Application");
{
  const s = L.content(deck, "5 · APPLICATION, NEXT STEPS, QUESTIONS", "Treasury loadings shift across regimes, not robustly within 1990–2009",
    "GLS test, bootstrap p-values (B = 999); Su–Wang Ĵ rejects in every sample",
    "Paper Tables 6–7; results/empirical15.csv. Teal p < 0.01 (robust); amber 0.01–0.05; grey ≥ 0.05.");
  const smp = [["JKV17 1970-2009", "JKV17 1970–2009"], ["CMT8 1982-2007", "CMT8 1982–2007"], ["GSW17 1982-2007", "GSW17 1982–2007"],
    ["JKV17 1990-2009", "JKV17 1990–2009"], ["CMT8 1990-2009", "CMT8 1990–2009"], ["GSW17 1990-2009", "GSW17 1990–2009"]];
  const rows = [["Sample", "SW Ĵ", "p, R = 3", "p, R = 4"]];
  smp.forEach(([k, lab]) => {
    const a = L.emp(k, 3), b = L.emp(k, 4);
    rows.push([lab, { t: a.SW_J.toFixed(0), o: { color: K.RED } }, L.pCell(a.pboot_Jc), L.pCell(b.pboot_Jc)]);
  });
  L.table(s, rows, { y: 1.75, colW: [2.4, 0.9, 1.2, 1.2], hl: [2, 3], fs: 12.5, rowH: 0.32 });
  L.txt(s, "Long samples (1970–2009, 1982–2007): robust rejection at R = 3 and 4, every lag rule and bandwidth. Within 1990–2009: depends on data set and R.",
    { x: 0.75, y: 4.15, w: 5.7, h: 0.9, fontSize: 12.5 });
  L.card(s, 6.75, 1.75, 5.8, 1.75, "Next steps", [
    "Benchmark against Peng–Su–Yan (2025), a HAC-robust test",
    "1,000+ reps in bootstrap cells; close 3 cited proof steps",
    "Sieve AR filter for ARMA / measurement error",
  ], { bs: 12.5, hs: 14.5 });
  L.card(s, 6.75, 3.6, 5.8, 2.45, "Questions for you", "", { rule: K.NAVY });
  const qs = ["Are experiments A–D convincing? What else to run?", "Target JoE / JBES / ET with yields as application?",
    "OK to cite Su–Wang's supplement for CLT steps in a draft?", "Finite AR(p) or sieve (p → ∞)?"];
  qs.forEach((q, k) => { L.numDot(s, 6.93, 4.03 + k * 0.48, k + 1, K.NAVY, 0.32); L.txt(s, q, { x: 7.35, y: 4.03 + k * 0.48, w: 5.1, h: 0.4, fontSize: 12.5 }); });
  L.takeaway(s, "Su–Wang's in-sample instability inside the Great Moderation is mostly serial correlation, not loadings.", 6.2);
}

L.finish(deck, "Pitch6_SuWang_BT_GLS_wk15.pptx");
