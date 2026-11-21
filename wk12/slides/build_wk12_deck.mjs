import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { Presentation, PresentationFile } from "@oai/artifact-tool";

const root = process.cwd();
const skillDir = process.env.PRESENTATIONS_SKILL_DIR;
const buildDir = path.join(root, "wk12", ".slide-build");
const outputDir = path.join(root, "wk12", "slides");
const finalPath = path.join(outputDir, "Week12_Serial_Dependence_Update.pptx");
const pythonExecutable = process.env.RUNTIME_PYTHON;
if (!skillDir || !pythonExecutable) throw new Error("Set PRESENTATIONS_SKILL_DIR and RUNTIME_PYTHON");
const C = { paper: "#F7F5F0", navy: "#17264B", teal: "#0C7772", grey: "#586477", light: "#DCE2E5", red: "#A33C2E" };
const font = "Microsoft YaHei";
const W = 1280, H = 720;
const deck = Presentation.create({ slideSize: { width: W, height: H } });

function text(slide, value, x, y, w, h, size = 24, color = C.navy, bold = false, align = "left") {
  const box = slide.shapes.add({
    geometry: "textbox",
    position: { left: x, top: y, width: w, height: h },
    fill: "none",
    line: { style: "solid", fill: "none", width: 0 },
  });
  box.text = value;
  box.text.style = { typeface: font, fontSize: size, color, bold, alignment: align,
                     verticalAlignment: "middle", wrap: "square", autoFit: "none", insets: 0 };
  return box;
}

function base(title, number, notes = "") {
  const slide = deck.slides.add();
  slide.background.fill = C.paper;
  text(slide, title, 64, 43, 1130, 70, 39, C.navy, true);
  text(slide, `${number} / 8`, 1140, 663, 80, 25, 14, C.grey, false, "right");
  slide.speakerNotes.text = notes;
  return slide;
}

// 1. Main result
{
  const s = base("收益率曲线检验：残差自相关之后", 1,
    "Local sources: wk12/ADVISOR_BRIEF_ZH.md; wk12/RESEARCH_LOG_ZH.md. The candidate is not the Su–Wang statistic.");
  text(s, "Week 12 · JKV 17 个期限与 Treasury 8 个期限", 68, 145, 1100, 55, 26, C.grey);
  text(s, "我们找到了一个有条件的 size / power 改善", 68, 278, 1120, 92, 39, C.teal, true);
  text(s, "关键前提：前期稳定，误差的波动和跨期限相关也稳定。", 68, 389, 1090, 100, 30, C.navy);
  text(s, "真实数据的拒绝目前仍不能直接解释为载荷断点。", 68, 543, 1090, 67, 27, C.red, true);
}

// 2. Scientific question
{
  const s = base("先分清两个问题", 2,
    "Local source: wk12/RESEARCH_LOG_ZH.md §1. A post-break fourth factor is a rank-adequacy alternative, not proof of loading change conditional on rank four.");
  text(s, "三因子够不够？", 70, 178, 500, 60, 34, C.teal, true);
  text(s, "后半段加入第四因子", 70, 258, 500, 55, 27);
  text(s, "3 → 4", 70, 350, 470, 95, 54, C.navy, true);
  text(s, "固定因子数后，载荷变了吗？", 646, 178, 560, 65, 31, C.teal, true);
  text(s, "同样三个因子，期限载荷改变", 646, 258, 560, 65, 25);
  text(s, "Λ₍前₎ → Λ₍后₎", 646, 350, 560, 95, 45, C.navy, true);
  text(s, "这两种备择分别报告 power，不能把前者当成后者的证据。", 70, 548, 1120, 73, 25, C.grey);
}

// 3. Initial good result
{
  const s = base("独立误差下，原 size / power 很好", 3,
    "Local source: Week 9 results summarized in wk12/ADVISOR_BRIEF_ZH.md. JKV17. Nominal 5%. Power refers to a baseline-strength planted fourth factor, not the half-strength candidate on slide 6.");
  text(s, "无断点 · size", 76, 175, 500, 43, 25, C.grey);
  text(s, "3.8%", 74, 225, 500, 120, 78, C.teal, true);
  text(s, "加入强第四因子 · power", 654, 175, 530, 43, 25, C.grey);
  text(s, "接近 100%", 652, 225, 550, 120, 67, C.teal, true);
  text(s, "含义：在“逐月独立误差”这个模拟里，检验少误报、能检出。", 76, 427, 1095, 95, 28);
  text(s, "它还不能保证真实收益率数据上的拒绝可信。", 76, 556, 1095, 61, 26, C.red, true);
}

// 4. Serial dependence
{
  const s = base("真实残差会连续几个月偏高或偏低", 4,
    "Local sources: wk12/results/real_ar_diagnostic.csv; wk12/RESEARCH_LOG_ZH.md §3. AR(0.3) no-break stress result is from Week 9/10 original iid-month bootstrap, not the new candidate.");
  text(s, "三因子残差的一阶自相关中位数", 70, 156, 1080, 47, 27, C.grey);
  text(s, "JKV  0.61", 70, 218, 490, 100, 58, C.navy, true);
  text(s, "Treasury  0.69", 640, 218, 550, 100, 58, C.navy, true);
  text(s, "压力测试：没有断点，只让误差具有 AR(0.3)", 70, 394, 1110, 66, 29);
  text(s, "原独立月份 bootstrap 几乎每次都拒绝", 70, 470, 1130, 80, 37, C.red, true);
  text(s, "问题是“误报”，不是检不出真正的变化。", 70, 583, 1100, 45, 24, C.grey);
}

// 5. What we did
{
  const s = base("解决路线：先拟合，再校准", 5,
    "Local sources: wk11 bandwidth diagnostics; wk12/joint_forecast_fit.py; wk12/RESEARCH_LOG_ZH.md §§1,3,7. Narrower h lowers residual AR but leaves only ~14 effective observations. AR1 improves holdout MSE modestly; AR2-3 add no stable gain.");
  text(s, "1", 76, 165, 60, 53, 37, C.teal, true);
  text(s, "检查三/四因子与 bandwidth", 145, 160, 1000, 58, 30, C.navy, true);
  text(s, "窄带宽可降低残差相关，但局部有效样本变短。", 145, 220, 1000, 54, 23, C.grey);
  text(s, "2", 76, 304, 60, 53, 37, C.teal, true);
  text(s, "拟合残差 AR(1)–AR(3)", 145, 300, 1000, 58, 30, C.navy, true);
  text(s, "AR(1) 有一定预测改善；再加阶数没有稳定收益。", 145, 359, 1000, 54, 23, C.grey);
  text(s, "3", 76, 443, 60, 53, 37, C.teal, true);
  text(s, "重做整套 bootstrap 的 size / power", 145, 439, 1000, 58, 30, C.navy, true);
  text(s, "无变化、加因子、改载荷、只改噪音：四类情景分别核验。", 145, 500, 1000, 76, 23, C.grey);
}

// 6. Candidate and numbers
{
  const s = base("有条件的改善：后半段新增曲率", 6,
    "Local source: wk12/results/ns_shape_refined_summary_start1000.csv, 500 panels/cell, B=199, nominal 5%. Half-strength fourth factor; prespecified first 120 months stable; AR-aware bootstrap. Volatility-shift stress source: wk12/results/ns_shape_refined_volshift_summary.csv, 100 panels/cell. Not a direct numerical comparison with the original Su–Wang test.");
  text(s, "前期拟合三因子与 AR 噪音；后半段只找第四曲率，避免把新信号当噪音。", 68, 143, 1115, 84, 25, C.grey);
  text(s, "数据", 70, 264, 235, 42, 23, C.grey, true);
  text(s, "AR", 325, 264, 180, 42, 23, C.grey, true);
  text(s, "无变化 size", 535, 264, 280, 42, 23, C.grey, true);
  text(s, "半强度 power", 846, 264, 330, 42, 23, C.grey, true);
  const rows = [
    ["JKV", "0.3", "4.0%", "90.4%"],
    ["JKV", "0.6", "4.8%", "73.4%"],
    ["Treasury", "0.3", "5.4%", "72.6%"],
    ["Treasury", "0.6", "5.6%", "58.4%"],
  ];
  rows.forEach((r, i) => {
    const y = 321 + i * 54;
    text(s, r[0], 70, y, 235, 44, 24);
    text(s, r[1], 325, y, 180, 44, 24);
    text(s, r[2], 535, y, 280, 44, 27, C.teal, true);
    text(s, r[3], 846, y, 330, 44, 27, C.teal, true);
  });
  text(s, "限制：只把后半段噪音波动放大 1.5 倍，也会有 93%–99% 的拒绝。", 68, 571, 1130, 76, 24, C.red, true);
}

// 7. Literature
{
  const s = base("文献给出的三条线索", 7,
    "Sources: Diebold & Li (2006), https://elearning.unito.it/sme/pluginfile.php/473145/course/section/81686/DieboldLi_JoE06.pdf ; Hamilton & Wu (2014), https://www.sciencedirect.com/science/article/abs/pii/S0304407613001887 ; Su & Wang (2017), https://ink.library.smu.edu.sg/context/soe_research/article/2778/viewcontent/Time_VaryingFactorModels_JoE2017_Su_Wang.pdf ; Breitung & Eickmeier (2011), https://doi.org/10.1016/J.JECONOM.2010.11.008 . Local interpretation in wk12/RESEARCH_LOG_ZH.md.");
  text(s, "收益率的三因子模型", 70, 146, 520, 50, 28, C.teal, true);
  text(s, "Diebold–Li (2006)：水平、斜率、曲率；给因子建 AR 动态。", 70, 206, 1100, 62, 23);
  text(s, "Hamilton–Wu (2014)：收益率模型的测量/设定误差可能有时间相关。", 70, 277, 1100, 75, 23);
  text(s, "检验结构变化", 70, 393, 520, 50, 28, C.teal, true);
  text(s, "Su–Wang (2017)：检验固定与时变载荷；是我们的原方法参照。", 70, 452, 1100, 62, 23);
  text(s, "Breitung–Eickmeier (2011)：提出允许误差序列相关的断点 LM 检验。", 70, 520, 1100, 73, 23);
  text(s, "这些论文不替代我们在 N = 8 / 17 下的 size / power 验证。", 70, 618, 1100, 42, 21, C.grey);
}

// 8. Takeaway
{
  const s = base("结论：先明确误差假设，再解释拒绝", 8,
    "Local sources: wk12/ADVISOR_BRIEF_ZH.md; wk12/RESEARCH_LOG_ZH.md §7. Exact observational equivalence when the error may include an unrestricted new common component. This is an identification limit, not a numerical failure of a particular bootstrap.");
  text(s, "我们可以说", 72, 162, 310, 55, 29, C.teal, true);
  text(s, "在预先稳定的基准期和稳定误差条件下，size / power 明显改善。", 72, 222, 1110, 76, 28);
  text(s, "我们还不能说", 72, 340, 380, 55, 29, C.red, true);
  text(s, "真实数据的拒绝已经识别出新增因子或载荷断点。", 72, 399, 1110, 76, 28);
  text(s, "请导师决定：能否合理限制误差波动和跨期限相关的变化？", 72, 551, 1110, 75, 27, C.navy, true);
}

await fs.mkdir(buildDir, { recursive: true });
await fs.mkdir(outputDir, { recursive: true });
for (const [i, slide] of deck.slides.items.entries()) {
  const png = await deck.export({ slide, format: "png", scale: 1 });
  await fs.writeFile(path.join(buildDir, `slide-${String(i + 1).padStart(2, "0")}.png`),
                     new Uint8Array(await png.arrayBuffer()));
}
const { finalizePresentation } = await import(pathToFileURL(path.join(skillDir, "container_tools/artifact_tool_utils.mjs")).href);
const candidatePath = path.join(buildDir, "candidate.pptx");
await (await PresentationFile.exportPptx(deck)).save(candidatePath);
const receipt = path.join(buildDir, "validation-v2.json");
const result = await finalizePresentation({
  workspaceDir: root,
  candidatePath,
  finalPath,
  pythonExecutable,
  integrityValidatorPath: path.join(skillDir, "container_tools/inspect_presentation_package_integrity.py"),
  layoutValidatorPath: path.join(skillDir, "container_tools/inspect_presentation_layout_geometry.py"),
  layoutArgs: ["--expected-slide-size-emu", "12192000,6858000", "--validate-heading-fit"],
  explicitTotalSlideCount: 8,
  fontPolicy: { basis: "design", families: [font] },
  verifyArtifactToolImport: true,
  receiptPath: receipt,
});
console.log(JSON.stringify({ finalPath, receipt, result }, null, 2));
