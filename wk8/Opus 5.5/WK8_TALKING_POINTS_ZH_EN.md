# 讲稿：国债收益率曲线的因子载荷是否随时间变化
# Talking points: do Treasury factor loadings change over time?

对应 `wk8/treasury_pca.pptx`：主线第 1–25 页，每周进展第 26–41 页（第 7 周 27–34，第 8 周 35–41），附录 A1–A14（页码和第七周相同）。**A 部分是本周汇报**，每周替换；**B 部分是项目主体**（项目、概念、逐页讲稿、时间轴），每周在上面精进。本周所有数字见 `wk8/results/`（`scan_compare_counts.csv`、`fullsize_summary.csv`、`sim_summary.csv`、`full_sample_levels.csv`）和 `treasury_curve_research_wk8.ipynb`；计划见 `wk8/docs/WK8_WORK_PLAN_ZH_EN.md`。本稿已按 10 月 22 日的三项独立审查（方法、代码、数字）修订。
Matches `wk8/treasury_pca.pptx`: main story slides 1–25, weekly progress slides 26–41 (week 7 on 27–34, week 8 on 35–41), appendix A1–A14. **Part A is this week's report**; **Part B is the project body**. Numbers: `wk8/results/` and the notebook; plan: `wk8/docs/WK8_WORK_PLAN_ZH_EN.md`. Revised after three independent reviews (method, code, numbers) on 22 October.

---

# 汇报纪要（简版）/ Week 8 in brief

1. **断点扫描改用和全样本一样的带宽**（JKV 71 个月、财政部 85 个月，每个窗口固定）。窗口比带宽短时，按您说的用 boundary kernel；论文里两个边界区不会重叠，我们两边同时截断、重新归一化，不重叠时和论文完全一样。结果断点没有变少，反而从 27 个变成 31 个。同一个 d 下只有 3 个和原来相差 3 个月以内，正文里的 d=4 日期也移动了 18–19 个月。其中 10 个日期是 60 个月的最小窗口定出来的（带宽固定后，窗口缩短几个月 p 几乎不变），不是数据定的。所以全样本带宽也定不出日期。另外先更正一句：第 29 页的 0.342 是 p 值，带宽越小越容易拒绝，上次是我读反了。
2. **全样本检验的 size。** 按论文的设计（500 个 Svensson 假数据，B=200），JKV 和财政部各校准一套，在 1%、5%、10% 下都没有过度拒绝，JKV 三因子还明显偏保守；power 在 1% 时是 97–100%。但这个结论还不算硬：假数据的噪声是独立的，正好就是 bootstrap 自己假设的模型，而真实残差的一阶自相关有 0.5–0.7，这一点还没验证。
3. **扫描在三个水平下的误报。** 没有断点的假数据上，扫描报出断点的比例是：1% 时 3–14%，5% 时 24–42%，10% 时 45–60%。同样数据上全样本检验只有 0–8%。扫描对几百个窗口逐个检验，误报会累积；水平越高断点报得越早，但在真实断点之前误报的比例也从 2–3% 涨到 35–38%。

**结论**：论文主线放全样本检验，它在 bootstrap 假设下不过度拒绝，power 也高。断点扫描只能作辅助，用 1%，日期按时期读。

**请您定四件事**：① 主线用全样本检验、扫描作加分项？② 要不要用带自相关的噪声重做 size 检查？③ 扫描的最小窗口改成 2 倍带宽（JKV 143、财政部 169 个月），保证 h ≤ ½？④ 全样本检验用 5%、扫描用 1%？

---

# 本周三件事（汇报主线）/ This week in three points

**开场**：上次的要求都做完了；先更正一个口误（第 29 页的数字是 p 值）；断点结果和预期不一样，要重点讲；最后四个问题请您定。
**Opening**: last meeting's requests are done; first a correction (slide 29 shows p-values); the break result is not what we expected and is the main item; four questions at the end.

**1. 全样本带宽扫描：断点没有变少 / Full-sample bandwidth: the breaks do not fall**（第 36–38 页 / slides 36–38）
- 规则：每个窗口固定 T·h（JKV 71.4、财政部 84.5 个月），边界用截断再归一化的 boundary kernel；其他（999 + 9,999 次、1%、60/60、后退）不变，新结果都是新文件。
  Rule: a fixed T·h in every window (71.4 / 84.5 months), the cut-and-normalise boundary kernel; everything else unchanged, new files only.
- 结果：27 → 31 个断点，同一个 d 下只有 3 个和原来相差 3 个月以内；正文 d=4 日期移动 18–19 个月。
  Result: 27 → 31 breaks, only 3 within 3 months of an old one at the same d; the main-story d = 4 dates move by 18–19 months.
- 来源：短窗口是扫描设计造成的（旧 25/27、新 28/31 都在比 2·T·h 短的窗口里）；全样本带宽下 10 个日期靠后退定、窗口都在 49–59 个月，是最小窗口定的。
  Source: short windows come from the scan design (25/27 old, 28/31 new); 10 new dates come from retreating to 49–59-month windows, set by the minimum window.

**2. 全样本检验在独立噪声下不过度拒绝 / The full-sample test does not over-reject with i.i.d. noise**（第 39 页 / slide 39）
- 500 次、B=200、p\*：没有一格显著高于名义水平，JKV 三因子明显偏保守；power 97–100%。局限：真实残差有自相关（0.5–0.7），这一点还没检查。
  500 runs, B = 200, p\*: no cell significantly above nominal, JKV 3-factor clearly conservative; power 97–100%. Caveat: real residuals are autocorrelated (0.5–0.7), not yet checked.

**3. 扫描的误报随 α 放大 / The scan's false alarms grow with α**（第 40 页 / slide 40）
- 1%：3–14%；5%：24–42%；10%：45–60%。全样本检验同样数据上 0–8%，不超过 α。所以扫描只用 1%。
  1%: 3–14%; 5%: 24–42%; 10%: 45–60%; the full test 0–8% on the same data, never above α. So the scan stays at 1%.

---

# A. 第 8 周汇报 / Week 8 report

### A0. 今天怎么讲（一页）/ Today in one page

1. 第 35 页过一遍整周（2 分钟），开头先更正第 29 页的 p 值。
   Slide 35 for the whole week (2 minutes), opening with the slide-29 p-value correction.
2. 第 36 页：规则和 boundary kernel（2 分钟；老师说"论文有 boundary kernel，没问题"，这里说清楚论文没有重叠的情况、我们怎么处理）。
   Slide 36: the rule and the boundary kernel (2 minutes).
3. 第 37–38 页：断点没有变少，很多日期是最小窗口定的（4 分钟，本周重点）。
   Slides 37–38: the breaks do not fall, many dates are set by the minimum window (4 minutes; the main item).
4. 第 39 页：全样本检验在独立噪声下不过度拒绝，并主动说明残差自相关的局限（3 分钟）——这条进了正文结论⑤。
   Slide 39: no over-rejection with i.i.d. noise, stating the autocorrelation caveat (3 minutes) — now main conclusion ⑤.
5. 第 40 页：扫描的误报随 α 放大（2 分钟）。
   Slide 40: the scan's false alarms grow with α (2 minutes).
6. 第 41 页：四个问题（剩下的时间）。
   Slide 41: four questions (the rest of the time).

### A1. 逐页讲法 / What to say, slide by slide

见 B3 的"第 8 周进展"（第 35–41 页）。
See "Week 8 progress" in B3 (slides 35–41).

### A2. 这周做了什么 / What I did

- 断点扫描加了"全样本带宽"模式（每个窗口固定全样本的 T·h），重扫两套数据 d=3、4、5（6 个扫描，999 + 9,999 次，1%）。
  Added a full-sample-bandwidth mode to the scan and rescanned both data sets at d = 3, 4, 5.
- 查论文的 boundary kernel，实现两边截断归一化（`wk8/scripts/wk4_common.py`），加测试：不重叠时和原来逐位相同，重叠时权重加起来为 1；第七周的扫描原样复现。
  Implemented the two-sided cut-and-normalise boundary kernel with tests; the week-7 scan reproduces exactly.
- 全样本检验的 size/power：Svensson 假数据，两套校准，500 次、B=200（论文的设计），一次读出 1%、5%、10%。
  Full-sample size and power in the paper's design, both calibrations, at 1, 5 and 10%.
- 扫描仿真：两套校准 × 无断点三因子/无断点四因子/有断点 × 1%、5%、10%，每格 100 次，检验和真实数据完全一样。
  Scan simulations: both calibrations × three setups × three levels, 100 runs per cell, exactly the real-data test.
- 提速（结果完全相同）：三个水平共享同一个窗口的 bootstrap 抽样（窗口和种子相同，只是停止点不同），所有任务放进一个队列；144 个"窗口×水平×顺序"组合逐个核对完全相同，旧方法已跑完的 258 次重复逐条一致；实测同一任务快约 1.6 倍（496 秒 → 308 秒）。
  Speed-up with identical results: 144 window × level × order cases identical, all 258 earlier replications reproduced; measured about 1.6× faster on one task (496 s → 308 s).
- 三项独立审查（方法、代码、数字）后修订：第 38 页的解释改成两种带宽同口径比较；"size 对"改成"在独立噪声下不过度拒绝"并说明残差自相关；"全样本检验 0–5%"改为 0–8%；"多数偏保守"改为"JKV 三因子明显偏保守"；补充 d=4 检出率、重复之间共用 bootstrap 种子等局限。数字本身都核对无误。
  Revised after three independent reviews: slide 38 compares both bandwidths on the same footing; "right size" became "no over-rejection with i.i.d. noise" with the autocorrelation caveat; 0–5% corrected to 0–8%; added the d = 4 detection rates and the shared-seed caveat. All numbers verified.

### A3. 和上周相比改了什么 / What changed since last week

- 更正：会上我把第 29 页的数字当成"比例"，其实是 p 值；第 29 页副标题已写明。
  Correction: slide 29's cells are p-values; the subtitle now says so.
- 正文第 25 页结论⑤改为：论文的 bootstrap 在我们的 N 下 size 接近名义水平，并且在按两条曲线校准的假数据上（独立噪声）全样本检验在 1%、5%、10% 下不过度拒绝（第 39 页）。原来关于 Table 3 的那句移到附录 A8–A11 的讲法里。
  Main slide 25, conclusion ⑤: adds the week-8 result with the i.i.d.-noise qualifier; the Table 3 sentence lives on in appendix A8–A11.
- 正文第 16、23、25 页讲稿加了第八周补充（断点又变了、正文 d=4 日期移动 18–19 个月；size 检查用的是独立噪声）。
  Notes on main slides 16, 23 and 25 gained week-8 additions.
- 第七周的结果一个都没改；第八周所有结果都是 `wk8/results/` 里的新文件。
  No week-7 result changed; week 8 adds new files only.

### A4. 会议要求与完成情况 / Meeting requests and status

| 会上的要求 / Request | 状态 / Status | 页 / Slides |
|---|---|---|
| 扫描用和全样本一样的带宽 / Scan with the full-sample bandwidth | 完成；断点没有变少（27 → 31），10 个日期由最小窗口定 / Done; breaks do not fall | 36–38 |
| 窗口比带宽短时用 boundary kernel / Boundary kernel for short windows | 完成，两边截断归一化 / Done, two-sided renormalisation | 36 |
| 只用 Svensson，1%、5%、10% 都做，看 size / Svensson only, 1/5/10%, size | 完成：全样本检验在独立噪声下不过度拒绝；扫描误报随 α 放大 / Done | 39–40 |
| 两个数据集都做 / Both data sets | 所有实验都做了 / Every experiment | 37–40 |
| （更正）0.342 是 p 值 / (Correction) 0.342 is a p-value | 已更正 / Corrected | 29 |

### A5. 请老师决定 / Decisions for the advisor（第 41 页 / slide 41）

1. 论文主线用全样本检验，扫描作为加分项，两种带宽都报告？
   Main result = the full-sample test, the scan a plus under both bandwidths?
2. 用和真实数据一样的残差自相关（一阶 0.5–0.7）重做 size 检查？（我提出的，没跑。）
   Redo the size check with autocorrelated noise at the real lag-1? (My suggestion, not run.)
3. 扫描若用全样本带宽，最小窗口设成 2·T·h（JKV 143、财政部 169 个月）保证 h≤½？（我提出的，没跑。）
   A 2·T·h minimum window so h ≤ ½? (My suggestion, not run.)
4. 水平：全样本检验 5%、扫描 1%？
   Levels: the full-sample test at 5%, the scan at 1%?

### A6. 需要主动说明的局限 / Caveats to state

- **最重要**：size 检查的噪声是独立同分布的，正是 bootstrap 自己假设的模型；真实残差一阶自相关 0.5–0.7。所以只能说"在 bootstrap 假设成立时不过度拒绝"。论文理论也假设误差是鞅差（假设 A.7）。
  **Most important**: the size check uses i.i.d. noise, the bootstrap's own model; real residuals have lag-1 autocorrelation 0.5–0.7. So it shows no over-rejection under the bootstrap's assumptions only.
- h≥½（甚至 >1）在论文理论之外（论文假设 h→0）；截断归一化只处理了核权重，方差项里的卷积核和 √h 仍是论文的内部形式。所以不同窗口的 J 值不能直接比大小，只看 bootstrap p 值。h≥½ 时单个窗口检验的 size 没有单独测过。
  h ≥ ½ is outside the theory; only the kernel weights are renormalised, so J levels are not comparable across windows (only bootstrap p-values are); single-window size at h ≥ ½ was not measured.
- 全样本 size 实验用论文的设计（B=200、p\*），和真实数据的 9,999 次、加一 p 值不完全一样；DGP 是按收益率曲线校准的 Svensson，不能和论文 Table 3 逐格比较。
  The size study uses the paper's design, not the real data's 9,999 draws and add-one p; not comparable cell by cell with Table 3.
- 扫描仿真每格 100 次：比例在 5% 附近标准误约 2 个百分点，10% 附近约 3 个，50% 附近约 5 个。各次重复之间同一个窗口用的是同一个 bootstrap 种子（第六周起的写法），所以重复之间不完全独立，标准误略偏乐观，影响很小。
  100 runs per scan cell (s.e. 2–5 points); replications reuse the same bootstrap seed for a given window (since week 6), so they are not fully independent; small effect.
- 财政部校准的仿真用 T=480（真实是 540），所以全样本带宽是 76.9 个月，不是 84.5，前向窗口也少约 60 个，可能低估真实扫描的误报。
  Treasury-calibrated simulations use T = 480: T·h 76.9 instead of 84.5 and about 60 fewer windows, likely understating the real scan's false alarms.
- d=4 的检出很弱：1% 时三年内只找到 20%（JKV）和 2%（财政部），中位延迟 78 和 93 个月；而且 d=4 也会因为噪声方差变化而拒绝（第 31 页），所以正文第③条的 d=4 日期要谨慎读。
  d = 4 detection is weak (20% / 2% within three years at 1%; delays 78 / 93 months), and d = 4 also reacts to noise-variance changes.

### A7. 可能被问到 / Likely questions

- **"为什么用全样本带宽断点反而多了？"** 没有变少的原因不在"窗口短"本身（两种带宽都大多在短窗口找到断点），而在于 T·h 固定后，窗口缩短几个月 p 几乎不变：第一个 60 个月窗口一拒绝，后退就停在 49–59 个月，于是每段几乎都在五六年后定出一个断点。10 个日期就是这样定的，是最小窗口决定的，不是数据决定的。
  "Why more breaks with the full-sample bandwidth?" Not because windows are short (both rules find most breaks in short windows), but because with T·h fixed p barely changes as the window shrinks: retreat stops at 49–59 months, so 10 dates are set by the minimum window.
- **"是不是检验在这种情况下过度拒绝？"** 在独立噪声的模拟里，1% 时全样本带宽扫描的误报是 JKV 3–7%，接近第七周逐窗口带宽的 4–5%；财政部校准 d=4 是 14%，偏高（第七周没有财政部的对照）。真实数据还有残差自相关，模拟没有覆盖，所以不能排除。
  "Does it over-reject there?" With i.i.d. noise the JKV 1% false alarms (3–7%) are close to week 7's (4–5%); Treasury d = 4 is high (14%); real autocorrelation is not covered.
- **"size 偏保守、不超过名义水平，是不是说明拒绝可信？"** 只能说在独立噪声下检验不会过度拒绝。真实残差有自相关，这正是要不要重做 size 检查（问题 2）的原因。
  "Does the size result make the rejections credible?" Only under i.i.d. noise; real residuals are autocorrelated, hence question 2.
- **"为什么扫描在 5% 时误报这么多？"** 扫描沿时间对几百个窗口检验，任何一个拒绝就算断点，每个窗口的错误会累积；1% 时还在 3–14%。
  "Why so many false alarms at 5%?" Hundreds of window tests, any rejection counts; errors accumulate.
- **"boundary kernel 你是怎么做的？"** 论文的公式是把核函数除以它在样本内那部分的面积，只截断一边；两个边界区重叠时我们两边同时截断，是同一个公式的推广，不重叠时和论文完全一样。
  "How is the boundary kernel done?" The paper's formula truncated on both sides; identical to the paper without overlap.
- **"'和全样本一样的带宽'你理解成月数，不是 h？"** 是的，固定 T·h（月数）。老师会上说"低于带宽也没问题"、"会相对比较大"、"断点会少很多"，都只有按月数理解才成立（固定 h=0.149 在 60 个月的窗口里只有 9 个月，反而更窄）。请老师确认一句。
  "Same bandwidth in months, not h?" Yes, fixed T·h; the meeting's remarks only make sense that way (a fixed h = 0.149 would be narrower). Please confirm.

---

# B. 项目主体（每周精进）/ Project body (refined weekly)

## B1. 项目一页看懂 / The project on one page

- **问题**：因子模型把整条收益率曲线压缩成几个共同因子（水平、斜率、曲率…），并通常假设每个期限对因子的敏感度（载荷）永远不变。这个假设在美国国债上成立吗？
  **Question**: Factor models compress the yield curve into a few common factors (level, slope, curvature…) and usually assume each maturity's sensitivity to them (its loading) never changes. Does that hold for U.S. Treasuries?
- **方法**：用 Su & Wang (2017) 的检验。先用全样本拟合一组固定载荷（全局 PCA），再让载荷随时间平滑变化、在每个月附近单独拟合（局部 PCA）；两者的差距如果大到噪声解释不了，就拒绝“载荷固定”。
  **Method**: The Su & Wang (2017) test. Fit one set of fixed loadings on the whole sample (global PCA), then let the loadings vary smoothly and refit around each month (local PCA); if the gap is too large to be noise, reject fixed loadings.
- **数据**：JKV（1970–2009，17 个期限，零息收益率）和财政部官方曲线（1981–2026，8 个期限，par 收益率），两套分开检验，不合并。对照断点用的宏观数据（联邦基金利率、CPI、失业率）来自 FRED，只用来画图，不进检验。
  **Data**: JKV (1970–2009, 17 maturities, zero-coupon yields) and the official Treasury curve (1981–2026, 8 maturities, par yields), tested separately, never pooled. The macro series used to read the breaks (Fed funds rate, CPI, unemployment) come from FRED and are only plotted, never tested.
- **结论 1**：财政部数据在 3、4、5 个因子下都拒绝固定载荷；JKV 只拒绝 3 个因子。
  **Finding 1**: Treasury data reject fixed loadings with 3, 4 and 5 factors; JKV rejects only with 3.
- **结论 2**：JKV 4 因子不拒绝，是因为 1970 年代拉低了检验的功效：样本从 1977 到 1986 年任何一年开始都拒绝。
  **Finding 2**: JKV's 4-factor non-rejection comes from the 1970s lowering the test's power: every sample starting between 1977 and 1986 rejects.
- **结论 3**：载荷在少数时点变化。4 因子的断点很少；在所有窗口设置下都出现的只有 JKV 1981-08（利率见顶之后两个月）和财政部 1993-06（1994 年加息之前），JKV 2004/05 大致稳健；换成 0.5 倍或 1.5 倍 Silverman 带宽后，断点个数和日期都会变（JKV d=4 是 2、8、5 个），而且噪声方差的变化也会产生同样的信号，所以日期只能近似地读。断点更接近美联储政策转向而不是总统换届，但不能说断点领先加息。
  **Finding 3**: The loadings change at a few dates. Four-factor breaks are few; the ones found under every window setting are JKV 1981-08 (two months after the rate peaked) and Treasury 1993-06 (before the 1994 hikes), with JKV 2004/05 roughly robust; under 0.5× or 1.5× Silverman the number and dates of breaks change (JKV d = 4: 2, 8, 5), and a change in noise variance can give the same signal, so dates are approximate. Breaks sit nearer turns in Fed policy than changes of president, but they do not lead the hikes.
- **结论 4**：作者代码实际跑的 bootstrap 和论文写的不同；按代码跑能复现论文 Table 3，但在我们这种期限少的数据上会严重过度拒绝，所以实证用论文写的版本。
  **Finding 4**: The authors' code runs a different bootstrap from the one in the paper; run that way it reproduces Table 3, but it over-rejects badly on data with few maturities like ours, so our tests use the paper's version.
- **结论 5**：检验能找到人为设定的"三因子变四因子"断点（PCA 和 Svensson 两种假数据都是每次都在真实断点之后报出断点，但三年内找到的只有 55–68%），没有断点时在真实秩下的假阳性 3–5%；日期偏晚（中位数晚 27–33 个月），而且残差波动率的变化也会被判成断点。扫描整体比单次全样本检验更容易拒绝（没有断点时真实秩下 4–5% 对 0–1%）。
  **Finding 5**: The test finds a planted three-to-four-factor break (a break dated after the planted one in every run with PCA and with Svensson fake data, but within three years only in 55–68%), with 3–5% false alarms at the true rank when there is none; it dates breaks late (a median 27–33 months) and also reads a change in residual volatility as a break. The scan as a whole rejects more easily than one full-sample test (4–5% at the true rank vs 0–1% with no break).

---

## B2. 概念 / Concepts

| 概念 | 解释 | Term | Explanation |
|---|---|---|---|
| 因子 | 推动很多期限一起动的共同力量，如整体利率水平；看不见，要估计。 | factor | A common force that moves many maturities together, e.g. the overall rate level; unobserved, so estimated. |
| 载荷 | 某个期限对某个因子的敏感度。本项目检验的就是它变不变。 | loading | A maturity's sensitivity to a factor. Whether it changes is what this project tests. |
| 秩 d | 模型允许几个因子。d=3 是传统的水平/斜率/曲率；也看 d=4、5，因为因子更多的固定模型可能模仿载荷的变化。 | rank d | How many factors the model allows. d = 3 is the classic level/slope/curvature; d = 4, 5 are also tested because a fixed model with more factors can mimic changing loadings. |
| 全局 / 局部 PCA | 全局：全部月份估一组固定载荷（原假设）。局部：每个月加权使用附近月份重新估，载荷可以变（备择假设）。 | global / local PCA | Global: one fixed set of loadings from all months (null). Local: re-estimated each month from weighted nearby months, so loadings can change (alternative). |
| 带宽 h | 局部估计看多远。按 Silverman 规则由样本长度 T 和期限数 N 算出：JKV 全样本 h≈0.149，即目标月前后约 71 个月，越近权重越大。断点扫描里每个窗口按自己的长度重算，60 个月的窗口约 ±14 个月。 | bandwidth h | How far the local fit looks, set by Silverman's rule from the sample length T and the number of maturities N: for the full JKV sample h ≈ 0.149, about 71 months each side, nearer months weighted more. In the break scan each window recomputes it from its own length, about ±14 months for a 60-month window. |
| 有效带宽 T·h | h 乘样本长度，即目标月前后看多少个月；按 Silverman 规则大约随 T^0.8 增长。 | effective bandwidth T·h | h times the sample length: how many months each side the local fit looks; under Silverman's rule it grows roughly like T^0.8. |
| M 和 J | M：局部和固定拟合的平均差距。J：M 减去偏差再除以标准差，越大越不像噪声。 | M and J | M: the average gap between the local and fixed fits. J: M minus its bias, divided by its standard deviation; larger means less like noise. |
| bootstrap 和 p 值 | 假设载荷固定，按残差造很多份假数据，每份算一次 J，得到原假设下 J 的分布；真实 J 越靠右，p 越小。 | bootstrap, p-value | Assume fixed loadings, build many artificial data sets from the residuals, compute J on each to get its null distribution; the further right the real J, the smaller p. |
| 拒绝 | p < 0.01 就拒绝“载荷固定”。不拒绝不等于证明固定，只是证据不够。 | reject | Reject fixed loadings when p < 0.01. Not rejecting does not prove they are fixed; the evidence is just not strong enough. |
| 99% 临界值 | bootstrap 分布的 99% 分位数，J 超过它就拒绝；图上常画成虚线。 | 99% critical value | The 99th percentile of the bootstrap distribution; reject when J exceeds it. Usually drawn as a dashed line. |
| size / power | size：载荷真的固定时错误拒绝的比例，应接近 5%。power：载荷真的在变时能发现的比例，越高越好。 | size / power | Size: how often the test wrongly rejects when loadings are truly fixed; should be near 5%. Power: how often it detects loadings that truly change; higher is better. |
| 断点 | 顺序扫描时第一个让检验拒绝的月份，固定结构在这里失效。 | break | In a sequential scan, the first month that makes the test reject; the fixed structure fails there. |
| 协方差 / 对角 bootstrap | 造假数据时误差是否保留期限之间的相关性。论文写的是协方差版，作者代码实际跑的是对角版（每个期限独立）。 | covariance / diagonal bootstrap | Whether the artificial errors keep the correlation across maturities. The paper describes the covariance version; the authors' code actually runs the diagonal one (each maturity independent). |
| 首段 / 续段窗口 | 断点扫描里，第一段从多少个月开始检验（首段），断点之后新的一段从多少个月开始检验（续段）。 | first / restart window | In the break scan, the window length at which testing starts in the first segment, and after each break. |
| 稳健断点 | 在四个续段窗口（12、24、36、60 个月）下都出现、日期相差不超过 3 个月的断点。第 7 周发现换带宽规则后没有断点能满足这个标准，所以日期按近似读。 | robust break | A break found under all four restart windows (12, 24, 36, 60 months), dated within 3 months. Week 7 found none that also survives other bandwidth rules, so dates are approximate. |
| 假警报 | 真实没有断点时扫描仍报出断点的比例。每个窗口是 1% 的检验，但扫描连续检验几百个窗口，真实秩下整体约 4–5%。 | false alarm | How often the scan reports a break when there is none. Each window test is at 1%, but the scan tests hundreds of windows, so the overall rate at the true rank is about 4–5%. |
| Nelson–Siegel / Svensson | 用解析的载荷描述收益率曲线：水平、斜率、曲率（Nelson–Siegel，一个 λ），Svensson 再加第二个曲率（第二个 λ）。第 7 周用它们造假数据。 | Nelson–Siegel / Svensson | Analytic loadings for the curve: level, slope, curvature (Nelson–Siegel, one λ); Svensson adds a second curvature (a second λ). Used for week 7's fake data. |
| DGP | 仿真里生成数据的设定。论文 DGP 1–3 载荷固定（测 size），DGP 4–7 载荷变化（测 power）。 | DGP | The data-generating setup in a simulation. The paper's DGPs 1–3 have fixed loadings (size), DGPs 4–7 changing ones (power). |

---

## B3. 逐页讲稿 / Slide by slide

## 主线 / Main story（第 1–25 页 / slides 1–25）

### 开场与数据 / Opening and data

**1 · 封面 / Title**
- 讲法：今天回答一个问题：固定载荷模型对美国国债收益率曲线够不够用。
  Say: Today's question is whether fixed-loading factor models are adequate for the U.S. Treasury yield curve.

**2 · 为什么重要 / Why it matters**
- 看什么：2006–2026 年 2 年期和 10 年期收益率，经历了危机、零利率、疫情和加息。
  What: 2-year and 10-year yields over 2006–2026, through a crisis, zero rates, a pandemic and tightening.
- 怎么读：两条线有时一起动，有时斜率完全不同；固定模型却假设它们和因子的关系始终一样。
  How to read: The two lines sometimes move together and sometimes diverge, yet a fixed model assumes their link to the factors never changes.
- 讲法：形势差别这么大，一套固定的敏感度未必够用，这就是要检验的。
  Say: With regimes this different, one fixed set of sensitivities may not be enough; that is what we test.

**3 · 三套数据 / Three data sources**
- 看什么：JKV（零息，直接从债券价格剥离）、财政部 par 曲线（官方）、美联储 GSW（模型拟合）。
  What: JKV (zero-coupon, stripped directly from bond prices), the official Treasury par curve, and the Fed's GSW curve (model-fitted).
- 要点：财政部全程只有 3 个月到 10 年这 8 个期限完整，其余不插值、直接去掉，所以 N=8；GSW 是拟合出来的，只作对照。
  Key point: Only the 8 maturities from 3 months to 10 years are complete for Treasury; the rest are dropped, not interpolated, so N = 8. GSW is fitted and used only for comparison.
- 数据核实：财政部官网 1990 年以前没有数据，1990 年以前用美联储 H.15 存档，和官网在 430 个共同月末上逐值相同；JKV 和期刊存档文件完全一致。
  Verified: treasury.gov has nothing before 1990; the pre-1990 data come from the Fed's H.15 archive, identical to treasury.gov on all 430 shared month-ends; JKV matches the journal's archive file.
- 讲法：两套主数据期限不同、零息和 par 也不同，所以分开报告。
  Say: The two main data sets have different maturities and yield types, so they are reported separately.

**4 · 数据长什么样 / What the data look like**
- 怎么读：左边 JKV、右边财政部，横轴是期限（年），纵轴是平均收益率，两张图同一个刻度。四个时期：1981 年末（9–12 月，两套数据都有）、1993、2007、2023 年（JKV 只到 2009 年，所以左图没有 2023）；颜色在两张图里对应同一个时期，线的末端直接标了年份。
  How to read: JKV on the left, Treasury on the right; maturity (years) on the x-axis, average yield on the y-axis, one scale for both. Four periods: late 1981 (September–December, when both panels exist), 1993, 2007 and 2023 (JKV ends in 2009, so no 2023 on the left); each colour is the same period in both panels, and each line is labelled at its end.
- 看点：沃尔克时期整条曲线在 14% 左右；1993 年陡峭向上；2007 年几乎是平的；2023 年短端高于长端、曲线倒挂。两套数据重叠的年份形状基本一样。
  What stands out: in the Volcker era the whole curve sits near 14%; 1993 is steep; 2007 is flat; 2023 is inverted. Where the panels overlap the shapes agree.
- 讲法：曲线的水平和形状在不同时期差别很大，这正是固定载荷要描述的对象。原来的年度热力图（导师之前要求放回的）在附录 A14，被问到再翻。
  Say: The curve's level and shape change a lot across periods; that is what a fixed-loading model has to describe. The annual heat map (restored earlier at the advisor's request) is in appendix A14, for questions.

**5 · Su & Wang (2017) 和本项目 / Su & Wang (2017) and this project**
- 讲法：检验方法来自这篇论文；我们不提新检验，而是把它系统地用在国债上，检查秩、样本期和断点，并复现论文的仿真。
  Say: The test comes from this paper; we do not propose a new one but apply it carefully to Treasuries, check ranks, periods and breaks, and replicate the paper's simulations.

**6 · 原假设 / The hypothesis**
- 看什么：模型 yᵢₜ = wᵢₜ′βₜ + εᵢₜ。原假设：每个期限的载荷 wᵢₜ 不随时间变；备择：会变。
  What: The model yᵢₜ = wᵢₜ′βₜ + εᵢₜ. Null: each maturity's loading wᵢₜ does not change over time; alternative: it does.
- 为什么看几个秩：只拒绝 d=3 可能只是 3 个因子不够，所以连续看 d=3、4、5。
  Why several ranks: Rejecting d = 3 alone may only mean three factors are too few, so d = 3, 4 and 5 are all tested.

**7 · 全局和局部模型 / Global and local models**
- 怎么读：左边全局 PCA 用全部月份估一组载荷；右边局部 PCA 每个月重新估，附近月份权重大。
  How to read: Left, global PCA estimates one set of loadings from all months; right, local PCA re-estimates them each month with more weight on nearby months.
- 要点：带宽公式给出 JKV 的 h≈0.149，约前后 71 个月，目标月权重最大、到 ±71 个月降到 0；每套数据、每个窗口都用自己的带宽。
  Key point: The bandwidth rule gives h ≈ 0.149 for JKV, about 71 months each side, with the target month weighted most and zero weight at ±71 months; every data set and window uses its own bandwidth.

**8 · 从差距到决定 / From gap to decision**
- 三步：① 算 M（局部和固定拟合的平均平方差）；② 标准化成 J；③ bootstrap 9,999 次得到原假设下 J 的分布，算出 p 值。
  Three steps: ① compute M (the average squared gap between local and fixed fits); ② standardize it into J; ③ bootstrap 9,999 times for J's null distribution and compute the p-value.
- 规则：p < 0.01 拒绝；9,999 次时能报告的最小值是 p ≤ 0.0001。
  Rule: Reject when p < 0.01; with 9,999 draws the smallest reportable value is p ≤ 0.0001.

**9 · bootstrap 决定长什么样 / What the bootstrap decision looks like**
- 怎么读：蓝色柱是载荷固定时 J 的分布，虚线是 99% 临界值，红线是真实 J；红线在虚线右边就拒绝，箭头表示真实 J 太大画不下。
  How to read: Blue bars are J's distribution under fixed loadings, the dashed line is the 99% critical value, the red line is the real J; red right of dashed means reject, and an arrow means the real J is off the chart.
- 看点：只有 JKV 的 d=4、d=5 红线落在分布中间，其余都拒绝。
  What stands out: Only JKV d = 4 and d = 5 fall inside their null; everything else rejects.

### 主要结果 / Main results

**10 · 全样本检验 / Full-sample tests**
- 怎么读：红格拒绝，绿格不拒绝；格里是 J 对临界值和 p 值。
  How to read: Red cells reject, green do not; each cell shows J against its critical value and the p-value.
- 结论：财政部两个样本在 d=3、4、5 下全部拒绝；JKV 只拒绝 d=3（d=4 的 p=0.34，d=5 的 p=0.26）。带宽从 0.5 倍到 2 倍，财政部结论都不变；JKV 只有 d=4 在最窄的 0.5 倍带宽下勉强拒绝。
  Result: Both Treasury samples reject at d = 3, 4 and 5; JKV rejects only d = 3 (p = 0.34 at d = 4, 0.26 at d = 5). Across bandwidths from 0.5× to 2× the Treasury decisions never change; for JKV only d = 4 flips, barely rejecting at the narrowest 0.5×.
- 注意：财政部只有 8 个期限，d=5 只剩 3 个维度，要谨慎；N=8 时对缓慢漂移的功效只有约 30%。
  Caution: Treasury has only 8 maturities, so d = 5 leaves three dimensions; at N = 8 power against slow drift is only about 30%.

**11 · 不同时间段 / Sub-periods**
- 怎么读：每张卡片是一次独立的完整检验，下面的数是 J 除以临界值，大于 1 就拒绝；绿框是两套数据重叠的 1990–2009 年。
  How to read: Each card is a separate full test; the number is J divided by its critical value, and above 1 means reject. The green frame is the 1990–2009 overlap of the two data sets.
- 结论：d=3 在 8 个样本里全部拒绝，d=4 有 6 个拒绝；重叠期 JKV 和财政部三个秩的结论完全一样。
  Result: d = 3 rejects in all 8 samples and d = 4 in 6; on the overlap JKV and Treasury agree at every rank.
- 讲法：结论不取决于数据来源；财政部 2010–2026 只有 200 个月，功效低，所以不拒绝 d=4、5。
  Say: The result does not depend on the data source; Treasury 2010–2026 has only 200 months and low power, so it does not reject d = 4 or 5.

**12 · 1970 年代（一）/ The 1970s (1)**
- 怎么读：左图每根柱子是一次检验，只改变样本开始年份（都到 2009 年），超过虚线 1 就拒绝；右图是各时期占的月份比例和固定模型误差比例。
  How to read: On the left each bar is a full test, changing only the start year (all end in 2009), and above the dashed line at 1 means reject; on the right are each period's share of months and of the fixed model's misfit.
- 结论：1970–76 年开始都不拒绝，1977 到 1986 年开始全部拒绝；1970–76 只占 18% 的月份，却占 30% 的误差。
  Result: Starts in 1970–76 do not reject, every start from 1977 to 1986 does; 1970–76 is 18% of the months but 30% of the misfit.
- 讲法：按图下三个编号格子讲：① 疑问：全样本不拒绝，1980 年以后却拒绝；② 做法：只改开始年份，重跑 17 次；③ 答案：1970–76 一离开样本，结论就翻转。
  Say: Follow the three numbered boxes under the charts: ① the puzzle: the full sample does not reject but 1980 onward does; ② the test: rerun 17 times, changing only the start year; ③ the answer: the decision flips as soon as 1970–76 leaves the sample.

**13 · 1970 年代（二）：为什么拉低功效 / The 1970s (2): why power falls**
- 怎么读：左图是固定模型逐季度的误差，峰值在 70 年代高通胀和沃尔克时期；右图两个 bootstrap 分布，蓝色从 1980 年开始、红色从 1970 年开始，实线是真实 J，虚线是临界值。
  How to read: On the left is the fixed model's misfit by quarter, peaking in the 1970s inflation and the Volcker years; on the right are two bootstrap distributions, blue starting in 1980 and red in 1970, with solid lines for the real J and dashed for the critical values.
- 机制：bootstrap 用残差造假数据，70 年代的大误差被当成噪声，原假设分布整体右移（中位数 21→61），而真实 J 只从 40 升到 65，所以从 1970 年开始就不拒绝。
  Mechanism: The bootstrap builds its artificial data from the residuals, so the large 1970s misfit is treated as noise and the null shifts right (median 21 → 61), while the real J rises only from 40 to 65, so the 1970 start does not reject.
- 讲法：按图下三个编号格子讲：① 误差来自历史（70 年代通胀、沃尔克）；② bootstrap 拿这些误差造假数据，门槛被抬高；③ J 涨得没有门槛快，所以不拒绝。按老师说的，70 年代是历史留下的痕迹，不是数据差；全样本不拒绝是功效下降，不是固定载荷成立。
  Say: Follow the three numbered boxes: ① the misfit is history (1970s inflation, Volcker); ② the bootstrap builds its fake data from that misfit, so the bar rises; ③ J rises more slowly than the bar, so no rejection. As you said, the 1970s are a trace of history, not bad data; the full-sample non-rejection is lost power, not support for fixed loadings.

### 断点检测 / Break scan

**14 · 规则 / The rule**
- 四步：① 从 60 个月开始逐月加长窗口；② 第一个使检验拒绝的月份是断点；③ 如果第一个窗口一满就拒绝，就逐月缩短窗口，找到不再拒绝的位置，那里就是断点；④ 断点之后同样从 60 个月重新开始，只用断点之后的数据。
  Four steps: ① grow the window month by month from 60 months; ② the first month that makes the test reject is the break; ③ if the very first window already rejects, shrink it month by month until it no longer rejects, and that point is the break; ④ after a break, start again at 60 months using only post-break data.
- 为什么续段用 60 而不是 12：会上举例说可以短到 12 个月，我也跑了（附录 A1），断点有 50 个，几乎每两三年一个。12 个月的窗口几乎没有功效，而逐月检验相当于做很多次 1% 的检验，即使结构没变也会碰到假断点，所以正文用 60 个月。
  Why 60, not 12, after a break: The meeting's example was 12 months; I ran it too (appendix A1) and it gives 50 breaks, about one every two or three years. 12-month windows have almost no power, and testing month after month at 1% adds false breaks even when nothing changed, so the main slides use 60.
- 注意：每个新窗口都是一次 1% 的检验，扫描越长越会碰到偶然的断点，所以日期只能当候选。
  Caution: Each new window is a fresh 1% test, so a long scan will find some breaks by chance; read the dates as candidates.

**15 · 参数 / Parameters**
- 看什么：上面是示意图：首段窗口攒满才开始检验，逐月加长，第一次拒绝就是断点；断点之后攒满续段窗口再检验。下面的表列出六个设置的含义、主扫描取值和第 6 周网格试过的值。
  What: The schematic on top: testing starts once the first window is full and grows month by month; the first rejection is the break; after a break testing waits for a full restart window. The table gives each setting's meaning, its main-scan value and what the week-6 grid tried.
- 要点：只有首段窗口和续段窗口（青色）是主观选择，主扫描都是 60 个月；网格试了首段 24、36、60、100 和续段 12、24、36、60，共 32 组。水平 1%、回退、带宽由规则或老师的要求定。
  Key point: Only the first and restart windows (teal) are our choice, 60 months each in the main scan; the grid tried first windows 24, 36, 60, 100 and restarts 12, 24, 36, 60 (32 settings). The level, retreat and bandwidth are set by rule or as agreed.

**16 · 结果 / Results**
- 怎么读：每行一个数据集和秩；每段横条是一段"固定载荷成立"的稳定期。**深蓝和浅蓝没有含义，只是交替上色，好区分相邻的两段**；深色竖线是断点，上面标年份（'81 = 1981）；灰色段是没有可信日期的边界断点（新规则下没有）。背景每年一条细线、每 5 年一条深一点的线，顶部有逐年刻度，可以直接对年份。
  How to read: Each row is a data set and rank; each bar is a stable stretch in which fixed loadings hold. **Dark and light blue carry no meaning; they only alternate so neighbouring stretches can be told apart.** The navy tick is a break, labelled with its year ('81 = 1981); grey would be an undated edge break (none under the new rule). A light gridline marks every year and a darker one every five, with yearly ticks on top, so dates can be read straight off the axis.
- 结论：六行一共 27 个断点，全部有日期（旧规则下有 15 个没有可信日期）。d=4 最清楚：JKV 只有 1981-08 和 2004-12，财政部 1981–2026 是 1993-06、1999-02、2004-03 和 2019-11。
  Result: 27 breaks across the six rows, all dated (the old rule left 15 undated). d = 4 is the clearest: JKV has only 1981-08 and 2004-12; Treasury 1981–2026 has 1993-06, 1999-02, 2004-03 and 2019-11.
- 讲法：这是续段 60 个月的结果。d=3 的断点多，d=4 的断点少、间隔长。接下来对照历史；但要先说明：换了搜索设置以后只有少数断点还在，检验给的日期也偏晚（第 17–18 页；假数据见第 7 周进展），所以历史对照只当候选。
  Say: This is the 60-month-restart scan. d = 3 breaks often, d = 4 rarely. Next comes the history comparison, with one caveat up front: only a few breaks survive other search settings and the test dates changes with a delay (slides 17–18; fake data in the week-7 section), so the matches are candidates.
- 第 7 周补充：这里用的是 Silverman 带宽；换成 0.5 倍或 1.5 倍，断点个数和日期都会变（附录 A13），所以日期按近似读。
  Week 7: this uses the Silverman bandwidth; under 0.5× or 1.5× the number and dates of breaks change (appendix A13), so read them as approximate.

**17 · 稳健性（一）：断点个数 / Robustness (1): break counts**
- 怎么读：每行一个数据集和秩，每列一个续段窗口（12、24、36、60 个月）；格子里是四个首段窗口（24、36、60、100 个月）下断点个数的范围，颜色越深断点越多。
  How to read: Rows are data sets and ranks, columns restart windows (12, 24, 36, 60 months); each cell is the range of break counts over the four first windows (24, 36, 60, 100 months), darker for more breaks.
- 结论：首段窗口几乎不影响，24、36、60 个月的 d=4 断点完全一样；续段窗口影响很大：JKV d=4 续段 24 个月有 8 个断点，60 个月只有 2 个；财政部 6 个对 4 个，日期也不同。
  Result: The first window hardly matters (24, 36 and 60 months give identical d = 4 breaks); the restart window matters a lot: JKV d = 4 has 8 breaks with a 24-month restart and 2 with 60; Treasury 6 and 4, at different dates.
- 讲法：按老师 10 月 6 日提出的标准，往前进、往后退的结论应该一样；在 1% 下续段 24 和 60 不一样，所以光靠 1% 还不够。
  Say: By the advisor's standard (6 October) the two searches should agree; at 1% a 24- and a 60-month restart do not, so 1% alone is not enough.

**18 · 稳健性（二）：哪些断点经得住 / Robustness (2): which breaks survive**
- 怎么读：每个面板四条细道，从上到下是续段 12、24、36、60 个月；每条竖线是一个断点；青色带标出四条道里都出现（相差 3 个月以内）的断点，左边列出年份。
  How to read: Each panel has four lanes, restart 12, 24, 36 and 60 months from top to bottom; each tick is a break; teal bands mark breaks found in all four lanes (within 3 months), with their years on the left.
- 结论：d=4 只剩 JKV 1981-08 和财政部 1993-06；JKV 2004 年在 12、24、60 个月续段都有，36 个月时推到 2005-10，算大致稳健；财政部 1999、2004、2019 年只在 60 个月续段出现。d=3 稳健的是 JKV 1974、2006 年和财政部 1993、1997、2004、2007 年。
  Result: At d = 4 only JKV 1981-08 and Treasury 1993-06 remain; JKV's 2004 break appears with 12, 24 and 60-month restarts and moves to 2005-10 with 36, so it is roughly robust; Treasury's 1999, 2004 and 2019 appear only with a 60-month restart. Robust d = 3 breaks: JKV 1974 and 2006; Treasury 1993, 1997, 2004 and 2007.
- 讲法：所以并不是每个 d=4 断点都在利率转折处，后面的历史对照（第 19–22 页）只当候选。
- 第 7 周补充：这里只换了窗口；换成 0.5 倍或 1.5 倍 Silverman 带宽后，断点个数和日期也会变（附录 A13）。
  Say: So not every d = 4 break sits at a policy turn; the history matches that follow (slides 19–22) are candidates only.
  Week 7: only the windows change here; under 0.5× or 1.5× Silverman the number and dates of breaks also change (appendix A13).

**19 · 断点和政策历史 / The breaks against policy history**
- 怎么读：一条 1970–2026 年的时间轴。最上面是历任总统（蓝色民主党、红色共和党）和主要财政政策，中间是美联储主席和加息（红）、降息（绿）周期，灰色竖条是 NBER 衰退期，红线标出 1973–82 年的大通胀；下面四行是 JKV 和财政部 d=3、d=4 的断点。
  How to read: One timeline for 1970–2026. Top: presidents (blue Democrat, red Republican) and fiscal milestones; then Fed chairs and tightening (red) and easing (green) cycles; grey bands are NBER recessions and the red line marks the 1973–82 Great Inflation; the bottom four rows are the d = 3 and d = 4 breaks for JKV and Treasury.
- 刻度：底部每年一个刻度，断点区域有逐年竖线（每 5 年加深），可以把断点直接对到年份。
  Ticks: There is a tick for every year along the bottom, and yearly gridlines (darker every five years) behind the break rows, so each break lines up with its year.
- 结论：断点集中在美联储政策转向的时候（1981、1984、1994、1998、2004–07、2016、2019、2024），而不是总统换届的时候；大的财政事件（1981、2017 年减税，2020–21 年纾困）附近没有系统性的断点。
  Result: Breaks cluster at turns in Fed policy (1981, 1984, 1994, 1998, 2004–07, 2016, 2019, 2024), not at changes of president; there is no systematic break near the big fiscal events (the 1981 and 2017 tax cuts, the 2020–21 relief).
- 补充：时间轴顶上加了 Great Moderation（1985–2007）；底部结论是"断点更接近政策转向而不是总统换届；d=4 在所有窗口设置下都出现的只有 1981 和 1993 年"。
  Also: the Great Moderation (1985–2007) is labelled at the top; the bottom line reads that breaks sit nearer Fed turns than changes of president, and only 1981 and 1993 survive every window setting at d = 4.
- 讲法：曲线结构的变化更接近货币政策而不是财政政策；这是对照，不是因果结论，而且日期偏晚（第 31 页）。
  Say: Changes in the curve's structure sit nearer monetary than fiscal policy; a comparison, not a causal claim, and the dates run late (slide 31).

**20 · 断点和利率、通胀、失业率 / The breaks against the policy rate, inflation and unemployment**
- 怎么读：上面一格是联邦基金利率（深蓝）和 CPI 同比通胀（红），下面一格是失业率（绿），都是 FRED 的月度数据。粉色竖条是加息周期，灰色是衰退期，左上红线是 1973–82 年的大通胀。黑色实线是 JKV 的 d=4 断点，黑色虚线是财政部的 d=4 断点，顶上标了年月；最下面两行小刻度是 d=3 断点。底部每年一个刻度。
  How to read: The top panel shows the Fed funds rate (navy) and CPI inflation year on year (red), the lower panel unemployment (green), all monthly from FRED. Pink bands are tightening cycles, grey recessions, and the red bar at top left the 1973–82 Great Inflation. Solid black lines are JKV d = 4 breaks and dashed lines Treasury d = 4 breaks, dated at the top; the two tick rows at the bottom are d = 3 breaks. There is a tick for every year.
- 结论：在所有窗口设置下都出现的 d=4 断点只有 1981 和 1993 年；1999、2004、2019 年的竖线只在续段 60 个月时出现，只当候选。JKV 1981-08 在联邦基金利率 1981 年 6 月 19.1% 的高点之后两个月，通胀已从 14.6% 回落到 10.8%；财政部 1993-06 在 1994 年加息之前。
  Result: Only 1981 and 1993 survive every window setting at d = 4; the 1999, 2004 and 2019 lines appear only with a 60-month restart and are candidates. JKV 1981-08 comes two months after the Fed funds peak of 19.1% in June 1981, with inflation already down from 14.6% to 10.8%; Treasury 1993-06 precedes the 1994 hikes.
- 注意：断点后要等 60 个月才能再检验，所以 2022 年的通胀和加息在财政部 d=4 这一行还检验不到。这是对照，不是因果结论。
  Caution: After a break the scan waits 60 months, so the 2022 inflation and hikes cannot yet show up in the Treasury d = 4 row. A comparison, not a causal claim.

**21 · d=4 的候选事件 / Candidate events, d = 4**
- 怎么读：每个断点和一年内最近的政策或市场事件，括号里是断点在事件之后几个月（负数是事件在断点之后）；* 是临界断点（p 在 0.008–0.01，日期约 ±1 个月），† 是回退确定的断点。
  How to read: Each break with the nearest policy or market event within a year; the bracket gives months after the event (negative means the event came after the break); * marks borderline breaks (p 0.008–0.01, dated to about ±1 month), † breaks dated by retreat.
- 结论：6 个断点都有候选事件：JKV 1981-08（1981 年衰退、收益率见顶后 1 个月）、2004-12（2004 年加息后 6 个月）；财政部 1993-06、1999-02、2004-03（1994、1999、2004 年三轮加息之前几个月）和 2019-11（2019 年降息后 4 个月）。
  Result: All 6 breaks have a candidate: JKV 1981-08 (a month after the 1981 recession began and yields peaked) and 2004-12 (6 months into the 2004 tightening); Treasury 1993-06, 1999-02 and 2004-03 (a few months before the 1994, 1999 and 2004 tightenings) and 2019-11 (4 months after the 2019 cuts).
- 标题是"只有 1981 和 1993 年的 d=4 断点经得住所有窗口设置"，这两个日期标成青色。
  The title says only the 1981 and 1993 d = 4 breaks survive every window setting, and those two dates are in teal.
- 讲法：不能说"财政部断点在加息前几个月、市场提前定价"：1999、2004 年断点不稳健，而且检验的日期本来就偏晚，看不出领先。只当候选。
  Say: We cannot say "Treasury breaks come months before hikes, as markets price them in": the 1999 and 2004 breaks are not robust and the test dates changes with a delay, so no lead can be read. Candidates only.

**22 · d=3 的候选事件 / Candidate events, d = 3**
- 结论：16 个断点里 15 个在一年内有候选事件。紧贴事件（3 个月以内）的有：1984-05（1984 年加息）、1998-09（LTCM 危机降息，当月）、2006-04（这轮加息最后一次之前）、财政部 1997-05（亚洲金融危机之前 2 个月）、2004-06（2004 年加息，当月）、2007-10（次贷）、2016-03（2015 年 12 月加息之后）、2024-08（2024 年首次降息）。
  Result: 15 of 16 breaks have a candidate within a year. Those within three months: 1984-05 (the 1984 tightening), 1998-09 (the LTCM easing, same month), 2006-04 (just before the last hike of that cycle), and for Treasury 1997-05 (two months before the Asian crisis), 2004-06 (the 2004 tightening, same month), 2007-10 (subprime), 2016-03 (after the December 2015 liftoff) and 2024-08 (the 2024 first cut).
- 注意：1977-02 一年内没有找到候选事件；1974-08 离 1973 年 10 月石油禁运有 10 个月，比较松。d=3 断点多，说明固定三因子很难长期维持。
  Caution: 1977-02 has no candidate within a year, and 1974-08 is a loose 10 months after the October 1973 oil embargo. d = 3 breaks often, so a fixed three-factor model rarely holds for long.

### 检验在小样本下可靠 / The test is reliable at small N

**23 · 小样本 size（论文写的 bootstrap）/ Size at small N (paper's bootstrap)**
- 怎么读：载荷真的固定时的拒绝率（%），应接近 5%；绿色明显低于 5%，灰色接近，红色偏高；右边是我们的样本规模。
  How to read: Rejection rates (%) when loadings are truly fixed, which should be near 5%; green is clearly below, grey close, red above; our sample sizes are on the right.
- 结论：N=8–20 时最高 5.4%，检验不会乱报；JKV 规模下是 3.4–7.4%。论文基准格我们 0.6%、论文 6.4%，原因见附录 A8。
  Result: The maximum at N = 8–20 is 5.4%, so the test does not raise false alarms; at the JKV size it is 3.4–7.4%. At the paper's benchmark we get 0.6% vs the paper's 6.4%; appendix A8 explains why.

**24 · 小样本 power（论文写的 bootstrap）/ Power at small N (paper's bootstrap)**
- 怎么读：载荷真的在变时的拒绝率；绿色 ≥80%，灰色 50–80%，红色 <50%。
  How to read: Rejection rates when loadings truly change; green ≥ 80%, grey 50–80%, red < 50%.
- 结论：JKV 规模下所有设计 ≥90%；弱点是 N=8 时的缓慢漂移（约 30%），所以财政部的“不拒绝”说明力有限。
  Result: At the JKV size every design is ≥ 90%; the weak spot is slow drift at N = 8 (about 30%), so Treasury non-rejections carry little weight.

### 结论 / Conclusion

**25 · 结论 / Conclusions**
- 看什么：整个研究的五条结论和一句含义，正文最后一页。
  What: The study's five conclusions and its implication, on the last main slide.
- 结论：① 固定载荷被拒绝：财政部官方数据在 3、4、5 个因子下都拒绝（6/6 个检验），JKV 拒绝传统的三因子模型；② 唯一的例外是功效问题：JKV 四因子不拒绝来自 1970 年代，样本从 1977 到 1986 年任何一年开始都拒绝；③ 载荷在少数时点变化：在所有窗口设置下都出现的四因子断点只有 JKV 1981 年和财政部 1993 年，其他日期只是候选，而且日期偏晚；④ 结论稳健：在不同时间段、两套数据的重叠期、0.5 到 2 倍的所有带宽下，这些拒绝都成立；⑤ 推断可靠：论文写的协方差 bootstrap 在我们的样本规模下能控制 size（5–7%），论文 Table 3 反映的是作者代码里的对角 bootstrap，它在期限少、相关强的数据上会过度拒绝。
  Conclusions: ① fixed loadings are rejected: official Treasury yields reject them with 3, 4 and 5 factors (6 of 6 tests), and JKV rejects the classic three-factor model; ② the one exception is a power problem: JKV's four-factor non-rejection comes from the 1970s, and every sample starting from 1977 to 1986 rejects; ③ the loadings change at a few dates: the four-factor breaks found under every window setting are JKV 1981 and Treasury 1993, the other dates are candidates, and dates run late; ④ the rejections hold across sub-periods, across the two data sources on their overlap, and at every bandwidth from 0.5× to 2×; ⑤ the inference is sound: the paper's covariance bootstrap holds size at our sample sizes (5–7%), while the paper's Table 3 reflects the released code's diagonal bootstrap, which over-rejects with few, correlated maturities.
- 讲法：含义是，给国债收益率曲线建模时应该允许载荷随时间变化；单个断点的日期只能近似地读。
  Say: The implication is that models of the Treasury curve should let loadings change over time; individual break dates are only approximate.
- 第 7 周补充：第③条改为：1981（JKV）和 1993（财政部）在所有窗口设置下都出现，但换成 0.5 倍或 1.5 倍 Silverman 后断点个数和日期都会变（附录 A13），而且模拟显示噪声方差的变化也会让 d=4 拒绝（第 31 页），所以日期按近似读。第④条的"0.5 到 2 倍的所有带宽"指全样本检验：财政部在所有带宽下都拒绝；JKV d=4 只在窄带宽下拒绝（第 29 页，附录 A6）。
  Week 7: conclusion ③ now reads: 1981 (JKV) and 1993 (Treasury) survive every window setting, but under 0.5× or 1.5× Silverman the number and dates of breaks change (appendix A13), and the simulation shows a change in noise variance alone makes d = 4 reject (slide 31), so dates are approximate. Conclusion ④'s "every bandwidth from 0.5× to 2×" is the full-sample test: Treasury rejects at every bandwidth; JKV d = 4 only at narrow ones (slide 29, appendix A6).
- 第 8 周补充：第⑤条加了本周的结果：在按 JKV 和财政部两条曲线校准、噪声独立同分布的 Svensson 假数据上（论文设计，500 次、B=200），全样本检验在 1%、5%、10% 下不过度拒绝（第 39 页）；真实残差有自相关（0.5–0.7），这个前提还要检查。关于 Table 3 的那句移到附录 A8–A11 的讲法里。第③条：全样本带宽下断点又变了，正文两个 d=4 日期分别移动 19 和 18 个月（第 37 页），日期仍按时期读。
  Week 8: conclusion ⑤ adds this week's result: on Svensson data calibrated to both curves with i.i.d. noise (paper's design, 500 runs, B = 200) the full-sample test does not over-reject at 1, 5 or 10% (slide 39); real residuals are autocorrelated (0.5–0.7), a premise still to check. The Table 3 sentence moves to appendix A8–A11. Conclusion ③: under the full-sample bandwidth the breaks move again, the two d = 4 dates by 19 and 18 months (slide 37); dates remain episodes.

## 第 7 周进展 / Week 7 progress（第 26–34 页 / slides 26–34）

**26 · 分隔页：每周进展 / Divider: weekly progress** — 正文主线已经按最新结论更新（第 6 周的稳健性网格已并入第 17–18 页）；这里只放本周的进展，只有第 7 周一张卡。
  Say: the main story is kept current (week 6's robustness grid is now slides 17–18); this section holds only this week's progress, one card for week 7.

**27 · 本周更新 / This week**
- 看什么：10 月 13 日会上的每条要求、做出了什么、在第几页；红色一行是附录里额外检查的结论：真实断点随带宽变化。
  What: Each request from the 13 October meeting, what it found and where; the red row is the appendix's extra check: real breaks move with the bandwidth.
- 讲法：先说清楚上次带宽那句话说错了，再用这一页过完整周；然后展开第 29、31 页；最后到第 34 页请老师定三件事。
  Say: Open with the bandwidth correction, then the whole week on this slide; expand slides 29 and 31; end on slide 34 with the three decisions.

**28 · 带宽（一）：本来就是逐窗口的 / Bandwidth (1): already per window**
- 怎么读：每行一组窗口长度，青色是 JKV、深蓝是财政部，横条是有效带宽 T·h 的平均值，灰线是最小到最大；两条红竖线是全样本的 T·h（JKV 71、财政部 84 个月）。右边是 Su–Wang 的带宽公式。
  How to read: Rows are window-length groups, teal JKV and navy Treasury; bars are the mean effective bandwidth T·h, grey lines min to max; the red lines are the full-sample T·h (JKV 71, Treasury 84 months). Su–Wang's bandwidth rule is on the right.
- 公式的逻辑：h = (2.35/√12)·T^(−1/5)·N^(−1/10)，是论文用的 Silverman 经验法则。1/√12 是时间指标 t/T 的标准差（t/T 在 [0,1] 上近似均匀分布，论文脚注 3）；2.35 是 Epanechnikov 核对应的 Silverman 常数；T^(−1/5) 是非参数估计的常用速度；N^(−1/10) 是论文针对面板 N 个序列的调整。T 是被检验窗口的长度，所以 T·h 大约随 T^0.8 增长：60 个月的窗口约 14 个月，480 个月约 71 个月。
  The rule's logic: h = (2.35/√12)·T^(−1/5)·N^(−1/10) is Silverman's rule of thumb as used in the paper. 1/√12 is the s.d. of the time index t/T, roughly uniform on [0, 1] (the paper's footnote 3); 2.35 is Silverman's constant for the Epanechnikov kernel; T^(−1/5) the usual nonparametric rate; N^(−1/10) the paper's adjustment for N series. T is the length of the window being tested, so T·h grows roughly like T^0.8: about 14 months for a 60-month window, 71 for 480.
- 讲法：老师要求的做法本来就在用，不需要改代码；会上我说的 71 个月是全样本的值。也正因为每个窗口都比全样本窄得多，两者的结论才可能不一致。
  Say: The advisor's rule was already in use; the 71 months I quoted is the full sample's. And because every window smooths far more narrowly than the full sample, the two can disagree.

**29 · 带宽（二）：只换 h，结论就翻转 / Bandwidth (2): only h flips the verdict**
- 怎么读：同一份 JKV 数据、同一个检验，每一行从左到右只改带宽 h；青色是 1% 下拒绝。
  How to read: The same JKV data and test; along each row only the bandwidth h changes; teal rejects at 1%.
- 结论：d=4 在 71 个月时 p=0.34，缩到 24 个月 p<0.001。只改 h 结论就翻转，所以分歧来自带宽。财政部在所有带宽下都拒绝，没有这个矛盾。
  Result: d = 4 has p = 0.34 at 71 months and < 0.001 at 24. The verdict flips with h alone, so the disagreement comes from the bandwidth. Treasury rejects at every h.
- 为什么 h 能决定结果：检验比较"一组固定载荷的拟合"和"局部拟合"，差距大就拒绝。局部拟合在第 t 个月只用前后 T·h 个月。全样本前后各 71 个月，一共约 12 年，几年里的变化会和前后很多年平均在一起，局部和固定差不多，不拒绝；扫描窗口只看前后 11–52 个月，变化不会被平均掉，就拒绝。扫描偶然报断点只有 4–5%，不是运气。
  Why h decides: the test compares a fixed fit with a local fit and rejects when the gap is large. The local fit at month t uses only ±T·h months. With ±71 months (about 12 years) a change lasting a few years is averaged away, so local ≈ fixed and no rejection; the scan's ±11–52 months keep it, so it rejects. Chance breaks are only 4–5%.
- 还没验证：窄带宽下全样本检验的 size（d=4 在 36 个月 p=0.011，在边界上，和附录 A6 一致）。
  Not yet checked: the full test's size at narrow h (d = 4 at 36 months: p = 0.011, borderline, as in appendix A6).

**30 · 埋入断点（一）：两种设计 / Planted break (1): two designs**
- 看什么：左图是 Svensson 的四个载荷随期限的形状；右边是假数据的公式。
  What: The left chart shows the four Svensson loadings by maturity; the right panel gives the formulas for the fake data.
- 为什么 Level 是一条平线：Nelson–Siegel 里水平因子的载荷按定义在所有期限上都等于 1，它的因子让整条曲线平行移动，不是我们把它固定的。
  Why the level line is flat: in Nelson–Siegel the level loading is 1 at every maturity by definition; its factor shifts the whole curve in parallel. We did not fix it.
- 公式：收益率 y_it = Σ_k Λ_k(τ_i) f_kt + e_it。两种载荷：① Svensson：Λ = 1、(1−e^(−λ1τ))/(λ1τ)、再减 e^(−λ1τ)，第 240 个月之后加一个同样形状、用 λ2 的驼峰；λ1=0.0636 共用，λ2=0.0359，所以三因子嵌套在四因子里。② PCA：JKV 的前 3 个、之后前 4 个主成分。因子：f_kt = ρ_k f_k,t−1 + u_kt，u_kt ~ N(0, σ_k²)，ρ、σ 用真实拟合估计（按老师的设计各自 AR(1)）。噪声：e_it ~ iid N(0, s_i²)，s_i 是真实拟合里第 i 个期限的残差标准差，三因子时 5–14 个基点，四因子时 5–9 个基点，所以断点处噪声会变小。
  Formulas: yields y_it = Σ_k Λ_k(τ_i) f_kt + e_it. Two loading designs: ① Svensson: Λ = 1, (1−e^(−λ1τ))/(λ1τ), that minus e^(−λ1τ), plus after month 240 the same hump with λ2; λ1 = 0.0636 shared, λ2 = 0.0359, so three factors nest in four. ② PCA: JKV's first 3, then 4, principal components. Factors: f_kt = ρ_k f_k,t−1 + u_kt, u_kt ~ N(0, σ_k²), ρ and σ from the real fit (an AR(1) each, as the advisor specified). Noise: e_it ~ iid N(0, s_i²), s_i the s.d. of maturity i's real residual, 5–14 bp with three factors and 5–9 bp with four, so the noise drops at the break.
- 设定：480 个月，断点在第 240 个月，每种设定 100 次；Svensson 设计用和真实数据完全相同的检验（999 + 9,999 次，1%）。对照组：全程三因子、全程四因子、两段噪声相同。
  Setup: 480 months, break at 240, 100 runs per setup; the Svensson design uses exactly the real-data test (999 + 9,999 draws, 1%). Controls: three factors throughout, four throughout, equal noise in both halves.

**31 · 埋入断点（二）：两种设计结论一致 / Planted break (2): both designs agree**
- 怎么读：左列 PCA 载荷，右列 Svensson。PCA 那一列用的是 199 次 bootstrap，所以只比方向。
  How to read: PCA loadings on the left, Svensson on the right. The PCA column uses 199 draws, so compare directions only.
- 结论：误报 3%/5% 对 5%/4%；两种设计都是每次都在真实断点之后报出断点，三年内找到 55% 对 68%；中位数晚 33 和 27 个月；d=4 在断点数据里也"找到"断点（99% 和 95%）。
  Result: false alarms 3%/5% vs 5%/4%; both date a break after the planted one in every run, within three years in 55% vs 68%; median delays 33 and 27 months; d = 4 also "finds" the break (99% and 95%).
- 讲法：检验能找到断点，但日期晚两年多。d=4 的"断点"是因为三因子段噪声更大，到断点处噪声变小，检验把它当成了断点，不是因为多了一个因子。另外因子少会反复断：四因子数据用 d=3 扫，平均 5.9 个断点。
  Say: The test finds the break but dates it more than two years late. d = 4's "break" comes from the noise dropping at the break, not from the extra factor. Too few factors also break repeatedly: d = 3 on four-factor data finds 5.9 breaks on average.

**32 · 断点集中的五个时期 / Where the breaks cluster**
- 看什么：三种带宽、两套数据下所有 d=4 断点，按时间归成五个时期；每行是找到的断点、当时发生了什么、我的理解。
  What: All d = 4 breaks under three bandwidths and both data sets, grouped into five episodes; each row gives the breaks, what happened and my reading.
- 五个时期：① 1981–84（JKV 三种带宽都有）：1981 年 6 月联邦基金利率见顶约 19%，1982 年 10 月放弃货币总量目标，反通胀结束，利率水平重新定位。② 1991–94（五个断点）：衰退后降到 3% 并维持很久，1994 年 2 月意外加息，短端急转。③ 2004–06（四个）：从 1% 加到 5.25%，长端几乎不动（conundrum），短端和长端脱钩。④ 2008（财政部两种带宽都在 2008-09）：雷曼，12 月起零利率，短端被钉住。⑤ 2019–21（三个）：降息、疫情零利率、通胀上来。
  Five episodes: ① 1981–84 (JKV, all three bandwidths): the Fed funds peak near 19% in June 1981 and the end of money targets in October 1982 end the disinflation; the level resets. ② 1991–94 (five breaks): cuts to 3% after the recession, then surprise hikes from February 1994. ③ 2004–06 (four): hikes from 1% to 5.25% while long yields barely move (the conundrum). ④ 2008 (Treasury 2008-09 under two bandwidths): Lehman and the zero policy rate. ⑤ 2019–21 (three): cuts, zero rates, the inflation surge.
- 讲法：断点都落在美联储政策阶段转换的时候。要说两点：检验平均晚两年，所以变化可能更早开始；有些可能只是波动率变化。这是对照，不是因果。
  Say: Breaks sit where Fed policy changes regime. Two caveats: the scan runs about two years late, so each change probably began earlier; some may be volatility shifts. A comparison, not a causal claim.

**33 · 断点检测的整体思路 / The break-scan story in five steps**
- 看什么：把所有断点检测的工作串成一条线，每一步写问题、发现和对应的页码；最后一行（青色）是现在能说的结论。
  What: All the break-scan work as one line; each step gives the question, the finding and the slides; the last row (teal) is what we can now say.
- 五步：① 全样本拒绝固定载荷 → 载荷什么时候变？用顺序扫描找断点。② 搜索参数：1% 下首段窗口几乎不影响、续段窗口影响大；所有窗口设置下都出现的 d=4 断点只有 JKV 1981-08 和财政部 1993-06。③ 带宽：h 跟着窗口变；全样本带宽更宽（约 71 个月），很可能把局部变化平滑掉；换成 0.5 倍或 1.5 倍 h，断点会移动（JKV d=4：2、8、5 个）。④ 检验靠不靠得住：假数据上误报 4–5%，断点每次都能报出但中位数晚 27 个月，d=4 对噪声变化也会反应。⑤ 能说什么：载荷确实会变，集中在几个时期（约 1981–83、1992–93、2004–06），只能按区间读，部分可能是波动率变化。
  Five steps: ① the full sample rejects fixed loadings, so when do they change? A sequential scan. ② Search settings: at 1% the first window hardly matters, the restart window does; under every window setting only JKV 1981-08 and Treasury 1993-06 survive at d = 4. ③ Bandwidth: h follows each window; the full sample's wider bandwidth (about 71 months) likely smooths away the local change; under 0.5× or 1.5× h the breaks move (JKV d = 4: 2, 8, 5). ④ Does the scan work: on fake data 4–5% false alarms, the break found in every run but a median 27 months late, and d = 4 reacts to noise changes. ⑤ What we can say: loadings do change, in a few episodes (about 1981–83, 1992–93, 2004–06), read as ranges; some may be volatility shifts.
- 讲法：一句话：扫描告诉我们载荷会变，但不能精确告诉我们什么时候变；时期是稳健的，具体月份不是。
  Say: In one line: the scan tells us the loadings change, not exactly when; the episodes are robust, the months are not.

**34 · 小结 / Summary**
- 已确立：每个窗口本来就有自己的带宽，保留 Silverman；Svensson 假数据每次都在真实断点之后报出断点；d=4 对噪声突变敏感。
  Settled: each window already had its own bandwidth, Silverman stays; on Svensson fake data a break is dated after the planted one in every run; d = 4 reacts to noise jumps.
- 注意：扫描比全样本检验更容易拒绝（真实秩下 4–5%）；断点个数和日期随带宽变化（附录 A13，JKV d=4：2、8、5 个）；日期中位数晚 27 个月，三年内找到的只有 68%。
  Keep in mind: the scan rejects more easily than the full test (4–5% at the true rank); the break count and dates move with the bandwidth (appendix A13; JKV d = 4: 2, 8, 5); dates run a median 27 months late, within three years in 68% of runs.
- 请老师决定：① 带宽按窗口还是全样本和子样本统一；② 日期按区间报告；③ 4–5% 的假警报能否接受。
  For the advisor: ① per-window bandwidth or one T·h for full and sub-samples; ② report dates as ranges; ③ are 4–5% false alarms acceptable.

## 第 8 周进展 / Week 8 progress（第 35–41 页 / slides 35–41）

**26 · 分隔页（第 8 周补充）/ Divider (week 8)** — 加了第 8 周的卡片（第 35–41 页）：断点 27 → 31、10 个日期由 60 个月窗口定；全样本检验在独立噪声下不过度拒绝；扫描误报随 α 放大。
  Say: the divider now has a week-8 card (slides 35–41).

**35 · 本周更新 / This week**
- 看什么：10 月 21 日会上的每条要求、做出了什么、在第几页；红色一行是和预期不一样的结果：断点没有变少。
  What: each request from 21 October, what it found and where; the red row is the result that differs from the expectation.
- 讲法：先更正第 29 页（数字是 p 值）；再用这一页过完整周；重点展开第 37–38 页；第 39 页要连同残差自相关的局限一起讲；最后第 41 页四个问题。
  Say: open with the slide-29 correction; expand 37–38; present slide 39 with its autocorrelation caveat; end on 41.

**36 · 全样本带宽（一）：规则和 boundary kernel / Full-sample bandwidth (1): rule and boundary kernel**
- 看什么：左边是规则，每个窗口固定全样本的 T·h（JKV 71.4、财政部 84.5 个月），60/120/240 个月窗口里的 h；右边是 boundary kernel 的公式和一个 60 个月窗口里三个时点的权重：实线（本周的做法）每个时点权重加起来都是 1，虚线（论文写法在两区重叠时）加起来只有 0.50–0.97。
  What: the rule and h by window length; the boundary kernel and a 60-month window's weights: solid sums to one, dashed (paper's form with overlap) 0.50–0.97.
- 讲法：论文的 boundary kernel 只截断一边，它的仿真里两个边界区从不重叠；我们两边同时截断，是同一个公式的推广，不重叠时完全一样（第七周的扫描原样复现）。注意 h≥½ 已经在论文理论之外；方差项没有边界修正，所以不同窗口的 J 不能直接比大小，只看 bootstrap p 值。
  Say: the paper truncates one side and never meets overlap; we truncate both; identical without overlap. h ≥ ½ is outside the theory; compare windows by bootstrap p only, not by J.

**37 · 全样本带宽（二）：断点又变了 / Full-sample bandwidth (2): the breaks move again**
- 看什么：六个面板（两套数据 × d=3、4、5），每个面板上面一条是逐窗口带宽（第 4–7 周），下面一条是全样本带宽。
  What: six panels; top lane per-window bandwidth, bottom lane the full-sample bandwidth.
- 结论：27 → 31 个断点，同一个 d 下只有 3 个和原来相差 3 个月以内。d=4：JKV 1981-08、2004-12 → 1976-11、1983-03、1987-06、1994-09、2002-01、2008-02；财政部 1993-06、1999-02、2004-03、2019-11 → 1991-12、1996-05、2002-10、2011-02、2016-08、2025-06。正文的两个 d=4 日期分别移动 19 个月（JKV）和 18 个月（财政部）。
  Result: 27 → 31 breaks, only 3 within ±3 months at the same d; the main-story d = 4 dates move by 19 (JKV) and 18 (Treasury) months.
- 讲法：老师预计断点会少很多，结果没有；全样本带宽也定不下日期。
  Say: the advisor expected far fewer; it did not happen, and this bandwidth does not settle the dates either.

**38 · 全样本带宽（三）：很多新日期是 60 个月窗口定的 / Full-sample bandwidth (3): many new dates are set by the 60-month window**
- 看什么：左边两种带宽同口径比较（窗口长度=段起点到断点的月数，2·T·h 都用各数据集的全样本 T·h）：断点个数 27/31，中位窗口 62/69 个月，比 2·T·h 短的 25/27 和 28/31，靠后退定日期的 13/10 个，后者的窗口 27–56 和 49–59 个月。右边是含义。
  What: both rules on the same footing: 27/31 breaks, median windows 62/69 months, 25/27 and 28/31 below 2·T·h, 13/10 retreat-dated with windows 27–56 and 49–59 months.
- 结论：短窗口是扫描设计（60 个月起步、断点后重开）造成的，两种带宽都一样；全样本带宽特有的是：T·h 固定时窗口缩短几个月 p 几乎不变，后退停在 60 个月附近，所以 10 个日期落在段起点后 49–59 个月，由最小窗口决定。
  Result: short windows come from the scan design; what is specific to the full-sample bandwidth is that retreat stops near 60 months, so 10 dates are set by the minimum window.
- 讲法：拒绝只说明数据偏离了 bootstrap 的原假设（载荷固定、噪声独立），不能区分是载荷变了、波动率变了还是残差自相关。无断点模拟 1% 时误报 JKV 7%/3%、财政部 7%/14%（d=3/4），财政部 d=4 偏高。全样本带宽没有帮助定出日期。
  Say: a rejection says the data leave the bootstrap's null, not why. No-break false alarms at 1%: 7%/3% (JKV), 7%/14% (Treasury). The full-sample bandwidth does not help date the changes.

**39 · Size（一）：全样本检验 / Size (1): the full-sample test**
- 看什么：Svensson 假数据（独立同分布噪声，JKV、财政部各校准一套），论文的设计（500 次、B=200、p\*），1%、5%、10%；上两行 size，下两行 power（多出一个因子）。颜色和第 23 页一样。
  What: Svensson data with i.i.d. noise, the paper's design, three levels; two size rows, two power rows (an extra factor); colours as on slide 23.
- 结论：没有一格显著高于名义水平（JKV 三因子 0.2/2.0/4.4%，四因子 0.4/3.4/7.2%；财政部 0.8/3.6/6.4%、1.0/4.2/8.4%）；JKV 三因子明显偏保守，其余在误差以内；power 1% 时 97–100%。
  Result: no size cell significantly above nominal; JKV 3-factor clearly conservative; power 97–100% at 1%.
- 讲法：主线检验在 bootstrap 自己的假设下不会过度拒绝，这条写进了正文结论⑤。但假数据噪声是独立的，真实残差一阶自相关 0.5–0.7，所以还不能说真实数据的每个拒绝都可信——要不要用自相关噪声重做，是第 41 页的问题 2。
  Say: no over-rejection under the bootstrap's own assumptions (now conclusion ⑤); real residuals are autocorrelated, hence question 2 on slide 41.

**40 · Size（二）：扫描 / Size (2): the scan**
- 看什么：全样本带宽的扫描在 1%、5%、10% 下的误报（无断点数据报出断点的比例）、同样三因子数据上全样本检验的拒绝率、有断点时三年内找到的比例和中位延迟（从真实断点前 12 个月起算）；灰色一行是第七周逐窗口带宽 1%。
  What: the scan's false alarms at 1/5/10%, the full test on the same panels, detection within three years and delay; grey row week 7.
- 结论：误报 1% 时 3–14%，5% 时 24–42%，10% 时 45–60%；全样本检验 0–8%，不超过 α。有断点时（d=3）水平越高越早（JKV 中位延迟 27 → 16、财政部 32 → 23 个月），但断点前误报从 2–3% 涨到 35–38%。d=4 在 1% 时三年内只找到 20%（JKV）和 2%（财政部）。
  Result: false alarms 3–14% / 24–42% / 45–60%; full test 0–8%; higher levels date earlier but false early breaks rise to 35–38%; d = 4 detection is weak.
- 讲法：扫描是很多次检验，整体误报不等于 α；所以扫描只用 1%，作为辅助。100 次的标准误在 2–5 个百分点。
  Say: many tests, so the overall error is not α; the scan stays at 1%, as a supporting tool.

**41 · 小结 / Summary**
- 已确立：带宽越小越易拒绝（第 29 页是 p 值）；在独立噪声下全样本检验在两套校准、三个水平都不过度拒绝；boundary kernel 的权重在任何窗口里都加起来为 1，不重叠时和论文一样。
  Settled: smaller h rejects more easily; with i.i.d. noise the full test does not over-reject; the boundary kernel's weights sum to one.
- 注意：全样本带宽下 27 → 31 个断点，10 个日期由 60 个月窗口定；真实残差有自相关（0.5–0.7），size 检查用的是独立噪声；扫描误报随 α 放大；h≥½ 在理论之外，日期在所有带宽规则下都会变。
  Keep in mind: 27 → 31 breaks, 10 set by the minimum window; real residuals are autocorrelated; the scan's false alarms grow with α; h ≥ ½ is outside the theory.
- 请老师决定：① 主线全样本检验、扫描作加分项、两种带宽都报告；② 用自相关噪声重做 size 检查；③ 最小窗口 2·T·h；④ 全样本 5%、扫描 1%。
  For the advisor: ① main result and the scan as a plus; ② redo size with autocorrelated noise; ③ a 2·T·h minimum window; ④ 5% / 1%.

## 附录 / Appendix（有人问再翻 / for questions）

**分隔页 / Divider** — 四组：A1–A4 断点扫描的检查，A5–A7 核函数和带宽，A8–A9 协方差与对角 bootstrap，A10–A11 Table 3 细节。
  Four groups: A1–A4 break-scan checks, A5–A7 kernel and bandwidth, A8–A9 covariance vs diagonal bootstrap, A10–A11 Table 3 detail.

**A1 · 续段 12 个月 / 12-month restart** — 同样的扫描，断点后从 12 个月就重开：断点从 27 个增加到 50 个，几乎每两三年一个，原因见第 14 页；第 17–18 页把 12、24、36、60 个月放在一起比较。
  The same scan restarting at 12 months after each break: 50 breaks instead of 27, about one every two or three years; slide 14 explains why, and slides 17–18 compare 12, 24, 36 and 60 months.

**A2 · 第四周原来的规则 / The earlier week-4 rule** — 100 个月窗口、不回退、断点后也等 100 个月；灰色段是没有可信日期的边界断点。和沃尔克时期（1979 年 10 月到 1982 年 10 月执行货币总量目标）对比：JKV 的 d=4 在所有规则下都是 1981-08，新旧一样；旧规则下 d=5 还有一个 1982-12 的断点，正好在 1982 年 10 月放弃货币总量目标之后两个月，新规则下没有出现。所以新规则在沃尔克时期并不更吻合；正文用新规则，是因为每个日期都可信、断点少。
  100-month windows, no retreat, 100 months after a break; grey stretches are undated edge breaks. Against the Volcker era (M1 targeting from October 1979 to October 1982): JKV d = 4 breaks at 1981-08 under every rule; the old rule also gives a d = 5 break at 1982-12, two months after M1 targeting ended, which the new rule does not find. So the new rule is not closer to the Volcker dates; the main slides use it because every date is credible and breaks are few.

**A3 · 首段 60 还是 100 个月 / First window: 60 or 100 months** — 9 行里 5 行断点年份完全一样，1 行只差第一个断点；三套数据的 d=4 完全一样，和老师预期一致。
  5 of 9 rows give identical break years and 1 differs only in its first break; d = 4 is identical for all three data sets, as you expected.

**A4 · 完整网格 / The full grid** — 32 组参数下每个面板的断点个数：四组列是首段 24、36、60、100 个月，每组里是续段 12、24、36、60 个月；红色是和首段 60 个月不同的格子。首段窗口几乎不影响，续段越长断点越少。
  Break counts for all 32 settings: column groups are first windows of 24, 36, 60 and 100 months, each split by restart window (12, 24, 36, 60); red marks counts that differ from a 60-month first window. First windows barely matter; longer restarts give fewer breaks.

**A5 · 核函数怎么加权 / How the kernel weights nearby months** — 局部估计用的是全样本，但目标月附近的月份权重大得多：Epanechnikov 核，目标月权重 0.75，平滑降到 ±71 个月（JKV，h≈0.149）时为零。和滚动窗口的区别是没有硬边界。
  Each local estimate uses the whole sample but weights months near the target far more: an Epanechnikov kernel with weight 0.75 at the target month, falling smoothly to zero at ±71 months (JKV, h ≈ 0.149); unlike a rolling window there is no hard edge.

**A6 · 带宽稳健性：JKV / Bandwidth: JKV** — 带宽乘 0.5、0.8、1、1.2、2 倍，每个都单独做 bootstrap：d=3 在 5 个带宽下都拒绝；d=4 只在 0.5 倍（±36 个月）时拒绝（p=0.0095）；d=5 都不拒绝。和正文一致：JKV 的 d=4 不拒绝是功效问题，最窄的带宽能看到。
  h scaled by 0.5, 0.8, 1, 1.2 and 2, each with its own bootstrap: d = 3 rejects at all five; d = 4 only at 0.5× (±36 months, p = 0.0095); d = 5 at none. Consistent with the main story: JKV's d = 4 non-rejection is a power issue, visible at the narrowest bandwidth.

**A7 · 带宽稳健性：财政部 / Bandwidth: Treasury** — d=3、4、5 在 5 个带宽下全部拒绝（p ≤ 0.0016）。结论第 4 条"在所有带宽下都成立"指的就是这两页。
  d = 3, 4 and 5 reject at all five bandwidths (p ≤ 0.0016). Conclusion 4's "at every bandwidth" refers to these two slides.

**A8 · 按代码跑法复现论文 / Reproducing the paper the way the code runs**
- 看什么：作者 MATLAB 的 `MultiNormal.m` 只有在 Cholesky 分解失败时才用协方差；调用前加了一个小岭项，所以永远不会失败，结果每个期限的误差独立抽（对角 bootstrap），而不是论文 4.6 节写的协方差 bootstrap。
  What: The authors' `MultiNormal.m` uses the covariance only when the Cholesky decomposition fails; a small ridge is added beforehand, so it never fails and each maturity's errors are drawn independently (a diagonal bootstrap), not the covariance bootstrap of Section 4.6.
- 怎么读：右边是基准格的 size：论文写法 1.2%，代码实际跑法 7.5%，论文 6.4%；完整的 Table 3 有 22/24 格在 2 个标准误以内，Table 4 的 power 也对上（细节在附录 A10）。
  How to read: The right panel gives benchmark size: 1.2% for the printed method, 7.5% the way the code runs, 6.4% in the paper; over the full Table 3, 22 of 24 cells are within 2 standard errors, and Table 4 power matches (detail in appendix A10).
- 第四周为什么没对上：当时逐项改成 MATLAB 的五处做法，size 最多 2%，所以当时没解释清；原因是上次照抄的是代码里那条协方差分支，而 MATLAB 根本走不到那里。
  Why the week-4 check missed it: week 4 switched five choices to MATLAB's and size stayed at most 2%, because that check copied the covariance branch of the code, which MATLAB never reaches.

**A9 · 我们的数据该用哪个 bootstrap / Which bootstrap for our data**
- 怎么读：在我们的样本规模下，蓝色是论文写的协方差版，红色是代码那种对角误差；前两组柱子是 size（应是 5%），后两组是 power。
  How to read: At our sample sizes, blue is the paper's covariance bootstrap and red the code's diagonal errors; the first two pairs are size (should be 5%), the last two power.
- 结论：协方差版 size 5–7%，对角版 12–82%，所以实证用论文写的版本，我们的拒绝不是检验过大造成的。
  Result: The covariance version holds size at 5–7%, the diagonal one gives 12–82%, so our tests use the paper's version and our rejections are not an artefact of an oversized test.
- 注意：论文版偏保守，N=8 时对缓慢漂移的功效只有约 31%。
  Caution: The paper's version is conservative, with only about 31% power against slow drift at N = 8.

**A10 · Table 3 逐格对照 / Table 3 cell by cell** — 灰色是论文，彩色是按代码跑法的结果，绿色表示在 2 个标准误以内；每格 300 次模拟、B=99（论文 500 次、B=200）。
  Grey is the paper, colour our rerun of the code's bootstrap, green within 2 standard errors; 300 replications and B = 99 per cell (paper: 500 and 200).

**A11 · DGP 3 / DGP 3** — 论文的“截面相关”DGP 在代码里同样经过 `MultiNormal`，误差其实独立；照代码生成和论文基本一致，真加上截面相关后代码版 size 是 17–21%。所以论文 Table 3 从来没在截面相关下检验过这个 bootstrap。
  The paper's cross-correlated DGP also passes through `MultiNormal` in the code, so its errors are independent; generated that way it roughly matches the paper, while with real cross-correlation the code's bootstrap has 17–21% size. Table 3 never tested this bootstrap under cross-correlation.


**A12 · 额外带宽检查（一）：模拟 / Extra bandwidth check (1): simulation** — 老师说"也可以尝试用仿真看看用什么带宽"，是在以为 h 没有跟着窗口变的前提下说的，所以这是额外检查。比较 Silverman、0.5 倍、1.5 倍：假警报 4%/5%、9%/5%、8%/3%，三年内找到 66%、62%、66%，延迟 27–28 个月，差距在 1–1.5 个标准误；分不出差别，保留 Silverman。这一页是 199 次 bootstrap（每窗口实际水平 0.5%），没有重跑，只在三种带宽之间互相比较。原来用的"T·h 固定 36 个月"在短窗口里 h 超过 0.5、核函数出错，"h 固定 0.149"和 Silverman 几乎一样，已撤回。
  An extra check: the advisor's "you could also try choosing the bandwidth by simulation" assumed h did not follow the window. Silverman, 0.5× and 1.5×: false alarms 4%/5%, 9%/5%, 8%/3%; found within three years 66%, 62%, 66%; delays 27–28 months; gaps of 1–1.5 standard errors, so Silverman stays. These runs use 199 draws (per-window level 0.5%), not rerun, and are compared only across bandwidths. The earlier fixed T·h = 36 (kernel invalid for h > 0.5) and fixed h = 0.149 (barely different from Silverman) were withdrawn.

**A13 · 额外带宽检查（二）：真实数据 / Extra bandwidth check (2): real data** — 每个面板三条细道（Silverman、0.5 倍、1.5 倍）。断点个数和日期都会变：JKV d=4 是 2、8、5 个，财政部 d=4 是 4、7、5 个；按 ±3 个月，三种带宽下都出现的只有 JKV d=3 的 2001 年。模拟里三种带宽差不多，真实数据却差很多，说明不稳定来自数据本身，所以正文日期按近似读。
  Each panel has three lanes (Silverman, 0.5×, 1.5×). The count and dates move: JKV d = 4 finds 2, 8 and 5 breaks, Treasury d = 4 finds 4, 7 and 5; within ±3 months only JKV d = 3's 2001 appears under all three. The rules perform alike in simulation but not on the real data, so the instability is in the data and the main story reads dates as approximate.

**A14 · 数据的年度热力图 / The data as an annual heat map** — 第三周的热力图（导师之前要求放回），每行一个期限、每列一年，颜色越深利率越高。第七周正文第 4 页改成了四个时期的曲线图，这张移到附录。
  The week-3 heat map (restored earlier at the advisor's request): rows are maturities, columns years, darker is higher. Main slide 4 now shows the curve in four periods; this one moved to the appendix.

---

## B4. 时间轴：每周进展 / Timeline: weekly progress

**第 1–2 周（至 9 月 16 日）/ Weeks 1–2 (to 16 Sep)**
- 进展：搭好 2006–2026 月度面板（GSW 加短端，17 个期限），用 Python 实现 Su–Wang 检验；初步结果是固定 3、4 因子拒绝，5 因子不拒绝（p=0.084）；写成工作论文初稿（9 月 11 日）。
  Progress: Built the 2006–2026 monthly panel (GSW plus the short end, 17 maturities) and implemented the Su–Wang test in Python; first results rejected fixed 3 and 4 factors but not 5 (p = 0.084); working-paper draft on 11 Sep.

**第 3 周（至 9 月 24 日）/ Week 3 (to 24 Sep)**
- 进展：稳健性检查（带宽、子样本、顺序扫描、MATLAB 公式比较），做出 J 分布图和热力图。
  Progress: Robustness checks (bandwidth, sub-periods, sequential scan, MATLAB formula comparison) and the first J-distribution and heat-map visuals.
- 9 月 24 日会议：不再用拟合的 GSW，改用 JKV 和财政部数据；解释 JKV 1970 和 1980 起点结论不同；做多断点扫描；在小 N 下复现论文 Table 3/4；手动核对数据。
  24 Sep meeting: Drop the fitted GSW curve for JKV and Treasury data; explain why JKV starting in 1970 and 1980 disagree; run a multi-break scan; replicate Tables 3–4 at small N; check the data by hand.

**第 4 周（至 9 月 29 日）/ Week 4 (to 29 Sep)**
- 进展：核实三套数据，财政部延长到 1981 年；查明 JKV 的矛盾是功效问题；用 100 个月窗口做多断点扫描；小 N 仿真显示 size 正常、power 高，但论文基准格 0.6% 对 6.4% 没解释清。
  Progress: Verified all three sources and extended Treasury to 1981; traced the JKV puzzle to power; ran the multi-break scan with 100-month windows; small-N simulations showed sound size and high power, but the 0.6% vs 6.4% benchmark gap stayed open.
- 9 月 29 日会议：断点改为 60 个月起、第一个窗口就拒绝时往回退、断点后可用更短的窗口（举例 12 个月）重开；独立复核蒙特卡洛；先不写论文。会后补充：70 年代用图说明、找回第三周的图、字体 14 号、再查 Table 3。
  29 Sep meeting: Start breaks at 60 months, retreat when the first window rejects, allow a shorter restart after a break (12 months as the example); re-check the simulations independently; no write-up yet. Follow-ups: chart the 1970s, restore the week-3 visuals, 14-pt fonts, re-check Table 3.

**第 5 周（至 10 月 4 日）/ Week 5 (to 4 Oct)**
- 进展：按新规则重做断点（修正一个回退时漏记断点的错误）；最后加了一页整个研究的结论；比较续段 12 个月和 60 个月，正文用 60 个月；核对 d=3、d=4 断点对应的历史事件，加了一页 1970–2026 年的政策历史时间轴；70 年代做成两页图；找回第三周的图；deck 按主题组织为正文 25 页；找到复现不出论文的原因并复现了 Table 3/4；发现 DGP 3 在代码里没有截面相关；独立核对了全部数字和代码。
  Progress: Redid the break scan with the new rule (fixing a bug that dropped retreat-dated breaks); added a final slide with the study's conclusions; compared 12- and 60-month restarts and used 60 in the main slides; checked the d = 3 and d = 4 breaks against history and added a 1970–2026 policy timeline; charted the 1970s on two slides; restored the week-3 visuals; organized the deck by topic into 25 main slides; found why the paper did not replicate and reproduced Tables 3–4; found that DGP 3 has no cross-correlation in the code; independently checked every number and the code.
- 10 月 6 日会议：显著性水平用 1%，续段 12、24 个月重跑，不同搜索参数下断点应该一致；小 N 检验可用、按协方差版；新实验：用真实载荷造前三因子、后四因子的假数据，看检验能否找到断点；把幻灯片发给老师。
  6 Oct meeting: use a 1% level, rerun with 12- and 24-month restarts, and breaks should agree across search settings; the small-N test is usable with the covariance bootstrap; new experiment: fake data with real loadings, three factors then four, to see whether the test finds the break; send the slides.

**第 6 周（至 10 月 13 日）/ Week 6 (to 13 Oct)**
- 进展：确认所有扫描一直是 1%；跑了 32 组首段 × 续段的网格，发现首段窗口几乎不影响、续段窗口决定断点个数，在所有设置下都出现的 d=4 断点只有 JKV 1981-08 和财政部 1993-06，收回"每个 d=4 断点都在利率转折处"；假数据实验显示检验 100% 找到断点但日期中位数晚 33 个月、没有断点时假阳性 3–5%、残差波动率变化也会触发断点；发现不加残差时检验退化，改为加小噪声；历史时间轴加上 Great Moderation；PPT 改为三段：主线（第 1–23 页，一直保持最新结论）、每周进展（第 24–31 页）、附录（A1–A11；协方差与对角 bootstrap 的比较移到附录，补回第 3、4 周的核函数和带宽页）。
  Progress: Confirmed every scan has been at 1%; ran a 32-setting first × restart grid and found the first window hardly matters while the restart window sets the count, with only JKV 1981-08 and Treasury 1993-06 surviving every setting at d = 4, so "every d = 4 break sits at a policy turn" is withdrawn; the fake-data experiment found the planted break 100% of the time but a median 33 months late, with 3–5% false alarms and sensitivity to residual-volatility changes; found that the test degenerates without a residual and added small noise; labelled the Great Moderation; the deck now has three parts: the main story (slides 1–23, always current), weekly progress (slides 24–31) and the appendix (A1–A11; the covariance vs diagonal comparison moved there, and the week-3/4 kernel and bandwidth slides came back).
- 待定：第 31 页的三个问题。
  Pending: The three questions on slide 31.
- 10 月 13 日会议：老师认为全样本不拒绝、子样本拒绝很奇怪，怀疑带宽没有随样本长度重算，要求按每次扫描的样本长度用 Silverman 规则算 h 并重跑；用仿真看该用什么带宽；假数据要用 Svensson 模型（第六周用的是 JKV 的 PCA 载荷）；节奏可以，先要对结论有信心再开始写。
  13 Oct meeting: the advisor found it odd that the full sample does not reject while sub-samples do and suspected the bandwidth was not recomputed for the sample length; asked to recompute h with Silverman's rule for each scan window and rerun, to choose the bandwidth by simulation, and to build the fake data from the Svensson model (week 6 used JKV PCA loadings); the pace is fine, and writing waits until we are confident in the conclusions.

**第 7 周（至 10 月 20 日）/ Week 7 (to 20 Oct)**
- 进展：核对后发现扫描本来就逐窗口重算带宽（T·h 3.5–64 个月），会上说的 71 个月是全样本的值；全样本和扫描不一致很可能是带宽（JKV 全样本带宽缩到 24 个月就拒绝 d=4），扫描的偶然断点在真实秩下只有 4–5%；用 Nelson–Siegel/Svensson 重做假数据，并改用和真实数据完全相同的检验（999 + 9,999 次，1%），结论和第六周一致（每次都报出断点、三年内 68%、中位数晚 27 个月、d=4 对噪声变化敏感）；额外比较了 0.5 倍、1.5 倍 Silverman（附录 A12–A13）：模拟分不出差别，但真实断点随带宽变化，正文日期改按近似读；四个独立审查后修正了表述；第 6 周进展并入正文。
  Progress: found that the scan already recomputes the bandwidth per window (T·h 3.5–64 months) and that the 71 months quoted in the meeting is the full sample's; the full-sample vs scan gap is likely the bandwidth (JKV's full sample rejects d = 4 once the bandwidth is 24 months), with the scan's chance breaks only 4–5% at the true rank; rebuilt the fake data from Nelson–Siegel/Svensson and switched the simulations to exactly the real-data test (999 + 9,999 draws, 1%), with week 6's conclusions (a break in every run, within three years 68%, a median 27 months late, d = 4 sensitive to noise changes); an extra comparison of 0.5× and 1.5× Silverman (appendix A12–A13) cannot separate them in simulation, but real breaks move with the bandwidth, so the main story reads dates as approximate; wording corrected after four independent reviews; week 6 folded into the main story.
- 待定：第 34 页的三个问题。
  Pending: The three questions on slide 34.
- 10 月 21 日会议：第 29 页的 0.342 是 p 值，带宽越小越容易拒绝，符合直觉（我会上读反了）；d=5 在 12 个月不拒绝可能是巧合；扫描断点要用和全样本一样的带宽，起始长度无所谓、可以后退，窗口比带宽短由 boundary kernel 处理，预计断点会少很多；仿真只用 Svensson，1%、5%、10% 都做，size 一定要对；两个数据集都做，结果出来再选；论文主线是全样本检验，扫描是加分项。
  21 Oct meeting: 0.342 on slide 29 is a p-value and smaller h rejects more easily (I misread it); d = 5 at 12 months is likely chance; scan with the full-sample bandwidth, start length does not matter, retreat allowed, short windows handled by the boundary kernel, expect far fewer breaks; Svensson only, at 1, 5 and 10%, size must be right; both data sets, choose later; the main result is the full-sample test, the scan a plus.

**第 8 周（至 10 月 27 日）/ Week 8 (to 27 Oct)**
- 进展：扫描加了全样本带宽模式（JKV 71.4、财政部 84.5 个月），boundary kernel 改为两边截断归一化（论文没有两区重叠的情况；不重叠时和论文逐位相同）；断点没有变少（27 → 31，同一个 d 下只有 3 个和原来相差 3 个月以内，10 个日期由 60 个月最小窗口定，正文 d=4 日期移动 18–19 个月）；全样本检验在独立噪声的 Svensson 假数据上（论文设计，500 次、B=200）两套校准、三个水平都不过度拒绝，power 97–100%，写进正文结论⑤，但真实残差有自相关（0.5–0.7）还没检查；扫描的误报随 α 放大（1% 3–14%，5% 24–42%，10% 45–60%）；三个水平共享 bootstrap 抽样，结果完全相同、快约 1.6 倍；三项独立审查后修订了表述。
  Progress: a full-sample-bandwidth scan mode with a two-sided boundary kernel; the breaks do not fall (27 → 31, 10 dates set by the minimum window, the d = 4 dates move 18–19 months); with i.i.d. noise the full-sample test does not over-reject at 1/5/10% (power 97–100%), now conclusion ⑤, with residual autocorrelation still to check; the scan's false alarms grow with α; identical results about 1.6× faster; wording revised after three independent reviews.
- 待定：第 41 页的四个问题。
  Pending: the four questions on slide 41.
