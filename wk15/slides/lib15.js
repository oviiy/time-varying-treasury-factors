// Shared style + helpers for the wk15 decks (pitch + overall). Style follows the wk14 pitch/storyline decks:
// navy title slides, cream content slides, teal kicker, navy title, grey subtitle, teal takeaway bar, source footer.
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");
const { imageSize } = (() => {
  // minimal PNG size reader (no extra deps)
  return { imageSize: (f) => { const b = fs.readFileSync(f); return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) }; } };
})();

const K = {
  NAVY: "172554", TEAL: "0F766E", RED: "B4473B", INK: "1E293B", GRAY: "64748B", CREAM: "F6F3EC",
  LIGHT: "E7ECF3", LINE: "CBD5E1", MINT: "DCEFEA", AMBER: "B7791F", WHITE: "FFFFFF", SOFT: "C9D3E6",
};
const THEME = {
  name: "TVTF wk15 paper",
  headFontFace: "Calibri",
  bodyFontFace: "Calibri",
  colors: {
    dk1: K.INK, lt1: K.WHITE, dk2: K.NAVY, lt2: K.CREAM,
    accent1: K.TEAL, accent2: K.RED, accent3: K.GRAY, accent4: "8FB8A8", accent5: K.AMBER, accent6: K.LINE,
    hlink: K.TEAL, folHlink: K.NAVY,
  },
};
const EQDIR = path.join(__dirname, "eq");
const D = JSON.parse(fs.readFileSync(path.join(__dirname, "deck_data.json"), "utf8"));

function newDeck(title, footer) {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  pres.title = title;
  pres.author = "wk15";
  pres.defineSlideMaster({
    title: "TITLE_NAVY",
    background: { color: K.NAVY },
    objects: [
      { placeholder: { options: { name: "kicker", type: "body", x: 0.75, y: 0.75, w: 11.8, h: 0.35, fontSize: 13, bold: true, color: "8FB8A8", charSpacing: 1 }, text: "" } },
      { placeholder: { options: { name: "title", type: "title", x: 0.75, y: 1.15, w: 11.8, h: 1.5, fontSize: 34, bold: true, color: K.WHITE, valign: "top", align: "left" }, text: "" } },
      { placeholder: { options: { name: "sub", type: "body", x: 0.75, y: 2.75, w: 11.8, h: 0.7, fontSize: 18, color: K.SOFT, valign: "top", align: "left" }, text: "" } },
    ],
  });
  pres.defineSlideMaster({
    title: "DIVIDER",
    background: { color: K.CREAM },
    objects: [
      { rect: { x: 0, y: 0, w: 4.2, h: 7.5, fill: { color: K.NAVY }, line: { color: K.NAVY } } },
      { placeholder: { options: { name: "num", type: "body", x: 0.6, y: 2.9, w: 3.2, h: 1.2, fontSize: 60, bold: true, color: "8FB8A8", valign: "middle" }, text: "" } },
      { placeholder: { options: { name: "title", type: "title", x: 4.8, y: 2.6, w: 7.9, h: 0.9, fontSize: 32, bold: true, color: K.NAVY, valign: "bottom", align: "left" }, text: "" } },
      { placeholder: { options: { name: "sub", type: "body", x: 4.8, y: 3.6, w: 7.9, h: 1.6, fontSize: 18, color: K.GRAY, valign: "top", align: "left" }, text: "" } },
    ],
    slideNumber: { x: 12.1, y: 7.0, w: 0.8, h: 0.3, fontSize: 10, color: K.GRAY, align: "right" },
  });
  pres.defineSlideMaster({
    title: "CONTENT",
    background: { color: K.CREAM },
    margin: [0.5, 0.75, 0.6, 0.75],
    objects: [
      { placeholder: { options: { name: "kicker", type: "body", x: 0.75, y: 0.38, w: 11.8, h: 0.3, fontSize: 13, bold: true, color: K.TEAL }, text: "" } },
      { placeholder: { options: { name: "title", type: "title", x: 0.75, y: 0.66, w: 11.8, h: 0.62, fontSize: 28, bold: true, color: K.NAVY, valign: "top", align: "left" }, text: "" } },
      { placeholder: { options: { name: "sub", type: "body", x: 0.75, y: 1.3, w: 11.8, h: 0.38, fontSize: 15, color: K.GRAY, valign: "top", align: "left" }, text: "" } },
      { placeholder: { options: { name: "src", type: "body", x: 0.75, y: 7.02, w: 10.6, h: 0.28, fontSize: 9, color: K.GRAY, valign: "top", align: "left" }, text: "" } },
    ],
    slideNumber: { x: 12.1, y: 7.0, w: 0.8, h: 0.3, fontSize: 10, color: K.GRAY, align: "right" },
  });
  const deck = { pres, footer };
  return deck;
}

function titleSlide(deck, section, kicker, title, sub) {
  deck.pres.addSection({ title: section });
  const s = deck.pres.addSlide({ masterName: "TITLE_NAVY", sectionTitle: section });
  s.addText(kicker, { placeholder: "kicker" });
  s.addText(title, { placeholder: "title" });
  s.addText(sub, { placeholder: "sub" });
  deck.section = section;
  return s;
}
function section(deck, name) { deck.pres.addSection({ title: name }); deck.section = name; }
function divider(deck, num, title, sub) {
  section(deck, title);
  const s = deck.pres.addSlide({ masterName: "DIVIDER", sectionTitle: deck.section });
  s.addText(num, { placeholder: "num" });
  s.addText(title, { placeholder: "title" });
  s.addText(sub, { placeholder: "sub" });
  return s;
}
function content(deck, kicker, title, sub, src) {
  const s = deck.pres.addSlide({ masterName: "CONTENT", sectionTitle: deck.section });
  s.addText(kicker, { placeholder: "kicker" });
  s.addText(title, { placeholder: "title" });
  if (sub) s.addText(sub, { placeholder: "sub" });
  if (src) s.addText(src, { placeholder: "src" });
  return s;
}
function txt(s, text, o) {
  s.addText(text, Object.assign({ isTextBox: true, fontSize: 15, color: K.INK, valign: "top", margin: 0 }, o));
}
// teal takeaway bar at the bottom
function takeaway(s, text, y = 6.2) {
  s.addShape("rect", { x: 0.75, y, w: 0.07, h: 0.55, fill: { color: K.TEAL }, line: { color: K.TEAL }, objectName: "takeaway bar" });
  s.addText(text, { isTextBox: true, x: 1.0, y, w: 11.55, h: 0.55, fontSize: 16, bold: true, color: K.NAVY, valign: "middle", margin: 0 });
}
function numDot(s, x, y, n, color = K.TEAL, d = 0.42) {
  s.addShape("ellipse", { x, y, w: d, h: d, fill: { color }, line: { color }, objectName: "dot " + n });
  s.addText(String(n), { isTextBox: true, x, y, w: d, h: d, fontSize: 15, bold: true, color: K.WHITE, align: "center", valign: "middle", margin: 0 });
}
// numbered point: bold head + body
function point(s, x, y, w, n, head, body, o = {}) {
  numDot(s, x, y + 0.02, n, o.color || K.TEAL);
  const runs = [{ text: head, options: { bold: true, fontSize: o.hs || 17, color: o.hc || K.INK, breakLine: !!body } }];
  if (body) runs.push({ text: body, options: { fontSize: o.bs || 14.5, color: o.bc || K.INK } });
  s.addText(runs, { isTextBox: true, x: x + 0.6, y, w: w - 0.6, h: o.h || 0.85, valign: "top", margin: 0, paraSpaceAfter: 2 });
}
// white card with a teal top rule
function card(s, x, y, w, h, head, body, o = {}) {
  s.addShape("rect", { x, y, w, h, fill: { color: o.fill || K.WHITE }, line: { color: o.line || K.LINE, width: 0.75 }, objectName: "card " + head });
  s.addShape("rect", { x, y, w, h: 0.06, fill: { color: o.rule || K.TEAL }, line: { color: o.rule || K.TEAL }, objectName: "card rule" });
  const runs = [{ text: head, options: { bold: true, fontSize: o.hs || 16, color: o.hc || K.NAVY, breakLine: true } }];
  if (Array.isArray(body)) body.forEach((b, i) => runs.push({ text: b, options: { fontSize: o.bs || 13.5, color: K.INK, bullet: o.bullets === false ? false : { indent: 14 }, breakLine: i < body.length - 1 } }));
  else if (body) runs.push({ text: body, options: { fontSize: o.bs || 13.5, color: K.INK } });
  s.addText(runs, { isTextBox: true, x: x + 0.18, y: y + 0.16, w: w - 0.36, h: h - 0.26, valign: "top", margin: 0, paraSpaceAfter: 4 });
}
function chip(s, x, y, text, color = K.TEAL, w = 0.9) {
  s.addShape("roundRect", { x, y, w, h: 0.28, rectRadius: 0.06, fill: { color }, line: { color }, objectName: "chip " + text });
  s.addText(text, { isTextBox: true, x, y, w, h: 0.28, fontSize: 10.5, bold: true, color: K.WHITE, align: "center", valign: "middle", margin: 0 });
}
function stat(s, x, y, w, big, label, color = K.RED) {
  s.addText(big, { isTextBox: true, x, y, w, h: 0.9, fontSize: 46, bold: true, color, margin: 0, valign: "bottom" });
  s.addText(label, { isTextBox: true, x, y: y + 0.95, w, h: 0.9, fontSize: 13.5, color: K.INK, margin: 0, valign: "top" });
}
// equation image; height in inches = px/200*scale*0.72
function eq(s, name, x, y, scale = 1, o = {}) {
  const f = path.join(EQDIR, name + ".png");
  const { w, h } = imageSize(f);
  const W = (w / 200) * 0.62 * scale, H = (h / 200) * 0.62 * scale;
  s.addImage({ path: f, x: o.center ? x - W / 2 : x, y, w: W, h: H, altText: o.alt || "equation " + name });
  return { w: W, h: H };
}
// table in the storyline style; rows[0] header; cell may be {t, o}
function table(s, rows, o) {
  const fs = o.fs || 13;
  const hl = new Set(o.hl || []); // highlighted column indexes ("ours")
  const bLine = (pt) => [{ type: "none" }, { type: "none" }, { type: "solid", pt, color: K.LINE }, { type: "none" }];
  const mk = (c, i, j, head) => {
    const base = { fontSize: head ? fs - 0.5 : fs, bold: head, color: head ? K.NAVY : K.INK, align: j && !(o.left && o.left.includes(j)) ? "center" : "left", valign: "middle",
      fill: { color: head ? K.LIGHT : hl.has(j) ? K.MINT : K.CREAM }, border: bLine(head ? 1 : 0.6), margin: [0.03, 0.08, 0.03, 0.08] };
    if (c && typeof c === "object") return { text: String(c.t), options: Object.assign(base, c.o || {}) };
    return { text: String(c), options: base };
  };
  const data = rows.map((r, i) => r.map((c, j) => mk(c, i, j, i === 0)));
  s.addTable(data, Object.assign({ x: 0.75, w: 11.8, rowH: 0.34 }, o));
}
// helpers for coloured numbers
const f1 = (x) => (x === undefined || x === null || x < 0 || Number.isNaN(x) ? "–" : Number(x).toFixed(1));
function sizeCell(x, lo = 2, hi = 8.5) {
  if (x === undefined || x === null || x < 0) return { t: "–", o: { color: K.GRAY } };
  const bad = x > 10 || x < 1; const ok = x >= lo && x <= hi;
  return { t: f1(x), o: { color: bad ? K.RED : ok ? K.TEAL : K.AMBER, bold: bad || ok } };
}
function pCell(p, B = 999) {
  const t = p <= 1 / (B + 1) + 1e-9 ? "<0.001" : Number(p).toFixed(3);
  const color = p < 0.01 ? K.TEAL : p < 0.05 ? K.AMBER : K.GRAY;
  return { t, o: { color, bold: p < 0.05 } };
}
const AX = { catAxisLabelColor: K.INK, valAxisLabelColor: K.GRAY, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
  catAxisLabelFontSize: 12, valAxisLabelFontSize: 11, valGridLine: { color: "D9DEE5", size: 0.5 }, catGridLine: { style: "none" },
  dataLabelFontFace: "+mn-lt", dataLabelFontSize: 10, legendFontFace: "+mn-lt", legendFontSize: 12, titleFontFace: "+mn-lt",
  plotArea: { fill: { color: K.CREAM } } };

async function finish(deck, file) {
  const { applyTheme } = require(path.join(process.env.PPTX_SKILL, "scripts/apply_theme.js"));
  await deck.pres.writeFile({ fileName: file });
  await applyTheme(file, THEME);
  console.log("wrote", file);
}

// ----------------------------------------------------------------- data views
const ERR = ["iid", "ar03", "ar06", "ar09", "hetar", "ar06x", "ar2", "garch", "arma"];
const ERRL = { iid: "i.i.d.", ar03: "AR(1), ρ = 0.3", ar06: "AR(1), ρ = 0.6", ar09: "AR(1), ρ = 0.9", hetar: "Heterogeneous AR, ρᵢ ~ U(0, 0.8)",
  ar06x: "AR(0.6) + cross-sectional dependence", ar2: "AR(2), (0.5, 0.2)", garch: "AR(0.6) + GARCH(1,1)", arma: "ARMA(1,1), (0.6, 0.3)" };
const ERRS = { iid: "i.i.d.", ar03: "AR .3", ar06: "AR .6", ar09: "AR .9", hetar: "het. AR", ar06x: "AR .6 + cross", ar2: "AR(2)", garch: "AR .6 + GARCH", arma: "ARMA" };
const size = (N, T, e) => D.size_all.find((r) => r.N === N && r.T === T && r.error === e);
const boot = (e) => D.boot.find((r) => r.error === e) || {};
const pow = (alt, e, b, N) => D.power.find((r) => r.alt === alt && r.error === e && Math.abs(r.b - b) < 1e-9 && r.N === N);
const yld = (sc, ds) => D.yield.find((r) => r.scenario === sc && r.dataset === ds) || {};
const emp = (sample, r, lag = "aic6", h = 2) => D.emp.find((x) => x.sample === sample && x.r === r && x.lag === lag && x.hmult === h);

module.exports = { K, THEME, D, newDeck, titleSlide, section, divider, content, txt, takeaway, numDot, point, card, chip, stat, eq, table,
  f1, sizeCell, pCell, AX, finish, ERR, ERRL, ERRS, size, boot, pow, yld, emp };

// ----------------------------------------------------------------- literature slides (shared by both decks)
function relatedWork(deck, kicker) {
  const s = content(deck, kicker, "Closest papers: Su–Wang, Fu–Hong–Wang, and Peng–Su–Yan",
    "Three tests of constant loadings against breaks or smooth change, and how each treats serial correlation",
    "Su & Wang (2017 JoE; 2020 ET); Fu, Hong & Wang (2023 JoE 233(1), 302–331); Peng, Su & Yan (2025 JoE 251, 106042; arXiv 2406.00941).");
  const Y = { t: "Yes", o: { color: K.TEAL, bold: true } }, Nn = { t: "No", o: { color: K.RED, bold: true } };
  const rows = [["", "Su–Wang (2017, 2020)", "Fu–Hong–Wang (2023)", "Peng–Su–Yan (2025)", "This paper"],
    ["Statistic", "Local vs global PCA fit (kernel, L2)", "Fourier transform of factor-weighted residuals (no smoothing)", "Kernel-weighted cross-products of PCA residuals, summed over series", "Local vs global GLS fit on AR-whitened data (kernel, L2)"],
    ["Serially correlated errors", Nn, Nn, { t: "Yes: unknown form, HAC variance", o: { color: K.TEAL, bold: true } }, { t: "Yes: AR(pᵢ), modelled by GLS", o: { color: K.TEAL, bold: true } }],
    ["Local power rate", "T^(−½) N^(−¼) h^(−¼)", "(NT)^(−½)", "(NT)^(−½) h^(−¼) if E fₜ ≠ 0; N^(−½) h^(¼) if E fₜ = 0", "T^(−½) N^(−¼) h^(−¼), times a GLS gain"],
    ["Critical values", "N(0,1); Gaussian bootstrap (independent over time)", "Asymptotic", "N(0,1), or simulated from an i.i.d. Gaussian design", "N(0,1), or wild sieve bootstrap on the data"],
    ["Size with AR errors", { t: "82–93% (AR 0.2, PSY's design); 100% (AR 0.6, ours)", o: { color: K.RED, bold: true } }, { t: "8–10% (AR 0.2, PSY's design)", o: { color: K.AMBER, bold: true } }, { t: "≈ 6% (AR 0.2)", o: { color: K.TEAL, bold: true } }, { t: "2.4–7.4% (asymptotic), 3–6.5% (bootstrap)", o: { color: K.TEAL, bold: true } }],
  ];
  table(s, rows, { y: 1.8, colW: [2.1, 2.4, 2.35, 2.55, 2.4], fs: 12, rowH: 0.62, hl: [4], left: [1, 2, 3, 4] });
  takeaway(s, "Peng–Su–Yan is the direct competitor: it also fixes Su–Wang's size problem, by robustifying rather than modelling the errors.", 6.25);
  s.addNotes("PSY numbers from their Table 1 (N = 50, T = 200, AR(0.2) errors): SW 0.82-0.93, FHW 0.08-0.10, PSY about 0.06. PSY Section 3.3: neither Su-Wang (2017, 2020) nor FHW (2023) allows serial dependence. PSY's fast rate needs E f_t != 0 (Theorem 3); otherwise Proposition 2 with a slower rate.");
  return s;
}
function positioning(deck, kicker) {
  const s = content(deck, kicker, "How our paper differs from Peng–Su–Yan and Fu–Hong–Wang",
    "Four points of difference, and where Peng–Su–Yan is stronger", "Theorem 2 (GLS gain); Section 2 (Su–Wang nested); Theorem 4 (bootstrap); Section 5 (application). PSY: Theorem 3 and Proposition 2.");
  const cards = [
    ["1  A direct extension of Su–Wang", "Same model, null, statistic and local rate; nests Su–Wang when ρᵢ = 0. Prop. 1 explains analytically why Su–Wang fails; Peng–Su–Yan show it only in simulations."],
    ["2  Model the persistence, gain power", "GLS whitening raises the noncentrality by (1 + ρ² − 2ρφ)/(1 − ρ²): ×2.1 for AR(0.6) errors with serially uncorrelated factors. A HAC-robust test leaves this gain unused."],
    ["3  Sees changes that cancel across series", "We sum squared local–global gaps series by series. PSY's leading term aggregates residuals over series first and needs E fₜ ≠ 0; with demeaned data (E fₜ = 0) its rate drops to N^(−½) h^(¼)."],
    ["4  Built for small-N panels like yields", "Wild sieve bootstrap that redoes every step; designs calibrated to Treasury panels with N = 8–17; an application to four Treasury data sets."],
  ];
  cards.forEach((c, k) => card(s, 0.75 + k * 2.99, 1.85, 2.82, 3.35, c[0], c[1], { bs: 13.5, hs: 15.5 }));
  s.addShape("rect", { x: 0.75, y: 5.35, w: 11.8, h: 0.72, fill: { color: K.LIGHT }, line: { color: K.LIGHT }, objectName: "psy stronger" });
  txt(s, [{ text: "Where Peng–Su–Yan is stronger: ", options: { bold: true, color: K.NAVY } },
    { text: "serial dependence of unknown form (we assume finite AR, so ARMA and measurement error over-reject), and a faster rate in N when E fₜ ≠ 0. Next: add PSY and FHW to our Monte Carlo (running) to measure the trade-off." }],
    { x: 0.9, y: 5.4, w: 11.55, h: 0.62, fontSize: 13, valign: "middle" });
  takeaway(s, "Our niche: a Su–Wang test that keeps its power by modelling the persistence, with small-N inference for yields.", 6.3);
  return s;
}
module.exports.relatedWork = relatedWork;
module.exports.positioning = positioning;
