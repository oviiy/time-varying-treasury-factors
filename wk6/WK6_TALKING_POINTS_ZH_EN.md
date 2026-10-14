# 讲稿：国债收益率曲线的因子载荷是否随时间变化
# Talking points: do Treasury factor loadings change over time?

对应 `wk6/treasury_pca.pptx`：主线第 1–23 页，每周进展第 24–31 页（目前是第 6 周），附录 A1–A11。**A 部分是本周汇报**，每周替换；**B 部分是项目主体**（项目、概念、逐页讲稿、时间轴），每周在上面精进。所有表格见 `treasury_curve_research_wk6.ipynb`（第 1–6 节同第 5 周，第 7–8 节是本周新增）。
Matches `wk6/treasury_pca.pptx`: main story slides 1–23, weekly progress slides 24–31 (week 6 so far), appendix A1–A11. **Part A is this week's report**, replaced every week; **Part B is the project body** (project, concepts, slide-by-slide notes, timeline), refined week by week. Every table is in `treasury_curve_research_wk6.ipynb` (sections 1–6 as in week 5, 7–8 new this week).

---

# 本周三件事（汇报主线）/ This week in three points

**开场**：上次会上的要求都做完了，有一个结论要改，最后有三件事请您定。
**Opening**: last meeting's requests are done; one conclusion changes; three decisions for you at the end.

**1. 检查断点稳不稳 / Are the breaks robust?**（第 14–16、26–27 页 / slides 14–16, 26–27）

- **代码一直就是 1%，不是会上说的 5%。** 上周所有结果，包括续段 12 个月时的 50 个断点，都是在 1% 下得到的，所以"降到 1%"这一招已经用过了，问题不在阈值。
  The code has always used 1%, so lowering the level cannot be the fix.
- **扫描里只有两个参数是我们主观选的**（第 15 页）：
  - 首段窗口：样本开头先攒多少个月的数据，才做第一次检验；
  - 续段窗口：找到断点以后，新的一段要攒多少个月新数据，才重新开始检验。
  - 其余参数按规则定：水平 1%（999 次 bootstrap 筛选，拒绝时再做 9,999 次确认）；d=3、4、5 都跑；第一个窗口就拒绝时往回退；带宽按 Silverman 规则自动算。
  Only the first window and the restart window are our choice; the level, d, retreat and bandwidth follow rules.
- **32 组设置**：首段窗口 24、36、60、100 个月 × 续段窗口 12、24、36、60 个月 × 两套数据（JKV、财政部）= 32 组；每组都跑 d=3、4、5，一共 96 次扫描。
  4 first windows × 4 restart windows × 2 data sets = 32 settings, each at d = 3, 4, 5 (96 scans).
- **结果**：
  - 首段窗口几乎不影响结果：24、36、60 个月给出的 d=4 断点完全一样。
  - 断点个数主要由续段窗口决定。以 JKV d=4 为例，续段 24 个月有 8 个断点，续段 60 个月只有 2 个。
  - 所以按您说的"往前进、往后退结论要一样"的标准，续段 24 和 60 在 1% 下并不一致。
  The first window barely matters; the restart window sets the count (JKV d = 4: 8 breaks at 24, 2 at 60), so 24 and 60 disagree at 1%.
- **原因**：
  - 续段越短，断点后越早开始检验，检验次数就越多，每次的功效也越低，偶然的拒绝就越多。这呼应了您的直觉：数据少本该少拒绝，结果反而频繁拒绝，说明问题出在短窗口里的检验本身。
  - 前一个断点的日期一变，后面每一段的起点都跟着变，差异会一路传下去。
  - 续段 60 个月等于规定两个断点至少隔 5 年，间隔太近的变化会被漏掉，比如财政部 1993 年之后、1997 年的那次。
  Short restarts mean more, weaker tests; one moved break shifts the rest; a 60-month restart imposes a 5-year minimum spacing.
- **稳健断点**：在所有续段窗口下都出现的 d=4 断点只有两个：JKV 1981-08（沃尔克时期利率见顶之后）和财政部 1993-06（1994 年加息之前）。财政部的 1999、2004、2019 年只在续段 60 个月时出现，所以上周说的"每个 d=4 断点都在加息转折处"要收回。
  Only JKV 1981-08 and Treasury 1993-06 survive every restart window at d = 4; last week's "every d = 4 break sits at a policy turn" is withdrawn.
- **为什么正文仍然用 60/60**：
  - 首段窗口 60 不影响结论。
  - 续段 60 最保守、断点最少，而且在假数据上（续段 60）没有断点时的误报率只有 3–5%。
  - 但它不是被证明"最好"的：短续段下的误报率我们没有测过；您上次也提过"从 24 个月开始会比较好"。
  - 所以结论只依赖稳健断点（1981、1993），不管续段窗口选 24 还是 60，它们都在。用哪个值请您定。
  Main slides keep 60/60 (most conservative; 3–5% false alarms on fake data), but conclusions rest only on the robust breaks, which hold for any restart window; the final choice is yours.

- **Insight：稳健断点几乎都落在紧缩周期的转折处 / Insight: the robust breaks sit at turns of the tightening cycle**
  - 在所有续段窗口下都出现的断点一共 12 个（d=3、4、5 合计），其中 11 个在美联储政策转向前后 8 个月以内（联邦基金利率，FRED）：
    11 of the 12 robust breaks (d = 3, 4, 5) fall within eight months of a Fed policy turn:

    | 断点 / Break | 数据 · d | 附近的货币政策 / Nearby policy | 类型 / Type |
    |---|---|---|---|
    | 1974-08 | JKV · 3 | 利率 1974-07 见顶 12.9%，之后转向宽松 / FF peak 12.9% in Jul 1974 | 紧缩结束 / end of tightening |
    | 1981-08 | JKV · 4 | 沃尔克紧缩，利率 1981-06 见顶 19.1% / Volcker peak 19.1% in Jun 1981 | 紧缩结束 / end of tightening |
    | 1988-11 | 财政部 · 5 | 1988–89 加息途中，1989-03 见顶 / mid 1988–89 hikes | 紧缩途中 / during tightening |
    | 1993-06、1993-08 | 财政部 · 4、3 | 利率在 3% 低位，1994-02 开始加息 / ~3%, hikes from Feb 1994 | 加息前 / before tightening |
    | 1994-03 | 财政部 · 5 | 1994 年加息开始后一个月 / a month into the 1994 hikes | 加息开始 / start of tightening |
    | 1997-05 | 财政部 · 3 | 1997-03 加息之后、亚洲金融危机之前 / after the Mar 1997 hike | 紧缩 / tightening |
    | 1998-08 | 财政部 · 5 | 俄罗斯违约、LTCM，1998-09 开始降息 / Russia, LTCM, cuts from Sep 1998 | 转向宽松 / turn to easing |
    | 2004-06 | 财政部 · 3 | 2004-06 第一次加息，同月 / first hike, same month | 加息开始 / start of tightening |
    | 2006-04 | JKV · 3 | 2006-06 最后一次加息之前 / before the last hike, Jun 2006 | 紧缩结束 / end of tightening |
    | 2007-10 | 财政部 · 3 | 2007-09 开始降息，次贷危机 / first cut Sep 2007, subprime | 转向宽松 / turn to easing |
    | 1975-08 | JKV · 5 | 宽松途中，附近没有明确转向 / mid-easing, no clear turn | — |

  - **和上周一样的方向，但证据更硬了**：上周说的是续段 60 个月下所有的 d=4 断点；这周只看换了搜索设置还在的断点，规律依然成立：断点集中在**紧缩周期的开始（1993–94、2004）和结束（1974、1981、2006）**，而不是总统换届。
    Same direction as last week, on firmer ground: using only the breaks that survive every setting, they cluster at the **start (1993–94, 2004) and end (1974, 1981, 2006) of tightening cycles**, not at changes of president.
  - **1994 年那一轮最清楚**：财政部在 d=3、4、5 三个秩下都在 1993–94 年断（1993-06、1993-08、1994-03），即 1994 年"债券大屠杀"那一轮加息前后。两套数据在 2004–06 年那一轮也都有断点（财政部 2004-06，JKV 2006-04）。
    The 1994 episode is the clearest: Treasury breaks at d = 3, 4 and 5 around 1993–94, the 1994 bond-market sell-off; both data sets also break in the 2004–06 cycle.
  - **含义**：收益率曲线的因子结构（载荷）在紧缩周期的转折处变化，固定载荷模型在这些时期最容易失效。
    Implication: the curve's factor structure changes at turns of the tightening cycle, which is where fixed-loading models are most likely to fail.
  - **要说清楚的边界**：
    - 只说"吻合"，不说"领先"：模拟显示检验给出的日期平均晚 2–3 年，所以 1993 年的断点反映的变化可能更早就开始了；
    - 事件次数少，统计上不能下结论，只能作为经济解释（您上次也是这么说的）；
    - 检验对波动率变化也敏感，紧缩转折处往往伴随利率波动率的变化，两者暂时分不开。
    Say "coincides", not "leads" (dates run 2–3 years late); too few events for a statistical claim; tightening turns also move rate volatility, which the test also detects.

**2. 用假数据测试检验本身 / Testing the test on fake data**（第 28–30 页 / slides 28–30）

- **设计**：按您说的，载荷用 JKV 真实数据拟合，前 240 个月三因子、后 240 个月四因子；因子是 AR(1)，参数也从真实因子估计；期限数和真实数据一样（17 个）；扫描规则和真实数据完全一样（1%，60/60）。每种设定重复 100 次。
  As you specified: JKV loadings, three factors then four, AR(1) factors, 17 maturities, the real-data scan rule; 100 replications.
- **有一处和会上说的不同，请您确认**：不加残差的话，每一段数据正好是秩 3 或秩 4，拟合残差只剩 1e-31 的舍入误差，统计量变成纯数值噪声，纯三因子那一段也会被判出断点。所以我加了和真实拟合残差同样大小的期限噪声（0.05–0.13 个百分点），加了以后检验恢复正常。
  Without a residual the test degenerates; noise the size of the real fit residual (0.05–0.13 pp) is added, for your confirmation.
- **结果**：
  - 检验每次都能找到断点（100 次里 100 次），但平均晚 2–3 年（中位数晚 33 个月；两段噪声相同时晚 21 个月）。
  - 没有断点时，误报率只有 3–5%。
  The break is found every time but a median 33 months late; 3–5% false alarms with no break.
- **一个意外**：有断点时，d=4 也几乎每次拒绝。原因是前后两段的噪声大小不同；把两段噪声设成一样后，d=4 的拒绝率降到 8%。说明检验对残差波动率的变化也敏感，不只是对载荷变化。
  The test also reacts to a change in residual volatility (d = 4 rejects 99% of runs, 8% with equal noise).
- **含义**：
  - 检验能用；但断点日期偏晚，不能用来说"断点领先加息"，这和您说的"次数少，统计上得不出结论"一致。
  - 因子个数取少了会反复断：用 d=3 扫四因子数据，平均有 4.7 个断点。
  - 70 年代末、2008 年的断点可能部分反映利率波动率的变化。
  The test works, but dates are late, so no "breaks lead hikes"; too few factors break repeatedly; some breaks may reflect volatility.

**3. 小样本检验的问题已经说清楚 / Small N is settled**（第 21–22 页，附录 A8–A9 / slides 21–22, appendix A8–A9）

- 按论文写的协方差版，N=8–20 时 size 都在 5% 左右（最高 5.4%）；JKV 规模下是 3.4–7.4%；power 大多接近 100%，只有 N=8 时缓慢漂移那一格偏低。所以小样本下检验可用，正好回应您上次的疑虑。
  With the paper's covariance bootstrap, size stays near 5% at N = 8–20 and power is mostly near 100%; the test is usable at small N.
- 论文基准格我们 0.6%、论文 6.4% 的差异，原因是作者代码实际跑的是对角版 bootstrap。按代码跑法能复现（7.5% 对 6.4%）。这部分已经确定，移到附录 A8–A9，不再深挖。
  The paper's higher benchmark comes from its code's diagonal bootstrap; settled and moved to appendix A8–A9.
- 我们真实数据的拒绝都是 p ≤ 0.0001，远超这个误差范围。
  Our empirical rejections at p ≤ 0.0001 are far beyond that margin.

**请您定三件事 / Three decisions**（第 31 页 / slide 31）

1. 断点怎么报告：固定一个续段窗口（60 还是您说的 24），还是只报告在所有窗口下都稳健的断点？或者试更严的水平，比如 0.1%？
   How to report breaks: fix one restart window (60 or 24), report only robust breaks, or try a stricter level such as 0.1%?
2. 假数据里加和真实拟合残差同样大小的噪声，可以吗？
   Is noise the size of the real fit residual acceptable in the fake data?
3. "后半段用 Swanson 的四因子"，是指 Swanson 的货币政策因子，还是我们自己拟合的第四个因子？这次用的是后者。
   Does "Swanson's four factors" mean his policy factors or our fitted fourth factor (used here)?

---

# A. 第 6 周汇报 / Week 6 report

### A0. 今天怎么讲（一页）/ Today in one page

**PPT 结构 / Deck layout**：主线第 1–23 页（一直保持最新结论）→ 每周进展第 24–31 页（本周的证据）→ 附录 A1–A11。今天**从第 25 页讲起**，需要时跳回主线。
Main story on slides 1–23 (kept current) → weekly progress on slides 24–31 (this week's evidence) → appendix A1–A11. **Start today on slide 25** and jump back to the main story when needed.

**开场 / Opening**：老师好。上次会上的要求都做完了，有一个结论要改，最后有三件事请您定。我先用一页讲完整周，再展开。
Last meeting's requests are all done; one conclusion changes, and there are three decisions for you at the end. One slide for the whole week first, then the detail.

| 顺序 / Order | 页 / Slide | 一句话 / One line | 分钟 / Min |
|---|---|---|---|
| 1 | 25 | 本周总览：会上每条要求、结果、页码，以及收回的说法。 / This week at a glance. | 2 |
| 2 | 14–15 | （跳回主线）扫描规则不变，一直是 1%；第 15 页定义首段窗口、续段窗口等参数。 / (Main story) the rule is unchanged and was always at 1%; slide 15 defines the windows and other settings. | 2 |
| 3 | 26 | 首段窗口几乎不影响；续段窗口决定断点个数；续段 24 和 60 在 1% 下不一致。 / The restart window, not the first, sets the count; 24 and 60 disagree. | 3 |
| 4 | 27 | 四个续段窗口下都出现的 d=4 断点只有 JKV 1981-08、财政部 1993-06。 / Only 1981-08 and 1993-06 survive at d = 4. | 3 |
| 5 | 28 | 假数据设计：前三因子后四因子；必须加一点残差。 / Fake-data design; a little residual is needed. | 2 |
| 6 | 29 | 100% 找到断点，中位数晚 33 个月；没有断点时 3–5% 假阳性；噪声方差变化也会触发断点。 / Found every time, 33 months late. | 3 |
| 7 | 30 | 三条读法：日期偏晚、因子少会反复断、波动率也算。 / Three reading rules. | 2 |
| 8 | 17–19 | （跳回主线）历史对照已改为候选，加了 Great Moderation。 / (Main story) history now reads as candidates. | 2 |
| 9 | 21–22 | （跳回主线）回应会上的疑虑：协方差版在 N=8–20 时 size≈5%、power 大多≈100%。 / (Main story) the covariance bootstrap at small N. | 1 |
| 10 | 31 | 三个决定。 / Three decisions. | 3 |
| 11 | 23 | 结论第 3 条改为"载荷在少数时点变化"。 / Conclusion 3 updated. | 1 |

**时间紧 / Short version**（约 12 分钟 / about 12 min）：25 → 26 → 27 → 29 → 30 → 31。

### A1. 逐页讲法（照着讲）/ What to say, slide by slide

**第 25 页 · 本周总览 / Slide 25 · This week**
- 讲：上次您提了四件事。第一，显著性水平用 1%、换 12 和 24 个月重跑；第二，不同参数下断点要一致；第三，用假数据造一个三因子变四因子的断点，看检验能不能找出来；第四，小 N 用协方差版。每一行是做出来的结果和页码。最后一行是红色的：上周"每个 d=4 断点都在利率转折处"这句话要收回。
  Say: You asked for four things: 1% and reruns with 12 and 24 months; breaks that agree across settings; a fake 3 → 4 factor break; and the covariance bootstrap at small N. Each row gives the result and the slides. The red row withdraws last week's "every d = 4 break sits at a policy turn".

**第 14 页 · 规则（跳回主线）/ Slide 14 · The rule (main story)**
- 讲：先澄清一件事。会上我们说"现在是 5%"，我回去查了，代码一直就是 1%，上周所有结果、包括续段 12 个月的 50 个断点，都是 1% 下的。所以问题不在于水平取几，下一页解释真正的原因。
  Say: One correction first. In the meeting we said "5%", but the code has always used 1%; every result last week, including the 50 breaks with a 12-month restart, was at 1%. So the level is not the issue; the next slide shows what is.

**第 15 页 · 参数（主线）/ Slide 15 · Parameters (main story)**
- 讲：扫描里只有两个设置是我们主观选的。首段窗口：样本开头攒多少个月才做第一次检验；续段窗口：找到断点以后，新的一段要攒多少个月新数据才重新检验。主扫描两个都是 60 个月。其余的都按规则定：水平 1%、d=3/4/5 都跑、第一个窗口就拒绝时往回退、带宽按公式算。网格就是把这两个窗口各试 4 个值：4×4×2 套数据 = 32 组，每组 d=3、4、5，共 96 次扫描。
  Say: Only two settings are our choice. The first window: months of data before the sample's first test; the restart window: months of new data after a break before testing resumes. Both are 60 in the main scan. The rest follow rules: 1%, d = 3, 4, 5, retreat, bandwidth by formula. The grid tries four values of each: 4 × 4 × 2 data sets = 32 settings, each at d = 3, 4, 5: 96 scans.

**第 26 页 · 断点个数 / Slide 26 · Break counts**
- 讲：我把两个主观参数都扫了一遍：首段窗口 24、36、60、100 个月，续段窗口 12、24、36、60 个月，一共 32 组。结论有两条。首段窗口几乎不影响，24、36、60 给出的 d=4 断点完全一样。续段窗口影响很大：JKV 的 d=4，续段 24 个月有 8 个断点，60 个月只有 2 个；财政部 6 个对 4 个，而且日期不同。
- 讲：按您的标准，往前进和往后退应该一样；现在 1% 下不一样，所以光靠 1% 不够。原因是续段越短，每段检验次数越多、每次功效越低；而且前一个断点一挪，后面每一段都跟着挪。
  Say: I scanned both subjective parameters: first windows 24, 36, 60, 100 and restart windows 12, 24, 36, 60, 32 settings. The first window hardly matters. The restart window matters a lot: JKV d = 4 has 8 breaks with a 24-month restart and 2 with 60; Treasury 6 and 4, at different dates. By your standard the two should agree; at 1% they do not. Short restarts mean more tests with less power, and one moved break shifts every later segment.

**第 27 页 · 哪些断点经得住 / Slide 27 · Which breaks survive**
- 讲：每个面板四条细道，从上到下是续段 12、24、36、60 个月。青色是四条道里都出现的断点。d=4 只剩两个：JKV 1981-08，沃尔克时期利率见顶之后；财政部 1993-06，1994 年加息之前。JKV 2004 年附近大致也算。财政部 1999、2004、2019 年只在 60 个月续段出现，所以上周的说法要收回。
  Say: Four lanes per panel, restart 12 to 60 from top to bottom; teal marks breaks found in all four. At d = 4 only two remain: JKV 1981-08, after the Volcker rate peak, and Treasury 1993-06, before the 1994 hikes; JKV around 2004 roughly holds. Treasury's 1999, 2004 and 2019 appear only with a 60-month restart, so last week's claim is withdrawn.

**第 28 页 · 假数据设计 / Slide 28 · Fake-data design**
- 讲：按您说的做：载荷用 JKV 真实数据拟合，前 240 个月三因子、后 240 个月四因子；因子是 AR(1)，参数也从真实因子估计；扫描规则和真实数据完全一样。
- 讲：有一处和会上说的不一样，想请您确认：不加残差的话，每一段正好是秩 3 或秩 4，拟合残差只剩 1e-31 的舍入误差，统计量变成数值噪声，纯三因子那一段也会被判出断点。所以我加了和真实拟合残差一样大的期限噪声，0.05 到 0.13 个百分点，加了以后检验就正常了。
  Say: As you described: JKV loadings, three factors for 240 months then four, AR(1) factors with real-data parameters, the same scan rule. One difference to confirm: without a residual each half is exactly rank 3 or 4, residuals are rounding error and the statistic is numerical noise, so breaks appear even in the pure three-factor half. I added maturity noise the size of the real fit residual (0.05–0.13 pp), and the test behaves.

**第 29 页 · 假数据结果 / Slide 29 · Fake-data results**
- 讲：100 次重复，d=3 每次都找到了断点，但中位数晚 33 个月；两段噪声一样大时晚 21 个月。没有断点时，假阳性在 3% 到 5%，正常。
- 讲：有一个意外：有断点时 d=4 也几乎每次拒绝。原因是前后两段噪声大小不同，我把两段噪声设成一样后，降到 8%。也就是说，这个检验对残差波动率的变化也敏感，不只是载荷。
  Say: Over 100 runs d = 3 finds the break every time, a median 33 months late (21 with equal noise). With no break, false alarms are 3–5%. One surprise: d = 4 also rejects almost every time, because the noise level differs between the halves; with equal noise it drops to 8%. So the test also reacts to changes in residual volatility.

**第 30 页 · 怎么读真实断点 / Slide 30 · Reading the real dates**
- 讲：这三条直接影响正文的解读。第一，日期偏晚，所以"断点比加息早半年"不能说明领先，这和您上次说的"次数少、统计上得不出结论"一致。第二，因子取少了会反复断，真实数据 d=3 断点多可能部分是这个原因。第三，波动率变化也算，70 年代末、2008 年的断点可能部分反映利率波动率。
  Say: These three rules change how the main story reads: dates are late, so "a break six months before a hike" shows no lead, as you said; too few factors break repeatedly, which may explain many real d = 3 breaks; and volatility counts, so breaks in the late 1970s and 2008 may partly reflect rate volatility.

**第 17–19 页 · 历史对照（跳回主线）/ Slides 17–19 · History (main story)**
- 讲：所以正文里这三页都改了：历史时间轴加了 Great Moderation（1985–2007），底部结论改成"断点更接近政策转向而不是总统换届，d=4 经得住所有设置的只有 1981 和 1993"；事件表里这两个日期标成了青色，其余只当候选。
  Say: So these three main-story slides changed: the Great Moderation (1985–2007) is labelled, the bottom lines now say breaks sit nearer policy turns than changes of president and only 1981 and 1993 survive at d = 4, and those two dates are teal in the event table; the rest are candidates.

**第 21–22 页 · 小 N（跳回主线）/ Slides 21–22 · Small N (main story)**
- 讲：会上您担心严格按协方差版做，size 和 power 会不对。这两页就是协方差版：N=8 到 20 时 size 都在 5% 左右，power 大多接近 100%，只有 N=8 时缓慢漂移那一格偏低。所以小 N 下检验可用。按代码跑法复现论文的那部分已经确定了，移到附录 A8–A9。
  Say: You worried the covariance version would give wrong size and power; these two slides are that version: size near 5% at N = 8–20 and power mostly near 100%, low only for slow drift at N = 8. The test is usable at small N. The replication of the paper via the code's bootstrap is settled and now sits in appendix A8–A9.

**第 31 页 · 三个决定 / Slide 31 · Three decisions**
- 讲：想请您定三件事。第一，断点怎么报告：只报告所有设置下都出现的断点，还是试更严的水平，比如 0.1%？第二，假数据里加一点残差可以吗？第三，后半段用"Swanson 的四因子"，是指 Swanson 的货币政策因子，还是我们自己拟合的第四个因子？这次用的是后者。
  Say: Three decisions: report only breaks that survive every setting, or try a stricter level such as 0.1%; is a small residual in the fake data acceptable; and does "Swanson's four factors" mean his monetary-policy factors or our fitted fourth factor (used here)?

**第 23 页 · 结论（跳回主线）/ Slide 23 · Conclusions (main story)**
- 讲：整体结论不变：固定载荷被拒绝，JKV 四因子的例外是功效问题，结果在子样本和带宽下都稳健，推断可靠。只有第 3 条改了：载荷在少数时点变化，经得住所有设置的四因子断点是 1981 和 1993 年，日期只能近似地读。
  Say: The overall conclusions stand: fixed loadings are rejected, JKV's four-factor exception is a power issue, results hold across sub-periods and bandwidths, inference is sound. Only conclusion 3 changes: loadings change at a few dates, 1981 and 1993 survive every setting, and dates are approximate.

### A2. 这周做了什么 / What I did

1. **核实显著性水平**：上周 36 个扫描结果全部是 1%；扫描加了显式的 `--alpha` 参数，结果文件里都会记录（第 14 页）。
   **Checked the level**: all 36 scans last week were at 1%; the scan now records an explicit `--alpha` (slide 14).
2. **稳健性网格**：首段 24、36、60、100 × 续段 12、24、36、60，共 32 组，JKV 和财政部各 d=3、4、5（第 26–27 页，附录 A4）。
   **Robustness grid**: 32 settings for JKV and Treasury at d = 3, 4, 5 (slides 26–27, appendix A4).
3. **假数据实验**：前三因子后四因子，100 次重复，另做全程三因子、全程四因子、两段噪声相同三组对照（第 28–30 页）。
   **Fake-data experiment**: planted 3 → 4 factor break, 100 replications, three controls (slides 28–30).
4. **更新主线**：历史对照降为候选，加了 Great Moderation；结论第 3 条更新（第 17–19、23 页）。
   **Updated the main story**: history as candidates, Great Moderation, conclusion 3 (slides 17–19, 23).
5. **重排 PPT**：主线 → 每周进展 → 附录。协方差与对角 bootstrap 的比较移到附录（A8–A9），补回第 3、4 周的核函数和带宽页（A5–A7）。
   **Reorganized the deck**: main story → weekly progress → appendix; covariance vs diagonal moved to A8–A9; the week-3/4 kernel and bandwidth slides are back as A5–A7.

### A3. 和上周相比改了什么 / What changed since last week

- **收回一个说法**：上周第 17–18 页和结论第 3 条说"每个 d=4 断点都在利率转折处（1981、1993–94、1999、2004、2019）"。网格之后只有 JKV 1981-08 和财政部 1993-06 在所有续段窗口下都出现，JKV 2004/05 大致稳健；其余只当候选。
  **One claim withdrawn**: last week's slides 17–18 and conclusion 3 said every d = 4 break sits at a policy turn. After the grid only JKV 1981-08 and Treasury 1993-06 survive every restart window, with JKV 2004/05 roughly robust.
- **不再说"断点领先加息"**：检验的日期中位数晚 21–33 个月（第 29 页），领先性无从谈起。
  **No more "breaks lead hikes"**: the test dates changes a median 21–33 months late (slide 29).
- **PPT 结构**：主线（第 1–23 页）一直保持最新；每周的证据放在进展部分（本周第 24–31 页），以后按周往后接；确定但不是主结论的放附录。
  **Deck structure**: the main story (1–22) stays current; each week's evidence goes in the progress section (23–30 this week); settled side results go to the appendix.

### A4. 会议要求与完成情况 / Meeting requests and status

10 月 6 日会议的要求，逐条对应到 PPT。/ Requests from the 6 October meeting, mapped to the deck.

| # | 要求 / Request | 完成情况 / Status | 页 / Slides |
|---|---|---|---|
| 1 | P 值阈值用 1% / Use 1% | 一直是 1%；现在是显式参数 / Always 1%; now an explicit parameter | 14, 25 |
| 2 | 续段 12、24 个月重跑 / Rerun with 12 and 24 months | 32 组网格（含 12、24、36、60）/ 32-setting grid | 26–27, A4 |
| 3 | 不同参数下断点要一致 / Same breaks across settings | 首段一致，续段不一致；列出稳健断点 / First window yes, restart no; robust breaks listed | 26–27 |
| 4 | 假数据：前三因子后四因子 / Fake data 3 → 4 factors | 100% 找到，中位数晚 33 个月 / Found every time, 33 months late | 28–30 |
| 5 | 真实载荷、AR(1) 因子、期限数一致 / Real loadings, AR(1), same maturities | 照做（JKV 17 个期限）/ As asked | 28 |
| 6 | 假数据不加残差 / No residual | 检验会失效，改为加小噪声，请确认 / Breaks the test; small noise added, to confirm | 28 |
| 7 | 小 N 按协方差版 / Covariance at small N | 第 21–22 页即协方差版 / Slides 21–22 | 21–22 |
| 8 | 断点的预测性只能参考 / Predictive value is anecdotal | 不说领先，只当候选 / No lead claimed | 17–19, 30 |
| 9 | 历史阶段（Great Moderation）/ Name the periods | 加在历史时间轴上 / On the timeline | 17 |
| 10 | 发幻灯片给老师 / Send the slides | 会前或会后发 / Before or after the meeting | — |

会议逐字稿：`wk6/docs/20261006191858-Michael预定的会议-逐字稿文本-1.md`。计划和完整结果：`wk6/docs/WK6_WORK_PLAN_ZH_EN.md` 第 10 节；所有表格：`treasury_curve_research_wk6.ipynb`。
Transcript: `wk6/docs/20261006191858-Michael预定的会议-逐字稿文本-1.md`. Plan and results: `wk6/docs/WK6_WORK_PLAN_ZH_EN.md`, Section 10; tables: `treasury_curve_research_wk6.ipynb`.

### A5. 请老师决定 / Decisions for the advisor（第 31 页 / slide 31）

1. 正文只报告所有续段窗口下都出现的断点，还是试更严的水平（0.1%，需要至少 1,999 次 bootstrap）？
   Report only breaks that survive every restart window, or try a stricter level (0.1%, at least 1,999 draws)?
2. 假数据加和真实拟合残差同样大小的噪声，可以吗？
   Is noise the size of the real fit residual acceptable in the fake data?
3. "Swanson 四因子"是指 Swanson 的货币政策因子，还是我们拟合的第四个因子？
   Does "Swanson's four factors" mean his policy factors or our fitted fourth factor?

### A6. 需要主动说明的局限 / Caveats to state

- 假数据用快速模式（每个窗口 199 次 bootstrap、不做 9,999 次确认），断点只放在样本中间，只用了 JKV 的参数；"两段噪声相同"只有 50 次。
  The fake data use the quick mode (199 draws, no confirmation), one mid-sample break and JKV parameters only; the equal-noise control has 50 runs.
- "所有设置下都出现"用 ±3 个月容差，首段固定为 60 个月（首段不影响 d=4）。
  "Survives every setting" uses ±3 months with the first window fixed at 60 (it does not affect d = 4).
- 检验对残差波动率变化敏感，真实断点可能部分反映利率波动率。
  The test reacts to residual-volatility changes; real breaks may partly reflect rate volatility.
- Great Moderation 按文献标为 1985–2007；您会上说的是"95 年以后到 08 年危机"，终点一致，起点文献更早。
  The Great Moderation is labelled 1985–2007 as in the literature; you described it as about 1995 to the 2008 crisis — same end, earlier start.

### A7. 可能被问到 / Likely questions

- **"1% 下为什么还有这么多断点？"** 不是水平的问题，是逐月检验次数多：每加一个月就多一次 1% 的检验，续段越短次数越多。另外续段窗口本身规定了两个断点最少隔多久：续段 60 个月时，前一个断点后 5 年内不检验，自然看不到中间的变化。
  **"Why so many breaks at 1%?"** It is the number of monthly tests, which grows as the restart shortens; and the restart window sets a minimum spacing between breaks, so a 60-month restart cannot see a change within five years of the last break.
- **"有没有别的办法？"** 有三类：只报告稳健断点（已经能做）；更严的水平（0.1%）；断点文献里 Bai–Perron 那类 sup 检验（最正规、工作量最大）。我也初步试过"连续 k 个月拒绝才算断点"：JKV 上续段 24 和 60 能一致，财政部不行（原因是上面说的最小间隔），而且日期会往后推，所以没有继续。请您选方向。
  **"Any alternatives?"** Report robust breaks only (ready now); a stricter level (0.1%); or a Bai–Perron-style sup test (most rigorous, most work). A quick try of "k consecutive rejections" made JKV agree but not Treasury (the minimum-spacing issue) and pushed dates later, so I stopped. Your call on the direction.
- **"为什么 JKV 和财政部的断点不同？"** 两套数据的期限个数（17 对 8）、样本起点和收益率类型（零息对 par）都不同；前一个断点不同，后面整条路径就不同。两边一致的是 1993 年前后。
  **"Why do JKV and Treasury differ?"** Different maturities (17 vs 8), start dates and yield types; one different break shifts the whole path. Both agree around 1993.
- **"为什么断点日期偏晚？"** 扫描是往前逐月加数据，要等断点后积累够证据才拒绝。模拟里中位数晚 21–33 个月。
  **"Why are dates late?"** The scan grows forward and needs enough post-break data to reject; in the simulation the lag is a median 21–33 months.
- **"下一步做什么？"** 按您今天定的方向：如果选 0.1%，先跑续段 24 和 60 两组看能不能收敛（约半天）；如果选 sup 检验，先写方法设计，再实现（一到两周）。假数据也会按您对残差和 Swanson 四因子的决定重跑。
  **"Next steps?"** Follow today's decision: with 0.1%, rerun restarts 24 and 60 first (about half a day); with a sup test, write the design then implement (one to two weeks). The fake data will be rerun per your decisions on the residual and the four-factor model.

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
- **结论 3**：载荷在少数时点变化。4 因子的断点很少；在所有搜索设置下都出现的只有 JKV 1981-08（利率见顶之后两个月）和财政部 1993-06（1994 年加息之前），JKV 2004/05 大致稳健；其他日期随设置变化，只能当候选。断点更接近美联储政策转向而不是总统换届，但不能说断点领先加息。
  **Finding 3**: The loadings change at a few dates. Four-factor breaks are few; the ones found under every search setting are JKV 1981-08 (two months after the rate peaked) and Treasury 1993-06 (before the 1994 hikes), with JKV 2004/05 roughly robust; other dates move with the setting and are candidates. Breaks sit nearer turns in Fed policy than changes of president, but they do not lead the hikes.
- **结论 4**：作者代码实际跑的 bootstrap 和论文写的不同；按代码跑能复现论文 Table 3，但在我们这种期限少的数据上会严重过度拒绝，所以实证用论文写的版本。
  **Finding 4**: The authors' code runs a different bootstrap from the one in the paper; run that way it reproduces Table 3, but it over-rejects badly on data with few maturities like ours, so our tests use the paper's version.
- **结论 5**：检验能找到人为设定的"三因子变四因子"断点（100 次里 100 次），没有断点时假阳性 3–5%；但日期偏晚（中位数晚 21–33 个月），而且残差波动率的变化也会被判成断点。
  **Finding 5**: The test finds a planted three-to-four-factor break (100 of 100 runs), with 3–5% false alarms when there is none; but it dates breaks late (a median 21–33 months) and also reads a change in residual volatility as a break.

---

## B2. 概念 / Concepts

| 概念 | 解释 | Term | Explanation |
|---|---|---|---|
| 因子 | 推动很多期限一起动的共同力量，如整体利率水平；看不见，要估计。 | factor | A common force that moves many maturities together, e.g. the overall rate level; unobserved, so estimated. |
| 载荷 | 某个期限对某个因子的敏感度。本项目检验的就是它变不变。 | loading | A maturity's sensitivity to a factor. Whether it changes is what this project tests. |
| 秩 d | 模型允许几个因子。d=3 是传统的水平/斜率/曲率；也看 d=4、5，因为因子更多的固定模型可能模仿载荷的变化。 | rank d | How many factors the model allows. d = 3 is the classic level/slope/curvature; d = 4, 5 are also tested because a fixed model with more factors can mimic changing loadings. |
| 全局 / 局部 PCA | 全局：全部月份估一组固定载荷（原假设）。局部：每个月加权使用附近月份重新估，载荷可以变（备择假设）。 | global / local PCA | Global: one fixed set of loadings from all months (null). Local: re-estimated each month from weighted nearby months, so loadings can change (alternative). |
| 带宽 h | 局部估计看多远。JKV 的 h≈0.149，即目标月前后约 71 个月，越近权重越大。 | bandwidth h | How far the local fit looks. For JKV h ≈ 0.149, about 71 months each side, with nearer months weighted more. |
| M 和 J | M：局部和固定拟合的平均差距。J：M 减去偏差再除以标准差，越大越不像噪声。 | M and J | M: the average gap between the local and fixed fits. J: M minus its bias, divided by its standard deviation; larger means less like noise. |
| bootstrap 和 p 值 | 假设载荷固定，按残差造很多份假数据，每份算一次 J，得到原假设下 J 的分布；真实 J 越靠右，p 越小。 | bootstrap, p-value | Assume fixed loadings, build many artificial data sets from the residuals, compute J on each to get its null distribution; the further right the real J, the smaller p. |
| 拒绝 | p < 0.01 就拒绝“载荷固定”。不拒绝不等于证明固定，只是证据不够。 | reject | Reject fixed loadings when p < 0.01. Not rejecting does not prove they are fixed; the evidence is just not strong enough. |
| 99% 临界值 | bootstrap 分布的 99% 分位数，J 超过它就拒绝；图上常画成虚线。 | 99% critical value | The 99th percentile of the bootstrap distribution; reject when J exceeds it. Usually drawn as a dashed line. |
| size / power | size：载荷真的固定时错误拒绝的比例，应接近 5%。power：载荷真的在变时能发现的比例，越高越好。 | size / power | Size: how often the test wrongly rejects when loadings are truly fixed; should be near 5%. Power: how often it detects loadings that truly change; higher is better. |
| 断点 | 顺序扫描时第一个让检验拒绝的月份，固定结构在这里失效。 | break | In a sequential scan, the first month that makes the test reject; the fixed structure fails there. |
| 协方差 / 对角 bootstrap | 造假数据时误差是否保留期限之间的相关性。论文写的是协方差版，作者代码实际跑的是对角版（每个期限独立）。 | covariance / diagonal bootstrap | Whether the artificial errors keep the correlation across maturities. The paper describes the covariance version; the authors' code actually runs the diagonal one (each maturity independent). |
| 首段 / 续段窗口 | 断点扫描里，第一段从多少个月开始检验（首段），断点之后新的一段从多少个月开始检验（续段）。 | first / restart window | In the break scan, the window length at which testing starts in the first segment, and after each break. |
| 稳健断点 | 在四个续段窗口（12、24、36、60 个月）下都出现、日期相差不超过 3 个月的断点。 | robust break | A break found under all four restart windows (12, 24, 36, 60 months), dated within 3 months. |
| DGP | 仿真里生成数据的设定。论文 DGP 1–3 载荷固定（测 size），DGP 4–7 载荷变化（测 power）。 | DGP | The data-generating setup in a simulation. The paper's DGPs 1–3 have fixed loadings (size), DGPs 4–7 changing ones (power). |

---

## B3. 逐页讲稿 / Slide by slide

## 主线 / Main story（第 1–23 页 / slides 1–23）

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

**4 · 数据长什么样（热力图）/ What the data look like (heat map)**
- 怎么读：每行一个期限（短端在上），每列一年，颜色越深利率越高，两张图用同一个刻度。
  How to read: Rows are maturities (short end on top), columns are years, darker is higher, one colour scale for both panels.
- 看点：1979–84 沃尔克时期利率最高；2009–15 和 2020–21 短端贴近零而长端还在动。
  What stands out: Rates peak in the 1979–84 Volcker years; in 2009–15 and 2020–21 the short end sits at zero while the long end still moves.
- 讲法：曲线的水平和形状在不同时期差别很大，这正是固定载荷要描述的对象。
  Say: The curve's level and shape change a lot across periods; that is what a fixed-loading model has to describe.

### 方法 / Method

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
- 讲法：这是续段 60 个月的结果。d=3 的断点多，d=4 的断点少、间隔长。接下来对照历史；但要先说明：换了搜索设置以后只有少数断点还在，检验给的日期也偏晚（第 6 周进展，第 26–30 页），所以历史对照只当候选。
  Say: This is the 60-month-restart scan. d = 3 breaks often, d = 4 rarely. Next comes the history comparison, with one caveat up front: only a few breaks survive other search settings and the test dates changes late (week-6 progress, slides 26–30), so the matches are candidates.

**17 · 断点和政策历史 / The breaks against policy history**
- 怎么读：一条 1970–2026 年的时间轴。最上面是历任总统（蓝色民主党、红色共和党）和主要财政政策，中间是美联储主席和加息（红）、降息（绿）周期，灰色竖条是 NBER 衰退期，红线标出 1973–82 年的大通胀；下面四行是 JKV 和财政部 d=3、d=4 的断点。
  How to read: One timeline for 1970–2026. Top: presidents (blue Democrat, red Republican) and fiscal milestones; then Fed chairs and tightening (red) and easing (green) cycles; grey bands are NBER recessions and the red line marks the 1973–82 Great Inflation; the bottom four rows are the d = 3 and d = 4 breaks for JKV and Treasury.
- 刻度：底部每年一个刻度，断点区域有逐年竖线（每 5 年加深），可以把断点直接对到年份。
  Ticks: There is a tick for every year along the bottom, and yearly gridlines (darker every five years) behind the break rows, so each break lines up with its year.
- 结论：断点集中在美联储政策转向的时候（1981、1984、1994、1998、2004–07、2016、2019、2024），而不是总统换届的时候；大的财政事件（1981、2017 年减税，2020–21 年纾困）附近没有系统性的断点。
  Result: Breaks cluster at turns in Fed policy (1981, 1984, 1994, 1998, 2004–07, 2016, 2019, 2024), not at changes of president; there is no systematic break near the big fiscal events (the 1981 and 2017 tax cuts, the 2020–21 relief).
- 第 6 周补充：时间轴顶上加了 Great Moderation（1985–2007）；底部结论改为"断点更接近政策转向而不是总统换届；d=4 在所有设置下都出现的只有 1981 和 1993 年"。
  Week 6: the Great Moderation (1985–2007) is labelled at the top; the bottom line now reads that breaks sit nearer Fed turns than changes of president, and only 1981 and 1993 survive every setting at d = 4.
- 讲法：曲线结构的变化更接近货币政策而不是财政政策；这是对照，不是因果结论，而且日期偏晚（第 30 页）。
  Say: Changes in the curve's structure sit nearer monetary than fiscal policy; a comparison, not a causal claim, and the dates run late (slide 30).

**18 · 断点和利率、通胀、失业率 / The breaks against the policy rate, inflation and unemployment**
- 怎么读：上面一格是联邦基金利率（深蓝）和 CPI 同比通胀（红），下面一格是失业率（绿），都是 FRED 的月度数据。粉色竖条是加息周期，灰色是衰退期，左上红线是 1973–82 年的大通胀。黑色实线是 JKV 的 d=4 断点，黑色虚线是财政部的 d=4 断点，顶上标了年月；最下面两行小刻度是 d=3 断点。底部每年一个刻度。
  How to read: The top panel shows the Fed funds rate (navy) and CPI inflation year on year (red), the lower panel unemployment (green), all monthly from FRED. Pink bands are tightening cycles, grey recessions, and the red bar at top left the 1973–82 Great Inflation. Solid black lines are JKV d = 4 breaks and dashed lines Treasury d = 4 breaks, dated at the top; the two tick rows at the bottom are d = 3 breaks. There is a tick for every year.
- 第 6 周更正：在所有设置下都出现的只有 1981 和 1993 年；1999、2004、2019 年的竖线只在续段 60 个月时出现，底部结论栏已改。下面是上周的描述，只当候选：
  Week 6 correction: only 1981 and 1993 survive every setting; the 1999, 2004 and 2019 lines appear only with a 60-month restart, and the bottom bar now says so. Last week's description below is candidates only:
- 上周的读法：每个 d=4 断点都在利率的转折处。JKV 1981-08 在联邦基金利率 1981 年 6 月 19.1% 的高点之后两个月，通胀已从 14.6% 回落到 10.8%；财政部 1993-06、1999-02、2004-03 都在利率低点附近、新一轮加息之前几个月（2004-03 时利率只有 1%）；JKV 2004-12 在那轮加息的中途；2019-11 在 2019 年三次降息之后。
  Last week's reading: Every d = 4 break sits where the policy rate turns. JKV 1981-08 comes two months after the Fed funds peak of 19.1% in June 1981, with inflation already down from 14.6% to 10.8%; Treasury 1993-06, 1999-02 and 2004-03 sit near the rate's lows, months before a hiking cycle (the rate was 1% in 2004-03); JKV 2004-12 is midway through those hikes; 2019-11 follows the 2019 cuts.
- 注意：断点后要等 60 个月才能再检验，所以 2022 年的通胀和加息在财政部 d=4 这一行还检验不到。这是对照，不是因果结论。
  Caution: After a break the scan waits 60 months, so the 2022 inflation and hikes cannot yet show up in the Treasury d = 4 row. A comparison, not a causal claim.

**19 · d=4 的候选事件 / Candidate events, d = 4**
- 怎么读：每个断点和一年内最近的政策或市场事件，括号里是断点在事件之后几个月（负数是事件在断点之后）；* 是临界断点（p 在 0.008–0.01，日期约 ±1 个月），† 是回退确定的断点。
  How to read: Each break with the nearest policy or market event within a year; the bracket gives months after the event (negative means the event came after the break); * marks borderline breaks (p 0.008–0.01, dated to about ±1 month), † breaks dated by retreat.
- 结论：6 个断点都有候选事件：JKV 1981-08（1981 年衰退、收益率见顶后 1 个月）、2004-12（2004 年加息后 6 个月）；财政部 1993-06、1999-02、2004-03（1994、1999、2004 年三轮加息之前几个月）和 2019-11（2019 年降息后 4 个月）。
  Result: All 6 breaks have a candidate: JKV 1981-08 (a month after the 1981 recession began and yields peaked) and 2004-12 (6 months into the 2004 tightening); Treasury 1993-06, 1999-02 and 2004-03 (a few months before the 1994, 1999 and 2004 tightenings) and 2019-11 (4 months after the 2019 cuts).
- 第 6 周更正：标题改为"只有 1981 和 1993 年的 d=4 断点经得住所有设置"，这两个日期标成青色。
  Week 6 correction: the title now says only the 1981 and 1993 d = 4 breaks survive every setting, and those two dates are in teal.
- 讲法：上周说"财政部断点在加息前几个月，符合市场提前定价"，现在收回：1999、2004 年断点不稳健，而且检验的日期本来就偏晚，看不出领先。只当候选。
  Say: Last week's "Treasury breaks come months before hikes, as markets price them in" is withdrawn: the 1999 and 2004 breaks are not robust and the test dates changes late, so no lead can be read. Candidates only.

**20 · d=3 的候选事件 / Candidate events, d = 3**
- 结论：16 个断点里 15 个在一年内有候选事件。紧贴事件（3 个月以内）的有：1984-05（1984 年加息）、1998-09（LTCM 危机降息，当月）、2006-04（这轮加息最后一次之前）、财政部 1997-05（亚洲金融危机之前 2 个月）、2004-06（2004 年加息，当月）、2007-10（次贷）、2016-03（2015 年 12 月加息之后）、2024-08（2024 年首次降息）。
  Result: 15 of 16 breaks have a candidate within a year. Those within three months: 1984-05 (the 1984 tightening), 1998-09 (the LTCM easing, same month), 2006-04 (just before the last hike of that cycle), and for Treasury 1997-05 (two months before the Asian crisis), 2004-06 (the 2004 tightening, same month), 2007-10 (subprime), 2016-03 (after the December 2015 liftoff) and 2024-08 (the 2024 first cut).
- 注意：1977-02 一年内没有找到候选事件；1974-08 离 1973 年 10 月石油禁运有 10 个月，比较松。d=3 断点多，说明固定三因子很难长期维持。
  Caution: 1977-02 has no candidate within a year, and 1974-08 is a loose 10 months after the October 1973 oil embargo. d = 3 breaks often, so a fixed three-factor model rarely holds for long.

### 检验在小样本下可靠 / The test is reliable at small N

**21 · 小样本 size（论文写的 bootstrap）/ Size at small N (paper's bootstrap)**
- 怎么读：载荷真的固定时的拒绝率（%），应接近 5%；绿色明显低于 5%，灰色接近，红色偏高；右边是我们的样本规模。
  How to read: Rejection rates (%) when loadings are truly fixed, which should be near 5%; green is clearly below, grey close, red above; our sample sizes are on the right.
- 结论：N=8–20 时最高 5.4%，检验不会乱报；JKV 规模下是 3.4–7.4%。论文基准格我们 0.6%、论文 6.4%，原因见附录 A8。
  Result: The maximum at N = 8–20 is 5.4%, so the test does not raise false alarms; at the JKV size it is 3.4–7.4%. At the paper's benchmark we get 0.6% vs the paper's 6.4%; appendix A8 explains why.

**22 · 小样本 power（论文写的 bootstrap）/ Power at small N (paper's bootstrap)**
- 怎么读：载荷真的在变时的拒绝率；绿色 ≥80%，灰色 50–80%，红色 <50%。
  How to read: Rejection rates when loadings truly change; green ≥ 80%, grey 50–80%, red < 50%.
- 结论：JKV 规模下所有设计 ≥90%；弱点是 N=8 时的缓慢漂移（约 30%），所以财政部的“不拒绝”说明力有限。
  Result: At the JKV size every design is ≥ 90%; the weak spot is slow drift at N = 8 (about 30%), so Treasury non-rejections carry little weight.

### 结论 / Conclusion

**23 · 结论 / Conclusions**
- 看什么：整个研究的五条结论和一句含义，正文最后一页。
  What: The study's five conclusions and its implication, on the last main slide.
- 结论：① 固定载荷被拒绝：财政部官方数据在 3、4、5 个因子下都拒绝（6/6 个检验），JKV 拒绝传统的三因子模型；② 唯一的例外是功效问题：JKV 四因子不拒绝来自 1970 年代，样本从 1977 到 1986 年任何一年开始都拒绝；③ 载荷在少数时点变化：在所有搜索设置下都出现的四因子断点只有 JKV 1981 年和财政部 1993 年，其他日期只是候选，而且日期偏晚；④ 结论稳健：在不同时间段、两套数据的重叠期、0.5 到 2 倍的所有带宽下，这些拒绝都成立；⑤ 推断可靠：论文写的协方差 bootstrap 在我们的样本规模下能控制 size（5–7%），论文 Table 3 反映的是作者代码里的对角 bootstrap，它在期限少、相关强的数据上会过度拒绝。
  Conclusions: ① fixed loadings are rejected: official Treasury yields reject them with 3, 4 and 5 factors (6 of 6 tests), and JKV rejects the classic three-factor model; ② the one exception is a power problem: JKV's four-factor non-rejection comes from the 1970s, and every sample starting from 1977 to 1986 rejects; ③ the loadings change at a few dates: the four-factor breaks found under every search setting are JKV 1981 and Treasury 1993, the other dates are candidates, and dates run late; ④ the rejections hold across sub-periods, across the two data sources on their overlap, and at every bandwidth from 0.5× to 2×; ⑤ the inference is sound: the paper's covariance bootstrap holds size at our sample sizes (5–7%), while the paper's Table 3 reflects the released code's diagonal bootstrap, which over-rejects with few, correlated maturities.
- 讲法：含义是，给国债收益率曲线建模时应该允许载荷随时间变化；单个断点的日期只能近似地读。
  Say: The implication is that models of the Treasury curve should let loadings change over time; individual break dates are only approximate.

## 第 6 周进展 / Week 6 progress（第 24–31 页 / slides 24–31）

**24 · 分隔页：每周进展 / Divider: weekly progress** — 说明：正文主线已经按最新结论更新；每周会上要求做的事和得到的证据放在这里，按周往后接。
  Say: the main story is kept current; what each meeting asked for and the evidence stay here, week after week.

**25 · 本周更新 / This week**
- 看什么：10 月 6 日会上的每条要求、做出了什么、在第几页；最后一行是收回的说法（红色）。
  What: Each request from the 6 October meeting, what it found and where it is; the last row (red) is what is withdrawn.
- 讲法：先用这一页讲完整周的结论，再挑第 26–27、29–30 页展开；最后到第 31 页请老师定三件事。
  Say: Use this slide to give the whole week in one pass, then open slides 26–27 and 29–30; end on slide 31 with the three decisions.

**26 · 稳健性（一）：断点个数 / Robustness (1): break counts**
- 怎么读：每行一个数据集和秩，每列一个续段窗口（12、24、36、60 个月）；格子里是四个首段窗口（24、36、60、100 个月）下断点个数的范围，颜色越深断点越多。
  How to read: Rows are data sets and ranks, columns restart windows (12, 24, 36, 60 months); each cell is the range of break counts over the four first windows (24, 36, 60, 100 months), darker for more breaks.
- 结论：首段窗口几乎不影响，24、36、60 个月的 d=4 断点完全一样；续段窗口影响很大：JKV d=4 续段 24 个月有 8 个断点，60 个月只有 2 个；财政部 6 个对 4 个，日期也不同。
  Result: The first window hardly matters (24, 36 and 60 months give identical d = 4 breaks); the restart window matters a lot: JKV d = 4 has 8 breaks with a 24-month restart and 2 with 60; Treasury 6 and 4, at different dates.
- 讲法：按您的标准，往前进、往后退的结论应该一样；在 1% 下续段 24 和 60 不一样，所以光靠 1% 还不够。
  Say: By your standard the two searches should agree; at 1% a 24- and a 60-month restart do not, so 1% alone is not enough.

**27 · 稳健性（二）：哪些断点经得住 / Robustness (2): which breaks survive**
- 怎么读：每个面板四条细道，从上到下是续段 12、24、36、60 个月；每条竖线是一个断点；青色带标出四条道里都出现（相差 3 个月以内）的断点，左边列出年份。
  How to read: Each panel has four lanes, restart 12, 24, 36 and 60 months from top to bottom; each tick is a break; teal bands mark breaks found in all four lanes (within 3 months), with their years on the left.
- 结论：d=4 只剩 JKV 1981-08 和财政部 1993-06；JKV 2004 年在 12、24、60 个月续段都有，36 个月时推到 2005-10，算大致稳健；财政部 1999、2004、2019 年只在 60 个月续段出现。d=3 稳健的是 JKV 1974、2006 年和财政部 1993、1997、2004、2007 年。
  Result: At d = 4 only JKV 1981-08 and Treasury 1993-06 remain; JKV's 2004 break appears with 12, 24 and 60-month restarts and moves to 2005-10 with 36, so it is roughly robust; Treasury's 1999, 2004 and 2019 appear only with a 60-month restart. Robust d = 3 breaks: JKV 1974 and 2006; Treasury 1993, 1997, 2004 and 2007.
- 讲法：上周"每个 d=4 断点都在利率转折处"的说法要收回，正文里的历史对照（第 17–20 页）只当候选。
  Say: Last week's claim that every d = 4 break sits at a policy turn is withdrawn; the history matches in the main story (slides 17–20) are candidates only.

**28 · 假数据（一）：设计 / A planted break (1): design**
- 看什么：用真实数据的参数造收益率曲线，前 240 个月三因子，后 240 个月四因子，看检验能不能找到这个断点。
  What: Yield curves built from real-data parameters, three factors for 240 months and four for the next 240, to see whether the test finds the break.
- 做法：载荷来自 JKV 17 个期限的主成分；每个因子是 AR(1)，系数和冲击大小用真实因子估计；收益率 = 载荷 × 因子 + 一点期限噪声；扫描规则和真实数据完全一样，d=3、d=4 各扫一遍，每种设定 100 次。
  How: Loadings from a PCA of JKV's 17 maturities; each factor an AR(1) with persistence and shock size from the real factors; yields = loadings × factors + a little maturity noise; the scan rule is the real-data one, at d = 3 and d = 4, 100 replications per setup.
- 要点：不加噪声时每一段正好是秩 3 或秩 4，残差只剩舍入误差，J 成了数值噪声，纯三因子段也会被判出断点；加上和真实拟合残差同样大小的噪声后检验恢复正常。
  Key point: Without noise each half is exactly rank 3 or 4, residuals are rounding error and J is numerical noise, so breaks appear inside the pure three-factor half; noise the size of the real fit residual restores the test.

**29 · 假数据（二）：结果 / A planted break (2): results**
- 怎么读：左图是 d=3 扫描在真实断点之后第一个断点出现的时间（100 次）；右表是各种设定下出现任何断点的比例。
  How to read: Left, when the d = 3 scan first breaks after the true break (100 runs); right, the share of runs with any break, by setup.
- 结论：每次都找到（100%），但中位数晚 33 个月（两段噪声一样大时晚 21 个月）；没有断点时假阳性：全程三因子 d=3 为 3%，全程四因子 d=4 为 5%。意外的是 d=4 在有断点时也 99% 拒绝；把两段噪声设成一样大后降到 8%，所以是噪声方差的变化触发的。
  Result: The break is found every time (100%) but a median 33 months late (21 with equal noise in both halves); with no break, false alarms are 3% (three factors, d = 3) and 5% (four factors, d = 4). Unexpectedly d = 4 also rejects in 99% of runs with the planted break; with equal noise it falls to 8%, so the change in noise variance is what triggers it.

**30 · 假数据（三）：怎么读真实断点 / A planted break (3): reading the real dates**
- 三条读法：① 日期偏晚：已知变化中位数晚 33 个月才被找到，所以"断点出现在加息前半年"不能说明领先；② 因子少会反复断：四因子数据用 d=3 扫平均 4.7 个断点，真实数据 d=3 断点多可能部分是少了一个因子；③ 波动率也算：只是噪声大小变化，d=4 就 99% 拒绝，70 年代末、2008 年附近的断点可能部分反映利率波动率。
  Three rules: ① dates are late: a known change is found a median 33 months after it happens, so a break six months before a hike does not show a lead; ② too few factors break repeatedly: d = 3 on four-factor data finds 4.7 breaks on average, so the many real d = 3 breaks may partly reflect a missing factor; ③ volatility counts: a change in noise size alone makes d = 4 reject 99% of the time, so late-1970s and 2008 breaks may partly reflect rate volatility.
- 讲法：回到正文第 17–20 页的历史对照时，用这三条来读：日期是近似的、偏晚的，只有少数经得住所有设置。
  Say: Back in the main story (slides 17–20), read the history matches with these three rules: the dates are approximate and late, and only a few survive every setting.

**31 · 小结 / Summary**
- 已确立：所有扫描都是 1%；首段窗口几乎不影响；检验能找到人为设定的断点，没有断点时假阳性 3–5%；小 N 下论文写的 bootstrap 能控制 size。
  Settled: every scan is at 1%; the first window hardly matters; the test finds a planted break, with 3–5% false alarms when there is none; at small N the printed bootstrap holds size.
- 注意：续段 24 和 60 个月在 1% 下不一致；d=4 在所有设置下都出现的只有 JKV 1981-08 和财政部 1993-06；日期中位数晚 33 个月；波动率突变也会被判成断点。
  Keep in mind: 24- and 60-month restarts disagree at 1%; only JKV 1981-08 and Treasury 1993-06 survive every setting at d = 4; dates run a median 33 months late; volatility jumps also read as breaks.
- 请老师决定：① 只报告所有设置下都出现的断点，还是试更严的水平（0.1%）；② 假数据加小残差是否可以；③ "Swanson 四因子"指哪一个。
  For the advisor: ① report only breaks that survive every setting, or try a stricter level (0.1%); ② is a small residual in the fake data acceptable; ③ which "Swanson four factors" is meant.

## 附录 / Appendix（有人问再翻 / for questions）

**分隔页 / Divider** — 四组：A1–A4 断点扫描的检查，A5–A7 核函数和带宽，A8–A9 协方差与对角 bootstrap，A10–A11 Table 3 细节。
  Four groups: A1–A4 break-scan checks, A5–A7 kernel and bandwidth, A8–A9 covariance vs diagonal bootstrap, A10–A11 Table 3 detail.

**A1 · 续段 12 个月 / 12-month restart** — 同样的扫描，断点后从 12 个月就重开：断点从 27 个增加到 50 个，几乎每两三年一个，原因见第 14 页；第 26–27 页把 12、24、36、60 个月放在一起比较。
  The same scan restarting at 12 months after each break: 50 breaks instead of 27, about one every two or three years; slide 14 explains why, and slides 26–27 compare 12, 24, 36 and 60 months.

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
- 上周为什么没对上：第四周逐项改成 MATLAB 的五处做法，size 最多 2%，所以当时没解释清；原因是上次照抄的是代码里那条协方差分支，而 MATLAB 根本走不到那里。
  Why last week's check missed it: Week 4 switched five choices to MATLAB's and size stayed at most 2%, because that check copied the covariance branch of the code, which MATLAB never reaches.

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
