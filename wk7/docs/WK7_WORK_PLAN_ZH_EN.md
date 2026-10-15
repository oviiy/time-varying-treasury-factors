# 第七周工作计划 / Week 7 Work Plan

来源：2026-10-13 与秦老师（JunhuiQian）的会议逐字稿（`20261013185720-Michael预定的会议-逐字稿文本-1.md`）及自动纪要（`...纪要文本-1.pdf`）。`wk7/` 目前只有 `docs/`。下次会议时间逐字稿里没说，按惯例暂定 2026-10-20（待确认）。
Source: the transcript and auto-summary of the 2026-10-13 meeting with the advisor. `wk7/` holds only `docs/`. The next meeting time was not stated; assumed 2026-10-20 by habit (to confirm).

---

## 0. 一句话总结 / Summary

**中文**：导师认可 wk6 的节奏，也没推翻结论，但抓到一个他认为会造成"全样本不拒绝、子样本却拒绝"的疑点：**带宽 h 应该随每次扫描的窗口长度重算**。另外要把假数据实验里的因子模型换成 Nelson–Siegel–Svensson。导师的原话："首先要把结论做的，要能够我们自己得要有信心才能开始写。"所以论文仍不开始写。

**English**: The advisor accepted the pace and overturned nothing, but flagged one suspect for "full sample does not reject while sub-samples do": the bandwidth h should be recomputed for each scan window. The fake-data experiment should also use Nelson–Siegel–Svensson factors. His line: we must be confident in the conclusions before we start writing, so writing still waits.

---

## 1. 待办事项（会议纪要）/ Todo (from the meeting summary)

- [ ] 修正断点检测里的带宽，按每次窗口的样本量动态算 h，重跑断点检验 @Michael
- [ ] 用 Svensson 模型重新做假数据拟合与仿真 @Michael
- [ ] 把本次汇报的幻灯片发给导师 @Michael
- [ ] 导师口头补充：可以用仿真实验看"该用什么 bandwidth"（00:23:05–00:23:12）
- [ ] Recompute h from each window's sample size and rerun the break scan @Michael
- [ ] Redo the fake-data fit and simulation with the Svensson model @Michael
- [ ] Send this meeting's slides to the advisor @Michael
- [ ] Verbal addition: use the simulation to decide which bandwidth to use

---

## 2. 先查清：扫描里的带宽已经是逐窗口重算的 / First: the scan already recomputes h per window

**中文**：会议里你同意了"断点扫描沿用整个样本的 71 个月带宽"，自动纪要也这么写。但代码不是这样：

- `tool/su_wang_monthly.py:21-23`：`kernel_matrices(t, n, h=None)` 在 `h is None` 时用 `h = (2.35/√12)·t^-0.2·n^-0.1`，这里的 `t` 是传进来的数据长度。
- `wk6/scripts/run_multibreak.py` 的 `WindowTester` 调 `run_test(self.y[s:e], rank, ...)`，没有传 `h`，所以每个窗口用自己的 `t`。输出 `spec` 里也写着 `"bandwidth": "own h per window"`。
- 数据印证：`wk6/results/grid_scans.json` 里 28,571 个窗口检验的 `Th_months`（h×T，即有效带宽，单位月）从 3.5 变到 64.1，有 518 个不同的值，不是一个常数。
- 71 个月是**全样本**（T = 480）的 T·h，只在全样本检验里出现。

也就是说导师要的"每次用新的 h"，**扫描里已经做了**。仿真代码 `sim_regime_break.py` 也已核对：它通过同一个 `WindowTester` 扫描，所以仿真里的 h 同样是逐窗口重算。审计表在 `wk7/results/bandwidth_audit.csv`（窗口 60 个月时 T·h ≈ 11–14，窗口 480 个月时约 59–64，全样本 71）。

**这和导师真正担心的是不是同一件事，需要核对**。导师说了两句看起来相反的话：（a）"每次检验都要用新的 bandwidth，因为样本不一样了"（00:15:28）；（b）"把整个样本和子样本结论要能够一致的话，估计得要用同样的 bandwidth"（00:14:07）。按 Silverman 规则，T·h ∝ T^0.8，所以 480 个月的全样本有效带宽（71 个月）远大于 60 个月窗口的（约 14 个月），两者平滑程度本来就不同；这可能才是"全样本不拒绝、子样本拒绝"的来源，而不是"没重算"。

**English**: In the meeting you agreed that the scan reuses the full sample's 71-month bandwidth, and the auto-summary says so. The code does not. `kernel_matrices(t, n)` sets `h = (2.35/√12)·t^-0.2·n^-0.1` from the length of the data passed in; `WindowTester` calls `run_test(self.y[s:e], ...)` without `h`; the output spec says "own h per window"; and the 28,571 window tests in `grid_scans.json` have `Th_months` from 3.5 to 64.1 (518 distinct values). The 71 months is the full sample's T·h (T = 480). So what the advisor asked for is **already done in the scan**. The simulation code (`sim_regime_break.py`) is checked too: it runs the same `WindowTester`, so h is recomputed per window there as well. The audit table is `wk7/results/bandwidth_audit.csv` (T·h about 11–14 at 60-month windows, 59–64 at 480 months, 71 for the full sample).

Whether this is what the advisor really worries about needs checking: he said both "recompute h each time" and "to make sample and sub-sample agree, use the same bandwidth". Under Silverman's rule T·h ∝ T^0.8, so the full sample's effective bandwidth (71 months) is far wider than a 60-month window's (about 14 months). That difference in smoothing, not a missing recompute, may be why the full sample does not reject while sub-samples do.

---

## 3. 实验一：带宽与"全样本 vs 子样本"一致性 / Experiment 1: bandwidth and full- vs sub-sample consistency

目的：回答导师的"全样本不拒绝，子样本却拒绝，怎么回事"（JKV d = 4、5；Treasury 全拒绝）。
Goal: explain why the full sample does not reject while sub-samples do (JKV d = 4, 5; Treasury rejects throughout).

1. **审计（不用重跑）/ Audit, no reruns**：用现有 `grid_scans.json` 做一张表：窗口长度 → 平均 `Th_months`，旁边放全样本的 71。用来向导师证明扫描已逐窗口重算，并把 T^0.8 的差别摆给他看。
   From the existing `grid_scans.json`, tabulate window length → mean `Th_months`, next to the full sample's 71, as evidence that the scan already recomputes h and to show the T^0.8 gap.
2. **加一个带宽开关 / Add a bandwidth switch**：给 `run_multibreak.py` 加 `--bw-mode`，默认 `silverman`（现状，不改结果）；备选 `fixed_th`（每个窗口固定同样的有效带宽 T·h = 36 个月；71 个月不可行，因为 60 个月的窗口比 71 还短，h 会超过 1）和 `fixed_h`（固定 h = 0.149，即全样本的 h）。已实现于 `wk7/scripts/run_multibreak.py`。默认值保持现状，这样 wk6 的所有结果仍可复现。
   Add `--bw-mode` to `run_multibreak.py`: `silverman` (current, default), `fixed_th` (T·h = 36 months in every window; 71 is infeasible because a 60-month window is shorter than 71 and h would exceed 1) and `fixed_h` (h = 0.149, the full sample's h). Implemented in `wk7/scripts/run_multibreak.py`. The default stays as is so wk6 results still reproduce.
3. **在 60/60 设定下重跑 / Rerun at 60/60**：JKV 1970–2009 与 Treasury 1981–2026，d = 3、4、5，三种带宽，看 d = 4 的两个稳固断点（1984、2004）是否还在、断点总数怎么变。wk6 已经证明初始窗口和续段窗口影响不大，所以不再做网格，只做 60/60。
   JKV 1970–2009 and Treasury 1981–2026, d = 3, 4, 5, three bandwidth modes: do the two robust d = 4 breaks (1984, 2004) survive, and how does the break count move? wk6 showed the window settings matter little, so no grid, only 60/60.
4. **一致性检查 / Consistency check**：把全样本检验也用 T·h = 36 / 24 / 12 个月重算（`wk7/scripts/full_sample_bw.py`，让全样本和子样本有效带宽相同），看 JKV d = 4、5 是否仍不拒绝。
   Rerun the full-sample test with T·h = 36 / 24 / 12 months (`wk7/scripts/full_sample_bw.py`) so full and sub-samples share an effective bandwidth, and check whether JKV d = 4, 5 still fail to reject.
5. **用仿真选带宽 / Choose by simulation**：导师说"先尝试做仿真实验，看看应该用什么 bandwidth"。用已有的纯三因子 / 纯四因子对照（量 size）和三→四因子（量 power 和滞后），比较三种带宽。成功标准：size 更接近 1%，power 不掉。
   As the advisor suggested: use the existing pure-3, pure-4 controls (size) and the 3→4 break (power, lag) to compare the three modes; better means size closer to 1% with power intact.

**耗时 / Cost**：wk6 的仿真要开机跑一两天，扫描网格 32 个设定也不短。先用 `--quick` 算每个设定的耗时，再决定跑哪几个。这个估计是我的判断，还没有实测。
A wk6 simulation took one to two days and the 32-setting grid was long too. Time each setting with `--quick` first, then pick which to run. This is my estimate, not measured.

---

## 3b. 实验一补充：为什么全样本不拒绝、扫描却拒绝 / Experiment 1b: why the full sample does not reject but the scan does

**中文**：带宽已逐窗口重算（第 2 节），所以它本身解释不了这个矛盾。候选解释都还没检验：（a）扫描是几百次重叠窗口检验取最强，比单次全样本检验更容易拒绝（多重检验）；（b）全样本带宽 T·h≈71 个月远宽于窗口的 14–60 个月；（c）断点只在局部可见，被全样本的宽核平滑掉。wk5 唯一相关的对照（1970 年带宽用在 1980–2009 子样本，仍拒绝）排除不了这些。做法：

1. 仿真每次重复，同时算全样本检验（999 次 bootstrap，Silverman h）和扫描（`sim_regime_break.py` 已加，输出 `full_p{d}`）。在纯三因子 / 纯四因子（无断点）下统计"扫描找到断点而全样本不拒绝"的频率：高 = 这是扫描的多重检验性质（解释 a）；在三→四因子下比较两种检验的检出率（全样本的功效）。
2. `full_sample_bw.py`：真实数据的全样本检验换成 T·h = 36 / 24 / 12 个月，看 JKV d = 4、5 的"不拒绝"会不会变（检验解释 b）。
3. 如果 1 和 2 都不能解释，再问导师；不自行加新方法（按导师的安排来）。

**English**: Per-window bandwidth is already in place (Section 2), so it cannot explain the puzzle; the candidate explanations are untested: (a) the scan is the strongest of hundreds of overlapping window tests, so it rejects more easily than one full-sample test (multiple testing); (b) the full sample's T·h ≈ 71 months is far wider than the windows' 14–60; (c) the break is visible only locally and smoothed out by the wide kernel. The only related wk5 control (1970 bandwidth on 1980–2009, still rejects) cannot rule these out. Plan: (1) each simulation replication also runs the full-sample test (999 draws, Silverman h) next to the scan (added to `sim_regime_break.py`, output `full_p{d}`); under pure 3- and pure 4-factor data count how often the scan finds a break while the full sample does not (high = multiple-testing property of the scan, explanation a), and under 3→4 compare the two tests' detection rates (the full sample's power). (2) `full_sample_bw.py`: real-data full-sample test at T·h = 36 / 24 / 12 months to see whether JKV d = 4, 5 stays "not rejected" (explanation b). (3) If neither explains it, ask the advisor; no new methods on our own.

---

## 4. 实验二：用 Svensson 模型重做假数据 / Experiment 2: redo the fake data with Svensson

**中文**：会议里你发现 wk6 的仿真其实是用 **JKV 因子载荷（PCA）** 造假数据，不是 Nelson–Siegel–Svensson。导师在 00:22:56 没有反对，纪要也把它列为待办。

1. 三因子段用 Nelson–Siegel（水平、斜率、曲率），四因子段用 Nelson–Siegel–Svensson（再加第二个曲率）。载荷是 λ 固定后的解析形式，不需要 PCA。
2. λ 与因子动态（AR(1) 系数、新息方差）从真实数据拟合；其余沿用 wk6 的设计：T = 480，断点在第 240 月，加上**真实数据方差的残差**（会议里你已经定了，因为不加残差，纯三因子也会扫出大量假断点）。
3. 对照组、重复次数、记录项都和 wk6 一样（纯 3 因子、纯 4 因子、3→4），并且用实验一选定的带宽。
4. 对比 wk6 的结果（size 3–5%，power 约 100%，中位滞后约 33 个月），看换成 NSS 后有没有变化。你问过 AI，对方认为影响不大；这是推测，要以跑出来的结果为准。
5. 注意：纪要说"AI 认为差异不大"，导师没有就此表态，只说要补做。

**English**: wk6's simulation built its fake curves from **JKV PCA loadings**, not Nelson–Siegel–Svensson. The advisor did not object and the summary lists the redo as a todo. Three-factor half: Nelson–Siegel (level, slope, curvature); four-factor half: Nelson–Siegel–Svensson (a second curvature). Loadings are analytic given λ, no PCA. λ and the AR(1) dynamics come from a real-data fit; the rest follows wk6 (T = 480, break at month 240, with a residual at the real-data variance, which you settled in the meeting because without it even pure three-factor data throws many false breaks). Same controls and records as wk6, with the bandwidth chosen in Experiment 1. Compare with wk6 (size 3–5%, power about 100%, median lag about 33 months). The "little impact" view came from asking an AI; it is a guess, so go by the results.

---

## 5. 已经汇报、不用再做的 / Reported and not to be redone

- 显著性水平：代码一直是 1%（wk6 已确认）。
- 初始窗口、续段窗口 12/24/36/60 的网格：不影响结论，D = 4 稳固断点是 1984 和 2004 附近（对应紧缩周期结束）。
- 仿真里要不要加残差：加，用真实数据方差。
- 仿真结果（wk6）：纯因子数据假警报约 3–5%（名义 1%，导师认为"还是有点偏差"）；3→4 因子基本 100% 检出，中位滞后约 33 个月。导师解释滞后是因为 1% 水平比较保守。
- 时间线：导师说当前节奏没问题。

Significance level (1% all along), the initial/restart grid, the residual decision, and the wk6 simulation results (false alarm 3–5% against a nominal 1%, which the advisor called "a bit off"; power about 100%; median lag about 33 months, which he attributes to the conservative 1% level) are done. The advisor is fine with the pace.

---

## 6. 要问导师的问题 / Questions for the advisor

1. 带宽：扫描里的 h 已经逐窗口重算（第 2 节证据）。你说的是（a）这个已经满足，还是（b）希望全样本和子样本用**同样的有效带宽**（T·h 相同）？
2. 假数据：四因子段用 Svensson 模型，三因子段用 Nelson–Siegel，对吗？（这是我重读转录后的理解，这次会议里没有再确认。）
3. 假警报 3–5% 比名义 1% 高，要不要把它当作检验有 size 偏差来处理，还是接受？
4. 下次会议时间。
1. Bandwidth: h is already recomputed per window (Section 2). Do you mean (a) that is enough, or (b) that full and sub-samples should share the **same effective bandwidth** (equal T·h)?
2. Fake data: Nelson–Siegel for the 3-factor half and Svensson for the 4-factor half? (My reading after rereading the transcript; not re-confirmed this meeting.)
3. A 3–5% false-alarm rate against a nominal 1%: treat as size distortion, or accept?
4. Next meeting time.

---

## 7. 暂缓 / Deferred

论文写作不开始（导师：结论要先让我们自己有信心）。财政部期限不全 / GSW 数据、小 N 模拟、k 次连续拒绝实验（已取消，见 `archive/wk6_runk_experiment_20261013/`）都不做。
Paper writing waits (advisor: be confident in the conclusions first). Missing Treasury maturities / GSW data, the small-N simulation and the k-consecutive-rejections experiment (cancelled; see the archive) stay off.

---

## 8. 结果记录（2026-10-14）/ Results log

全部结果在 `wk7/results/`，验收脚本 `wk7/scripts/check_runs.py` 全部通过（12 个扫描、10 组仿真各 100 次、全样本表 24 行、wk6 回归一致）。一键复现：`zsh wk7/scripts/run_all.sh`。
Everything is in `wk7/results/`; `check_runs.py` passes on all of it (12 scans, 10 simulations of 100 runs, the 24-row full-sample table, the wk6 regression). Reproduce with `zsh wk7/scripts/run_all.sh`.

1. **带宽审计**：扫描本来就逐窗口重算 h，28,545 个窗口检验的 T·h 为 3.5–64 个月；71 个月只是全样本。会上"沿用 71"的说法和纪要都不对。
   Bandwidth audit: h was always recomputed per window (T·h 3.5–64 months over 28,545 tests); 71 months is the full sample only.
2. **全样本 vs 扫描**：无断点假数据上扫描 4–10% 报断点、全样本 0–1%；JKV 全样本 d=4 在 T·h=71/36 时不拒绝（p=0.34/0.011），24/12 时拒绝。两个解释（扫描多重检验、宽带宽）都有证据。
   Full sample vs scan: 4–10% vs 0–1% on no-break fake data; JKV d = 4 rejects only at T·h ≤ 24. Both explanations supported.
3. **用模拟选带宽**：Silverman、T·h=36、h=0.149 的假警报 4/5%、9/3%、4/5%，检出 100%，延迟 27–28 个月；差距在两个标准误内，保留 Silverman。
   Choosing by simulation: the three rules perform alike; Silverman stays.
4. **真实数据换带宽**：按 ±3 个月没有一个断点在三种规则下都出现；d=4 近似对应 JKV 1981–83、2004–06，财政部 1992–93。正文日期改为近似。
   Real data under three rules: no date survives all three within ±3 months; dates are approximate.
5. **Svensson 假数据**：NS（λ1=0.0636）→ NSS（λ1 共用、λ2=0.0359），三因子嵌套在四因子里。100% 检出，中位数晚 27 个月（PCA 33）；d=4 在断点数据 97%，两段噪声相同时 14% → 是噪声变化。
   Svensson fake data: found every time, 27 months late (PCA 33); d = 4's 97% falls to 14% with equal noise.
6. **过程中的更正**：第一次 NSS 仿真两段各自拟合 λ1（非嵌套），我一度把 d=4 的 98% 归因于此；改成共用 λ1 后仍是 97%，与 wk6 的 same4 对照比较后确认是噪声变化，原归因撤回。非嵌套结果存于 `results/nss_free_lambda/`。
   A correction along the way: a first NSS run fitted λ1 separately per half; I first blamed d = 4's 98% on that, but the nested rerun still gave 97% and the equal-noise control shows it is the noise change. The first run is kept in `results/nss_free_lambda/`.
7. **效率**：仿真改为 bootstrap 提前停止（判断不变，15/15 次逐个核对），约快 20 倍；并行数降到 5、`nice 15`，电脑不再卡死。
   Efficiency: early-stopped bootstrap (identical decisions, 15/15 checked), about 20× faster, on 5 workers at nice 15.

### 8b. 审查后的修正（2026-10-14 晚）/ Revisions after review

四个独立审查（方法、数字、表达、代码）后，对照导师的要求只修了相关的部分：
After four independent reviews (method, numbers, presentation, code), only what bears on the advisor's requests was fixed:

1. **带宽对照换掉**：T·h 固定 36 个月在短窗口里 h > 0.5，`kernel_matrices` 的边界修正失效（t=60 时权重和 0.93，t=40 时 0.59）；h 固定 0.149 和 Silverman 只差 1–1.5 倍。改用 0.5 倍、1.5 倍 Silverman（h ≤ 0.5），重跑 12 个真实扫描和 6 组模拟；旧结果在 `results/superseded_bw_rules/`。
   Bandwidth comparators replaced by 0.5× and 1.5× Silverman (h ≤ 0.5); 12 real scans and 6 simulations rerun; old results archived.
2. **新结果**：模拟分不出三种带宽（假警报 4/5%、9/5%、8/3%；三年内找到 66/62/66%；延迟 27/28/27 个月），保留 Silverman；真实数据断点个数和日期随带宽变化（JKV d=4：2、8、5 个；财政部 d=4：4、7、5 个），±3 个月内三种都出现的只有 JKV d=3 2001-07。
   Simulation cannot separate the bandwidths (Silverman stays); real break counts and dates move with the bandwidth.
3. **表述修正**：全样本 vs 扫描改为"主要是带宽"（真实秩下扫描偶然断点只有 4–5%）；"每次都找到"改为"每次都在真实断点后报出，三年内 66%"；注明模拟每窗口水平 0.5%（199 次 bootstrap），真实扫描约 1%；正文第 25 页结论③版面改为日期近似、波动率也可能产生信号；第 17 页首段窗口一句改准确。
   Wording: "mainly the bandwidth"; within-three-years detection; 0.5% per-window level in the simulations; main conclusion ③ and slide 17 corrected.
4. **不改的**：因子之间的相关性（导师 10 月 6 日指定每个因子用 AR(1)，残差 iid / 不需要）、模拟种子独立性、断点续跑校验、水平校准——都超出导师本周的要求，作为局限写在讲稿 A6。
   Not changed (beyond the advisor's requests; listed as caveats): factor cross-correlation (the advisor specified AR(1) per factor), seed independence, resume checks, level calibration.
5. 旧的启动脚本移到 `scripts/legacy/`；`run_all.sh` 改用新规则。

### 8c. 最终版（2026-10-15）/ Final version

- 对照导师原话（10 月 6 日"pvalue 用 1%"、10 月 13 日"跟 1% 比"、"同样的检测方法"），主线四组模拟改用和真实数据扫描完全相同的检验（999 次筛选、9,999 次确认、1%），替换 199 次的版本（每窗口实际水平只有 0.5%，是第 6 周为省时间自己定的）。结果：假警报 5%（三因子 d=3）、4%（四因子 d=4），全样本 0–1%；断点每次都在真实断点之后报出，三年内 68%，中位数晚 27 个月；d=4 在断点数据 95%，两段噪声相同时 14%。
  The four main simulations now use exactly the real-data test (999 + 9,999 draws, 1%), as the advisor asked; results above.
- 0.5 倍 / 1.5 倍 Silverman 的比较不是导师明确要求的（他的"也可以尝试用仿真看用什么带宽"建立在 h 没跟着窗口变的误解上），移到附录 A12–A13 作为额外检查，没有重跑。
  The 0.5×/1.5× comparison was not an explicit request; it moved to appendix A12–A13 as an extra check, not rerun.
- 判断规则仍是加一的 p 值（第 4 周起一直在用，999 次时实际约 0.9%）；论文的定义是 p* = (1/B)·#{J* > J}。差别很小，作为局限写在讲稿 A6。
  The add-one p-value rule is unchanged (effective ~0.9% at 999 draws); the paper's p* differs marginally; noted as a caveat.

交付：`wk7/treasury_pca.pptx`（46 页：正文 1–25 页，第 6 周的稳健性网格并入正文第 17–18 页；第 7 周第 27–32 页，附录 A1–A13（A12–A13 为额外带宽检查）；第 6 周的总览、总结和三页 PCA 假数据已删除）、`wk7/WK7_TALKING_POINTS_ZH_EN.md`、`wk7/treasury_curve_research_wk7.ipynb`。
Delivered: the deck (46 slides: main story 1–25 with week 6's robustness grid on 17–18; week 7 on 27–32, appendix A1–A13 (A12–A13 the extra bandwidth check); week 6's overview, summary and PCA fake-data slides dropped), the talking points and the notebook.
