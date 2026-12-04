// wk15 deck: "A GLS version of the Su–Wang test" — built from deck_data.json (numbers come from wk15/results).
// Run: NODE_PATH=/home/user/deckbuild/node_modules node build_deck.js
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");
const SKILL = process.env.PPTX_SKILL;
const { applyTheme } = require(path.join(SKILL, "scripts/apply_theme.js"));
const D = JSON.parse(fs.readFileSync(path.join(__dirname, "deck_data.json"), "utf8"));

const THEME = {
  name: "TVTF wk15",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1C2541", lt1: "FFFFFF", dk2: "3A506B", lt2: "EEF2F5",
    accent1: "2E7D5B", accent2: "B5473A", accent3: "8FB8A8", accent4: "8A9BB0",
    accent5: "D9A441", accent6: "5C6B7A", hlink: "2E7D5B", folHlink: "3A506B",
  },
};
const HEX = THEME.colors;
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "A GLS version of the Su–Wang test (wk15)";
const C = pres.SchemeColor;

// ---------- layouts
pres.defineSlideMaster({
  title: "TITLE_DARK",
  background: { color: HEX.dk1 },
  objects: [
    { placeholder: { options: { name: "kicker", type: "body", x: 0.7, y: 0.6, w: 11.9, h: 0.4, fontSize: 13, color: HEX.accent3, bold: true, charSpacing: 2 }, text: "" } },
    { placeholder: { options: { name: "title", type: "title", x: 0.7, y: 1.05, w: 11.9, h: 1.6, fontSize: 32, bold: true, color: HEX.lt1, valign: "top", align: "left" }, text: "" } },
    { placeholder: { options: { name: "sub", type: "body", x: 0.7, y: 2.8, w: 11.9, h: 0.6, fontSize: 18, color: "C9D3DD", align: "left" }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: HEX.lt1 },
  margin: [0.5, 0.6, 0.6, 0.6],
  objects: [
    { placeholder: { options: { name: "kicker", type: "body", x: 0.6, y: 0.3, w: 12.1, h: 0.35, fontSize: 12, color: HEX.accent1, bold: true }, text: "" } },
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.62, w: 12.1, h: 0.75, fontSize: 26, bold: true, color: HEX.dk1, valign: "top", align: "left" }, text: "" } },
    { text: { text: "wk15 · BT-GLS Su–Wang test", options: { x: 0.6, y: 7.05, w: 6, h: 0.3, fontSize: 10, color: HEX.accent6 } } },
  ],
  slideNumber: { x: 12.2, y: 7.05, w: 0.6, h: 0.3, fontSize: 10, color: HEX.accent6, align: "right" },
});

let n = 0;
function content(section, kicker, title) {
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: section });
  s.addText(kicker, { placeholder: "kicker" });
  s.addText(title, { placeholder: "title" });
  n++;
  return s;
}
function txt(s, text, o) {
  s.addText(text, Object.assign({ isTextBox: true, fontSize: 15, color: C.text1, valign: "top", margin: 0.05 }, o));
}
function card(s, x, y, w, h, head, body, opt = {}) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: opt.fill || C.background2 }, line: { color: opt.fill || C.background2 }, objectName: "card " + head });
  s.addText([{ text: head, options: { bold: true, fontSize: opt.headSize || 16, color: opt.headColor || C.accent1, breakLine: true } },
             { text: body, options: { fontSize: opt.bodySize || 13.5, color: C.text1 } }],
            { isTextBox: true, x: x + 0.2, y: y + 0.15, w: w - 0.4, h: h - 0.3, valign: "top", margin: 0, paraSpaceAfter: 4 });
}
function stat(s, x, y, w, big, label, color) {
  s.addText(big, { isTextBox: true, x, y, w, h: 0.95, fontSize: 48, bold: true, color: color || C.accent2, fontFace: THEME.headFontFace, margin: 0 });
  s.addText(label, { isTextBox: true, x, y: y + 0.95, w, h: 0.8, fontSize: 13, color: C.text2, margin: 0, valign: "top" });
}
const AX = { catAxisLabelColor: HEX.dk2, valAxisLabelColor: HEX.dk2, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
  catAxisLabelFontSize: 11, valAxisLabelFontSize: 11, valGridLine: { color: "DDE3E8", size: 0.5 }, catGridLine: { style: "none" },
  dataLabelFontFace: "+mn-lt", dataLabelFontSize: 10, legendFontFace: "+mn-lt", legendFontSize: 11, titleFontFace: "+mn-lt" };
function table(s, rows, o) {
  const head = rows[0].map((h) => ({ text: h, options: { bold: true, color: HEX.lt1, fill: { color: HEX.dk2 }, fontSize: o.fs || 12, align: "center", valign: "middle" } }));
  const body = rows.slice(1).map((r) => r.map((c, j) => {
    if (typeof c === "object" && c !== null) return { text: c.t, options: Object.assign({ fontSize: o.fs || 12, align: j ? "center" : "left" }, c.o) };
    return { text: String(c), options: { fontSize: o.fs || 12, align: j ? "center" : "left", color: HEX.dk1 } };
  }));
  s.addTable([head, ...body], Object.assign({ border: { type: "solid", pt: 0.5, color: "D5DCE2" }, fill: { color: HEX.lt1 }, valign: "middle", margin: 0.04 }, o));
}
const f1 = (x) => (x === undefined || x === null || x < 0 ? "–" : Number(x).toFixed(1));
const pv = (p, B) => (p <= 1 / (B + 1) + 1e-9 ? "<" + (1 / (B + 1)).toFixed(3) : Number(p).toFixed(3));

// ---------- 1. title
pres.addSection({ title: "Overview" });
{
  const s = pres.addSlide({ masterName: "TITLE_DARK", sectionTitle: "Overview" });
  s.addText("WEEK 15 · 3 DECEMBER 2026 · PAPER DRAFT", { placeholder: "kicker" });
  s.addText("Testing for time-varying factor loadings with serially correlated errors: a GLS version of the Su–Wang test", { placeholder: "title" });
  s.addText("Keep Su–Wang's model and null; change only the error assumption; rebuild the test with Breitung–Tenhofen GLS", { placeholder: "sub" });
  const items = [
    ["1", "Su–Wang's test fails whenever factors and errors are both persistent.", "In their own designs with AR(0.6) errors it rejects a true null in 100% of samples; on yields its statistic is 13–166."],
    ["2", "The GLS version is valid: N(0,1) limit, same local-power rate, bootstrap.", "Size 2.4–7.4% in Su–Wang's designs under AR, GARCH, cross-correlated errors (conservative for AR .9 / ARMA)."],
    ["3", "Treasury loadings change across monetary regimes, not within 1990–2009.", "Robust rejection (p < 0.01) for 1970–2009 and 1982–2007; no robust evidence inside 1990–2009."],
  ];
  items.forEach((it, k) => {
    const y = 3.85 + k * 1.05;
    s.addShape(pres.shapes.OVAL, { x: 0.7, y: y + 0.02, w: 0.5, h: 0.5, fill: { color: HEX.accent1 }, line: { color: HEX.accent1 }, objectName: "num" + it[0] });
    s.addText(it[0], { isTextBox: true, x: 0.7, y: y + 0.02, w: 0.5, h: 0.5, align: "center", valign: "middle", fontSize: 16, bold: true, color: HEX.lt1, margin: 0 });
    s.addText([{ text: it[1], options: { bold: true, fontSize: 17, color: HEX.lt1, breakLine: true } }, { text: it[2], options: { fontSize: 13.5, color: "C9D3DD" } }],
      { isTextBox: true, x: 1.45, y: y - 0.06, w: 11.2, h: 0.95, valign: "top", margin: 0 });
  });
  s.addNotes("Main message: the user's idea works. Su–Wang + Breitung–Tenhofen gives a test that keeps size under serial correlation, with a theory under Su–Wang's assumptions where only the error assumption changes.");
}

// ---------- 2. the problem
pres.addSection({ title: "Problem" });
{
  const s = content("Problem", "THE PROBLEM", "Su–Wang's test rejects a true null when errors are persistent");
  const sz = D.size_all.filter((r) => r.N === 100 && r.T === 100);
  const get = (e, k) => sz.find((r) => r.error === e)[k];
  stat(s, 0.6, 1.6, 3.8, Math.round(get("ar06", "SW")) + "%", "rejections of a TRUE null in Su–Wang's own DGP (N = T = 100) once errors are AR(0.6)", C.accent2);
  stat(s, 4.75, 1.6, 3.8, "0.45–0.84", "average first-order autocorrelation of three-factor residuals in our Treasury panels", C.dk2);
  stat(s, 8.9, 1.6, 3.8, "13–166", "Su–Wang Ĵ on the yield panels (N(0,1) 5% critical value: 1.64)", C.accent2);
  card(s, 0.6, 3.75, 6.0, 2.95, "Why (Proposition 1)",
    "Ĵ's bias correction uses only error variances. With autocorrelated errors the local fit has long-run variance instead, and when the factors are autocorrelated too the gap does not average out: the numerator drifts like (N/h)^½·ϑ, with ϑ = Σℓ tr(ΣF ΓF(ℓ))·γ(ℓ). Ĵ → ∞ under H0.", { bodySize: 14.5 });
  const fi = D.size_all; // factor-iid check is in the paper (Table 3)
  card(s, 6.85, 3.75, 5.85, 2.95, "Su–Wang saw this coming",
    "Their Assumption A.7(i) requires martingale-difference errors. They note that serial dependence \"will substantially complicate the asymptotic analysis\" and that they are \"not sure how to estimate the asymptotic variance\". That is the gap this paper fills.", { headColor: C.dk2, bodySize: 14.5 });
  s.addNotes("Numbers: results/summary15_size.csv (500 replications per cell) and results/empirical15.csv. Proposition 1 in paper Section 3.1; the distortion disappears when factors are serially uncorrelated (paper Table 3).");
}

// ---------- 3. same model, one assumption changed
{
  const s = content("Problem", "THE IDEA", "Keep Su–Wang's model; change only the error assumption");
  card(s, 0.6, 1.6, 5.9, 4.9, "Kept from Su–Wang (2017)",
    "Model Xit = λi(t/T)′Ft + eit and H0: λi(t) = λi0\nAssumptions A.1, A.3, A.4 (factors, loadings, kernel, bandwidth, N, T → ∞)\nInnovation conditions of A.7: m.d.s., mixing, moments, weak cross-sectional dependence\nEpanechnikov kernel, rule-of-thumb bandwidth family, one-sided test", { bodySize: 16 });
  card(s, 6.85, 1.6, 5.85, 4.9, "Changed",
    "A.7(i) \"eit is an m.d.s.\" is replaced by\n  ρi(L) eit = εit,  εit an m.d.s.\nwith series-specific AR(p) filters. Innovations may be conditionally heteroskedastic (GARCH, maturity-specific volatility changes) and cross-sectionally correlated.\n\nKey fact: under H0 the quasi-differenced equation ρi(L)Xit = λi0′ρi(L)Ft + εit still has constant coefficients and m.d.s. errors.", { headColor: C.accent2, bodySize: 16 });
  s.addNotes("Paper Section 2.2: Assumption A = Su–Wang A.1, A.3(i),(ii*), A.4; Assumption B = AR errors with Su–Wang's A.7 imposed on innovations; Assumption C adds N/(T^2 h) = O(1).");
}

// ---------- 4. the test
pres.addSection({ title: "Method" });
{
  const s = content("Method", "THE TEST", "Whiten with Breitung–Tenhofen, compare as Su–Wang, then calibrate");
  const steps = [
    ["1  Whiten", "PC start → AR(p) per series (pooled AIC, p ≤ 6) → GLS loadings by quasi-differenced OLS → GLS factors by 1/ω̂i²-weighted cross-section regressions (BT 2011, eqs. 14, 18, 21)."],
    ["2  Compare", "Local vs global GLS loadings on z_it = ρ̂i(L)F̂t. Exact identity: fit gap = Σs C^i_ts û_is, so M̂ = Σi v̂i′W^i v̂i, a quadratic form in innovations. Invariant to factor rotation and sign."],
    ["3  Centre & scale", "Ĵ = (M̂ − B̂)/V̂^½. B̂ = diagonal with leverage and AR-filter corrections (new this week); V̂ = 2Σs≠r D̂sr², robust to cross-correlation and changing volatility."],
    ["4  Calibrate", "N(0,1) for large N. For small N: wild sieve bootstrap (common Rademacher weight, AR recursion, same standardisation, full re-estimation each draw)."],
  ];
  steps.forEach((st, k) => card(s, 0.6 + k * 3.1, 1.65, 2.9, 4.0, st[0], st[1], { bodySize: 14.5 }));
  txt(s, "Tuning fixed in advance: h = 2 × Su–Wang rule of thumb (2.35/√12)·T^−1/5·N^−1/10; B = 199 (simulations), 999 (data).", { x: 0.6, y: 5.95, w: 12.1, h: 0.5, fontSize: 13, color: C.text2 });
  s.addNotes("Paper Section 2.3–2.5. Code: wk15/code/bt15.py::test(x, R, B, seed).");
}

// ---------- 5. leverage correction
{
  const s = content("Method", "METHOD · FINITE-SAMPLE CENTRING", "New this week: the centring needs a leverage correction");
  const c = D.center;
  s.addChart(pres.charts.BAR, [
    { name: "uncorrected Ĵ0", labels: c.labels, values: c.J0_mean },
    { name: "corrected Ĵ", labels: c.labels, values: c.Jc_mean },
  ], Object.assign({ x: 0.6, y: 1.55, w: 7.4, h: 4.9, barDir: "col", barGrouping: "clustered", chartColors: [HEX.accent4, HEX.accent1],
    showLegend: true, legendPos: "b", showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.00", valAxisMinVal: -1, valAxisMaxVal: 1,
    showTitle: true, title: "Mean of the statistic under H0 (should be 0), N = 200, T = 100", titleFontSize: 13, titleColor: HEX.dk1 }, AX));
  card(s, 8.3, 1.55, 4.4, 4.9, "What we found",
    "wk14's centring used the diagonal of the quadratic form with squared residuals. Residuals are orthogonal to the regressors and use an estimated AR filter, so E[M̂ − tr D̂] > 0.\n\nBias ≍ (N/(T²h))^½: zero asymptotically, but 0.2–0.7 sd in Su–Wang's designs, so N(0,1) size was 7–17%.\n\nFix: B̂ = Σ W_ss v̂²/(1 − π_s) − ŝ² tr(W P_E). Size becomes 2.4–7.4%. Bootstrap decisions on yield designs barely change (the bootstrap copies the bias).", { bodySize: 13 });
  s.addNotes("Mean of uncorrected J0 is largest for N=200, T=100 where N/(T^2 h) is largest, as Theorem 1(ii) predicts. Source: results/summary15_size.csv.");
}

// ---------- 6. theory
pres.addSection({ title: "Theory" });
{
  const s = content("Theory", "ASYMPTOTIC THEORY", "With AR errors, the GLS test keeps every property Su–Wang prove");
  const th = [
    ["Thm 1 · Null", "Ĵ →d N(0,1). Leading term is a martingale-difference sum in the innovations; AR-filter, leverage and factor-estimation terms are controlled (rates N/(T²h) = O(1), Nh → ∞). Uncorrected Ĵ0 is shifted by ≍ (N/(T²h))^½."],
    ["Thm 2 · Local power", "Nontrivial power against λit = λi0 + T^−½N^−¼h^−¼ gi(t/T), Su–Wang's rate. Noncentrality uses quasi-differenced factors: GLS gains if errors are more persistent than factors, loses if less (yield level factor)."],
    ["Thm 3 · Consistency", "Under fixed alternatives Ĵ diverges at rate T N^½ h^½."],
    ["Thm 4 · Bootstrap", "Wild sieve bootstrap: sup |P*(Ĵ* ≤ x) − Φ(x)| → 0. Common Rademacher weights keep cross-correlation and time-varying variances."],
  ];
  th.forEach((t, k) => card(s, 0.6 + (k % 2) * 6.15, 1.75 + Math.floor(k / 2) * 2.35, 5.95, 2.15, t[0], t[1], { bodySize: 14.5 }));
  txt(s, "Proof status (Appendix A.9): structure complete; three steps cite Su–Wang's supplement / BT rates rather than re-deriving moment bounds — listed explicitly in the paper.", { x: 0.6, y: 6.5, w: 12.1, h: 0.45, fontSize: 12.5, color: C.text2 });
  s.addNotes("GLS/OLS noncentrality ratio for AR(1) error rho and AR(1) factor phi: (1 + rho^2 − 2 rho phi)/(1 − rho^2).");
}

// ---------- 7. size, Su–Wang designs
pres.addSection({ title: "Simulations" });
{
  const s = content("Simulations", "MONTE CARLO · SU–WANG DESIGNS", "Size: Su–Wang 100% under serial correlation, GLS test near 5%");
  const z = D.size200;
  s.addChart(pres.charts.BAR, [
    { name: "Su–Wang Ĵ", labels: z.labels, values: z.SW },
    { name: "GLS Ĵ (this paper)", labels: z.labels, values: z.Jc },
  ], Object.assign({ x: 0.6, y: 1.5, w: 8.6, h: 5.2, barDir: "col", barGrouping: "clustered", chartColors: [HEX.accent2, HEX.accent1],
    showLegend: true, legendPos: "b", showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0", valAxisMaxVal: 110, valAxisMinVal: 0,
    showTitle: true, title: "Rejections under H0 at 5% (%), N = T = 200, 500 replications, N(0,1) critical values", titleFontSize: 13, titleColor: HEX.dk1 }, AX));
  const all = D.size_all.filter((r) => !["ar09", "arma"].includes(r.error));
  const lo = Math.min(...all.map((r) => r.Jc)), hi = Math.max(...all.map((r) => r.Jc));
  card(s, 9.45, 1.5, 3.25, 5.2, "Across all 4 sample sizes",
    `GLS Ĵ: ${lo.toFixed(1)}–${hi.toFixed(1)}% in 7 of 9 error designs; conservative for AR(0.9) and ARMA (0.4–2.0%), where the bootstrap fixes it.\n\nSu–Wang Ĵ: 99.8–100% whenever errors are autocorrelated; mean Ĵ ≈ 6 (AR .3), 13 (AR .6), 31–47 (AR .9).\n\nGARCH and cross-correlated innovations: no special treatment needed.`, { bodySize: 13 });
  s.addNotes("Table 1 of the paper. Designs: Su–Wang DGPs 1–3 with errors replaced; loadings fixed across replications.");
}

// ---------- 8. power
{
  const s = content("Simulations", "MONTE CARLO · POWER", "Power: under serial correlation only the GLS test sees the signal");
  const P = (D.power || []);
  const row = (alt, e, b, n) => P.find((r) => r.alt === alt && r.error === e && r.b === b && r.N === n) || {};
  const lab = { iid: "iid", ar06: "AR(0.6)", hetar: "het. AR" };
  const rows = [["Design", "Errors", "SW raw", "SW size-adj.", "GLS raw", "GLS size-adj."]];
  [["break", 0.1, "Break b = 0.1"], ["break", 0.2, "Break b = 0.2"], ["multi", 0.4, "Multiple breaks b = 0.4"]].forEach(([alt, b, name]) => {
    ["iid", "ar06"].forEach((e) => {
      const r = row(alt, e, b, 200);
      rows.push([name, lab[e], f1(r.SW_raw), { t: f1(r.SW_sa), o: { bold: e === "ar06", color: e === "ar06" ? HEX.accent2 : HEX.dk1 } }, f1(r.Jc_raw), { t: f1(r.Jc_sa), o: { bold: e === "ar06", color: e === "ar06" ? HEX.accent1 : HEX.dk1 } }]);
    });
  });
  table(s, rows, { x: 0.6, y: 1.6, w: 7.9, colW: [2.5, 1.1, 1.0, 1.15, 1.0, 1.15], fs: 13, rowH: 0.42 });
  card(s, 8.8, 1.6, 3.9, 4.6, "Reading",
    "N = T = 200, asymptotic tests, % rejections at 5%. Size-adjusted = 95% quantile of the same statistic under the matching null.\n\nWith AR errors Su–Wang always rejects, but its size-adjusted power is low: its serial-correlation bias swamps the signal.\n\nGLS power is higher with AR(0.6) than with iid errors here: the factors are less persistent than the errors (Theorem 2).\n\nSmooth changes that make a factor vanish locally (DGP 6): both tests near 100%.", { bodySize: 12.5 });
  s.addNotes("Paper Table 5 (all designs, both sample sizes). Under iid errors neither test dominates: Su–Wang (local PCA) is better for DGP 6 at N=100, GLS is better for single breaks.");
}

// ---------- 9. yield designs
{
  const s = content("Simulations", "MONTE CARLO · YIELD-CURVE DESIGNS (T = 240)", "Yield designs: bootstrap plus BT factors keep size near 5%");
  const Y = D.yield || [];
  const yr = (sc, ds) => Y.find((r) => r.scenario === sc && r.dataset === ds) || {};
  const sc = [["null_ar06", "AR(0.6)"], ["null_ar09", "AR(0.9)"], ["null_hetero", "Heterogeneous AR"], ["null_volslope_ar06", "Volatility change by maturity"],
              ["null_arma11", "ARMA(1,1)"], ["null_meas", "Persistent + measurement error"], ["alt_load_ar06", "POWER: loading shift 0.5"], ["alt_load_ar06_s075", "POWER: loading shift 0.75"]];
  const rows = [["Design (size unless noted)", "JKV17 PC factors", "JKV17 GLS Ĵ boot", "Tsy8 PC factors", "Tsy8 GLS Ĵ boot"]];
  sc.forEach(([k, name]) => {
    const a = yr(k, "JKV17"), b = yr(k, "Treasury8");
    rows.push([name, f1(a.pca_wk14), { t: f1(a.Jc_boot), o: { bold: true, color: HEX.accent1 } }, f1(b.pca_wk14), { t: f1(b.Jc_boot), o: { bold: true, color: HEX.accent1 } }]);
  });
  table(s, rows, { x: 0.6, y: 1.6, w: 8.2, colW: [3.0, 1.3, 1.3, 1.3, 1.3], fs: 13, rowH: 0.42 });
  card(s, 9.1, 1.6, 3.6, 4.9, "Reading",
    "N = 17 or 8, persistent level factor, Nh ≈ 3–6: N(0,1) is rough, use the bootstrap.\n\nPrincipal-component factors over-reject when volatility changes differently across maturities; BT's weighted factor step fixes this for N = 17. For N = 8 a leave-one-out variant is the robustness check.\n\nRemaining over-rejection: non-AR error dynamics. Hence p < 0.01 = robust in the data.", { bodySize: 12.5 });
  s.addNotes("PC-factor column: wk14 (100 replications). GLS column: wk15 re-run with identical seeds, 200 replications, B = 199. Paper Table 6.");
}

// ---------- 10. empirical
pres.addSection({ title: "Application" });
{
  const s = content("Application", "U.S. TREASURY YIELDS", "Loadings change across regimes, not robustly within 1990–2009");
  const E = D.emp.filter((r) => r.lag === "aic6" && r.hmult === 2);
  const er = (smp, r) => E.find((x) => x.sample === smp && x.r === r) || {};
  const smp = ["JKV17 1970-2009", "CMT8 1982-2007", "GSW17 1982-2007", "JKV17 1970-1989", "JKV17 1990-2009", "CMT8 1990-2009", "GSW17 1990-2009", "Tsy8 2010-2026", "GSW17 2010-2026"];
  const col = (p) => (p < 0.01 ? HEX.accent1 : p < 0.05 ? HEX.accent5 : HEX.accent6);
  const rows = [["Panel, sample", "SW Ĵ (R=3)", "GLS p (R=3)", "GLS p (R=4)"]];
  smp.forEach((m) => {
    const a = er(m, 3), b = er(m, 4);
    rows.push([m.replace("-", "–"), Number(a.SW_J).toFixed(0), { t: pv(a.pboot_Jc, a.B), o: { bold: true, color: col(a.pboot_Jc) } }, { t: pv(b.pboot_Jc, b.B), o: { bold: true, color: col(b.pboot_Jc) } }]);
  });
  table(s, rows, { x: 0.6, y: 1.55, w: 7.6, colW: [3.0, 1.5, 1.55, 1.55], fs: 13, rowH: 0.4 });
  card(s, 8.5, 1.55, 4.2, 5.0, "Reading",
    "Su–Wang rejects everywhere (Ĵ 13–166), but residual autocorrelation is 0.45–0.84: uninformative.\n\nGLS test (B = 999): robust rejection for the cross-regime samples, R = 3 and 4, every lag rule and bandwidth.\n\n1990–2009: JKV17 p = 0.20 / 0.39; 8-maturity panels reject only at 5% with R = 3; GSW17 rejects with R = 4 only.\n\n2010–2026 (zero lower bound): R = 3 rejected; R = 4 mixed.", { bodySize: 12.5 });
  s.addNotes("Green: p < 0.01; amber: 0.01–0.05; grey: ≥ 0.05. Full table and sensitivity in paper Tables 7–8; results/empirical15.csv.");
}

// ---------- 11. takeaways
pres.addSection({ title: "Next steps" });
{
  const s = content("Next steps", "WHERE THE PAPER STANDS", "Draft complete; four items before circulation");
  card(s, 0.6, 1.6, 5.95, 4.9, "Done this week",
    "Full English draft: model, assumptions, Proposition 1, Theorems 1–4 with proofs, Monte Carlo, application, appendix\n\nNew leverage-corrected centring (wk14 statistic had a finite-sample bias)\n\nNew experiments in Su–Wang's own designs (size, power, bootstrap, factor-iid check)\n\nEmpirical results re-run with B = 999 and fixed seeds; wk14 per-replication statistics reproduced exactly", { bodySize: 14 });
  card(s, 6.75, 1.6, 5.95, 4.9, "Next",
    "Write out the three proof steps that now cite Su–Wang's supplement (conditional variance, decoupling, uniform BT factor bounds)\n\nSieve version (p → ∞) for ARMA / measurement-error dynamics — the main remaining over-rejection\n\nCheck BT's JASA version of eqs. (18), (21) (we have the working paper)\n\nCompare with Mikkelsen–Hillebrand–Urga's GLS-LM test; then dating of the changes", { headColor: C.accent2, bodySize: 14 });
}

(async () => {
  const out = path.join(__dirname, "BT_GLS_SuWang_paper_wk15.pptx");
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("wrote", out, n + 1, "slides");
})();
