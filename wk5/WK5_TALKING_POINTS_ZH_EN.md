# 讲稿：国债收益率曲线的因子载荷是否随时间变化
# Talking points: do Treasury factor loadings change over time?

对应 `wk5/treasury_pca.pptx`（正文 25 页 + 附录 5 页）。**A 部分是本周汇报**，每周替换；**B 部分是项目主体**（项目、概念、逐页讲稿、时间轴），每周在上面精进。表格数字见 `treasury_curve_research_wk5.ipynb`。
Matches `wk5/treasury_pca.pptx` (25 main slides + 5 appendix). **Part A is this week's report**, replaced every week; **Part B is the project body** (project, concepts, slide-by-slide notes, timeline), refined week by week. Tables are in `treasury_curve_research_wk5.ipynb`.

---

# A. 第 5 周汇报 / Week 5 report

### A0. 今天怎么讲（一页）/ Today in one page

**开场 / Opening**：上次的四件事都做完了；最后有三件事请您定。
All four items from last meeting are done; three decisions at the end.

| 页 / Slide | 一句话结论 / One-line point | 分钟 / Min |
|---|---|---|
| 10 | 财政部 d=3/4/5 全拒绝；JKV 只有 d=4、5 不拒绝。 / Treasury rejects every rank; JKV fails to reject only at d = 4, 5. | 2 |
| 12 | 样本从 1977 年以后开始，JKV d=4 也拒绝；1970–76 只占 18% 的月份，却占 30% 的误差。 / Start in 1977 or later and JKV d = 4 rejects; 1970–76 is 18% of months but 30% of the misfit. | 3 |
| 13 | 70 年代把 bootstrap 门槛抬高（21→61），J 只从 40 升到 65：是功效下降，不是载荷固定。 / The 1970s raise the bar (21 → 61) faster than J (40 → 65): lost power, not fixed loadings. | 3 |
| 14 | 新规则：60 个月起、往回退、60 个月重开；用 12 个月会有 50 个断点，多是假的。 / New rule: 60 months, retreat, 60-month restart; a 12-month restart gives 50 mostly false breaks. | 2 |
| 15 | 27 个断点全部有日期；d=4 很少。 / 27 breaks, all dated; few at d = 4. | 2 |
| 16 | 断点跟美联储政策转向走，不跟总统换届。 / Breaks follow Fed turns, not presidents. | 2 |
| 17 | 每个 d=4 断点都在利率转折处：1981 年见顶、1993/99/04 年加息前的低点、2019 年降息后。 / Every d = 4 break sits where the policy rate turns: the 1981 peak, the lows before the '94/'99/'04 hikes, after the '19 cuts. | 3 |
| 22 | 论文 Table 3 是用代码里的对角 bootstrap 跑出来的；按代码跑能复现（7.5% 对 6.4%）。 / Table 3 comes from the code's diagonal bootstrap; run that way it replicates (7.5% vs 6.4%). | 4 |
| 23 | 在我们的数据上对角版 size 12–82%，协方差版 5–7%，所以实证全部用协方差版。 / On our data the diagonal version's size is 12–82%, the covariance one 5–7%, so all our tests use the covariance version. | 2 |
| 24 | 三个决定：60 个月重开？对角版只用于复现？请您在 MATLAB 里打印 `p`。 / Three decisions: 60-month restart? Diagonal only for replication? Please print `p` in MATLAB. | 3 |
| 25 | 固定载荷被拒绝，载荷随货币政策变化。 / Fixed loadings are rejected; loadings move with monetary policy. | 1 |

**可能被问 / If asked**：JKV 和财政部断点为什么不同？两边都在 2004 年断；1993 年 JKV 的 p≈0.02–0.04，差一点过线；其余差异来自样本区间和"前一个断点决定下一段起点"。所有实证（包括第 20–21 页）都用协方差 bootstrap，和论文正文一致。
Why do JKV and Treasury breaks differ? Both break around 2004; in 1993 JKV's p was 0.02–0.04, just short; the rest comes from sample spans and each break setting the next start. All empirics (slides 20–21 included) use the covariance bootstrap, as printed in the paper.

**时间紧 / Short version**：10 → 13 → 17 → 22 → 24（约 15 分钟 / about 15 min）。

### A1. 这周做了什么 / What I did

1. **断点检测按新规则重做**：首段 60 个月起；第一个窗口就拒绝时往回退；断点后从 60 个月重开。12 个月续段和首段 100 个月也都跑了，放在附录（第 14–19 页，附录 A1–A3）。
   **Redid the break scan with the new rule**: a 60-month first window, retreat when the first window rejects, a 60-month restart. The 12-month restart and the 100-month first window were also run and are in the appendix (slides 14–19, A1–A3).
2. **核对 d=3、d=4 断点对应的历史事件**，并加了两页 1970–2026 年的时间轴：一页是总统和财政政策、美联储主席、加息降息周期、衰退期；另一页把断点直接画在联邦基金利率、CPI 通胀和失业率上（第 16–19 页）。
   **Checked the d = 3 and d = 4 breaks against history** and added two 1970–2026 timelines: one with presidents and fiscal policy, Fed chairs, tightening and easing cycles and recessions; one plotting the breaks on the Fed funds rate, CPI inflation and unemployment (slides 16–19).
3. **70 年代用图说明**：为什么 JKV 全样本不拒绝 d=4（第 12–13 页）。
   **Charted the 1970s**: why full-sample JKV does not reject d = 4 (slides 12–13).
4. **找到复现不出论文 Table 3 的原因**，并按作者代码的实际跑法复现了 Table 3/4（第 22–23 页，附录 A4–A5）。
   **Found why Table 3 did not replicate** and reproduced Tables 3–4 the way the authors' code actually runs (slides 22–23, A4–A5).
5. **找回第三周的图、统一 PPT**：热力图、J 分布、不同时间段；全部 14 号字，按主题组织，最后加了结论页（第 4、9、11、25 页）。
   **Restored the week-3 visuals and unified the deck**: heat map, J distribution, sub-periods; all 14-pt, organized by topic, with a closing conclusions slide (slides 4, 9, 11, 25).
6. **独立核对**：另外两轮独立检查核对了全部数字和代码，查出的问题都已修正。
   **Independent checks**: two separate reviews checked every number and the code; everything they found is fixed.

### A2. 我的思考 / My reasoning

- **为什么续段用 60 个月而不是 12 个月**：12 个月的窗口几乎没有功效，而逐月检验相当于连续做很多次 1% 的检验，即使结构没变也会碰到假断点；结果是 50 个断点、每两三年一个，没法解释。60 个月时只有 27 个，d=4 的断点都能对上政策转向。
  **Why a 60-month restart, not 12**: 12-month windows have almost no power, and testing month after month at 1% piles up false breaks even when nothing changed; the result is 50 breaks, one every two or three years, which cannot be interpreted. With 60 months there are 27, and the d = 4 ones line up with policy turns.
- **为什么一定要往回退**：第一个窗口一满就拒绝时，旧规则把窗口边界当成断点，这个日期没有意义；往回退找到真正开始不稳定的月份，每个断点才有可信的日期。
  **Why retreat is needed**: when the first window rejects at once, the old rule recorded the window edge as the break, which is not a real date; retreating finds the month where stability actually ends, so every break has a credible date.
- **70 年代不是数据问题**：按您说的，那是高通胀和沃尔克时期留下的痕迹。关键在于这种拟合差会被 bootstrap 当成噪声，所以全样本不拒绝是功效下降，不能当作固定载荷成立的证据。
  **The 1970s are not a data problem**: as you said, they reflect the inflation and Volcker years. The point is that the bootstrap treats this misfit as noise, so the full-sample non-rejection is lost power, not evidence for fixed loadings.
- **为什么实证不换成代码版 bootstrap**：它能复现论文的表，但在我们这种期限少、期限之间相关强的数据上 size 是 12–82%；论文写的协方差版是 5–7%。复现论文和做我们的实证是两件事。
  **Why the empirics keep the printed bootstrap**: the code's version reproduces the paper's tables, but on data with few, highly correlated maturities its size is 12–82%, against 5–7% for the printed covariance version. Reproducing the paper and testing our data are separate questions.
- **断点只当候选**：每个窗口都是一次 1% 的检验，扫描越长越会碰到偶然的断点，所以只说"断点集中在政策转向附近"，不做因果结论。
  **Breaks are candidates**: each window is a fresh 1% test, so a long scan will find some breaks by chance; I only claim that breaks cluster near policy turns, with no causal conclusion.

### A3. 和上周相比改了什么 / What changed since last week

- **断点规则**：100 个月、不回退 → 60 个月、往回退、60 个月续段；没有日期的断点 15 → 0。JKV d=4 的 1981-08 和 2004-12 和上周一样；财政部 1981–2026 年 d=4 现在是 1993-06、1999-02、2004-03、2019-11，**上周的 2008-09 不在了**（1990–2026 年样本里仍有 2008-09），因为前面的断点移动后，后面的检验窗口跟着变了。上周的结果在附录 A2。
  **Break rule**: 100 months, no retreat → 60 months, retreat, 60-month restart; undated breaks 15 → 0. JKV d = 4 keeps 1981-08 and 2004-12; Treasury 1981–2026 d = 4 is now 1993-06, 1999-02, 2004-03 and 2019-11, **and last week's 2008-09 is gone** (it remains in the 1990–2026 sample), because earlier breaks moved and shifted the later windows. Last week's result is in appendix A2.
- **断点代码修过一个错误**：往回退找到日期时，旧代码漏记了那段稳定期和它的断点，重新开始也早了一个月；已修正并全部重跑。
  **A break-scan bug was fixed**: when retreat dated a break, the old code dropped that stable stretch and its break and restarted one month early; fixed and all scans rerun.
- **Table 3 的差距解释清楚了**：上周以为是作者另有代码，这次发现是 `MultiNormal.m` 的分支问题；上周的对照照抄了代码里那条协方差分支，但 MATLAB 根本走不到那里。
  **The Table 3 gap is explained**: last week I guessed the authors used other code; it is the `MultiNormal.m` branch, and last week's check copied the covariance branch, which MATLAB never reaches.
- **改正了一个旧结论**：上周附录"五个公式全部一致"来自第三周的 GSW 数据；在现在的数据上 30 格里 28 格一致，只有财政部 d=5 不同。这页已从 PPT 删掉，结论写在这里备查。
  **One old claim corrected**: last week's "all five formulas agree" came from the week-3 GSW panel; on the current data 28 of 30 cells agree and only Treasury d = 5 differs. The slide is removed; the result is noted here for reference.
- **PPT 结构**：不再按周分段，按主题组织；删去重复和过时的页（包括"拒绝在曲线上是什么样"那页）；结论放在最后。
  **Deck structure**: organized by topic rather than by week; duplicate and outdated slides removed (including "what a rejection looks like"); conclusions at the end.
- **更好读**：1970 年代两页下面加了"①疑问 ②做法 ③答案"三步说明；断点图加了图例（深浅色只是交替）和逐年刻度；结论栏和总结页文字更短，重点加粗。
  **Easier to read**: the two 1970s slides now carry a three-step strip (puzzle, test, answer); the break charts have a legend (the shades only alternate) and yearly ticks; conclusion bars and the summary are shorter, with the key point in bold.
- **新加一页宏观对照（第 17 页）**：从 FRED 下载联邦基金利率、CPI 和失业率（月度），把 d=4 断点画成竖线、d=3 断点画成刻度，叠在三条曲线和加息、衰退、大通胀的阴影上。
  **New macro slide (17)**: monthly Fed funds rate, CPI and unemployment from FRED, with d = 4 breaks as vertical lines and d = 3 breaks as ticks, over shading for tightening, recessions and the Great Inflation.

### A4. 会议要求与完成情况 / Meeting requests and status

9 月 29 日会议和会后补充的要求，逐条对应到 PPT。
Requests from the 29 September meeting and the follow-ups, each mapped to the deck.

| # | 要求 / Request | 完成情况 / Status | 页 / Slides |
|---|---|---|---|
| 1 | 断点首段改为 60 个月 / First break window of 60 months | 完成；60 和 100 个月都跑了，d=4 断点完全一样 / Done; d = 4 dates identical under 60 and 100 | 14–15, A3 |
| 2 | 第一个窗口就拒绝时往回退 / Retreat when the first window rejects | 完成；没有日期的断点从 15 个降到 0 个 / Done; undated breaks 15 → 0 | 14–15 |
| 3 | 断点后用更短的窗口重开（例如 12 个月）/ Shorter restart after a break (e.g. 12 months) | 跑了 12 个月（50 个断点），正文改用 60 个月，请老师确认 / 12 months run (50 breaks); main slides use 60, for your confirmation | 14, A1 |
| 4 | 两套数据分开检验 / Keep the data sets separate | 一直分开 / Always separate | 全部 / all |
| 5 | 断点和历史事件先不解读 / Hold off interpreting breaks | 只列候选事件，不做因果解读 / Candidates only, no causal reading | 16–19 |
| 6 | 独立复核蒙特卡洛 / Re-check the simulations independently | 找到原因并复现了 Table 3/4；MATLAB 最终确认请老师帮忙 / Cause found, Tables 3–4 reproduced; final MATLAB check pending | 22–23, A4–A5 |
| 7 | 先不写论文 / No write-up yet | 照办 / As agreed | — |
| 8 | 70 年代用图说明 / Chart the 1970s | 完成 / Done | 12–13 |
| 9 | 找回第三周的图 / Restore the week-3 visuals | 热力图、J 分布、不同时间段 / Heat map, J distribution, sub-periods | 4, 9, 11 |
| 10 | 字体 14 号 / 14-pt fonts | 全部 ≥ 14 号 / All ≥ 14 pt | 全部 / all |

会议逐字稿：`20260929203042-Michael预定的会议-逐字稿文本-1.md`（2026-09-29）。
Meeting transcript: `20260929203042-Michael预定的会议-逐字稿文本-1.md` (29 Sep 2026).

### A5. 请老师决定 / Decisions for the advisor

1. 正文用 60 个月续段、12 个月放附录，是否可以？
   Is a 60-month restart in the main slides, with 12 months in the appendix, acceptable?
2. 代码版 bootstrap 是否只作为"能复现论文"的说明，不用于我们的数据？
   Should the code's bootstrap be reported only as the replication of the paper, not used for our data?
3. 能否在 MATLAB 里打印 `MultiNormal` 中 `chol` 返回的 `p`，作最终确认？
   Could you print chol's `p` inside `MultiNormal` in MATLAB as the final check?

---

### A6. 需要主动说明的局限 / Caveats to state

- 复现用 300 次模拟、B=99（论文 500 次、B=200）；B=99 的分位数取法本身让 size 高约 0.6 个百分点。
  The replication uses 300 replications and B = 99 (paper: 500 and 200); with B = 99 the quantile rule alone adds about 0.6 points of size.
- MATLAB 没有实际运行，结论来自读代码并用 Python 按代码逻辑重建；独立移植的统计量和我们的一致到 1e-13。
  MATLAB was not run; the conclusion comes from reading the code and rebuilding its logic in Python, and an independent port matches our statistic to 1e-13.
- 证据确定的是“代码用对角而不是协方差”；论文 Table 3 用的是 DGP 13 是很强的推断，但代码调用的一个文件没有发布；代码的 DGP 和论文文字有小差异，我们按论文文字。
  The evidence establishes "diagonal, not covariance"; that Table 3 used DGP 13 is a strong inference, since one file the code calls was not released; the code's DGPs differ slightly from the paper's text, which we follow.
- 论文写的 bootstrap 不会过度拒绝，但偏保守；N=8 时对缓慢漂移的功效约 30%。
  The paper's bootstrap never over-rejects but is conservative; at N = 8 its power against slow drift is about 30%.
- 断点来自很多次 1% 的顺序检验，只能当候选；日期有约 ±1 个月误差。
  Breaks come from many sequential 1% tests and are candidates only; dates carry about ±1 month of error.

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
- **结论 3**：断点集中在美联储政策转向的时候，而不是总统换届的时候。4 因子的断点很少，而且都在利率转折处：JKV 只有 1981-08（利率见顶之后两个月）和 2004-12（2004 年加息中途），财政部的 1993、1999、2004 年断点都在加息之前的利率低点附近。
  **Finding 3**: Breaks cluster at turns in Fed policy, not at changes of president. Four-factor breaks are few and all sit where the policy rate turns: JKV has only 1981-08 (two months after the rate peaked) and 2004-12 (midway through the 2004 hikes), and the Treasury breaks of 1993, 1999 and 2004 sit near the rate's lows before a hiking cycle.
- **结论 4**：作者代码实际跑的 bootstrap 和论文写的不同；按代码跑能复现论文 Table 3，但在我们这种期限少的数据上会严重过度拒绝，所以实证用论文写的版本。
  **Finding 4**: The authors' code runs a different bootstrap from the one in the paper; run that way it reproduces Table 3, but it over-rejects badly on data with few maturities like ours, so our tests use the paper's version.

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
| DGP | 仿真里生成数据的设定。论文 DGP 1–3 载荷固定（测 size），DGP 4–7 载荷变化（测 power）。 | DGP | The data-generating setup in a simulation. The paper's DGPs 1–3 have fixed loadings (size), DGPs 4–7 changing ones (power). |

---

## B3. 逐页讲稿 / Slide by slide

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

**15 · 结果 / Results**
- 怎么读：每行一个数据集和秩；每段横条是一段"固定载荷成立"的稳定期。**深蓝和浅蓝没有含义，只是交替上色，好区分相邻的两段**；深色竖线是断点，上面标年份（'81 = 1981）；灰色段是没有可信日期的边界断点（新规则下没有）。背景每年一条细线、每 5 年一条深一点的线，顶部有逐年刻度，可以直接对年份。
  How to read: Each row is a data set and rank; each bar is a stable stretch in which fixed loadings hold. **Dark and light blue carry no meaning; they only alternate so neighbouring stretches can be told apart.** The navy tick is a break, labelled with its year ('81 = 1981); grey would be an undated edge break (none under the new rule). A light gridline marks every year and a darker one every five, with yearly ticks on top, so dates can be read straight off the axis.
- 结论：六行一共 27 个断点，全部有日期（旧规则下有 15 个没有可信日期）。d=4 最清楚：JKV 只有 1981-08 和 2004-12，财政部 1981–2026 是 1993-06、1999-02、2004-03 和 2019-11。
  Result: 27 breaks across the six rows, all dated (the old rule left 15 undated). d = 4 is the clearest: JKV has only 1981-08 and 2004-12; Treasury 1981–2026 has 1993-06, 1999-02, 2004-03 and 2019-11.
- 讲法：d=3 的断点多，说明固定三因子很难维持；d=4 的断点少、间隔长，后面三页看它们对应什么政策、宏观变化和事件。
  Say: d = 3 breaks often, so a fixed three-factor model rarely holds for long; d = 4 breaks are few and far apart, and the next three slides show which policies, macro moves and events they line up with.

**16 · 断点和政策历史 / The breaks against policy history**
- 怎么读：一条 1970–2026 年的时间轴。最上面是历任总统（蓝色民主党、红色共和党）和主要财政政策，中间是美联储主席和加息（红）、降息（绿）周期，灰色竖条是 NBER 衰退期，红线标出 1973–82 年的大通胀；下面四行是 JKV 和财政部 d=3、d=4 的断点。
  How to read: One timeline for 1970–2026. Top: presidents (blue Democrat, red Republican) and fiscal milestones; then Fed chairs and tightening (red) and easing (green) cycles; grey bands are NBER recessions and the red line marks the 1973–82 Great Inflation; the bottom four rows are the d = 3 and d = 4 breaks for JKV and Treasury.
- 刻度：底部每年一个刻度，断点区域有逐年竖线（每 5 年加深），可以把断点直接对到年份。
  Ticks: There is a tick for every year along the bottom, and yearly gridlines (darker every five years) behind the break rows, so each break lines up with its year.
- 结论：断点集中在美联储政策转向的时候（1981、1984、1994、1998、2004–07、2016、2019、2024），而不是总统换届的时候；大的财政事件（1981、2017 年减税，2020–21 年纾困）附近没有系统性的断点。
  Result: Breaks cluster at turns in Fed policy (1981, 1984, 1994, 1998, 2004–07, 2016, 2019, 2024), not at changes of president; there is no systematic break near the big fiscal events (the 1981 and 2017 tax cuts, the 2020–21 relief).
- 讲法：曲线结构的变化主要跟货币政策走，不跟财政政策走；这是对照，不是因果结论。
  Say: Changes in the curve's structure follow monetary policy rather than fiscal policy; this is a comparison, not a causal claim.

**17 · 断点和利率、通胀、失业率 / The breaks against the policy rate, inflation and unemployment**
- 怎么读：上面一格是联邦基金利率（深蓝）和 CPI 同比通胀（红），下面一格是失业率（绿），都是 FRED 的月度数据。粉色竖条是加息周期，灰色是衰退期，左上红线是 1973–82 年的大通胀。黑色实线是 JKV 的 d=4 断点，黑色虚线是财政部的 d=4 断点，顶上标了年月；最下面两行小刻度是 d=3 断点。底部每年一个刻度。
  How to read: The top panel shows the Fed funds rate (navy) and CPI inflation year on year (red), the lower panel unemployment (green), all monthly from FRED. Pink bands are tightening cycles, grey recessions, and the red bar at top left the 1973–82 Great Inflation. Solid black lines are JKV d = 4 breaks and dashed lines Treasury d = 4 breaks, dated at the top; the two tick rows at the bottom are d = 3 breaks. There is a tick for every year.
- 结论：每个 d=4 断点都在利率的转折处。JKV 1981-08 在联邦基金利率 1981 年 6 月 19.1% 的高点之后两个月，通胀已从 14.6% 回落到 10.8%；财政部 1993-06、1999-02、2004-03 都在利率低点附近、新一轮加息之前几个月（2004-03 时利率只有 1%）；JKV 2004-12 在那轮加息的中途；2019-11 在 2019 年三次降息之后。
  Result: Every d = 4 break sits where the policy rate turns. JKV 1981-08 comes two months after the Fed funds peak of 19.1% in June 1981, with inflation already down from 14.6% to 10.8%; Treasury 1993-06, 1999-02 and 2004-03 sit near the rate's lows, months before a hiking cycle (the rate was 1% in 2004-03); JKV 2004-12 is midway through those hikes; 2019-11 follows the 2019 cuts.
- 注意：断点后要等 60 个月才能再检验，所以 2022 年的通胀和加息在财政部 d=4 这一行还检验不到。这是对照，不是因果结论。
  Caution: After a break the scan waits 60 months, so the 2022 inflation and hikes cannot yet show up in the Treasury d = 4 row. A comparison, not a causal claim.

**18 · d=4 的候选事件 / Candidate events, d = 4**
- 怎么读：每个断点和一年内最近的政策或市场事件，括号里是断点在事件之后几个月（负数是事件在断点之后）；* 是临界断点（p 在 0.008–0.01，日期约 ±1 个月），† 是回退确定的断点。
  How to read: Each break with the nearest policy or market event within a year; the bracket gives months after the event (negative means the event came after the break); * marks borderline breaks (p 0.008–0.01, dated to about ±1 month), † breaks dated by retreat.
- 结论：6 个断点都有候选事件：JKV 1981-08（1981 年衰退、收益率见顶后 1 个月）、2004-12（2004 年加息后 6 个月）；财政部 1993-06、1999-02、2004-03（1994、1999、2004 年三轮加息之前几个月）和 2019-11（2019 年降息后 4 个月）。
  Result: All 6 breaks have a candidate: JKV 1981-08 (a month after the 1981 recession began and yields peaked) and 2004-12 (6 months into the 2004 tightening); Treasury 1993-06, 1999-02 and 2004-03 (a few months before the 1994, 1999 and 2004 tightenings) and 2019-11 (4 months after the 2019 cuts).
- 讲法：财政部的断点常常在加息之前几个月，这符合市场提前定价的逻辑；但只是候选，按约定先不做因果解读。
  Say: Treasury breaks often come a few months before a tightening, consistent with markets pricing it in ahead; still candidates only, with no causal reading yet, as agreed.

**19 · d=3 的候选事件 / Candidate events, d = 3**
- 结论：16 个断点里 15 个在一年内有候选事件。紧贴事件（3 个月以内）的有：1984-05（1984 年加息）、1998-09（LTCM 危机降息，当月）、2006-04（这轮加息最后一次之前）、财政部 1997-05（亚洲金融危机之前 2 个月）、2004-06（2004 年加息，当月）、2007-10（次贷）、2016-03（2015 年 12 月加息之后）、2024-08（2024 年首次降息）。
  Result: 15 of 16 breaks have a candidate within a year. Those within three months: 1984-05 (the 1984 tightening), 1998-09 (the LTCM easing, same month), 2006-04 (just before the last hike of that cycle), and for Treasury 1997-05 (two months before the Asian crisis), 2004-06 (the 2004 tightening, same month), 2007-10 (subprime), 2016-03 (after the December 2015 liftoff) and 2024-08 (the 2024 first cut).
- 注意：1977-02 一年内没有找到候选事件；1974-08 离 1973 年 10 月石油禁运有 10 个月，比较松。d=3 断点多，说明固定三因子很难长期维持。
  Caution: 1977-02 has no candidate within a year, and 1974-08 is a loose 10 months after the October 1973 oil embargo. d = 3 breaks often, so a fixed three-factor model rarely holds for long.

### 仿真与复现论文 / Simulations and replicating the paper

**20 · 小样本 size（论文写的 bootstrap）/ Size at small N (paper's bootstrap)**
- 怎么读：载荷真的固定时的拒绝率（%），应接近 5%；绿色明显低于 5%，灰色接近，红色偏高；右边是我们的样本规模。
  How to read: Rejection rates (%) when loadings are truly fixed, which should be near 5%; green is clearly below, grey close, red above; our sample sizes are on the right.
- 结论：N=8–20 时最高 5.4%，检验不会乱报；JKV 规模下是 3.4–7.4%。论文基准格我们 0.6%、论文 6.4%，原因见第 22 页。
  Result: The maximum at N = 8–20 is 5.4%, so the test does not raise false alarms; at the JKV size it is 3.4–7.4%. At the paper's benchmark we get 0.6% vs the paper's 6.4%; slide 22 explains why.

**21 · 小样本 power（论文写的 bootstrap）/ Power at small N (paper's bootstrap)**
- 怎么读：载荷真的在变时的拒绝率；绿色 ≥80%，灰色 50–80%，红色 <50%。
  How to read: Rejection rates when loadings truly change; green ≥ 80%, grey 50–80%, red < 50%.
- 结论：JKV 规模下所有设计 ≥90%；弱点是 N=8 时的缓慢漂移（约 30%），所以财政部的“不拒绝”说明力有限。
  Result: At the JKV size every design is ≥ 90%; the weak spot is slow drift at N = 8 (about 30%), so Treasury non-rejections carry little weight.

**22 · 按代码跑法复现论文 / Reproducing the paper the way the code runs**
- 看什么：作者 MATLAB 的 `MultiNormal.m` 只有在 Cholesky 分解失败时才用协方差；调用前加了一个小岭项，所以永远不会失败，结果每个期限的误差独立抽（对角 bootstrap），而不是论文 4.6 节写的协方差 bootstrap。
  What: The authors' `MultiNormal.m` uses the covariance only when the Cholesky decomposition fails; a small ridge is added beforehand, so it never fails and each maturity's errors are drawn independently (a diagonal bootstrap), not the covariance bootstrap of Section 4.6.
- 怎么读：右边是基准格的 size：论文写法 1.2%，代码实际跑法 7.5%，论文 6.4%；完整的 Table 3 有 22/24 格在 2 个标准误以内，Table 4 的 power 也对上（细节在附录 A4）。
  How to read: The right panel gives benchmark size: 1.2% for the printed method, 7.5% the way the code runs, 6.4% in the paper; over the full Table 3, 22 of 24 cells are within 2 standard errors, and Table 4 power matches (detail in appendix A4).
- 上周为什么没对上：第四周逐项改成 MATLAB 的五处做法，size 最多 2%，所以当时没解释清；原因是上次照抄的是代码里那条协方差分支，而 MATLAB 根本走不到那里。
  Why last week's check missed it: Week 4 switched five choices to MATLAB's and size stayed at most 2%, because that check copied the covariance branch of the code, which MATLAB never reaches.

**23 · 我们的数据该用哪个 bootstrap / Which bootstrap for our data**
- 怎么读：在我们的样本规模下，蓝色是论文写的协方差版，红色是代码那种对角误差；前两组柱子是 size（应是 5%），后两组是 power。
  How to read: At our sample sizes, blue is the paper's covariance bootstrap and red the code's diagonal errors; the first two pairs are size (should be 5%), the last two power.
- 结论：协方差版 size 5–7%，对角版 12–82%，所以实证用论文写的版本，我们的拒绝不是检验过大造成的。
  Result: The covariance version holds size at 5–7%, the diagonal one gives 12–82%, so our tests use the paper's version and our rejections are not an artefact of an oversized test.
- 注意：论文版偏保守，N=8 时对缓慢漂移的功效只有约 31%。
  Caution: The paper's version is conservative, with only about 31% power against slow drift at N = 8.

**24 · 小结 / Summary**
- 已确立：所有断点都有日期，续段用 60 个月时断点少，d=4 的断点都在政策转向附近；1970 年代拉低功效；两套数据在重叠期一致；带宽变化只让 JKV 的 d=4 在最窄带宽下变成拒绝；按代码跑法能复现论文。
  Established: Every break is dated; with a 60-month restart breaks are few and the d = 4 ones sit near policy shifts; the 1970s lower power; the two data sets agree on their overlap, and the only bandwidth effect is JKV d = 4 rejecting at 0.5×; the code's bootstrap reproduces the paper.
- 请导师决定：① 正文续段用 60 个月、12 个月放附录，是否可以；② 代码版 bootstrap 是否只作为复现论文的说明；③ 能否在 MATLAB 里打印 `chol` 返回的 `p` 作最终确认。
  For the advisor: ① is a 60-month restart in the main slides (12 in the appendix) acceptable; ② report the code's bootstrap only as the replication of the paper; ③ print chol's `p` in MATLAB as the final check.

**25 · 结论 / Conclusions**
- 看什么：整个研究的五条结论和一句含义，正文最后一页。
  What: The study's five conclusions and its implication, on the last main slide.
- 结论：① 固定载荷被拒绝：财政部官方数据在 3、4、5 个因子下都拒绝（6/6 个检验），JKV 拒绝传统的三因子模型；② 唯一的例外是功效问题：JKV 四因子不拒绝来自 1970 年代，样本从 1977 到 1986 年任何一年开始都拒绝；③ 载荷随货币政策变化：四因子断点很少，都在美联储政策转向的时候（1981、1993–94、1999、2004、2019 年），而不是总统换届或财政政策；④ 结论稳健：在不同时间段、两套数据的重叠期、0.5 到 2 倍的所有带宽下，这些拒绝都成立；⑤ 推断可靠：论文写的协方差 bootstrap 在我们的样本规模下能控制 size（5–7%），论文 Table 3 反映的是作者代码里的对角 bootstrap，它在期限少、相关强的数据上会过度拒绝。
  Conclusions: ① fixed loadings are rejected: official Treasury yields reject them with 3, 4 and 5 factors (6 of 6 tests), and JKV rejects the classic three-factor model; ② the one exception is a power problem: JKV's four-factor non-rejection comes from the 1970s, and every sample starting from 1977 to 1986 rejects; ③ the loadings change with monetary policy: four-factor breaks are few and sit at Fed turning points (1981, 1993–94, 1999, 2004, 2019), not at changes of president or fiscal policy; ④ the rejections hold across sub-periods, across the two data sources on their overlap, and at every bandwidth from 0.5× to 2×; ⑤ the inference is sound: the paper's covariance bootstrap holds size at our sample sizes (5–7%), while the paper's Table 3 reflects the released code's diagonal bootstrap, which over-rejects with few, correlated maturities.
- 讲法：含义是，给国债收益率曲线建模时应该允许载荷随时间变化，尤其是在货币政策体制转换的时候。
  Say: The implication is that models of the Treasury curve should let loadings change over time, above all across monetary-policy regimes.

### 附录 / Appendix（有人问再翻 / for questions）

**A1 · 续段 12 个月 / 12-month restart** — 同样的扫描，断点后从 12 个月就重开：断点从 27 个增加到 50 个，几乎每两三年一个，原因见第 14 页。
  The same scan restarting at 12 months after each break: 50 breaks instead of 27, about one every two or three years; slide 14 explains why.

**A2 · 第四周原来的规则 / The earlier week-4 rule** — 100 个月窗口、不回退、断点后也等 100 个月；灰色段是没有可信日期的边界断点。和沃尔克时期（1979 年 10 月到 1982 年 10 月执行货币总量目标）对比：JKV 的 d=4 在所有规则下都是 1981-08，新旧一样；旧规则下 d=5 还有一个 1982-12 的断点，正好在 1982 年 10 月放弃货币总量目标之后两个月，新规则下没有出现。所以新规则在沃尔克时期并不更吻合；正文用新规则，是因为每个日期都可信、断点少。
  100-month windows, no retreat, 100 months after a break; grey stretches are undated edge breaks. Against the Volcker era (M1 targeting from October 1979 to October 1982): JKV d = 4 breaks at 1981-08 under every rule; the old rule also gives a d = 5 break at 1982-12, two months after M1 targeting ended, which the new rule does not find. So the new rule is not closer to the Volcker dates; the main slides use it because every date is credible and breaks are few.

**A3 · 首段 60 还是 100 个月 / First window: 60 or 100 months** — 9 行里 5 行断点年份完全一样，1 行只差第一个断点；三套数据的 d=4 完全一样，和老师预期一致。
  5 of 9 rows give identical break years and 1 differs only in its first break; d = 4 is identical for all three data sets, as you expected.

**A4 · Table 3 逐格对照 / Table 3 cell by cell** — 灰色是论文，彩色是按代码跑法的结果，绿色表示在 2 个标准误以内；每格 300 次模拟、B=99（论文 500 次、B=200）。
  Grey is the paper, colour our rerun of the code's bootstrap, green within 2 standard errors; 300 replications and B = 99 per cell (paper: 500 and 200).

**A5 · DGP 3 / DGP 3** — 论文的“截面相关”DGP 在代码里同样经过 `MultiNormal`，误差其实独立；照代码生成和论文基本一致，真加上截面相关后代码版 size 是 17–21%。所以论文 Table 3 从来没在截面相关下检验过这个 bootstrap。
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
- 待定：第 24 页的三个问题。
  Pending: The three questions on slide 24.
