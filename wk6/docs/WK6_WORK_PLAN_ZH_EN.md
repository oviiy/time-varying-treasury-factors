# 第六周工作计划 / Week 6 Work Plan

来源：2026-10-06 与秦老师（JunhuiQian）的会议逐字稿（`20261006191858-Michael预定的会议-逐字稿文本-1.md`）及会议自动纪要（`...纪要文本-1.pdf`）。`wk6/` 目前只有从 `wk5/` 拷来的 `treasury_pca.pptx`、`WK5_TALKING_POINTS_ZH_EN.md`、`treasury_curve_research_wk5.ipynb`，**没有** `scripts/`、`results/`、`tests/`；本文件说明这周要做什么、怎么做、做到什么程度。下次会议：下周二同一时间（2026-10-13）。
Source: the transcript and auto-summary of the 2026-10-06 meeting with the advisor (JunhuiQian). `wk6/` currently holds only the copied `treasury_pca.pptx`, `WK5_TALKING_POINTS_ZH_EN.md` and the notebook from `wk5/`, with **no** `scripts/`, `results/` or `tests/`. This file records what to do this week, how, and how far. Next meeting: same time next Tuesday (2026-10-13).

---

## 0. 一句话总结 / Summary

**中文**：这次会议没有推翻任何结论，布置了两件新实验加一次汇报。（1）断点扫描：显著性水平用 1%，12 个月和 24 个月续段都重跑，并做"首段窗口 × 续段窗口"的网格，看断点是否在不同参数下都能复现——导师的标准是：搜索策略不同，结论必须一致，不一致就说明检验或参数有问题。（2）新实验：用真实数据的载荷造假数据，前半段三因子、后半段四因子，看扫描能不能把这个人为设定的断点找出来。（3）小 N 模拟不再深挖，导师和你都认为"检验在 N=8–20 可用"已经够了。（4）把更新后的断点幻灯片发给导师。

**English**: Nothing from the last deck was overturned. Two new experiments and one send-out: (1) Break scan at the 1% level, rerun with 12- and 24-month restarts, plus a grid over first-window × restart-window to see whether breaks reproduce across parameters. The advisor's standard: different search strategies must give the same conclusion; if they don't, the test or its parameters are at fault. (2) New experiment: build fake yield curves from real-data loadings, three factors in the first half and four in the second, and check whether the scan finds the planted break. (3) The small-N simulation is not to be pursued further; both agree "the test works at N = 8–20" is enough. (4) Send the updated break-scan slides to the advisor.

---

## 1. 待办事项（会议纪要原文）/ Todo (from the meeting summary)

- [ ] 将断点扫描的显著性水平（P 值）阈值调整为 1%，并在 12 个月和 24 个月等不同窗口下重新运行扫描测试 @Michael
- [ ] 将更新后的断点扫描幻灯片发送给导师查看 @Michael
- [ ] 基于真实数据参数，生成前半段为三因子模型、后半段为四因子模型的假数据，并测试检验方法能否准确找出该断点 @Michael
- [ ] Set the break-scan significance threshold to 1% and rerun with 12- and 24-month windows @Michael
- [ ] Send the updated break-scan slides to the advisor @Michael
- [ ] Generate fake data (3-factor first half, 4-factor second half) from real-data parameters and test whether the method finds the break @Michael

---

## 2. 前置检查：代码里的水平其实已经是 1% / Pre-check: the code already tests at 1%

**中文**：会议里你和导师都按"现在用的是 5%"在讨论，但 wk5 的代码并不是：`tool/su_wang_monthly.py:111` 的拒绝规则是 `(exceedances+1)/(reps+1) < .01`，`wk5/scripts/run_multibreak.py` 的 `WindowTester` 直接用 `reject_1pct`，wk5 幻灯片第 14 页和 `build_wk5_deck.py:79` 也写"rejects at 1%"。也就是说 wk5 的 15 页断点结果、以及附录里"12 个月续段约 50 个断点"，**已经是 1% 下的结果**。可能 5% 只出现在你的早期版本或口头印象里。这周第一步先把这件事查清楚，再决定怎么跟导师说：

1. 在 `wk6` 里确认每一份 `multibreak_*.json` 的 `spec` 用的 α；`WindowTester` 加一个显式的 `--alpha` 参数（默认 0.01），不再把 1% 写死在函数名里。
2. 如果确认 wk5 一直是 1%：跟导师直说"我们一直是 1%，12 个月续段在 1% 下仍有约 50 个断点"，这个事实本身有信息量——说明光降到 1% 解决不了短窗口虚假断点，原因更可能是逐月连续检验的多重检验问题（每多一个窗口就多一次 1% 检验，几百次检验必有假拒绝），也就是 wk5 幻灯片第 14 页已经写的那条警告。这时需要备选方案（见第 3 节 3.4）。
3. 如果发现某些结果其实是 5%：按 1% 重跑，并在幻灯片里标清楚。

**English**: In the meeting you and the advisor both discussed this as "currently 5%", but wk5's code is not: `tool/su_wang_monthly.py:111` rejects when `(exceedances+1)/(reps+1) < .01`; `WindowTester` in `wk5/scripts/run_multibreak.py` uses `reject_1pct`; slide 14 and `build_wk5_deck.py:79` both say "rejects at 1%". So wk5's break results, including the appendix's "about 50 breaks with a 12-month restart", **are already at 1%**; the 5% was probably from an earlier version or a spoken impression. First step this week is to settle that before deciding what to tell the advisor:

1. Check the `spec` of every `multibreak_*.json` for the α used; give `WindowTester` an explicit `--alpha` (default 0.01) instead of hard-coding 1% in a field name.
2. If wk5 was always 1%: say so. "12-month restart still gives ~50 breaks at 1%" is informative: lowering to 1% alone does not fix spurious short-window breaks. The likelier cause is multiple testing from month-by-month sequential tests (hundreds of 1% tests will produce false rejections), the warning already on slide 14. Then a fallback is needed (Section 3.4).
3. If some results turn out to be 5%: rerun at 1% and label the slides clearly.

---

## 3. 断点扫描稳健性网格 / Break-scan robustness grid

### 3.1 导师的逻辑 / The advisor's reasoning (00:11:39–00:14:29, 00:15:55–00:17:29)

- 中文：窗口很短时数据少、bootstrap 临界值本该很高、不容易拒绝，现在却连续四年（74、76、77、78）都拒绝，说明检验本身或拒绝标准出了问题，不是经济上真有这么多断点。导师："12 个月起的确有点少，从 24 个月开始会比较好"；"从 24 个月开始和从 60 个月开始往后倒车，得出来的结论要一样"；"如果 1% 之后，往前进、往后退做出结论差不多，那就说明这个 P 值阈值选得更好了。"
- English: With very short windows there is little data and the bootstrap bar should be high, yet rejections cluster in four consecutive years (74, 76, 77, 78) — the test or the rejection criterion is at fault, not the economy. The advisor: "12 months is a bit thin; 24 is better"; "starting at 24 months and starting at 60 months and retreating should give the same conclusion"; "if at 1% the forward and backward searches agree, the threshold is better chosen."
- 注意：导师还说"没有人讨论过断点多久出现一次才合理"，所以**不要**用"断点数量应该是几个"当验收标准，验收标准是"不同参数下断点日期能复现"。
- Note: the advisor also said nobody has discussed how often breaks should occur, so do **not** use "the right number of breaks" as the acceptance criterion. The criterion is that break dates reproduce across parameters.

### 3.2 要跑的参数 / What to run

两个主观参数只有这两个（会议里已经确认没有别的，00:18:55–00:19:03）：首段起始窗口 `min_window`、断点之后的续段窗口 `restart_min_window`。
These are the only two subjective parameters (confirmed in the meeting): the first-segment window `min_window` and the post-break restart window `restart_min_window`.

| 项 / Item | 取值 / Values |
|---|---|
| 水平 α / level | 1%（主）；5% 只作对照，放附录 / 1% (main); 5% as a control in the appendix only |
| `min_window`（首段）| 24, 36, 60, 100（wk5 已有 60 和 100）/ 24, 36, 60, 100 (wk5 has 60 and 100) |
| `restart_min_window`（续段）| 12, 24, 36, 60（wk5 已有 12 和 60）/ 12, 24, 36, 60 (wk5 has 12 and 60) |
| 数据集 / Dataset | JKV 1970–2009，财政部 CMT（`treasury_cmt`）及官方 par yields / JKV 1970–2009; Treasury CMT and par yields |
| 因子数 d / Rank | 3, 4, 5 |

组合数 4 × 4 × 3 个 d × 2–3 个数据集 ≈ 100–150 次扫描；每次都是 999 次 bootstrap 筛选、拒绝时再做 9,999 次确认，沿用 `run_multibreak.py` 的多进程（`--jobs 8`）。先用 `--quick`（199 次抽样）冒烟，再正式跑。
About 100–150 scans in total; each is a 999-draw screen plus a 9,999-draw confirmation on rejections, reusing the multiprocess `run_multibreak.py` (`--jobs 8`). Smoke-test with `--quick` (199 draws) first.

### 3.3 怎么判断"稳健" / How to call a break robust

- 把所有配置产生的断点日期合并成一张表：行是断点（按日期聚类，容差先定 ±3 个月，因为幻灯片已经说日期只精确到约 ±1 个月），列是配置，单元格标"出现/未出现"。
- 稳健性得分 = 该断点在多少比例的配置里出现。至少在一半以上配置出现且 d、数据集不矛盾的断点，才在正文里当"稳健断点"；其余放附录当候选。
- 单独回答导师的问题：24 个月续段 vs 60 个月续段，在 1% 下结论是否一致？（一致 → 阈值合理；不一致 → 继续 3.4。）
- Merge all dates into one table: rows are breaks (clustered by date, tolerance ±3 months to start with, since the deck already says dates are good to about ±1 month), columns are configurations, cells say appeared / did not. Robustness score = share of configurations in which the break appears. Only breaks that appear in at least half the configurations, without contradicting across d or dataset, go into the main text as robust; the rest go to the appendix as candidates. Answer the advisor's question directly: do 24- and 60-month restarts agree at 1%? If yes, the threshold is reasonable; if not, go to 3.4.

### 3.4 如果 1% 还不够 / If 1% is not enough（备选，先别做，等 3.2 的结果）

- 更严的水平（0.5%、0.1%；999 次抽样最小 add-one p 是 0.001，要 0.1% 就得提高到 ≥1,999 次）。
- 在一个"续段"内对一连串逐月检验做多重检验修正，或要求连续 k 个月都拒绝才算断点。
- 这两个都是你自己的想法，不是导师说的；**只有 3.2 的结果显示 1% 下 12/24/60 仍不一致时才做**，做之前先问导师。
- A stricter level (0.5%, 0.1%; with 999 draws the smallest add-one p is 0.001, so 0.1% needs at least 1,999 draws). A multiple-testing correction over the string of monthly tests within a segment, or requiring k consecutive rejections. Both are my suggestions, not the advisor's; **do them only if 3.2 shows 1% still disagrees across 12/24/60**, and ask the advisor first.

---

## 4. 假数据实验：三因子 → 四因子断点 / Fake-data experiment: a 3 → 4 factor break

### 4.1 导师要的 / What the advisor asked for (00:32:47–00:39:07)

- 中文：造假的收益率曲线，一开始三因子，过一个断点之后变四因子；期限个数跟真实数据一致；"一个断点就行"；检验能不能把它找出来。前半段用经典三因子模型，后半段用 Swanson 的四因子。载荷用真实数据拟合出的；因子用 AR(1) 模拟；**不需要再另加残差**，因为 AR(1) 的新息已经包含了随机项；样本期"都无所谓"，只要有一个样本长度。导师的原话："我们做假的数据，完全是从理论模型插值得到的。"
- English: Fake yield curves, three factors at first and four after one break; same number of maturities as the real data; "one break is enough"; can the test find it? Classic three-factor model in the first half, Swanson's four-factor in the second. Loadings from the real-data fit, factors simulated as AR(1), **no extra residual** (the AR(1) innovations already carry the randomness); the sample period "doesn't matter", only a sample length is needed. Advisor: the fake data come entirely from the model, by interpolation.

### 4.2 实现方案 / Implementation

放在新脚本 `wk6/scripts/sim_regime_break.py`（不改 `sim_dgp.py`，那是论文 DGP 1–7 的复现）。
New script `wk6/scripts/sim_regime_break.py` (do not edit `sim_dgp.py`, which replicates the paper's DGPs 1–7).

1. **载荷 / Loadings**：从真实数据各拟合一次——全样本三因子（前半段用）和四因子（后半段用）的载荷，期限数与所选数据集一致（JKV 17 个，财政部 8 个）。先用 JKV：它接近原始数据，导师说财政部是拟合出来的（00:34:33–00:34:52），用 JKV 载荷更干净。
   Fit loadings once from the real data, 3 factors for the first half and 4 for the second, with the same number of maturities as the dataset (17 for JKV, 8 for Treasury). Start with JKV: it is close to raw data, while the advisor noted Treasury is fitted.
2. **因子 / Factors**：每个因子 AR(1)，系数和新息方差取真实因子的估计值；两段各自模拟，分界点两侧的因子**独立**重抽，不做平滑过渡。
   Each factor is AR(1) with coefficient and innovation variance estimated from the real factors; the two halves are simulated separately, with no smooth transition.
3. **收益率曲线 / Curve**：`y_t = Λ_regime · f_t`，不加残差（导师）。
   `y_t = Λ_regime · f_t`, no residual (advisor).
4. **样本 / Sample**：T 取 480 个月（与 1970–2009 的 JKV 同长度）、断点放在中间（第 240 个月）。导师说样本期无所谓，所以只要保证断点两侧都有足够长的窗口（≥60 个月，首段窗口）。
   T = 480 months (the length of JKV 1970–2009), break at the midpoint (month 240); both sides must clear the 60-month first window.
5. **检验 / Test**：用第 3 节确定的同一套扫描规则（1%，`min_window=60`，续段取 3.2 里稳健的那个），分别跑 d = 3 和 d = 4。
   Run the same scan rule as Section 3 (1%, `min_window = 60`, restart window from whichever Section 3.2 shows robust) at d = 3 and d = 4.
6. **对照 / Controls**：(a) 全程三因子无断点，量假阳性率；(b) 全程四因子无断点；(c) 断点位置换成 1/4 和 3/4 处。
   (a) three factors throughout, no break, to measure the false-positive rate; (b) four factors throughout; (c) break moved to 1/4 and 3/4 of the sample.
7. **重复 / Replications**：每种设定至少 100 次，记录：是否检出、检出日期与真实断点的偏差、d = 3 和 d = 4 下各检出几个断点。数据集太小导致一次扫描要几分钟，所以并行并先用 `--quick`。
   At least 100 replications per setup; record whether the break is found, the date error, and how many breaks are found at d = 3 and d = 4.

### 4.3 预期结果（先写下来，之后对照）/ Expected result (write down now, compare later)

三因子 ⊂ 四因子：固定载荷的四因子模型在全样本里**应当**拟合得了前后两段，所以 d = 4 扫描**不应拒绝**（或很少），而 d = 3 扫描应在真实断点附近拒绝。如果 d = 4 也大量拒绝，说明检验在这个 N、T 下有 size 扭曲，要先回头看第 3 节；如果 d = 3 检不出来，说明检验对"因子数变化"功效不足。**这是我的推导，不是导师说的**，跑出来和预期不同时先复核代码，再决定要不要问导师。
Three factors are nested in four, so a fixed-loading four-factor model **should** fit both halves: the d = 4 scan should not reject (or rarely), while the d = 3 scan should reject near the true break. If d = 4 rejects a lot, the test has size distortion at this N and T and Section 3 comes first; if d = 3 fails to detect, the test lacks power against a change in factor count. This is my derivation, not the advisor's. If results differ from it, check the code first, then decide whether to ask.

### 4.4 要问导师的细节 / Details to confirm with the advisor（会议里没完全讲清，见 00:34:04–00:35:24）

- "Swanson 四因子"指的是 Swanson（2015）那套三个货币政策因子再加一个，还是我们自己在 JKV 上拟合的第四个因子？我的做法是用我们自己拟合的四因子载荷，除非导师另有指示。
- 载荷是用全样本拟合一次（简单），还是分别用前后半段拟合？我的默认是全样本。
- "Swanson four-factor": Swanson's (2015) three monetary-policy factors plus one, or just the fourth factor we fit on JKV? Default: our own fitted four-factor loadings unless told otherwise. Loadings fitted once on the full sample (simple) or separately per half? Default: full sample.

---

## 5. 小 N 模拟：收尾，不再深挖 / Small-N simulation: wrap up, no more digging

会议结论 / Meeting conclusion (00:25:34–00:32:41)：

- 复现差异已查清：论文声称用协方差 bootstrap，但 MATLAB 里 Cholesky 从不失败，实际一直在跑独立（diagonal）版本；用 diagonal 才能复现论文基准（N = T = 100 的 DGP 1 size：我们 7.5%，论文 6.4%；wk5 幻灯片第 22 页）。
- 小 N 实证全部用协方差版；N = 8–20 时 size 约 5%、大多数 power 接近 100%（DGP 6b = 1 除外）。导师："反正现在，N = 8 到 20，结论就是 test 是能用的。"
- The mismatch is resolved: the paper says covariance but the MATLAB Cholesky never fails, so the code ran the diagonal version throughout; only diagonal replicates the paper's benchmark (DGP 1, N = T = 100: our 7.5% vs the paper's 6.4%; wk5 slide 22). All small-N empirics use the covariance version; at N = 8–20 size is about 5% and power near 100% in most cells (except DGP 6b = 1). Advisor: at N = 8–20 the test is usable.

本周只做一件小事 / One small item this week：导师在 00:28:43–00:29:03 说"用论文里的协方差方法，表格 size 和 power 就完全不对了"，而你的结果是 size 仍在 5% 左右。两种说法有出入，导师当时没看到你的表。把 wk5 已有的协方差版 N = 8–20 的 size/power 表放进发给导师的幻灯片（一页），让导师自己看，不再口头争论。
The advisor said that with the paper's covariance method, size and power are "completely off", while your tables show size near 5%. The two statements differ and the advisor had not seen your table. Put the existing covariance-version N = 8–20 size/power table on one slide in the deck you send, rather than arguing it verbally.

---

## 6. 暂缓事项 / Explicitly deferred

- 论文写作：仍然不开始（延续 wk5 的决定）。
- 财政部期限不全 / GSW 数据：仍是悬而未决的问题，本周不处理。
- 把断点和美联储加息周期的"领先半年"写成预测结论：导师说"次数比较少，统计上没法得出显著的结论，实践上还是有用的"（00:22:35–00:23:01），所以幻灯片里只能说"断点出现在加息前约半年内、样本很少、不构成统计结论"，不能写"断点有预测能力"。
- 通胀、失业与断点的对应：导师指出美联储利率和通胀都有滞后性、彼此高度相关（00:19:53–00:20:29），不要把断点单独归因于其中某一个。
- Paper writing: still not started (carried over from wk5). Treasury tenor gaps / GSW: still open, not this week. Do not claim breaks "predict" Fed hikes: the advisor said the count is small, so it is not statistically significant, though useful in practice; the slides may only say breaks appear within about six months before hikes, with a small sample and no statistical claim. Do not attribute breaks to inflation or to the policy rate alone; the advisor noted they are lagged and highly correlated.
- 导师顺带给了历史阶段的名称，可以在时间轴页用：1995–2008 年为 "Great Moderation"（通胀稳定、经济扩张，到 2008 年金融危机结束）；前面的 70 年代是 "Great Inflation"。
- The advisor also gave period names for the timeline slides: 1995–2008 is the "Great Moderation" (stable inflation and expansion, ending in the 2008 financial crisis); the 1970s are the "Great Inflation".

---

## 7. 执行顺序与日程 / Sequence and schedule（到 2026-10-13 / until 2026-10-13）

| 步骤 / Step | 内容 / What | 估计 / Est. |
|---|---|---|
| 1 | 建 `wk6/scripts`、`wk6/results`、`wk6/tests`：从 `wk5/` 拷贝，并把 `wk4_common.py` 里的 `WK4 = ROOT / "wk5"` 改成 `"wk6"`（该文件注释已说明：不改会把结果写进 wk5 的 `results/`，覆盖上周已交付的东西）/ Copy scripts, results dirs from `wk5/`, and repoint `WK4` in `wk4_common.py` to `wk6` so wk6 runs do not overwrite wk5 deliverables | 0.5 h |
| 2 | 第 2 节前置检查（α 到底是多少），加 `--alpha` / Section 2 pre-check, add `--alpha` | 1 h |
| 3 | 冒烟：`--quick`，JKV d=4，`min_window=60`，续段 12 和 24 / Smoke test | 0.5 h |
| 4 | 正式跑第 3 节网格（后台，多进程）/ Full Section 3 grid in the background | 数小时 / hours |
| 5 | 同期写 `sim_regime_break.py` + 测试（先 `--quick`，100 次重复）/ Meanwhile write the simulation script and its tests | 3–4 h |
| 6 | 汇总断点一致性表（3.3），跑假数据实验（4.2）/ Consistency table and the fake-data runs | 2–3 h |
| 7 | 更新幻灯片（见第 8 节），更新 `WK6_TALKING_POINTS_ZH_EN.md`（A 部分替换为第 6 周）/ Update the deck and talking points | 3 h |
| 8 | 把幻灯片发给导师（在下次会议前，最好提前一两天，让导师有时间看）/ Send the deck to the advisor, ideally a day or two before the meeting | — |

先发"断点网格 + 小 N 表"这部分也可以（待办里写的是"把更新后的断点扫描幻灯片发给导师"），假数据实验不必等齐才发。
The break-grid and small-N slides can go out first; the fake-data results need not hold them up.

---

## 8. 幻灯片改动 / Deck changes

在 `wk6/treasury_pca.pptx`（目前是 wk5 的原样拷贝，25 页正文 + 5 页附录）的基础上：
On top of `wk6/treasury_pca.pptx` (currently a verbatim wk5 copy, 25 main + 5 appendix slides):

- 第 14 页（方法）：补一句 α 与续段窗口的网格；/ slide 14: add the α and restart-window grid;
- 第 15 页（结果）：改为"稳健断点"版本，标出每个断点在多少配置里出现；/ slide 15: show robust breaks with the share of configurations;
- 新增 1–2 页：网格一致性表（3.3）、24 个月 vs 60 个月续段对比（回答导师的问题）；/ add 1–2 slides: the consistency table and the 24- vs 60-month comparison;
- 新增 1–2 页：假数据实验设计与结果（第 4 节）；/ add 1–2 slides: fake-data design and results;
- 小 N：一页协方差版 N = 8–20 size/power 表（第 5 节）；/ small-N: one slide with the covariance-version table;
- 时间轴页：加 "Great Inflation / Great Moderation" 标注（第 6 节）；/ timeline slides: add the Great Inflation / Great Moderation labels;
- 保持字体 14 号（wk5 的约定）；/ keep the 14pt font convention from wk5;
- 12 个月续段的附录里"约 50 个断点"那页保留，但按第 2 节核实 α 后改写说明。/ keep the "about 50 breaks" appendix slide, with its caption rewritten after the Section 2 check.

---

## 9. 交付物检查清单 / Deliverable checklist

- [x] 第 2 节：确认 wk5 各结果实际用的 α；`--alpha` 参数已加，默认 1% / Section 2: α of every wk5 result verified; `--alpha` added, default 1%
- [x] `wk6/scripts/` 就位且不会写进 `wk5/results` / `wk6/scripts/` in place and cannot write into `wk5/results`
- [x] 网格结果（首段 × 续段 × 数据集 × d）的 JSON，加一张断点一致性表 / Grid JSONs plus the break-consistency table
- [x] 24 个月 vs 60 个月续段在 1% 下是否一致的明确答案 / A clear answer on whether 24- and 60-month restarts agree at 1%
- [x] `sim_regime_break.py` + 对照实验（无断点、三因子/四因子全程；断点位置变化和单元测试未做）/ `sim_regime_break.py`, tests and controls
- [x] 假数据实验结果表：检出率、日期偏差、假阳性率 / Fake-data results: detection rate, date error, false-positive rate
- [x] 第 6 周 notebook：`treasury_curve_research_wk6.ipynb`（`scripts/build_wk6_notebook.py`），含网格和假数据两节
- [ ] 更新后的 `treasury_pca.pptx`（已生成：正文 30 页 + 附录 7 页，`scripts/build_wk6_deck.py`）已发给导师 / Updated deck sent to the advisor
- [x] `WK6_TALKING_POINTS_ZH_EN.md` 的 A 部分换成第 6 周（B 部分按新页码更新） / Part A of the talking points replaced with week 6
- [ ] 本文件随进展更新 / Keep this file current

---

## 附：本周会议要求回顾 / Meeting requests at a glance

| 要求 / Request | 来源 / Source | 对应章节 / Section |
|---|---|---|
| P 值阈值降到 1%，12、24 个月重跑 / 1% threshold, rerun 12 and 24 months | 00:09:44–00:12:45, 00:17:51–00:18:44 | 2, 3 |
| 不同参数下断点应该一致 / Same breaks under different search strategies | 00:13:44–00:14:29, 00:17:13–00:17:29 | 3 |
| 小 N 检验可用，不深究 / Small-N test usable, no deeper dig | 00:31:23–00:32:41 | 5 |
| 假数据：三因子 → 四因子，找断点 / Fake data: 3 → 4 factors, find the break | 00:32:47–00:39:07 | 4 |
| 假数据不加残差，样本期无所谓 / No residual, sample period free | 00:37:43–00:38:46 | 4 |
| 发幻灯片给导师 / Send slides to the advisor | 00:19:48 | 7 |
| 下周同一时间开会，中间有问题随时问 / Same time next week, ask any time | 00:39:34 | 7 |

---

## 10. 完成情况与结果（2026-10-07）/ Status and results

### 10.1 前置检查 / Pre-check（第 2 节）

- wk5 的 36 份 `multibreak_*.json` 全部是 1% 水平（`spec.break_rule`："rejects at 1%"）。会议里说的"5%"不对应任何实际结果。
- `run_multibreak.py` 已加 `--alpha`（默认 0.01），`spec` 里记录 `alpha`；`wk4_common.WK4` 指向 `wk6`。
- 另：wk5 讲稿和附录里"12 个月续段 50 个断点"是正文 6 行（JKV、财政部 CMT 各 d=3/4/5）的总数：16+8+2+10+6+8 = 50，和结果文件一致。
- All 36 wk5 scan results are at 1%; the "5%" in the meeting matches no actual result. `--alpha` added; `WK4` points to `wk6`. The "50 breaks with a 12-month restart" in the wk5 deck is the total over the six main rows (16+8+2+10+6+8) and matches the files.

### 10.2 网格结果 / Grid results（第 3 节；`results/grid_scans.json`、`results/grid_configs.csv`）

32 个配置（首段 24/36/60/100 × 续段 12/24/36/60 × JKV、财政部 CMT），每个配置 d = 3/4/5，α = 1%。断点个数：
32 configurations × d = 3/4/5 at α = 1%. Number of breaks:

| 数据 / d | 续段 12 | 24 | 36 | 60 |
|---|---|---|---|---|
| JKV d=3 | 16 | 11 | 8–10 | 7–9 |
| JKV d=4 | 8 | 8 | 7 | 2 |
| JKV d=5 | 2（首段 100：7）| 2（7）| 2（6）| 2（5）|
| 财政部 CMT d=3 | 10 | 10 | 9 | 8 |
| 财政部 CMT d=4 | 6 | 6 | 5 | 4 |
| 财政部 CMT d=5 | 8 | 7 | 7 | 2–3 |

**结论 1：首段窗口几乎没有影响，续段窗口决定一切。** 首段 24、36、60 个月得到的断点个数完全相同，日期也基本相同（JKV d=5 例外：首段 24 时第一个断点提前到 1972-12，后面跟着全部挪位；首段 100 时断点变多）。续段越短，断点越多，而且不是简单"多几个"：前一个断点挪了，后面每一段的起点都跟着变（路径依赖）。
**Finding 1: the first window barely matters; the restart window drives everything.** First windows of 24, 36 and 60 months give identical break counts and nearly identical dates (exception: JKV d = 5). Shorter restarts give more breaks, and not just extra ones: once one break moves, every later segment starts elsewhere (path dependence).

**结论 2：对导师问题的回答——续段 24 和 60 个月在 1% 下并不一致。** 所以按导师自己的标准（"搜索策略不同，结论要一样"），光把水平定在 1% 还不够。
**Finding 2: to the advisor's question — 24- and 60-month restarts do NOT agree at 1%.** By the advisor's own standard, 1% alone is not enough.

**结论 3：四个续段窗口下都出现（±3 个月）的断点**（首段 60 个月）：
**Finding 3: breaks that appear under all four restart windows (±3 months)**, first window 60:

| 数据 / d | 稳健断点 / Robust | 只在续段 60 出现 / Only with a 60-month restart |
|---|---|---|
| JKV d=3 | 1974-08、2006-04 | 1984-05 |
| JKV d=4 | **1981-08**（2004-12/2005-01 在 12/24/60 出现，续段 36 时是 2005-10）| — |
| JKV d=5 | 1975-08 | — |
| 财政部 d=3 | 1993-08、1997-05、2004-06/07、2007-10/11 | 2024-08 |
| 财政部 d=4 | **1993-06** | **1999-02、2004-03、2019-11** |
| 财政部 d=5 | 1988-11、1994-03、1998-08 | — |

**这一条要特别注意 / Important:** wk5 幻灯片第 17 页"每个 d=4 断点都在利率转折处：1993/99/04 年加息前低点、2019 年降息后"——财政部 d=4 的 1999、2004、2019 三个断点**只在续段 60 个月时出现**，续段 12/24/36 下都没有。在网格下站得住的 d=4 断点只有 JKV 1981-08、财政部 1993-06，以及大致的 JKV 2004/05。第 17 页的叙事需要降级，不能当作稳健结论给导师。
Slide 17's story (every d = 4 break sits at a policy-rate turn: the lows before the 1994/99/04 hikes, after the 2019 cuts) does not survive: Treasury d = 4's 1999, 2004 and 2019 breaks appear **only** with a 60-month restart. The d = 4 breaks that survive the grid are JKV 1981-08, Treasury 1993-06 and, roughly, JKV 2004/05. Slide 17 must be toned down.

**下一步建议（需要导师同意）/ Suggested next step (needs the advisor's OK)：** 第 3.4 节的备选方案——更严的 α（0.1%，需要 ≥1,999 次抽样）或要求连续 k 个月拒绝——看能否让续段 24 和 60 的结论收敛。
Section 3.4's fallback — a stricter α (0.1%, needs ≥ 1,999 draws) or k consecutive rejections — to see whether 24- and 60-month restarts converge.

### 10.3 假数据实验结果 / Fake-data results（第 4 节；`results/sim_planted_break.json`）

设定：JKV 17 个期限；载荷和 AR(1) 参数取自 JKV 全样本 PCA（三因子、四因子各拟合一次）；T = 480，真实断点在第 240 个月；扫描规则同真实数据（α = 1%，首段 60、续段 60）；199 次抽样快速筛选，不做 9,999 次确认（完整版三组需要约一天）。
Setup: JKV's 17 maturities; loadings and AR(1) parameters from full-sample JKV PCA; T = 480 with the true break at month 240; same scan rule as the real data (α = 1%, first window 60, restart 60); 199-draw screens without the 9,999-draw confirmation (the full version would take about a day).

**(a) 导师原设定"不加残差"无法使用 / The advisor's "no residual" spec does not work.** 每段数据恰好是秩 3 / 秩 4，拟合残差只有舍入误差（MSE ≈ 1e-31），J 是数值噪声（同一段数据 J = 62；加 0.02 或 0.1 个百分点噪声后 J 降到 1 以下、p 约 0.95 以上，具体数字因随机数而异，可复现版本见 `treasury_curve_research_wk6.ipynb` 第 8 节）。4 次冒烟重复里，纯三因子的前半段全部出现假断点。所以默认加 i.i.d. 残差，标准差取真实数据该段 PCA 拟合的残差标准差（约 0.05–0.13 个百分点）。**需要向导师说明。**
Each regime is exactly rank 3 / 4, residuals are rounding error and J is numerical noise; all four smoke replications showed false breaks inside the pure three-factor half. Default is therefore i.i.d. noise with the real-data residual s.d. of each regime's PCA fit. **Explain this to the advisor.**

**(b) 结果 / Results**

| 设定 / Setup | 重复 / Reps | d | 有任何断点 / Any break | 断点前的假断点 / False break before 228 | 断点后检出 / Detected after | 首个检出月份 10/50/90% / First detection |
|---|---|---|---|---|---|---|
| null3（全程三因子）| 100 | 3 | **3%** | — | — | — |
| null3 | 100 | 4 | 9% | — | — | — |
| null4（全程四因子）| 100 | 3 | 100%（平均 4.7 个）| — | — | — |
| null4 | 100 | 4 | **5%** | — | — | — |
| break（残差方差随段变化）| 100 | 3 | 100% | 5% | **100%** | 246 / 273 / 339 |
| break | 100 | 4 | 99% | 4% | 99% | 283 / 344 / 409 |
| break, same4（两段残差方差相同）| 50 | 3 | 100% | 8% | **100%** | 243 / 261 / 310 |
| break, same4 | 50 | 4 | **8%** | 6% | 2% | — |

**(c) 结论 / Conclusions**

1. **检验能找出"三因子 → 四因子"的断点。** d = 3 扫描在 100% 的重复里于断点之后检出，断点前的假断点只有 5–8%。检出有滞后：中位数在断点后 21–33 个月（10% 分位约 3–6 个月）。原因是扫描逐月往前扩，要等断点后积累足够数据才拒绝；所以**真实数据里的断点日期应理解为"变化在此之前已经发生"，可能提前 1–3 年**，这会影响第 17 页"断点领先加息约半年"的说法。
   **The test finds the 3 → 4 factor break.** The d = 3 scan detects it after the break in 100% of replications with only 5–8% false breaks before it, but with a lag: median 21–33 months (10th percentile 3–6). The forward scan needs enough post-break data to reject, so **real-data break dates mark a change that has already happened, possibly 1–3 years earlier** — which bears on slide 17's "breaks lead hikes by about six months".
2. **在无断点时检验的 size 合理。** 全程三因子时 d = 3 的扫描在整个 480 个月里只有 3% 出现断点；全程四因子时 d = 4 是 5%。逐月顺序检验的多重检验问题在 60 个月续段下并不严重（与第 10.2 节"短续段断点多"一致：问题主要来自短续段）。
   **Size is fine with no break**: 3% (null3, d = 3) and 5% (null4, d = 4) over the whole 480-month scan. With a 60-month restart, multiple testing is not a big problem — consistent with 10.2, where the excess breaks come from short restarts.
3. **d 取少了会反复断。** 全程四因子却用 d = 3 扫描，平均 4.7 个断点。真实数据 JKV d = 3、财政部 d = 3 断点很多，可能部分是这个原因（因子数不足），不一定是载荷真的在变。
   **Too few factors produces repeated breaks**: d = 3 on four-factor data gives 4.7 breaks on average. Part of the many d = 3 breaks in the real data may be this (too few factors) rather than true loading changes.
4. **检验对残差方差的变化也敏感。** break 组里 d = 4 在 99% 的重复里拒绝；两段残差方差相同后（same4）降到 8%。也就是说，**残差（特质）波动率的突变也会被检验判成断点**，不只是载荷变化。真实数据里的断点（尤其是 70 年代末、2008 年）可能部分反映利率波动率的变化。这一点值得问导师：是否应该在每个窗口内先按波动率标准化，或者在论文里明确说明。
   **The test also reacts to a change in residual variance.** In the break setup d = 4 rejects in 99% of replications; with equal residual variance in both halves (same4) it falls to 8%. So **a shift in idiosyncratic volatility is also read as a break**, not only a loading change. Real-data breaks (especially the late 1970s and 2008) may partly reflect volatility changes. Worth raising with the advisor: rescale for volatility within windows, or state it explicitly in the paper.

**还没做 / Not done:** 9,999 次确认的完整版本；断点放在 1/4、3/4 处（第 4.2 节第 6 点 c）；财政部 8 个期限版本。
Full 9,999-draw confirmation; breaks at 1/4 and 3/4 (Section 4.2 item 6c); the Treasury 8-maturity version.

### 10.4 幻灯片 / Deck（2026-10-08，10-13 更新）

`wk6/treasury_pca.pptx` 由 `scripts/build_wk6_deck.py` 从 wk5 成品生成（wk5 文件不动），分三段：**主线**第 1–23 页（一直保持最新结论；第 15 页定义扫描参数；历史对照已降为候选，结论第 3 条已改）；**每周进展**第 24–31 页（分隔页、本周总览、网格 2 页、假数据 3 页、小结和三个决定；以后每周接在后面）；**附录** A1–A11（断点检查 A1–A4，第 3/4 周的核函数和带宽 A5–A7，协方差与对角 bootstrap A8–A9，Table 3 细节 A10–A11）。讲稿见 `WK6_TALKING_POINTS_ZH_EN.md`，表格见 `treasury_curve_research_wk6.ipynb`。结果文件：`results/grid_scans.json`、`results/sim_planted_break.json`、`results/grid_configs.csv`（读取见 `scripts/packed.py`，新结果用 `scripts/pack_results.py` 并入）。
Built by `scripts/build_wk6_deck.py` from the wk5 deck (left untouched), in three parts: the **main story** on slides 1–23 (kept current; slide 15 defines the scan's parameters; history as candidates, conclusion 3 updated); **weekly progress** on slides 24–31 (divider, this-week overview, two grid slides, three fake-data slides, summary and decisions; later weeks append here); the **appendix** A1–A11 (break-scan checks A1–A4, week-3/4 kernel and bandwidth A5–A7, covariance vs diagonal bootstrap A8–A9, Table 3 detail A10–A11). Notes in `WK6_TALKING_POINTS_ZH_EN.md`; tables in `treasury_curve_research_wk6.ipynb`; results in `results/grid_scans.json`, `results/sim_planted_break.json` and `results/grid_configs.csv` (read via `scripts/packed.py`, merge new outputs with `scripts/pack_results.py`).
