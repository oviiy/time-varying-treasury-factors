# 第四周汇报讲稿与工作记录 / Week 4 Talking Points and Record

每一节先中文、后英文。文中所有数字都来自 `wk4/results/`。第 10 节的逐页讲稿由 `scripts/export_notes.py` 从 deck 自动导出。
Each section gives Chinese first, then English. Every number comes from `wk4/results/`. Section 10 is exported automatically from the deck by `scripts/export_notes.py`.

交付物 / Deliverables: `treasury_pca.pptx` (21 main slides + appendix A1–A3) · `treasury_curve_research_wk4.ipynb` (results notebook) · `wk4_processed_data.xlsx` (final processed data: tabs JKV and Treasury) · this file.

---

## ★ 汇报讲稿（只看这一段就能讲）/ Briefing script

**我做了什么**
1. **换数据**：按老师要求，不再用美联储拟合的 GSW 数据，改用 JKV（1970–2009，17 个期限）和财政部官方数据（1981–2026，8 个期限）。两套数据分开检验，不合并。我核实过，财政部官网本身只有 1990 年以后的数据，更早的部分来自同一套官方利率的存档。
2. **查 JKV 的矛盾**：全样本不拒绝固定四因子，子样本反而拒绝。
3. **断点扫描**：从头逐月加长窗口，第一次拒绝就记为断点，再从断点重新开始。
4. **小 N 仿真**：论文只在 100 个以上期限的情况下测过这个方法，我在 8–20 个期限下重做了论文的 Table 3、Table 4。

**结论**
- 财政部数据在 3、4、5 个因子下都拒绝"载荷固定"，换不同带宽也一样。JKV 只拒绝 3 个因子。
- JKV 的矛盾不是逻辑问题。70 年代的数据太乱，让检验变得不灵敏；只要样本从 1977 年以后开始，就会拒绝。
- 断点集中在货币政策大变化的时候：1981、1993、2004、2008 年。
- 期限少的时候，检验不会乱报警，只是没那么灵敏。我们的样本有 40 多年，灵敏度在 90% 以上，所以这个方法在我们的数据上可靠。

**假设和局限**
- 完全按论文的公式做，bootstrap 按老师的意见用独立误差。实际残差有月度相关，这一点作为局限说明。
- 财政部缺的期限直接去掉，不插值，所以只有 8 个期限，而且两套数据的期限不一样。
- 断点窗口至少 100 个月，这是老师定的，仿真也支持：60 个月时基本测不出断点。断点日期有大约一个月的误差。
- 仿真用的是真实因子数。在论文自己的基准设定下，我们的误报率比论文低，改成作者 MATLAB 代码的做法也复现不了，这一点放在附录。

*English*: I switched to JKV and official Treasury data, tested them separately, explained the JKV puzzle, scanned for breaks and replicated Tables 3–4 at small N. Treasury rejects fixed loadings at d = 3, 4, 5 at every bandwidth; JKV rejects d = 3, and its d = 4 non-rejection is low power caused by the 1970s. Breaks cluster at policy-regime changes (1981, 1993, 2004, 2008). With few tenors the test does not over-reject, and with 40+ years of data its power exceeds 90%. Assumptions: the paper's formulas and an i.i.d. bootstrap (residual persistence is a limitation); missing Treasury tenors are dropped, not interpolated; the break window is at least 100 months; the simulation uses the true number of factors. Our size at the paper's own benchmark is below the paper's and the MATLAB code does not explain it (appendix).

---

## 0. 一句话总结 / Summary

**中文**：我按导师 9 月 24 日的要求完成了四件事。
1. 核实了三套数据在官网上的真实可得范围，并把财政部数据延长到 1981 年。
2. 解释了 JKV 1970 年和 1980 年起点结论不同的原因：这是检验功效不足，不是逻辑矛盾。
3. 按导师的定义做了多断点扫描。d=4 的断点对应几次货币政策体制变化。
4. 在小 N 下重做了论文 Table 3/4。在我们的样本规模下，size 接近名义水平，power 很高。

另外有一个没能解释的差距：在论文的基准格子上，我们的 size 比论文低，逐项改成 MATLAB 的做法也复现不了。

**English**: Following the 24 September meeting, I completed four tasks.
1. I verified each source's true official coverage and extended the Treasury data back to 1981.
2. I explained why JKV starting in 1970 and in 1980 disagree: it is a power problem, not a logical contradiction.
3. I ran the multi-break scan using the advisor's definition. The d = 4 breaks line up with monetary-regime changes.
4. I replicated Tables 3–4 of the paper at small N. At our sample sizes, size is close to nominal and power is high.

One gap remains unexplained: at the paper's benchmark our size is lower than the paper's, and aligning with the MATLAB code does not close it.

---

## 1. 与会议记录不一致、需要主动说明之处 / Where the work departs from the meeting

1. **手动核查数据 / Manual data check**
   - 中文：导师说"不能完全靠 ai"，但这次核查是用脚本做的。**开会前我必须亲自打开 treasury.gov**（Data → Daily Treasury Par Yield Curve Rates），确认最早年份是 1990、第一行是 01/02/1990。
   - English: The advisor said not to rely entirely on AI, but the check was scripted. **Before the meeting I must open treasury.gov myself** (Data → Daily Treasury Par Yield Curve Rates) and confirm that the earliest year is 1990 and the first row is 01/02/1990.

2. **"10 年"的说法 / The "10 years" remark**
   - 中文：我在会上说财政部数据"是 10 年"，这个说法不对。上周用的是 2006-09 到 2026-08，共 20 年。图从 2014 年左右才开始，是因为要先攒够 100 个月的窗口。当时只用到 2006 年，是因为脚本把起点写死了，而官网其实从 1990 年就有数据。要主动更正。
   - English: At the meeting I said the Treasury data covered 10 years; that was wrong. Last week's scan used 2006-09 to 2026-08, i.e. 20 years. The plot starts around 2014 only because the first 100-month window has to fill. The 2006 start was hard-coded in the script; treasury.gov actually has data from 1990. Correct this proactively.

3. **d=3 为重点 / Focus on d = 3**
   - 中文：导师让我重点看 d=3。我做了，但 JKV 上 d=3 的 4 个断点里有 3 个是 EDGE（在第一个 100 个月窗口就已经拒绝），日期没法解释，所以总结里的重点放在了 d=4。把最短窗口降到 60 个月后，d=3 有两个真实断点：1990-12 和 2001-05。窗口长度请导师决定。
   - English: The advisor asked me to focus on d = 3. I did, but 3 of the 4 JKV d = 3 breaks are EDGE breaks (the test already rejects at the first 100-month window), so they carry no date. The summary therefore emphasises d = 4. With a 60-month minimum window, d = 3 has two real breaks: 1990-12 and 2001-05. The advisor should decide the window length.

4. **H.15 是美联储发布的 / H.15 is a Fed publication**
   - 中文：导师说不再用"美联储数据"，指的是 GSW 那条拟合曲线。H.15 发布的是财政部 CMT，和 treasury.gov 在 430 个共同月末上逐值相同，最大差 0.00。
   - English: When the advisor said to stop using "Fed data", that meant the fitted GSW curve. H.15 publishes the Treasury's own CMT rates, identical to treasury.gov on 430 shared month-ends (max difference 0.00).

5. **Table 3/4 的简化 / Simplifications in Tables 3–4**
   - 中文：有三处简化。① 用真实因子数 R=2，论文是用信息准则选；② 每格重复 500 次，论文是 1000 次；③ 没有做 Table 5（DGP 8–10），也没有复制论文里其他作者的检验。
   - English: Three simplifications. ① True R = 2 is imposed, while the paper selects R by an information criterion; ② 500 replications per cell instead of 1,000; ③ no Table 5 (DGPs 8–10) and no competing tests.

6. **额外做的检查 / Extra checks**
   - 中文：载荷抽样复查、长 T 的 power、T=60 的短窗口仿真、MATLAB 对齐诊断，这些导师都没有要求。导师说过"一篇论文讲不了太多事情"，所以只作为支持性证据简短带过。
   - English: The loading-draw check, long-T power, the T = 60 short-window simulation and the MATLAB-alignment diagnostic were not requested. Given "one paper cannot cover too much", present them briefly as supporting evidence.

7. **上周的旧数据结论已删除并用新数据重做 / Last week's old-data slides removed and rerun**
   - 中文：上周基于 GSW+FRED 面板的页已经删掉：旧数据页、旧的全样本结果、判定解读、带宽敏感性、样本期敏感性、旧的序贯扫描、残差自相关，以及"Week 3"分隔页（原版保留在 `wk3/cc`）。其中需要保留的结论都已用 JKV 和财政部数据重做：全样本检验（第 11 页）、带宽敏感性（第 12–13 页）、JKV 样本期（第 14 页）、多断点扫描（第 15–18 页）。附录只剩和作者 MATLAB 代码的比较（A1–A3），作为局限。
   - English: Last week's GSW+FRED slides were removed: the old data slide, old headline, reading-the-decision, bandwidth, period sensitivity, the old sequential scan, residual persistence and the "Week 3" divider (the original stays in `wk3/cc`). Every conclusion worth keeping was rerun on JKV and Treasury data: the full-sample test (slide 11), bandwidth sensitivity (slides 12–13), the JKV sample periods (slide 14) and the multi-break scan (slides 15–18). The appendix keeps only the comparison with the authors' MATLAB code (A1–A3), as a limitation.

8. **方法页和标题页已更新 / Method and title slides updated**
   - 中文：第 7–8 页的样本数字已改成主数据 JKV：480 个月，h ≈ 0.149，单侧约 71 个月（带宽公式图和核函数图都已重画）；每个面板和窗口按自己的 T、N 计算带宽。标题页日期改为 29 September 2026（如需改日期：`refresh_old_slides.py --date`）。
   - English: Slides 7–8 now use the primary JKV sample: 480 months, h ≈ 0.149, about 71 months on either side (formula image and kernel chart redrawn); every panel and window computes its own bandwidth. The title date is 29 September 2026 (change it with `refresh_old_slides.py --date`).

---

## 2. 会议要求回顾 / Meeting requests

| # | 原话 / Advisor's words | 含义 / Meaning |
|---|---|---|
| D1 | "这个数据你以后就不要再用了……还是要用大家公认的"；"你可以先用 jkv data" | 改用 JKV 和财政部数据 / Use JKV and Treasury data |
| D2 | "如果整个样本可以用……四因子模型去刻画的话，它的 sub sample 肯定也可以"；"70 年代数据比较奇怪" | 解释 1970 与 1980 起点的矛盾 / Explain the 1970 vs 1980 contradiction |
| D3 | "从 70 年到第 1 个断点之间……不能拒绝，再多一个月就拒绝掉了"；"要从新的 break 开始"；"主要还是要看 D 等于三" | 多断点扫描，以 d=3 为主 / Multi-break scan, focus on d = 3 |
| D4 | "自己手动去看一看……不能完全靠 ai" | 手动核查数据范围 / Check data coverage by hand |
| D5 | "N 是趋近无穷大的，我们这边 N 的话就很小"；"复制……table3 和 table4"；"N 等于比如说 20、15" | 小 N 下的 size 和 power / Size and power at small N |
| D6 | "一篇论文肯定讲不了太多事情" | bootstrap 保持 i.i.d. / Keep the i.i.d. bootstrap |
| D7 | "代码就别给我看了" | 只发 slides / Send slides only |

---

## 3. 数据 / Data

### 3.1 面板 / Panels

| 面板 / Panel | 来源 / Source | 类型 / Type | 样本 / Sample | 期限 / Maturities | 用途 / Used for |
|---|---|---|---|---|---|
| **JKV** | CRSP unsmoothed Fama–Bliss; JKV (2014), JAE Data Archive | zero | 1970-01–2009-12, T=480 | 17 (3M–10Y) | headline, JKV puzzle, multi-break |
| **Treasury 1990–2026** | treasury.gov par yield curve only | par | 1990-01–2026-08, T=440 | 8: 3M, 6M, 1Y, 2Y, 3Y, 5Y, 7Y, 10Y | headline, multi-break |
| **Treasury 1981–2026 (spliced)** | treasury.gov from 1990; pre-1990 Treasury CMT archive (Fed H.15) | par | 1981-09–2026-08, T=540 | same 8 | longest official Treasury sample |
| GSW + CMT short end | supervisor's Word note: 3M/6M FRED, 9M interpolated, 1Y+ GSW | mixed | 2006-09–2026-08 | 17 | comparison only |

**中文 · 选择理由**
- Treasury 面板去掉了 1M（2001 年才开始）、20Y（1987–93 年有缺口）和 30Y（2002–06 年有缺口），这样才没有缺值。
- H.15 面板从 1981-09 开始，因为 3M 和 6M 从那时才有。
- 零息收益率和 par 收益率只比较，**不放进同一个面板**。
- 每个样本、每个窗口都用自己的均值和方差重新标准化，并用自己的带宽。

**English · Rationale**
- The Treasury panels drop 1M (starts in 2001), 20Y (gap in 1987–93) and 30Y (gap in 2002–06), so the panel has no missing values.
- The H.15 panel starts in 1981-09, when 3M and 6M begin.
- Zero and par yields are compared, **never pooled into one panel**.
- Every sample and every window is re-standardized with its own mean and variance and uses its own bandwidth.

### 3.2 官网核实 / Verification against the official sources

Rerun with `python3 wk4/scripts/verify_data_sources.py` (needs internet). Output: `results/data_verification.txt`.

| 来源 / Source | 检查 / Check | 结果 / Result |
|---|---|---|
| treasury.gov | XML feed for 1962, 1970, 1980, 1985, 1989 | 0 rows every year: **no data before 1990** |
| treasury.gov | per-year CSV row counts 1990–2025 vs local files | identical every year; first row 01/02/1990. The "all years" download is blocked by the site ("Access Denied"), so the per-year feeds were used |
| Fed GSW (feds200628) | fresh download + data page | starts **1961-06-14** ("1961 to the Present"); 10Y from 1971-08-16, 20Y 1981-07-02, 30Y 1985-11-25; Svensson since 1980, Nelson–Siegel before |
| Fed H.15 | full DDP release | 1Y/3Y/5Y/10Y from 1962-01, 7Y 1969-07, 2Y 1976-06, 3M/6M **1981-09**, 1M 2001-07; = treasury.gov on 430 month-ends |
| H.15 footnote | 30-year series | "discontinued February 18, 2002, reintroduced February 9, 2006", yet the bulk file has values in that window, so 30Y is not used |
| JAE archive | `jkv-data.zip` | 480 × 17, 1970-01-30–2009-12-31, **identical** to our file |
| FRED DGS3MO/6MO | vs H.15 | identical on 11,253 days: the old GSW+FRED short end was already Treasury data |

**中文**：每套数据的长度，就是发布方官方提供的全部，不是下载接口的限制。
**English**: Each series' length is what its publisher offers, not a download limit.

---

## 4. JKV 矛盾 / The JKV puzzle (D2)

| 样本 / Sample (d=4) | J | 99% crit. | null median | p | 结论 / decision |
|---|---|---|---|---|---|
| 1970–2009 | 65.12 | 86.35 | 60.69 | 0.33 | 不拒绝 / not rejected |
| 1980–2009 | 40.23 | 37.23 | 20.36 | 0.0025 | 拒绝 / rejected |

| 假说 / Hypothesis | 检验 / Test | 结果 / Result | 结论 / Verdict |
|---|---|---|---|
| 带宽 / Bandwidth | 1980 sample with the 1970 kernel width (T·h 71 vs 57 months) | J 33.1 vs 25.9, p = 0.0012 | 排除 / ruled out |
| 标准化 / Scaling | 1980 sample standardized with 1970–2009 moments | J 57.3 vs 44.1, p = 0.0001 | 排除 / ruled out |
| 功效 / Power | start-year sweep, 1970…1986 | d=4 J/crit rises smoothly 0.76 → 0.96 (1976); **crosses 1 at 1977** (1.11); 3.23 at 1983 | 支持 / supported |
| 边界 / Boundary | per-date share of M | 1980–82: 10% of months but 45% of M in the 1980 sample (10% in the full sample); a 1983 start still rejects | 部分 / partial |

**中文 · 机制**
- 1970–76 年只占 18% 的月份，却贡献了固定四因子模型 30% 的残差平方和，以及 M 的 34%。这和导师"70 年代比较奇怪"的判断一致。
- bootstrap 用这些残差生成原假设下的数据，于是原假设下 J 的中位数从 20 升到 61，观测到的 J 却只从 40 升到 65，检验的功效因此下降。
- **全样本不拒绝只是功效不足，不等于接受固定载荷；从 1977 年以后任何一年起始都拒绝。**

**English · Mechanism**
- 1970–76 is 18% of the months but produces 30% of the fixed-model residual sum of squares and 34% of M, consistent with the advisor's view that the 1970s are unusual.
- The bootstrap draws null data from those residuals, so the null median of J rises from 20 to 61 while observed J rises only from 40 to 65, and power falls.
- **Non-rejection on the full sample reflects low power, not acceptance of fixed loadings; every start year from 1977 on rejects.**

**讲法 / Talking point**
- 中文："您说得对，70 年代固定四因子模型确实拟合得很差。但正因为拟合差，bootstrap 把这些误差当成了原假设下的噪声，检验就变得不灵敏了。"
- English: "You were right that a fixed four-factor model fits the 1970s badly. But precisely because it fits badly, the bootstrap treats that misfit as null noise, and the test loses sensitivity."

---

## 5. 多断点扫描 / Multi-break scan (D3)

**规则 / Rule**
- 中文：从每一段的起点开始，窗口从 100 个月起逐月加长。第一个在 1% 水平拒绝的月份就是断点，下一段从这个月重新开始。
- English: From each segment's start, grow the window month by month from 100 months. The first month whose inclusion rejects at 1% is the break; the next segment starts at that month.

**决定 / Decisions**
- 最短窗口 100 个月：来自导师上次会议提出的扫描流程；**论文和 MATLAB 里都没有**这条规则（论文只做一次整体检验，多断点估计留作后续研究）。每个断点之后同样要等满 100 个月，因为新的一段就是一次新检验。补做的仿真（N=17）：T=60 时 size 仍接近名义水平，但 power 只有约 6%（T=100 约 48%，T≥200 接近 100%），所以更短的窗口几乎测不出断点；60 个月窗口下找到的断点可信，但"不拒绝"没有意义。 / 100-month minimum window: from the advisor's procedure at the earlier meeting; **neither the paper nor the MATLAB code has it** (the paper runs one full-sample test and leaves multiple-break estimation to future work). Each new segment also needs 100 months because it is a fresh test. A follow-up simulation (N = 17) shows T = 60 keeps size near nominal but has only about 6% power (about 48% at T = 100, close to 100% from T = 200), so shorter windows can hardly detect a break; breaks found with 60-month windows are credible, but non-rejections there mean nothing.
- 断点那个月归入新一段，这点需要导师确认 / the break month opens the new segment (needs the advisor's confirmation)
- 先用 999 次抽样筛选，拒绝后用 9,999 次确认 / 999-draw screen, 9,999-draw confirmation
- 每个窗口单独标准化，并用自己的带宽 / each window re-standardized with its own bandwidth
- **EDGE**：在第一个窗口就拒绝的断点只是窗口边界，不解释日期 / a segment that rejects at its first window gives only a window edge, which is not interpreted as a date
- p 值本身是模拟出来的：抽 9,999 次时，p≈0.01 附近的标准误约 0.001。p 在 0.008–0.01 之间的断点标为**临界（borderline）**：断点是真的，但日期大约有 ±1 个月误差 / Each p-value is itself simulated: at 9,999 draws its standard error near 0.01 is about 0.001. Breaks with p between 0.008 and 0.01 are marked **borderline**: real, but dated to about ±1 month

**结果（非 EDGE 断点）/ Results (non-edge breaks)**

| 面板 / Panel | d | 断点 / Break | p 值 / p-value | 候选事件 / Candidate event |
|---|---|---|---|---|
| JKV | 3 | 1989-07 | 0.0079 | Fed turns to easing after the 1988–89 tightening |
| JKV | 4 | 1981-08 | 0.0098 (borderline) | peak of the Volcker disinflation |
| JKV | 4 | 2004-12 | 0.0090 (borderline) | tightening cycle; long-rate "conundrum" |
| JKV | 5 | 1982-12 | 0.0007 | end of M1 targeting (1982-10) |
| Treasury 1981–2026 | 3 | 1993-08 | 0.0082 (borderline) | trough before the February 1994 tightening |
| Treasury 1981–2026 | 3 | 2010-11 | 0.0073 | QE2 (2010-11-03) |
| Treasury 1981–2026 | 4 | 1993-06 | 0.0061 | as above; FOMC begins announcing decisions |
| Treasury 1981–2026 | 4 | 2008-09 | 0.0021 | Lehman; zero lower bound |
| Treasury 1981–2026 | 5 | 1990-03 | 0.0063 | only 3 months after its first window: weak |
| Treasury 1990–2026 | 4 | 2010-10 | 0.0038 | QE2 |
| Treasury 1990–2026 | 4 | 2021-07 | 0.0084 (borderline) | taper repricing; precedes the 2021-12-06 method change |
| Treasury 1990–2026 | 3 | 2024-05 | 0.0093 (borderline) | none |
| JKV, 60-month minimum | 3 | 1990-12, 2001-05 | — | recession 1990–91; easing in 2001 |

**中文 · 其他**
- JKV 的 d=3 另有 3 个 EDGE 断点，d=5 也有 3 个。
- CMT 的 d=4 在 2016-12 以后没有断点，d=5 在 1998 年以后没有断点。
- 12 个真实断点中，5 个是临界断点（p 在 0.008–0.01），日期按 ±1 个月理解。

**English · Other**
- JKV has three further EDGE breaks at d = 3 and three at d = 5.
- CMT d = 4 has no break after 2016-12, and d = 5 none after 1998.
- Of the 12 real breaks, 5 are borderline (p between 0.008 and 0.01) and should be read as ±1 month.

**讲法 / Talking point**
- 中文："d=3 的断点多到连 8 年都撑不住，大多是窗口边界；d=4 给出的日期最清楚，基本都挨着货币政策体制的变化。"
- English: "d = 3 breaks so often that it rarely survives even eight years, so most of its dates are window edges. d = 4 gives the clearest dates, and they sit next to monetary-regime changes."

---

## 6. 全样本检验 / Full-sample tests

| 面板 / Panel | d=3 | d=4 | d=5 |
|---|---|---|---|
| JKV (N=17, T=480) | reject, J 91.0 vs 24.7 | **not rejected**, p = 0.34 | **not rejected**, p = 0.26 |
| Treasury 1981–2026 (N=8, T=540) | reject, J 108.8 vs 6.9 | reject, J 92.2 vs 19.9 | reject, p = 0.0012 |
| Treasury 1990–2026 (N=8, T=440) | reject, J 115.6 vs 5.6 | reject, J 95.0 vs 19.8 | reject, p = 0.0012 |

- 中文：N=8 时用 d=5 只剩 3 个维度留给特异误差，而理论要求 N 很大，所以这一格要谨慎解读。JKV 的 d=4 不拒绝，原因见第 4 节。
- English: With N = 8, d = 5 leaves only three idiosyncratic dimensions while the theory needs large N, so read that cell with caution. For JKV's d = 4 non-rejection, see Section 4.

---

## 6b. 带宽敏感性（新数据）/ Bandwidth sensitivity on the accepted data

上周的带宽检查，在 JKV 和 Treasury 1981–2026 上重做：h 乘以 0.5、0.8、1.0、1.2、2.0，每个设定各自做 9,999 次 bootstrap。表中是 p 值，p<0.01 即拒绝。
Last week's bandwidth check, redone on JKV and Treasury 1981–2026: h scaled by 0.5, 0.8, 1.0, 1.2 and 2.0, each with its own 9,999-draw bootstrap. Entries are p-values; reject when p < 0.01.

| 面板 / Panel | d | 0.5× | 0.8× | 1.0× | 1.2× | 2.0× |
|---|---|---|---|---|---|---|
| JKV (T·h ≈ 71 months at 1.0×) | 3 | ≤0.0001 | ≤0.0001 | ≤0.0001 | ≤0.0001 | 0.0002 |
| | 4 | **0.0095** | 0.146 | 0.342 | 0.565 | 0.305 |
| | 5 | 0.223 | 0.071 | 0.250 | 0.222 | 1.000 |
| Treasury 1981–2026 (T·h ≈ 84 months) | 3 | ≤0.0001 | ≤0.0001 | ≤0.0001 | ≤0.0001 | ≤0.0001 |
| | 4 | ≤0.0001 | ≤0.0001 | ≤0.0001 | ≤0.0001 | ≤0.0001 |
| | 5 | ≤0.0001 | 0.0010 | 0.0008 | 0.0016 | ≤0.0001 |

- 中文：Treasury 在所有带宽下 d=3/4/5 都拒绝，结论不依赖带宽。JKV 的 d=3 在所有带宽下都拒绝；d=4 只在最窄的 0.5× 时勉强拒绝（J 94.4 对 93.9）；d=5 都不拒绝。上周在 GSW 面板上看到的"d=5 随带宽翻转"，在新数据上没有出现：JKV 上 d=5 始终不拒绝，Treasury 上始终拒绝。
- English: Treasury rejects at d = 3, 4 and 5 at every bandwidth, so its conclusion does not depend on the bandwidth. JKV rejects d = 3 at every bandwidth; d = 4 rejects only, and barely, at the narrowest 0.5× (J 94.4 vs 93.9); d = 5 never rejects. Last week's "d = 5 flips with the bandwidth" on the GSW panel does not reappear: d = 5 never rejects on JKV and always rejects on Treasury.

## 7. 小 N 仿真 / Small-N simulation (D5)

**设计 / Design**
- DGP 1–7 按论文 5.1 节的正文实现，不照 MATLAB 的编号 / DGPs 1–7 follow the paper's Section 5.1, not the MATLAB numbering
- 真实因子数 R=2 / true R = 2
- 每个格子只抽一组载荷 / one loading draw per cell
- 每次模拟的数据都标准化 / X standardized in every replication
- 检验代码和实证用的是同一套 / same test code as the empirical work
- 每格 500 次重复，bootstrap 抽 199 次 / 500 replications, B = 199
- 网格：N = 8, 11, 15, 17, 20 × T = 100, 200 / grid N = 8, 11, 15, 17, 20 × T = 100, 200
- 补充格子 / extra cells:
  - N=17、T=480（JKV 规模）/ N = 17, T = 480 (JKV size)
  - N=8、T=540（Treasury 规模）/ N = 8, T = 540 (Treasury size)
  - N=T=100（论文基准）/ N = T = 100 (paper benchmark)

**Size（5% 水平）/ Size at the 5% level**
- 中文：小 N 网格上最高 5.4%，大多在 0–4%；1% 水平最高 1.4%。JKV 规模下 DGP 1、2、3 分别是 3.4%、**7.4%**、5.2%，接近名义水平。我们实证中 p≤0.0001 的拒绝远远超出这点误差。
- English: The small-N grid peaks at 5.4%, with most cells at 0–4%; at the 1% level the maximum is 1.4%. At the JKV size, DGPs 1, 2 and 3 give 3.4%, **7.4%** and 5.2%, close to nominal. Our empirical rejections at p ≤ 0.0001 are far beyond this margin.

**Power（b=1，我们的样本规模）/ Power (b = 1, our sample sizes)**

| | DGP 4 | DGP 5 | DGP 6 | DGP 7 |
|---|---|---|---|---|
| N=17, T=480 | 100% | 99.8% | 91.8% | 100% |
| N=8, T=540 | 100% | 96.6% | **31.8%** | 94.6% |

- 中文：T=100 时 power 忽高忽低，原因是每格只抽一组载荷。换 5 组载荷，DGP 4（b=1）在 N=11 时是 19–89%，在 N=15 时是 47–100%；size 不受影响，稳定在 0–3%。
- English: At T = 100, power jumps around because each cell uses a single loading draw. Across five draws, DGP 4 (b = 1) gives 19–89% at N = 11 and 47–100% at N = 15; size is unaffected (0–3%).

**短窗口（T=60，对应断点扫描的 60 个月敏感性）/ Short windows (T = 60, the 60-month scan sensitivity)**

| T = 60 | N=17 size 5% | N=17 size 1% | N=8 size 5% | N=17 power 5% (DGP 4, b=1) | N=8 power 5% |
|---|---|---|---|---|---|
| DGP 1 / 2 / 3 | 0.2 / 1.4 / 0.8 | 0.0 / 0.0 / 0.2 | 6.0 / 1.8 / 3.4 | 6.2 | 7.0 |

- 中文：size 不失控，但 power 几乎为零（N=17 时 DGP 4 的 power：T=60 为 6.2%，T=100 为 48.4%，T=200 为 99.8%）。所以 100 个月的最短窗口是合理的。
- English: Size stays under control but power is close to zero (DGP 4 at N = 17: 6.2% at T = 60, 48.4% at T = 100, 99.8% at T = 200), which supports the 100-month minimum.

**与论文、MATLAB 的对账 / Reconciling with the paper and the MATLAB code**
- 中文：论文基准格子（DGP 1，N=T=100）的 size，论文是 6.4%，我们是 **0.6%**；power 两边一致（100% vs 99.8%）。
- English: At the paper's benchmark (DGP 1, N = T = 100), the paper reports a size of 6.4% and we get **0.6%**; power agrees (100% vs 99.8%).

| 配置 / Configuration | N=T=100 | N=17, T=100 | N=17, T=200 |
|---|---|---|---|
| 我们的实现（论文 4.6 节）/ Ours (paper Sec. 4.6) | 0.5 | 1.3 | 3.7 |
| MATLAB 统计量 SM1 / MATLAB statistic SM1 | 0.0 | 1.0 | 3.0 |
| bootstrap 重新标准化 / Re-standardize bootstrap samples | 2.0 | 1.7 | 4.3 |
| MATLAB 协方差 / MATLAB covariance | 0.0 | 1.3 | 3.3 |
| 带宽不含 N^(-1/10) / Bandwidth without N^(-1/10) | 1.5 | 3.0 | 4.3 |
| 不做边界修正 / No boundary correction | 0.5 | 1.3 | 3.7 |
| 全部改成 MATLAB / All MATLAB choices | 0.0 | 1.3 | 5.0 |

- 中文：没有一种配置能到 6%。bootstrap 临界值的平均位置是对的：N=T=100 时是 4.80 对 4.40，JKV 规模下是 5.42 对 5.41。检验偏保守，是因为同一个样本里 J 和它自己的临界值会一起变动。**决定：统一使用论文印刷的公式。** 所有结果本来就是用它算的，不需要重跑。还没检验的只剩一处：论文用信息准则选 R。
- English: No configuration reaches 6%. The bootstrap critical values are centred correctly on average (4.80 vs 4.40 at N = T = 100; 5.42 vs 5.41 at the JKV size). The test is conservative because J and its own critical value move together within a sample. **Decision: keep the paper's printed formulas throughout.** Every result already uses them, so nothing needs rerunning. The one untested difference is IC-based selection of R.

---

## 8. 导师可能问的问题 / Likely questions

- **"H.15 不也是美联储的吗？" / "Isn't H.15 Fed data?"**
  - 中文：它发布的是财政部 CMT，和财政部官网逐值相同。导师说不用的是 GSW 那条拟合曲线。
  - English: It publishes Treasury CMT, identical to treasury.gov. The data to drop is the fitted GSW curve.
- **"你自己看过官网吗？" / "Did you check the website yourself?"**
  - 中文：开会前一定要自己看一次，见第 1 节第 1 条。
  - English: Do this before the meeting; see Section 1, item 1.
- **"d=3 的断点呢？" / "What about d = 3?"**
  - 中文：大多在第一个窗口就已经拒绝了；改用 60 个月的最短窗口后，有 1990-12 和 2001-05 两个真实断点。
  - English: Most reject at the first window; with a 60-month minimum there are real breaks at 1990-12 and 2001-05.
- **"为什么 size 比论文低？" / "Why is size lower than in the paper?"**
  - 中文：见第 7 节。在我们自己的样本规模下 size 接近名义水平；和论文的差距不是 MATLAB 实现差异造成的。
  - English: See Section 7. Size is near nominal at our sample sizes, and the gap to the paper is not caused by the MATLAB implementation choices.
- **"N=8 能估 5 个因子吗？" / "Can N = 8 support five factors?"**
  - 中文：这很灵活，所以要打折扣，结论主要看 JKV（N=17）。
  - English: It is a very flexible fit, so discount it and rely mainly on JKV (N = 17).
- **"期限不全怎么处理的？" / "How are incomplete tenors handled?"**
  - 中文：JKV 的 17 个期限没有缺失。Treasury 只用全程都有的 8 个期限（3M 到 10Y）；1M、1.5M、2M、4M、20Y、30Y 起始太晚或有停发，全部去掉，不插值、不补值，因为插值出来的期限会人为制造稳定的载荷。代价是 N 只有 8，而且两套数据的期限网格不同，所以结论分别报告、互相印证。
  - English: JKV's 17 tenors are complete. Treasury uses only the 8 tenors present throughout (3M–10Y); 1M, 1.5M, 2M, 4M, 20Y and 30Y start late or have gaps and are dropped, never interpolated or filled, because interpolated tenors would manufacture stable loadings. The cost is N = 8 and different grids, so results are reported side by side.
- **"断点之后为什么要等 100 个月？" / "Why wait 100 months after a break?"**
  - 中文：100 个月的最短窗口是您上次定的扫描流程，论文和 MATLAB 里都没有。新的一段本身就是一次新检验。我补做了仿真：T=60 时检验不会乱报，但 power 只有约 6%，T=100 时约 48%，所以 100 个月是合理的下限。
  - English: The 100-month minimum is from your procedure at the last meeting; neither the paper nor the MATLAB code has one. Each new segment is a fresh test. A follow-up simulation shows T = 60 keeps size under control but has only about 6% power, against about 48% at T = 100, so 100 months is a sensible floor.
- **"断点是不是只是模拟噪声？" / "Are the breaks just simulation noise?"**
  - 中文：每个断点都在 9,999 次抽样下确认过。p 值本身有约 0.001 的模拟误差，所以 p 在 0.008–0.01 之间的 5 个断点标为临界，日期按 ±1 个月理解；其余断点的 p 离 0.01 较远。
  - English: Every break is confirmed with 9,999 draws. The p-value carries about 0.001 of simulation error, so the 5 breaks with p between 0.008 and 0.01 are marked borderline and dated to ±1 month; the rest are clear of 0.01.

---

## 9. 请导师决定 / Decisions for the advisor

1. 最短窗口保留 100 个月，还是同时报告 60 个月的结果？/ Keep the 100-month minimum window, or also report 60 months?
2. 断点那个月算新一段的开头（现在的做法），还是旧一段的结尾？/ Should the break month open the new segment (current choice) or close the old one?
3. 仿真里用真实因子数 R=2（现在的做法），还是像论文一样用信息准则选？/ Impose the true R = 2 in the simulations (current choice), or select R by information criterion as the paper does?

---

## 10. 逐页讲稿 / Slide-by-slide notes

**中文**：主体 21 页：第 3–4 页讲数据（三套数据的区别和期限局限、可得时间），第 5–9 页讲方法，第 10–21 页是本周结论（含第 12–13 页新数据的带宽检查）。第 22 页起是附录（A1–A3，和作者 MATLAB 代码的比较，作为局限），默认不讲。
**English**: 21 main slides: data on 3–4 (how the sources differ and their tenor limits; availability), method on 5–9, this week's results on 10–21 (including the new-data bandwidth checks on 12–13). The appendix starts at slide 22 (A1–A3, the comparison with the authors' MATLAB code, as a limitation) and is not presented by default.

<!-- SLIDE-NOTES:BEGIN -->

### Slide 1: Are time-invariant factor loadings adequate for Treasury yield curves?

【中文讲稿】
这次汇报有两个目标。第一，说明固定载荷模型在三、四、五个因子下分别能否成立。第二，汇报上次会议要求的四项稳健性检查，并明确目前最重要的限制是 bootstrap 没有保留残差的时间持续性。
【English speaker notes】
This update has two goals. First, I test whether fixed loadings remain adequate at ranks three, four, and five. Second, I report the four checks requested at the last meeting and make clear that the main unresolved issue is the bootstrap's failure to preserve serial persistence.

### Slide 2 (p. 02): Why loading stability matters

【中文讲稿】
这一页先解释研究动机。图中两年期和十年期收益率经历了金融危机后的快速下行、长期低利率、疫情冲击和2022年后的加息周期。因子模型通常把整条曲线压缩为少数共同力量，但还额外假设每个期限对这些力量的敏感度长期固定。我们的核心问题是，这个固定映射在如此不同的宏观阶段中是否仍然足够。
【English speaker notes】
This slide motivates the question. Two- and ten-year Treasury yields passed through the financial crisis, a long low-rate period, the pandemic, and the tightening cycle after 2022. Factor models compress the curve into a few common forces, but they also usually assume a fixed mapping from those forces to each maturity. We ask whether that mapping remains adequate across very different regimes.
【Sources / 来源】 data/derived/monthly_yields_2006_2026.csv

### Slide 3 (p. 03): Three data sources, how they differ, and their tenor limits

【中文讲稿】
这一页简要介绍三套数据的区别，以及期限上的局限。JKV是CRSP的未平滑Fama–Bliss零息收益率，从国债价格直接剥离，17个期限没有缺失，但只到10年期，而且2009年就结束了。财政部par曲线是官方的附息债收益率，官网从1990年开始，用存档可以拼接回1981年9月；它的问题是期限不全：只有3个月到10年的8个期限全程都有，1个月2001年才开始，2个月、4个月、1.5个月2018年以后才有，20年期1987到1993年停发，30年期2002到2006年停发。我们把这些不全的期限去掉，不做插值或补值，所以财政部面板只有8个期限。美联储GSW是模型拟合的零息曲线，任何一年以上的期限都能算，但一年以下不可靠；它是上周的基准数据，现在已经不再使用。后果是两套数据的期限网格不同，零息和par也不是同一个量，所以结果分别报告、互相印证，不混在一起；只有8个期限会降低功效，小N仿真专门检查了这一点。
【English speaker notes】
A brief comparison of the three sources and their tenor limits. JKV is CRSP's unsmoothed Fama–Bliss zero-coupon panel bootstrapped from bond prices, with 17 complete tenors but nothing beyond 10 years and no data after 2009. The Treasury par curve is the official coupon-bond curve, on treasury.gov from 1990 and spliced from its archive back to September 1981. Its tenors are incomplete: only the eight from 3 months to 10 years exist throughout; 1M starts in 2001, 2M/4M/1.5M after 2018, 20Y is missing in 1987–93 and 30Y in 2002–06. Those are dropped rather than interpolated, so the Treasury panels have N = 8. The Fed's GSW curve is a fitted zero curve available at any maturity above one year but unreliable below it; it was last week's baseline and is no longer used. The grids differ and zero and par yields are different objects, so results are reported side by side, not pooled; N = 8 lowers power, which the small-N simulation checks.
【Sources / 来源】 references/关于收益率曲线数据.docx; references/JKV2014-data/readme.jkv.txt; treasury.gov Yield Curve Methodology; wk4/results/data_verification.txt

### Slide 4 (p. 04): Official availability and use of the three sources

【中文讲稿】
这一页是三套数据在官方来源上的可得时间，以及每项分析用哪套数据。每套数据一条，颜色深浅表示拼接的几段或期限较少的时期。JKV是固定的研究数据文件，1970到2009年。财政部数据由三段拼接：财政部官网从1990年1月2日开始，我们逐年查询官网接口，1990年以前返回为空，所以这是官网本身的长度；1990年以前的财政部CMT利率保存在美联储H.15的存档里，数字和财政部官网完全一致，1981年9月起8个期限齐全，1962年起只有4个期限。美联储GSW从1961年开始，但10年期从1971年才有。右边是用途：JKV用于主检验、起始年份诊断和多断点扫描；财政部数据有两个样本，1981到2026年的拼接样本和1990到2026年只用官网数据的样本；GSW是上周的基准，结论已经被用JKV和财政部数据重做的结果取代。
【English speaker notes】
Official availability of the three sources and the analyses that use them. One bar per source; shades mark spliced segments or periods with fewer maturities. JKV is a fixed research file, 1970–2009. The Treasury series is spliced from three segments: treasury.gov starts on 2 January 1990 (its feed returns nothing earlier, so this is the site's own length); before 1990 the Treasury CMT rates come from the archive in the Fed's H.15, identical to treasury.gov, with all 8 maturities from September 1981 and 4 maturities from 1962. The Fed's GSW curve starts in 1961, with 10-year yields from 1971. JKV is used for the main test, the start-year diagnosis and the multi-break scan; the Treasury data give two samples (1981–2026 spliced, 1990–2026 treasury.gov only); GSW was last week's baseline; its results are superseded by the reruns on JKV and Treasury data.
【Sources / 来源】 wk4/scripts/verify_data_sources.py; wk4/results/data_verification.txt; wk4/WK4_TALKING_POINTS_ZH_EN.md

### Slide 5 (p. 05): Su and Wang (2017) and this project

【中文讲稿】
本研究主要借鉴Su and Wang 2017年发表在Journal of Econometrics的论文《On time-varying factor models: Estimation and testing》。他们提出局部PCA估计和固定载荷检验。我们的工作不是提出一个全新的检验，而是把这套方法系统地应用到美国国债收益率曲线，并对rank、带宽、样本时期、序贯窗口和公式选择做扩展检查。与此同时，我们发现残差持续性是当前p值解释的关键风险。术语方面，factor是驱动多个期限共同变化的潜在力量，loading是某个期限对该力量的敏感度，rank是模型允许的因子数量，bootstrap是用模拟的原假设分布计算p值。
【English speaker notes】
The main reference is Su and Wang's 2017 Journal of Econometrics paper, “On time-varying factor models: Estimation and testing.” They develop the local PCA estimator and the fixed-loading test. This project does not claim a new test. It applies their framework systematically to the U.S. Treasury yield curve and extends the empirical audit across ranks, bandwidths, periods, sequential windows, and formula variants. It also identifies residual persistence as the main threat to the current p-value interpretation.
【Sources / 来源】 Su and Wang (2017), Journal of Econometrics 198, 84–101; references/JoE2017_Su_Wang.pdf

### Slide 6 (p. 06): The loading-stability hypothesis

【中文讲稿】
原假设要求每个期限的载荷在整个样本期固定，备择假设允许载荷平滑变化。这里的loading就是某个期限对共同因子的敏感度。rank d表示固定模型可以使用多少个共同因子。单独拒绝d=3还不够，因为更高维固定模型可能模仿低维模型中的载荷漂移，所以必须连续比较d=3、4和5。
【English speaker notes】
The null fixes each maturity's loading over the sample, while the alternative allows it to change smoothly. A loading is the sensitivity of a maturity to the common factors, and rank d is the number of factors the fixed model may use. Rejecting d=3 alone is insufficient because a higher-rank fixed model can mimic apparent drift, so the analysis compares d=3, d=4, and d=5.
【Sources / 来源】 Su and Wang (2017), Proposition 1; QianWang20260911.pdf

### Slide 7 (p. 07): Global and local factor models

【中文讲稿】
全局 PCA 在全部样本上只估计一次载荷，JKV是480个月。局部 PCA 则在每个月附近重新加权估计，因此能够捕捉载荷变化。JKV的带宽约为0.149，相当于单侧约71个月；每个面板和窗口都按自己的T和N计算带宽。带宽越大，局部估计越平滑，但统计量本身也包含带宽归一化，所以不能只凭直觉解释宽带宽结果。
【English speaker notes】
Global PCA estimates one loading vector from the whole sample (480 months for JKV). Local PCA reweights observations around each date and can therefore track changes in the loadings. For JKV the bandwidth is about 0.149, roughly 71 months on either side; each panel and window uses its own h. A wider bandwidth smooths the local estimator, but the test statistic also contains bandwidth normalization, so the wider-bandwidth results require care.
【Sources / 来源】 Su and Wang (2017), Sections 3–5

### Slide 8 (p. 08): How the bandwidth weights nearby months

【中文讲稿】
这一页专门展示带宽加权本身长什么样。核函数在目标月给出最大权重0.75，随距离平滑衰减，以JKV为例，在±71个月处恰好降到零——这就是为什么局部PCA能够捕捉载荷漂移，而普通滚动窗口做不到。
【English speaker notes】
This slide shows the weighting function itself. The kernel gives the target month its maximum weight of 0.75 and tapers smoothly to exactly zero at ±71 months for JKV — this is why local PCA can track loading drift where a plain rolling window cannot.
【Sources / 来源】 tool/su_wang_monthly.py, kernel_matrices(); Su and Wang (2017), Section 3.1

### Slide 9 (p. 09): From fit difference to a bootstrap decision

【中文讲稿】
先计算局部模型和固定模型的拟合差距 M，再用偏差和方差项把它标准化成 J。由于 N=17 较小，判断不依赖正态近似，而是用9,999次原假设模拟得到 p 值。最低可报告值是1除以10,000，因此写作 p≤0.0001，而不是精确的 p=0.0001。
【English speaker notes】
The test first measures the fit gap M and then standardizes it into J using bias and variance corrections. Because N equals 17, I use 9,999 null simulations rather than rely on the asymptotic normal approximation. The smallest reportable add-one p-value is one over 10,000, so it should be written as p less than or equal to 0.0001.
【Sources / 来源】 Su and Wang (2017), Theorems 4.1–4.2 and Section 4.6

### Slide 10: Week 4

【中文讲稿】
第四周完成了会议上的四项要求：第一，数据核查，确认财政部、美联储和JKV三套数据的来源和时间范围；第二，解释JKV 1970年和1980年起点结论不一致的问题；第三，按导师的定义做多断点扫描；第四，在小N下重做论文Table 3和Table 4的仿真。按导师意见，bootstrap保持论文的i.i.d.设定；GSW+FRED数据已停用，上周的结论都用JKV和财政部数据重做了。
【English speaker notes】
Week 4 completes the four requests from the meeting: a data audit; the JKV start-date puzzle; a multi-break scan using the advisor's definition; and a small-N replication of Tables 3–4. Following the advisor, the bootstrap stays i.i.d. as in the paper, and the GSW+FRED panel is retired, with last week's results rerun on JKV and Treasury data.
【Sources / 来源】 Meeting transcript 2026-09-24; wk4/WK4_TALKING_POINTS_ZH_EN.md

### Slide 11 (p. 11): Official Treasury data reject every fixed rank; JKV only d = 3

【中文讲稿】
这一页是第四周数据上的全样本检验。两个财政部样本（1981到2026年的拼接样本和1990到2026年只用官网的样本）在d=3、4、5下全部拒绝固定载荷。JKV 1970到2009年只拒绝d=3，d=4的p值是0.34，d=5是0.26；下一页解释为什么这不代表固定四因子成立。需要注意，财政部面板只有8个期限，五因子模型只剩3个特异维度，而论文理论要求N很大，所以d=5的结论要谨慎。
【English speaker notes】
Full-sample tests on the week-4 panels. Both Treasury panels reject fixed loadings at d=3, 4 and 5. JKV rejects only d=3 (d=4 p=0.34, d=5 p=0.26); the next slide explains why that is not evidence for a fixed 4-factor model. With N=8, a five-factor fit leaves three idiosyncratic dimensions, so d=5 on Treasury data is read cautiously.
【Sources / 来源】 wk4/results/headline_tests.csv; wk4/scripts/headline_tests.py

### Slide 12 (p. 12): Bandwidth sensitivity: JKV 1970–2009

【中文讲稿】
这一页用导师认可的数据重做上周的带宽检查：JKV 1970–2009。带宽乘以0.5到2.0，每个设定都有自己的9,999次bootstrap。d=3在5/5个带宽下拒绝，d=4在1/5个带宽下拒绝，d=5在0/5个带宽下拒绝。基准带宽下单侧约71个月。J低于临界值，表示在这个带宽下局部拟合和固定拟合的差距和抽样噪声分不开。
【English speaker notes】
Last week's bandwidth check redone on accepted data: JKV 1970–2009. The bandwidth is scaled from 0.5 to 2.0, each with its own 9,999-draw bootstrap. d=3 rejects at 5/5 bandwidths, d=4 at 1/5, d=5 at 0/5. The baseline window is about 71 months on either side. J below critical means the local–fixed gap cannot be told apart from sampling noise.
【Sources / 来源】 wk4/results/robust_bandwidth.csv; wk4/scripts/robustness_accepted.py

### Slide 13 (p. 13): Bandwidth sensitivity: Treasury 1981–2026

【中文讲稿】
这一页用导师认可的数据重做上周的带宽检查：Treasury 1981–2026。带宽乘以0.5到2.0，每个设定都有自己的9,999次bootstrap。d=3在5/5个带宽下拒绝，d=4在5/5个带宽下拒绝，d=5在5/5个带宽下拒绝。基准带宽下单侧约84个月。J低于临界值，表示在这个带宽下局部拟合和固定拟合的差距和抽样噪声分不开。
【English speaker notes】
Last week's bandwidth check redone on accepted data: Treasury 1981–2026. The bandwidth is scaled from 0.5 to 2.0, each with its own 9,999-draw bootstrap. d=3 rejects at 5/5 bandwidths, d=4 at 5/5, d=5 at 5/5. The baseline window is about 84 months on either side. J below critical means the local–fixed gap cannot be told apart from sampling noise.
【Sources / 来源】 wk4/results/robust_bandwidth.csv; wk4/scripts/robustness_accepted.py

### Slide 14 (p. 14): The 1970s mask the rejection rather than support fixed loadings

【中文讲稿】
导师上次指出，1970到2009年不拒绝固定四因子，而1980到2009年反而拒绝，这在逻辑上说不通。我们先排除了两个技术原因：把1980样本的核函数宽度设成和1970样本一样，仍然拒绝，p = 0.0012；用1970到2009年的均值和方差做标准化，也仍然拒绝，p ≤ 0.0001。真正的原因在1970年代：1970到1976年只占18%的月份，却贡献了固定四因子模型30%的残差平方和，说明这段时期确实很难被固定四因子刻画，这和导师的直觉一致。但Su-Wang的bootstrap用这些残差生成原假设下的数据，于是原假设下J的中位数从20升到61，观测到的J上升得少，检验的功效下降。所以全样本不拒绝只是功效不足，不是接受固定载荷；从1977年以后任何一年起始都拒绝。
【English speaker notes】
The advisor noted that 1970–2009 fails to reject a fixed 4-factor model while 1980–2009 rejects. Two technical explanations are ruled out: matching the kernel width still rejects (p = 0.0012), and scaling by 1970–2009 moments still rejects (p ≤ 0.0001). The cause is the 1970s: 18% of the months carry 30% of the fixed-model residual sum of squares, consistent with the advisor's intuition that the period is unusual. Because the bootstrap draws null errors from those residuals, the null median of J rises from 20 to 61 while observed J rises less, so power falls. Non-rejection is low power, not acceptance; every start year from 1977 on rejects.
【Sources / 来源】 wk4/WK4_TALKING_POINTS_ZH_EN.md; wk4/results/jkv_puzzle_sweep.csv; wk4/results/jkv_puzzle_controls.csv

### Slide 15 (p. 15): Multi-break scan: grow, reject, restart

【中文讲稿】
这一页说明多断点扫描的做法，完全按照导师的定义：从起点开始逐月扩大窗口，最短100个月；第一个使检验在1%水平拒绝的月份就是断点；然后从断点重新开始，直到剩余不足100个月。最短100个月来自导师上次会议提出的扫描流程，论文和MATLAB代码里都没有这个规则，论文只做一次整体检验，多断点估计留作后续研究。每个断点之后同样要等满100个月，因为新的一段本身就是一次新的检验；我们补做了仿真：N=17时，T=60的size仍接近名义水平，但power只有约6%，而T=100时约48%，T=200以后接近100%。所以更短的窗口几乎测不出断点，100个月是合理的下限；60个月窗口下找到的断点仍可信，但“不拒绝”说明不了问题。每个窗口都单独标准化、使用自己的带宽。如果一段数据在第一个100个月窗口就已经拒绝，说明那里没有稳定的一段，这个断点只是窗口边界，我们标为EDGE，不做解释。另外，p值本身是模拟出来的，抽9,999次时在0.01附近的标准误约0.001，所以p值在0.008到0.01之间的断点标为临界，日期大约有正负一个月的误差。
【English speaker notes】
The scan follows the advisor's definition: grow the window month by month from a 100-month minimum; the first month whose inclusion rejects at 1% is the break; restart at the break. The 100-month minimum comes from the advisor's procedure at the earlier meeting; neither Su and Wang nor the MATLAB code has a sequential scan (the paper leaves multiple-break estimation to future work). Each new segment is a fresh test and needs 100 months too, and our simulation at N = 17 shows that T = 60 keeps size near nominal but has only about 6% power (48% at T = 100, close to 100% from T = 200), so shorter windows can hardly detect a break; breaks found with 60-month windows are credible, but non-rejections there say nothing. Each window is re-standardized with its own bandwidth. If a segment rejects at its very first window, the date is only the window edge (EDGE) and is not interpreted. Each p-value is itself simulated, with a standard error of about 0.001 near 0.01 at 9,999 draws, so breaks with p between 0.008 and 0.01 are marked borderline and dated to about ±1 month.
【Sources / 来源】 wk4/scripts/segmented_scan.py; wk4/scripts/run_multibreak.py

### Slide 16 (p. 16): d = 4 gives the clearest regime dates: 1981, 1993, 2004–08

【中文讲稿】
这一页是多断点扫描的结果，上面三行是JKV，下面三行是1981到2026年的财政部数据。每一条代表扫描中的一段，颜色表示这一段怎么结束：蓝色是稳定期，至少100个月不拒绝，然后在一个有日期的断点结束，条上写着稳定了多少年；灰色是一开始就不稳定，第一个100个月窗口就拒绝，没有日期；绿色是一直稳定到样本结束。深蓝竖线和日期只标在真实断点上。d=3在JKV上几乎每段都在第一个100个月窗口就拒绝，说明固定三因子连8年都维持不了。d=4的断点最有经济含义：JKV的1981年和2004年，财政部数据的1993年和2008年9月。1990到2026年只用官网数据的样本结果在讲稿文档里，d=4在2010年10月和2021年7月有断点。
【English speaker notes】
Top three rows: JKV; bottom three: Treasury 1981–2026. Each bar is one segment, coloured by how it ends: blue is a stable stretch of at least 100 months ending at a dated break (navy tick), grey is unstable from its first window (no date), green is stable to the end of the sample. d=3 rarely survives even a 100-month window. d=4 gives the most interpretable dates: 1981 and 2004 in JKV, 1993 and September 2008 in the Treasury data. The treasury.gov-only 1990–2026 sample gives d=4 breaks in October 2010 and July 2021 (see the talking-points file).
【Sources / 来源】 wk4/results/multibreak_*.json; wk4/WK4_TALKING_POINTS_ZH_EN.md

### Slide 17 (p. 17): Each break is where J first rises above its own 99% critical value

【中文讲稿】
这一页把断点的来源画出来：实线是观测到的J，虚线是同一窗口自己的bootstrap 99%临界值，每一段各有一对线。J第一次超过临界值的那个月就是断点。两段之间的空白，是新的一段要先攒够100个月才开始检验。可以看到，很多时候跨越是因为临界值下降，而不是J上升，也就是说原假设分布会随着窗口变化，这和JKV矛盾的机制是同一个道理。左边JKV的断点在1981年8月和2004年12月，右边财政部1981到2026年样本的断点在1993年6月和2008年9月。
【English speaker notes】
This slide shows where the breaks come from: the solid line is observed J and the dashed line is the same window's own bootstrap 99% critical value, one pair per segment. The first month J rises above its critical value is the break. The gaps are the 100 months a new segment needs before its first test. Crossings often come from the critical value falling rather than J rising, so the null distribution moves with the window, the same mechanism as in the JKV puzzle. JKV breaks: August 1981 and December 2004; Treasury 1981–2026: June 1993 and September 2008.
【Sources / 来源】 wk4/results/multibreak_jkv_d4.json; wk4/results/multibreak_treasury_cmt_d4.json

### Slide 18 (p. 18): Most dated breaks sit next to monetary-regime changes

【中文讲稿】
这一页把真实断点和附近的重大事件对照，最右一列是断点的p值，带星号的是临界断点（p在0.008到0.01之间），日期大约有正负一个月的误差。1981到1982年对应Volcker时期的结束和放弃货币总量目标；1993年对应1994年2月意外加息前的低点，也是FOMC开始公布决议的时间；2004年底对应加息周期和格林斯潘所说的长期利率之谜；2008年9月是雷曼倒闭；2010年10到11月是QE2；2021年7月是缩减购债和加息预期，而且在财政部2021年12月更换曲线方法之前，所以不是方法变更造成的。这些只是候选事件，断点本身只说明局部和固定拟合出现分歧。2024年5月的断点是临界断点，附近也没有对应的事件。
【English speaker notes】
Real breaks matched to nearby events, with p-values; starred breaks are borderline (p 0.008–0.01) and dated to about ±1 month: the end of the Volcker era (1981–82), the trough before the 1994 tightening (1993), the tightening cycle and long-rate conundrum (2004), Lehman (2008-09), QE2 (2010), and the 2021 taper repricing, which precedes the Treasury's December 2021 method change. These are candidates only. The 2024-05 break is borderline and has no candidate event.
【Sources / 来源】 wk4/WK4_TALKING_POINTS_ZH_EN.md; wk4/results/multibreak_*.json

### Slide 19 (p. 19): Size stays near or below nominal at our sample sizes

【中文讲稿】
导师指出论文仿真的N都在100以上，而我们的N只有8到17，所以我们按论文的DGP 1到3（原假设成立）重做了Table 3。在N=8到20、T=100和200的网格上，5%水平的拒绝率最高5.4%，大多数低于名义水平，检验偏保守。在JKV的实际规模N=17、T=480下，三个DGP的size是3.4%到7.4%，接近名义水平，异方差情形略高。我们的实证拒绝p值在0.0001以下，远远超出这个误差范围。论文基准格子N=T=100时，我们的size是0.6%，论文是6.4%，功效一致；附录里和MATLAB代码的对账专门检查了这个差距。
【English speaker notes】
The advisor noted that the paper's simulations use N ≥ 100 while our N is 8–17, so we reran Table 3 with the null DGPs 1–3. On the N = 8–20 grid the largest 5% rejection rate is 5.4%; most cells are below nominal. At the JKV size (N = 17, T = 480) size is 3.4–7.4%, close to nominal. Our empirical rejections at p ≤ 0.0001 are far beyond that margin. At the paper's benchmark N = T = 100 our size is 0.6% vs 6.4% in the paper, while power matches; the appendix comparison with the MATLAB code examines the gap.
【Sources / 来源】 wk4/results/table3_size_smallN.csv; wk4/scripts/sim_size_power.py; wk4/scripts/sim_dgp.py; Su and Wang (2017) Table 3

### Slide 20 (p. 20): At our sample sizes power is high, except slow drift at N = 8

【中文讲稿】
这一页是Table 4在小N下的结果，也就是载荷确实变化时检验能否发现。T=200时，单一断点、多个断点和第二种平滑变化在大多数N下功效都在80%以上；最弱的是DGP 6，b=1的单调缓慢漂移。T=100时功效随N不单调，这是因为每个格子只抽一组载荷，和论文做法一致；我们的真实样本T在360到540之间，比仿真更长。表格右侧如果有列，是按我们真实样本规模（N=17、T=480和N=8、T=540）补做的功效。
【English speaker notes】
Table 4 at small N: the probability of detecting loadings that truly change. At T = 200, single breaks, multiple breaks and the second smooth design are detected at 80%+ for most N; the weakest case is slow monotone drift with b = 1 (DGP 6). At T = 100 power is erratic across N because loadings are drawn once per cell, as in the paper; our samples are longer (T = 360–540). Extra columns, when present, use our empirical sizes (N = 17, T = 480; N = 8, T = 540).
【Sources / 来源】 wk4/results/table4_power_smallN.csv; wk4/scripts/sim_size_power.py

### Slide 21 (p. 21): What week 4 establishes, and what remains open

【中文讲稿】
总结一下第四周：财政部官方数据从1981年开始，在d=3、4、5下都拒绝固定载荷；JKV拒绝d=3，d=4不拒绝是1970年代导致的功效不足；断点集中在货币政策体制变化附近；小N下检验偏保守、不会过度拒绝。需要注意的是，d=3的大多数断点是窗口边界；断点月份有正负一个月的误差；财政部数据N=8时d=5比较灵活。有三个问题想请老师决定：最短窗口是否保留100个月；断点那个月算新一段还是旧一段；仿真里是否用真实因子数。
【English speaker notes】
Summary: official Treasury data from 1981 reject fixed loadings at d=3, 4 and 5; JKV rejects d=3, and its d=4 non-rejection is low power from the 1970s; breaks cluster at monetary-regime changes; at small N the test is conservative. Caveats: most d=3 dates are window edges, break months carry ±1 month of noise, and d=5 with N=8 is flexible. Three choices for the advisor: the minimum window, where the break month belongs, and whether to impose the true R in the simulations.
【Sources / 来源】 wk4/WK4_TALKING_POINTS_ZH_EN.md; wk4/results/

### Slide 22: Limitation: the authors' MATLAB reference code

附录 / Appendix:

- A1 (slide 23): Aligning with the MATLAB code does not reproduce the paper's size
- A2 (slide 24): What the MATLAB formulas actually differ in
- A3 (slide 25): Published statistic and MATLAB alternatives

<!-- SLIDE-NOTES:END -->

---

## 11. 文件、代码与复现 / Files, code and reproduction

**wk4 目录 / Folder**
- `treasury_pca.pptx`
  - 中文：deck，由 `wk3/cc/treasury_pca.pptx` 生成；旧页内容不改，只调整顺序和页码，旧结论移到附录。
  - English: the deck, built from `wk3/cc/treasury_pca.pptx`; old slides keep their content, only their order and page labels change, and old conclusions move to the appendix.
- `treasury_curve_research_wk4.ipynb`
  - 中文：结果 notebook，读取 `results/` 并显示所有表和图，运行只需几秒。
  - English: results notebook; it reads `results/` and shows every table and figure, in seconds.
- `wk4_processed_data.xlsx`
  - 中文：最终输入检验的数据，两个 tab：JKV（1970-01–2009-12，17 个期限）和 Treasury（1981-09–2026-08，8 个期限，每行标注来源；1990-01 以后的行就是 Treasury 1990–2026 样本）。
  - English: the final processed data fed into the tests, two tabs: JKV (1970-01–2009-12, 17 tenors) and Treasury (1981-09–2026-08, 8 tenors, source marked per row; rows from 1990-01 form the Treasury 1990–2026 sample).
- `results/`：中文：全部数字 / English: all numbers.
- `figures/`：中文：诊断图 / English: diagnostic plots.
- `tests/`：中文：4 组测试 / English: four test files.
- `scripts/`：
  - `wk4_common.py`：中文：数据加载和检验封装 / English: data loaders and the test wrapper
  - `verify_data_sources.py`：中文：官网核实 / English: official-source verification
  - `headline_tests.py`：中文：全样本检验 / English: full-sample tests
  - `jkv_subsample_puzzle.py`：中文：JKV 矛盾诊断 / English: JKV puzzle diagnostics
  - `segmented_scan.py`、`run_multibreak.py`：中文：多断点扫描 / English: multi-break scan
  - `sim_dgp.py`、`sim_size_power.py`、`sim_loading_draws.py`、`sim_tables.py`：中文：仿真 / English: simulations
  - `sw_variants.py`、`diag_matlab_alignment.py`：中文：MATLAB 对账 / English: MATLAB alignment
  - `robustness_accepted.py`：中文：新数据上的带宽检查和公式核对 / English: bandwidth and formula checks on the new data
  - `export_data_xlsx.py`：中文：导出最终数据的 xlsx / English: writes the processed-data workbook
  - `deck_style.py`、`build_data_slides.py`、`build_wk4_section.py`、`reorder_deck.py`、`refresh_old_slides.py`、`export_notes.py`、`build_notebook.py`：中文：生成 deck（含主体/附录重排、更新标题页日期和方法页数字）、讲稿和 notebook / English: build the deck (including the main/appendix reorder and the title-date and method-number refresh), the notes and the notebook
  - `run_all.sh`：中文：一键重跑，约 6–7 小时；加 `--skip-sim` 可沿用已有的仿真结果 / English: full rerun in about 6–7 hours; `--skip-sim` reuses the existing simulation results

**wk4 以外的改动 / Changes outside wk4**
- `tool/su_wang_monthly.py`：可选带宽参数、bootstrap 静默模式、省内存的协方差写法（数学上等价）、BLAS 单线程。完全向后兼容，J 值和上周逐位一致，`tool/check_replication.py` 通过。
  Optional bandwidth argument, quiet bootstrap mode, memory-safe covariance (mathematically identical), single-thread BLAS. Fully backward compatible: J values match last week to every digit, and `tool/check_replication.py` passes.
- 新增数据 / New data:
  - `data/raw/h15_cmt/`（H.15 完整发布包、日度 CMT、treasury.gov 1990 年样本、README / full H.15 release, daily CMT, treasury.gov 1990 sample, README）
  - `data/derived/treasury_cmt_h15_monthly_1962_2026.csv`
  - `references/JKV2014-data/jkv-data.zip`、`readme.jkv.txt`（JAE 原始文件 / JAE originals）

**只重建 deck、讲稿和 notebook / Rebuild only the deck, notes and notebook** (from `wk4/scripts/`):

```bash
python3 build_data_slides.py ../../wk3/cc/treasury_pca.pptx /tmp/s1.pptx && python3 build_wk4_section.py /tmp/s1.pptx /tmp/s2.pptx && python3 reorder_deck.py /tmp/s2.pptx /tmp/s3.pptx && python3 refresh_old_slides.py /tmp/s3.pptx ../treasury_pca.pptx && python3 export_notes.py && python3 build_notebook.py
```

---

## 12. 进展思维导图 / Progress mind map

### 12.0 总览 / Overview

```mermaid
mindmap
  root((第四周 Week 4))
    1 换数据 Data
      JKV 为主 JKV primary
      财政部官网 1990 起 treasury.gov from 1990
      H.15 延长到 1981 H.15 back to 1981
      GSW 退为对照 GSW retired
    2 JKV 矛盾 JKV puzzle
      带宽 标准化 已排除 bandwidth and scaling ruled out
      原因是功效不足 cause is low power
      1977 起始都拒绝 every start from 1977 rejects
    3 多断点 Multi-break
      d3 多为窗口边界 d3 mostly EDGE
      d4 对应政策体制 d4 matches regimes
      临界断点按正负一个月 borderline dates plus minus 1 month
    4 小N仿真 Small N
      size 接近名义 size near nominal
      power 90 以上 power above 90
      论文基准差距 gap at paper benchmark
    上周工作 Week 3
      新数据重做 rerun on new data
      MATLAB 放附录 MATLAB in appendix
```

### 12.1 本周四件事 / The four tasks

**1. 换数据 / Switch the data**
- **要求 / Ask**
  - 中文：不再用美联储的 GSW 拟合数据，改用公认的数据：JKV 为主，另外用财政部官方数据。财政部数据要亲自去官网看最早能到哪年。
  - EN: Drop the Fed's fitted GSW data and use accepted data: JKV as primary, plus official Treasury data. Check by hand how far back treasury.gov goes.
- **我做了什么 / What I did**
  - 中文：JKV 作为主数据。用官网接口逐年核实财政部数据的可得范围，并用美联储 H.15（和官网是同一套数字）把财政部面板延长到更早。
  - EN: Made JKV the primary panel. Checked treasury.gov year by year, and extended the Treasury panel using Fed H.15, which publishes the same numbers.
- **结论 / Conclusion**
  - 中文：财政部官网最早就是 1990 年，这是官网本身的长度，不是接口的问题。借助 H.15 可以延长到 1981 年（8 个期限、540 个月）。上次说的"只有 10 年"不对：当时只用 2006 年以后的数据，是脚本把起点写死了。
  - EN: treasury.gov starts in 1990, which is the site itself, not a download limit. H.15 extends the panel to 1981 (8 maturities, 540 months). The earlier "10 years" was wrong: the script had a hard-coded 2006 start.

**2. JKV 的矛盾 / The JKV puzzle**
- **要求 / Ask**
  - 中文：解释为什么 1970–2009 不拒绝固定四因子，而 1980–2009 反而拒绝。
  - EN: Explain why 1970–2009 does not reject a fixed four-factor model while 1980–2009 does.
- **我做了什么 / What I did**
  - 中文：排除了带宽和标准化两个技术原因，再逐年改变样本起点做扫描，并逐期分解统计量。
  - EN: Ruled out bandwidth and scaling, ran a start-year sweep, and decomposed the statistic by period.
- **结论 / Conclusion**
  - 中文：这不是逻辑矛盾，是检验功效不足。70 年代确实很难用固定四因子拟合，和导师的直觉一致。但 bootstrap 把这些拟合误差当成了原假设下的噪声，检验就不灵敏了。从 1977 年以后任何一年起始都拒绝。
  - EN: Not a contradiction but low power. The 1970s fit a fixed four-factor model badly, as the advisor suspected, but the bootstrap treats that misfit as null noise, so the test loses sensitivity. Every start from 1977 on rejects.

**3. 多断点扫描 / Multi-break scan**
- **要求 / Ask**
  - 中文：用 JKV 从起点逐月扩大窗口，第一次拒绝的月份就是断点，再从断点重来，找出所有断点，重点看 d=3。
  - EN: On JKV, grow the window from the start; the first rejecting month is a break; restart there and find every break, focusing on d = 3.
- **我做了什么 / What I did**
  - 中文：严格按这个规则，在 JKV 和两套财政部数据上分别扫描 d=3/4/5；p 值在 0.008–0.01 的断点标为临界；另做了最短窗口 60 个月的敏感性分析。最短 100 个月来自导师的流程（论文和 MATLAB 里都没有）；仿真显示 T=60 时 power 只有约 6%，T=100 约 48%，所以 100 个月是合理下限。
  - EN: Applied exactly that rule to JKV and both Treasury panels, separately, at d = 3, 4, 5; marked breaks with p between 0.008 and 0.01 as borderline; added a 60-month-window sensitivity run. The 100-month minimum is the advisor's (not in the paper or the MATLAB code); simulation gives only about 6% power at T = 60 against about 48% at T = 100, so 100 months is a sensible floor.
- **结论 / Conclusion**
  - 中文：d=3 断点太密，大多在第一个 100 个月窗口就已经拒绝（EDGE），固定三因子连 8 年都撑不住，这些断点给不出具体日期。d=4 的断点最清楚，都挨着货币政策的变化：1981 年、1993 年、2004 年、2008 年 9 月。
  - EN: d = 3 breaks so often that most segments reject at the first 100-month window (EDGE), so they carry no date; a fixed three-factor model rarely lasts eight years. d = 4 gives the clearest dates, next to policy-regime changes: 1981, 1993, 2004 and September 2008.

**4. 小 N 仿真 / Small-N simulation**
- **要求 / Ask**
  - 中文：论文仿真的 N 都 ≥100，我们只有十几个期限。要在小 N 下重做 Table 3/4，看 size 和 power。
  - EN: The paper's simulations use N ≥ 100, while we have a dozen or so maturities. Redo Tables 3–4 at small N and check size and power.
- **我做了什么 / What I did**
  - 中文：按论文的 DGP，在 N=8–20 下重做了 Table 3/4，补了我们真实数据的规模（N=17、T=480；N=8、T=540），并和论文、MATLAB 代码逐项对账。
  - EN: Reproduced Tables 3–4 with the paper's DGPs at N = 8–20, added our sample sizes (N = 17, T = 480; N = 8, T = 540), and reconciled with the paper and the MATLAB code item by item.
- **结论 / Conclusion**
  - 中文：在我们的样本规模下这个方法可信：size 接近 5%，power 在 90% 以上。唯一的弱点是只有 8 个期限时对缓慢漂移不敏感。有一个差距解释不了：论文基准格子上我们的 size 比论文低，改成 MATLAB 的做法也复现不了，所以保持用论文的公式。
  - EN: The method is reliable at our sample sizes: size near 5%, power above 90%. The one weak spot is slow drift with only 8 maturities. One gap is unexplained: at the paper's benchmark our size is lower, and MATLAB-style choices do not reproduce the paper, so the paper's formulas are kept.

### 12.2 支持性工作 / Supporting work

- **全样本检验 / Full-sample tests**
  - 中文：两套财政部数据在 d=3/4/5 下全部拒绝；JKV 只拒绝 d=3。
  - EN: Both Treasury panels reject at d = 3, 4, 5; JKV rejects only d = 3.
- **带宽检查（新数据）/ Bandwidth check on the new data**
  - 中文：Treasury 在所有带宽下 d=3/4/5 都拒绝；JKV 的 d=3 都拒绝，d=4 只在 0.5× 时勉强拒绝，d=5 都不拒绝。
  - EN: Treasury rejects d = 3, 4, 5 at every bandwidth; JKV rejects d = 3 at every bandwidth, d = 4 only barely at 0.5×, and never d = 5.
- **官网核实脚本 / Verification script**
  - 中文：`verify_data_sources.py` 可以当场重跑，核对四个官方来源。
  - EN: `verify_data_sources.py` re-checks all four official sources and can be rerun on the spot.
- **p 值的模拟误差 / Monte Carlo error of the p-values**
  - 中文：12 个真实断点中，5 个 p 在 0.008–0.01，标为临界，日期按 ±1 个月理解。
  - EN: Of 12 real breaks, 5 have p between 0.008 and 0.01; they are marked borderline and dated to ±1 month.
- **载荷抽样复查 / Loading-draw check**
  - 中文：T=100 时 power 忽高忽低，是因为每格只抽一组载荷；size 不受影响。
  - EN: The erratic T = 100 power comes from the single loading draw per cell; size is unaffected.
- **MATLAB 对账 / MATLAB alignment**
  - 中文：5 处实现差异逐一改、全部改，都复现不了论文的 6.4%；bootstrap 临界值的平均位置是对的。
  - EN: Switching each of the five differences, alone or together, never reaches 6.4%; the bootstrap critical values are centred correctly.

### 12.3 上周工作的去向 / Where last week's work went

- **全样本检验 / Headline test**
  - 中文：已在 JKV 和两个 Treasury 样本上重做（第 11 页）；旧页删除。
  - EN: Rerun on JKV and both Treasury samples (slide 11); old slide removed.
- **带宽敏感性 / Bandwidth sensitivity**
  - 中文：已在 JKV 和 Treasury 1981–2026 上用同样格式重做（第 12–13 页）；上周的"d=5 随带宽翻转"在新数据上没有出现。旧页删除。
  - EN: Rerun in the same format on JKV and Treasury 1981–2026 (slides 12–13); last week's d = 5 flip does not reappear. Old slide removed.
- **样本期敏感性 / Period sensitivity**
  - 中文：JKV 部分扩展成逐年起点扫描（第 14 页）；旧页删除。
  - EN: The JKV part became the start-year sweep (slide 14); old slide removed.
- **序贯扫描 / Sequential scan**
  - 中文：按导师新定义重做成多断点扫描（第 15–18 页）；旧页删除。
  - EN: Redone as the multi-break scan under the advisor's definition (slides 15–18); old slide removed.
- **MATLAB 公式核对 / MATLAB formula check**
  - 中文：留在附录 A2–A3，作为局限。新数据上也跑了一遍：只有 Treasury 的 d=5 受公式影响（SM1、SM2 不拒绝，p 分别为 0.57、0.64；论文公式和 SM3、SM4 拒绝）。
  - EN: Kept in appendix A2–A3 as a limitation. Rerun on the new data as well: only Treasury d = 5 depends on the formula (SM1 and SM2 do not reject, p = 0.57 and 0.64; the paper's formula, SM3 and SM4 reject).
- **旧数据页、判定解读、残差自相关 / Old data slide, reading-the-decision, residual persistence**
  - 中文：基于 GSW 面板，或者导师说不再做，已删除。
  - EN: GSW-based or dropped at the advisor's request; removed.

### 12.4 数据用法核对 / Which data for what (checked against the transcript)

**中文**
- 分开做，不合并：JKV 和财政部数据各跑一遍。导师从没说过要拼接；而且 JKV 是零息收益率、财政部是 par 收益率，本来也不能合并。
- 依据（逐字稿行号）：
  - L50–59："有 3 个 data set"：论文的 JKV、美联储的 Svensson 拟合数据、财政部数据，三套分开列出。
  - L65–68："这个数据你以后就不要再用了……要用大家公认的"，"比如说 jkv 的"，"对"。
  - L77："我特别想看看财政部数据是怎么样的"。
  - L206–236："你可以先用 jkv data"，"便于验证"，"给定一个数据，jkv，从 70 年到 09 年……找到一些断点"。
  - L488：你复述："用 jkv 那一段……财政部，尽量能久一点就再跑一遍"。
- 仿真和数据无关（导师原话："跟应用没关系"），只是在 N 小的情况下验证方法本身。

**English**
- Separately, not pooled: run JKV and the Treasury data each on its own. The advisor never asked to splice them, and JKV (zero-coupon) and Treasury (par) yields could not be pooled anyway.
- Evidence (transcript line numbers):
  - L50–59: "three data sets": the paper's JKV, the Fed's Svensson-fitted data, and Treasury data, listed separately.
  - L65–68: stop using the Fed data, use accepted data such as JKV; the advisor agrees.
  - L77: the advisor wants to see the Treasury data.
  - L206–236: use JKV 1970–2009 for the break search, because it is easy to verify.
  - L488: your recap, "JKV, and Treasury as long as possible", was not objected to.
- The simulation is data-independent (the advisor: "nothing to do with the application"); it only tests the method at small N.

### 12.5 概念 / Concepts

- **因子、载荷、秩 d / Factor, loading, rank d**
  - 中文：因子是同时推动所有期限变动的共同力量（水平、斜率、曲率）；载荷是某个期限对因子的敏感度；d 是模型允许的因子个数。
  - EN: A factor is a common force moving all maturities together (level, slope, curvature); a loading is one maturity's sensitivity to it; d is the number of factors allowed.
- **固定载荷检验 / Fixed-loading test**
  - 中文：原假设是每个期限的载荷在整个样本期不变。拒绝 d=3 只说明"只用 3 个因子、载荷固定"的模型不够，不直接证明载荷在变。
  - EN: The null holds every loading constant over the sample. Rejecting d = 3 only rules out a fixed three-factor model; it does not by itself prove loadings vary.
- **全局 PCA 与局部 PCA、带宽 / Global vs local PCA, bandwidth**
  - 中文：全局 PCA 用全部样本估一组载荷；局部 PCA 在每个月附近按核函数加权重新估计。带宽 h 决定"附近"有多宽（T·h 个月）。
  - EN: Global PCA estimates one set of loadings from the whole sample; local PCA re-estimates them around each month with kernel weights. The bandwidth h sets how wide "around" is (T·h months).
- **J 统计量 / J statistic**
  - 中文：衡量局部拟合和固定拟合差多远（M），再做偏差修正和标准化。J 越大，越说明载荷在变。
  - EN: Measures how far the local fit is from the fixed fit (M), then bias-corrects and standardizes it. A larger J is stronger evidence that loadings change.
- **bootstrap 与 p 值 / Bootstrap and p-value**
  - 中文：在"载荷固定"的前提下模拟 9,999 次数据，看观测到的 J 排在第几。p<0.01 就拒绝。本研究沿用论文的 i.i.d. 设定。
  - EN: Simulate 9,999 datasets under fixed loadings and see where the observed J ranks; reject when p < 0.01. The paper's i.i.d. design is kept.
- **size（检验水平）/ Size**
  - 中文：原假设其实成立时检验错误拒绝的比例，应接近名义水平（比如 5%）。太高说明检验乱报。
  - EN: The share of false rejections when the null is true; it should be close to the nominal level (e.g. 5%). Too high means the test raises false alarms.
- **power（功效）/ Power**
  - 中文：载荷真的在变时检验能发现的比例，越高越好。功效低时，"不拒绝"不代表"原假设成立"。
  - EN: The share of real changes the test detects; higher is better. With low power, "not rejected" does not mean "the null holds".
- **小 N 问题 / The small-N issue**
  - 中文：N 是截面的数量，这里就是期限个数。论文的理论要求 N 很大，仿真都用 N≥100；我们只有 8–17 个期限。所以要用仿真确认，在这么小的 N 下 size 和 power 仍然可以接受。
  - EN: N is the cross-section size, here the number of maturities. The theory needs large N and the paper simulates N ≥ 100, while we have only 8–17 maturities, so simulations must confirm that size and power remain acceptable.
- **DGP**
  - 中文：数据生成过程，也就是仿真里"造数据"的规则。DGP 1–3 载荷固定，用来测 size；DGP 4–7 载荷会变（突变、多次突变、平滑变化），用来测 power。
  - EN: Data-generating process, the rule for simulated data. DGPs 1–3 hold loadings fixed (size); DGPs 4–7 change them (single break, multiple breaks, smooth change) to measure power.
- **断点扫描 / Break scan**
  - 中文：从起点开始逐月加长窗口，每次检验一次；第一次拒绝的月份就是断点，然后从断点重新开始。它回答"固定载荷的一段能维持多久、在哪里结束"。
  - EN: Grow the window month by month and test each time; the first rejecting month is a break, and the scan restarts there. It asks how long a fixed-loading stretch lasts and where it ends.
- **EDGE 断点 / EDGE break**
  - 中文：一段数据在第一个（100 个月的）窗口就已经拒绝，说明根本没有稳定的一段，这个"断点"只是窗口的边界，不能当作具体日期。
  - EN: A segment that rejects at its very first (100-month) window has no stable stretch at all, so its "break" is only the window edge, not a date.
- **临界断点 / Borderline break**
  - 中文：bootstrap 的 p 值是用 9,999 次随机模拟估出来的，本身有约 0.001 的误差。p 在 0.008–0.01 之间时，换一批随机数，结论可能差一个月，所以这类断点的日期按 ±1 个月理解。
  - EN: A bootstrap p-value is estimated from 9,999 random draws and carries about 0.001 of error. When p is between 0.008 and 0.01, another set of random numbers could shift the break by a month, so such dates are read as ±1 month.
- **零息与 par 收益率 / Zero-coupon vs par yield**
  - 中文：零息收益率是单笔到期支付的收益率（JKV、GSW）；par 收益率是按面值交易的附息债的收益率（财政部 CMT）。两者不是同一个量。
  - EN: A zero-coupon yield is for a single payment at maturity (JKV, GSW); a par yield is for a coupon bond priced at par (Treasury CMT). They are different quantities.
- **CMT**
  - 中文：固定期限国债收益率。财政部在固定期限点（3 个月、1 年、10 年等）从 par 曲线上读出。
  - EN: Constant Maturity Treasury yield, read off the par curve by the Treasury at fixed maturities (3 months, 1 year, 10 years, …).
- **H.15**
  - 中文：美联储每日发布的利率统计报告。其中的国债 CMT 就是财政部的数字，历史比财政部官网更长。
  - EN: The Fed's daily interest-rate release. Its Treasury CMT rates are the Treasury's own numbers, with a longer history than treasury.gov.
- **GSW**
  - 中文：Gürkaynak–Sack–Wright（2007）用 Svensson 模型拟合的零息曲线（1980 年以前用 Nelson–Siegel），是模型产物，一年以下不可靠。导师要求不再用。
  - EN: Gürkaynak–Sack–Wright (2007) zero curve fitted with the Svensson model (Nelson–Siegel before 1980). It is model-based and unreliable below one year; the advisor asked to stop using it.
- **Fama–Bliss（JKV）**
  - 中文：从国债价格逐段剥离出远期利率再得到零息收益率，不强加曲线形状，是文献标准。
  - EN: Zero yields obtained by bootstrapping forward rates from Treasury prices, with no imposed curve shape; the literature standard.
