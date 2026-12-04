// Weekly report wk15: wk14 weekly report (5 slides) updated to wk15 numbers + 2 slides on the paper.
const L = require("./lib15.js");
const { K } = L;
const deck = L.newDeck("Weekly report — week 15 — BT version of the Su–Wang test");
L.section(deck, "Report");
// 1 title
{
  const s = L.titleSlide(deck, "Report", "WEEKLY REPORT · WEEK 15 · 4 DECEMBER 2026", "A Breitung–Tenhofen version of the Su–Wang test",
    "Following your suggestion: GLS for factor models with persistent errors. Now written up as a paper draft.");
  const items = [
    ["Breitung–Tenhofen helps, and we assessed it step by step.", "Its two steps remove two separate sources of false alarms."],
    ["New: centring fixed (leverage correction); test now near 5% in Su–Wang's own designs.", "Size 2.4–7.4% asymptotic, 3–6.5% bootstrap, where Su–Wang rejects up to 100%."],
    ["Real data: robust rejection 1970–2009 and 1982–2007; no robust evidence within 1990–2009.", "Bootstrap now B = 999 on four Treasury data sets."],
    ["Paper draft (29 pp.): model, proofs, Monte Carlo, application.", "Slides 6–7."],
  ];
  items.forEach((it, k) => {
    const y = 3.7 + k * 0.78;
    L.numDot(s, 0.75, y + 0.03, k + 1, K.TEAL, 0.38);
    s.addText([{ text: it[0], options: { bold: true, fontSize: 15.5, color: K.WHITE, breakLine: true } }, { text: it[1], options: { fontSize: 13, color: K.SOFT } }],
      { isTextBox: true, x: 1.3, y: y - 0.02, w: 11.2, h: 0.72, valign: "top", margin: 0 });
  });
}
// 2 the test
{
  const s = L.content(deck, "THE NEW TEST", "BT-GLS J: remove the persistence, then compare as Su–Wang do",
    "Built on Breitung and Tenhofen (2011): GLS estimation of factor models with autocorrelated errors",
    "wk15/paper Section 2; code wk15/code/bt15.py. AR order by pooled AIC (p ≤ 6); h = 2 × Su–Wang rule.");
  const cols = [["1  Whiten the errors", "Fit an AR model to each maturity's errors; estimate loadings and factors by GLS (Breitung–Tenhofen)."],
    ["2  Compare", "Local vs fixed loadings on the whitened data, as in Su–Wang's Ĵ."],
    ["3  Centre and calibrate", "New: leverage-corrected centring. Then N(0,1), or a bootstrap that puts the persistence back and repeats every step."]];
  cols.forEach((c, k) => L.card(s, 0.75 + k * 3.99, 1.8, 3.82, 1.75, c[0], c[1], { bs: 13.5 }));
  L.eq(s, "qd", 0.75 + 1.91, 3.85, 1.0, { center: true });
  L.eq(s, "M", 4.74 + 1.91, 3.8, 0.72, { center: true });
  L.eq(s, "J", 8.73 + 1.91, 3.7, 1.0, { center: true });
  L.txt(s, "Step 1: quasi-differencing removes the predictable part of the errors. Step 3: the leverage term 1/(1 − πₛ) removes a small-sample bias that made last week's version over-reject (7–17%) in Su–Wang's designs.",
    { x: 0.75, y: 5.2, w: 11.8, h: 0.8, fontSize: 13, color: K.GRAY });
  L.takeaway(s, "Same null, same comparison and same kernel as Su–Wang; only the error model, centring and calibration are new.");
}
// 3 BT step by step (wk14, unchanged)
{
  const s = L.content(deck, "WHAT BREITUNG–TENHOFEN ADDS", "Breitung–Tenhofen, assessed on its own: each step fixes one failure",
    "Size (%) on the same yield-calibrated panels with each Breitung–Tenhofen step switched off and on",
    "Week 14 results (results/serial/bt_gls_wk14_rejections.csv); reproduced replication by replication in wk15.");
  const R = (t) => ({ t, o: { color: K.RED, bold: true } }), sec = (t) => [{ t, o: { bold: true, color: K.TEAL } }, "", "", "", ""];
  L.table(s, [["Size (%), no change in loadings", "JKV · without", "JKV · with BT", "Treasury · without", "Treasury · with BT"],
    sec("Loading step (quasi-differencing)"),
    ["AR(0.6) errors", R("100"), "3.0", R("100"), "4.0"],
    ["AR coefficient 0.2–0.7, differs by maturity", R("100"), "6.0", R("97"), "6.5"],
    sec("Factor step (weighted factors)"),
    ["Volatility rises unevenly, AR(0.3)", R("26.0"), "8.5", "15.0", "14.5"],
    ["Volatility rises unevenly, AR(0.6)", R("30.0"), "5.0", "15.0", "15.5"],
    ["Volatility × 1.5 at all maturities", "8.0", "5.0", "10.0", "7.0"]],
    { y: 1.8, colW: [4.4, 1.85, 1.85, 1.85, 1.85], hl: [2, 4], fs: 13, rowH: 0.4 });
  L.txt(s, "Without the loading step = original Su–Wang test. Without the factor step = principal-component factors.", { x: 0.75, y: 5.4, w: 11.8, h: 0.4, fontSize: 12.5, color: K.GRAY });
  L.takeaway(s, "Both steps matter: one removes the AR false alarms, the other the uneven-volatility ones.");
}
// 4 size and power on yield-calibrated designs
{
  const s = L.content(deck, "SIZE AND POWER · YIELD-CALIBRATED", "Size near 5% in most designs, and 10–30 points more power",
    "3 persistent Nelson–Siegel factors, T = 240; 200 simulated panels per cell; bootstrap B = 199; 5% level, %",
    "wk15 paper Table 5; results/summary15_yield.csv. Before = week-12 sieve-AR GLS-J with the old bootstrap. Tsy = Treasury, 8 maturities.");
  const y = (sc, ds) => L.yld(sc, ds).Jc_boot;
  const c = (x) => L.sizeCell(x, 1.5, 8.5);
  const sz = [["null_iid", "Independent"], ["null_ar06", "AR(0.6)"], ["null_ar09", "AR(0.9)"], ["null_hetero", "AR 0.2–0.7, by maturity"],
    ["null_volslope_ar06", "Volatility rises unevenly"], ["null_arma11", "ARMA(1,1)"], ["null_meas", "Persistent + measurement noise"]];
  L.txt(s, "SIZE · loadings constant (want ≈ 5)", { x: 0.75, y: 1.72, w: 5.5, h: 0.3, fontSize: 13, bold: true, color: K.TEAL });
  L.table(s, [["Errors", "JKV", "Treasury"], ...sz.map(([k, l]) => [l, c(y(k, "JKV17")), c(y(k, "Treasury8"))])],
    { x: 0.75, y: 2.05, colW: [3.3, 1.1, 1.1], fs: 12.5, rowH: 0.36 });
  L.txt(s, "POWER · loadings shift mid-sample, AR(0.6) errors", { x: 6.6, y: 1.72, w: 6, h: 0.3, fontSize: 13, bold: true, color: K.TEAL });
  const B = (t) => ({ t, o: { bold: true } });
  L.table(s, [["Shift strength", "JKV before", "JKV now", "Tsy before", "Tsy now"],
    ["0.25", "6.5", B("19.5"), "8.3", B("18.0")], ["0.5", "20.8", B("41.0"), "44.4", B("63.0")], ["0.75", "43.9", B("68.5"), "70.1", B("85.5")],
    ["Full", "57.9", B("80.0"), "96.3", B("99.0")], ["Shift + vol. × 1.5", "48.4", B("69.0"), "83.2", B("93.0")]],
    { x: 6.6, y: 2.05, colW: [1.9, 1.0, 1.0, 1.0, 1.0], fs: 12.5, rowH: 0.36, hl: [2, 4] });
  L.txt(s, "Red: still too high (non-AR error dynamics; maturity-specific volatility with only 8 maturities).", { x: 0.75, y: 5.4, w: 11.8, h: 0.4, fontSize: 12.5, color: K.GRAY });
  L.takeaway(s, "Correct size in most designs and clearly higher power. On real data we count only p < 0.01 as robust.");
}
// 5 real data (updated)
{
  const s = L.content(deck, "REAL DATA", "Real data: loadings shift across regimes, not robustly within 1990–2009",
    "Bootstrap p-values of the final test (B = 999, standardised yields). Teal: robust rejection, p < 0.01",
    "wk15 paper Tables 6–7; results/empirical15.csv. CMT = H.15 constant-maturity, 8 maturities; GSW = Gürkaynak–Sack–Wright, 17 maturities.");
  const smp = [["JKV17 1970-2009", "JKV 1970–2009 (across the Volcker years)", "Robust rejection"], ["CMT8 1982-2007", "Treasury CMT 1982–2007", "Robust rejection"],
    ["GSW17 1982-2007", "GSW 1982–2007", "Robust rejection"], ["Tsy8 2010-2026", "Treasury 2010–2026 (after 2008)", "Robust for r = 3 only"],
    ["JKV17 1990-2009", "JKV 1990–2009", "Not rejected"], ["CMT8 1990-2009", "Treasury CMT 1990–2009", "Only at 5%, not robust"], ["GSW17 1990-2009", "GSW 1990–2009", "Only r = 4; depends on R"]];
  const rows = [["Sample", "Months", "r = 3", "r = 4", "Reading"]];
  smp.forEach(([k, lab, rd]) => { const a = L.emp(k, 3), b = L.emp(k, 4); rows.push([lab, String(a.T), L.pCell(a.pboot_Jc), L.pCell(b.pboot_Jc), rd]); });
  L.table(s, rows, { y: 1.8, colW: [4.3, 1.1, 1.4, 1.4, 3.6], hl: [2, 3], fs: 13, rowH: 0.4 });
  L.txt(s, "Long-sample rejections hold under every AR-order rule and bandwidth. Changed from last week: B = 499 → 999; GSW data added; GSW 1990–2009 rejects only with 4 factors.",
    { x: 0.75, y: 5.35, w: 11.8, h: 0.6, fontSize: 12.5, color: K.GRAY });
  L.takeaway(s, "Loadings shift across regimes; within 1990–2009 there is no robust evidence of change.");
}
// 6 NEW paper: experiments
L.section(deck, "Paper");
{
  const s = L.content(deck, "THE PAPER · EXPERIMENTS", "What we ran for the paper, and what each experiment shows",
    "Four Monte Carlo experiments, ~43,000 replications; A–C use Su–Wang's own DGPs with only the errors changed",
    "wk15/paper Section 4, Tables 1–5; results/summary15_*.csv; code wk15/code/sim15.py, sim_yield15.py.");
  const B = (t) => ({ t, o: { bold: true, color: K.TEAL } });
  L.table(s, [["Experiment", "Design", "What it shows", "Headline result"],
    ["A  Size, asymptotic", "Su–Wang DGPs 1–3; 9 error types (i.i.d., AR .3/.6/.9, het. AR, cross-corr., AR(2), GARCH, ARMA); N, T ∈ {100, 200}; 500 reps", "Su–Wang breaks; ours holds 5% with N(0,1)", B("GLS 2.4–7.4%; Su–Wang 99.8–100%")],
    ["B  Size, bootstrap", "Same designs, N = T = 100, B = 199, 200 reps; Su–Wang's own bootstrap for comparison", "Resampling cannot rescue Su–Wang; our bootstrap fixes AR(0.9), ARMA", B("GLS 3–6.5%; Su–Wang's bootstrap 88–100%")],
    ["C  Power", "Su–Wang DGPs 4–6: single break, multiple breaks, smooth change; i.i.d. vs AR(0.6); size-adjusted; 300 reps", "GLS gains power when errors are persistent", B("AR(0.6), break b = 0.2: GLS 90% vs Su–Wang 9%")],
    ["D  Yield-calibrated", "Slide 4: Nelson–Siegel factors, N = 17 / 8, T = 240", "Works on yield-like small-N panels", B("Bootstrap 1.5–6.5% for AR errors")]],
    { y: 1.8, colW: [2.0, 4.7, 2.6, 2.5], fs: 11.5, rowH: 0.68, left: [1, 2, 3], hl: [3] });
  L.txt(s, [{ text: "Limits: ", options: { bold: true, color: K.RED } }, { text: "ARMA and measurement-error designs over-reject (8.5–17%), since we model finite AR. Under i.i.d. errors Su–Wang has more power against smooth change." }],
    { x: 0.75, y: 5.65, w: 11.8, h: 0.45, fontSize: 12 });
  L.takeaway(s, "In Su–Wang's own designs: their test rejects up to 100% under AR errors; ours stays near 5%.");
}
// 7 NEW paper: structure, theory, status
{
  const s = L.content(deck, "THE PAPER · THEORY AND STATUS", "Paper draft: why Su–Wang fails, why GLS works, and what is left",
    "29-page draft: Su–Wang's model and assumptions kept; only the errors become heterogeneous AR(pᵢ)",
    "wk15/paper/main.pdf; proofs in Appendix A (Lemmas A.1–A.6); open items in wk15/PAPER_NOTES_ZH.md.");
  L.card(s, 0.75, 1.8, 3.7, 4.25, "Structure", ["1  Introduction", "2  Model and test", "3  Theory: Prop. 1, Thms 1–4", "4  Monte Carlo (A–D)", "5  Treasury application", "6  Conclusion", "App. A proofs, App. B details"], { bs: 13 });
  const th = [["Prop. 1 · Su–Wang fails", "With AR errors and AR factors, a bias term ϑ ≠ 0 makes Ĵ_SW → ∞ under H₀", K.RED],
    ["Thm 1 · Null", "GLS Ĵ → N(0,1): after whitening, errors are ≈ m.d.s.", K.TEAL],
    ["Thm 2 · Local power", "Su–Wang's rate; noncentrality × ≈ 2.1 for AR(0.6) errors (GLS gain)", K.TEAL],
    ["Thm 3 · Consistency", "Diverges under fixed alternatives", K.TEAL],
    ["Thm 4 · Bootstrap", "Wild sieve bootstrap is valid", K.TEAL]];
  th.forEach((t, k) => {
    const yy = 1.8 + k * 0.66;
    s.addShape("rect", { x: 4.65, y: yy, w: 7.9, h: 0.58, fill: { color: K.WHITE }, line: { color: K.LINE, width: 0.75 }, objectName: "th" + k });
    s.addShape("rect", { x: 4.65, y: yy, w: 0.06, h: 0.58, fill: { color: t[2] }, line: { color: t[2] }, objectName: "tb" + k });
    L.txt(s, [{ text: t[0] + "   ", options: { bold: true, color: t[2] } }, { text: t[1] }], { x: 4.85, y: yy, w: 7.6, h: 0.58, fontSize: 13, valign: "middle" });
  });
  s.addShape("rect", { x: 4.65, y: 5.15, w: 7.9, h: 0.9, fill: { color: K.LIGHT }, line: { color: K.LIGHT }, objectName: "status" });
  L.txt(s, [{ text: "Status: ", options: { bold: true, color: K.NAVY } }, { text: "all parts written. Three proof steps still cite Su–Wang's supplement. Next: compare with Peng–Su–Yan (2025), more bootstrap reps, sieve AR filter for ARMA errors." }],
    { x: 4.8, y: 5.18, w: 7.65, h: 0.84, fontSize: 12.5, valign: "middle" });
  L.takeaway(s, "One GLS step removes the bias that breaks Su–Wang and raises power; all four promised parts are drafted.");
}
L.finish(deck, "Weekly_Report_2026-12-04_wk15.pptx");
