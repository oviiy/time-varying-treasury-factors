# wk18 交接文档（2026-12-13）

> 给接手的 agent：先读本文件，再按需读 `PLAN_ZH.md`（本周计划）、`RESULTS_ZH.md`（12-10/11 的诊断）、`SWEEP_ZH.md`（12-12 的框架内全扫描 + 框架外第一轮）。本文件是最新、最完整的状态，三份旧文档里的"下一步"以本文件为准。
> 所有跑过的任务都已结束，没有后台进程。

## 0. 任务背景与边界（必须遵守）

- 导师钱老师 2026-12-10 会议（`meetings/2026-12-10_wk17/` 的摘要和逐字稿）：
  - 保留 Peng, Su & Yan (2025) 的 PSY 框架（允许序列相关和截面相关，比较一般）。
  - **GLS 暂停**，不要提 GLS 类修正（导师认为它需要已知的 AR 结构）。
  - 针对收益率数据的特点改进 PSY：小 N（8–17）、T 较长、误差高度持久。
  - 目标：**size ≤ 5%，功效 ≥ 90%**（最好 95%）。
  - 回答导师的问题：强自相关下 N 要多大 size 才正常；T 变长的影响。
  - 用其他国家的收益率曲线做样本外验证。
- 用户 michael 的要求（12-12、12-13）：
  - **先穷尽 PSY 原文框架内的调参，再做框架外的东西**，不要发散太远（例如 GSW 那条线被导师认为是发散出来的）。报告里要标明哪些是原文内的参数选择、哪些超出原文。
  - 像独立研究者一样自己推进，不要每一步都停下来等批准。汇报要简洁、中文、不要加用户没要的旁支。
  - 国家选择：文献常用美、德、英、日（Diebold–Li–Yue 2008），加拿大可作为第五个。

## 1. 结论摘要（按时间顺序）

1. **N 梯度**（`code/ngrad.py`，图 `figures/fig18_ngrad.png`）：N 变大 size **不会**恢复，反而更差。AR(0.9) 下 N=8→200，size 从 53–79% 升到 95–97%（T=240 和 480 都一样）。原因：平均残差 ē 的持续性不随 N 下降，而 h=(TN)^{-1/5} 随 N 变小，放大了 ℓ=5 的 HAC 偏差。**问题在 HAC 滞后，不在小 N。**
2. **HAC 滞后扫描**（`code/lagsweep.py`）：ℓ 加大到 36 能把 size 压到 3–8%，但任何 ℓ 下原版 PSY 对 wk17 的载荷变化备择都几乎没有功效（拒绝率约等于 size）。
3. **wk17 的"载荷变化"备择基本不可识别**（`code/diag_signal.py`，见 `RESULTS_ZH.md` 第 3b 节）：加上去的载荷 v 有 99.7%（JKV17）/97.8%（Treasury8）落在原 3 个 NS 载荷张成的空间里。空间内的部分等价于"载荷不变、因子动态变"，任何旋转不变的检验都测不出。改 NS 衰减参数 λ 也一样（89–100% 在空间内）。
   → 新增可识别备择 `alt_out_*`：第 3 个因子的载荷在 T/2 后**移出**原载荷空间，幅度 κ·|v|（κ=0.05–0.3）。之后所有功效都以它为主要标准。
4. **PSY 框架内全组合扫描**（`code/sweep.py`、`sweep2.py`，详见 `SWEEP_ZH.md` 前半部分）：核函数 × h 常数 × HAC 滞后 × 预白化 × r × 去均值，共 840 种组合，每种配 iid 模拟和 AR 匹配模拟两种临界值。**没有一种组合同时达到 size≤5% 和功效≥90%。** size≤5% 的组合功效最高只有 1.3%。即使用不可行的"理想临界值"（取最差原假设本身的分位数），功效上限也只有 3–37%。结论：问题在统计量本身（只看平均残差的长短窗口方差比），不在参数或临界值。
5. **框架外第一轮：水平数据上的 score 版**（`code/shiftboot.py`、`score2.py`，`SWEEP_ZH.md` 后半部分）。统计量为 ξ_kt = f̂_kt·N^{-1/2}Σ_i ê_it，对 3 个因子各做一次 PSY 核对比再平均；临界值用循环平移残差并重估计 PCA。c=2 时 T=480 的功效为 93–96%，但持久误差下 size 为 8–16%。两种修 size 的尝试都没成功：反射平移（`score3.py`）和按期限交叉拟合（`score4.py`）。
6. **框架外第二轮（目前最好）：差分数据上的 score 版 "D-score"**（`code/angles.py`、`dscore_confirm.py`）。
   - 做法：对收益率**一阶差分** ΔX 做全局 PCA（r=3），然后算上面的 score 统计量（h = c·(TN)^{-1/5}，c=2，ℓ=⌈0.75T^{1/3}⌉）。临界值沿用 PSY 3.5 节的模拟方式：随机游走因子 + iid 误差，再差分，B=2000。
   - 为什么有效：差分去掉了误差的持续性。原假设在差分下保持不变（Δx = ΛΔf + Δe）。载荷变化会让 score 的局部均值发生平移，这一点在差分后仍然存在。
   - **1000 次重复的结果**（`results/dscore_summary.csv`，c=2、ℓ=pa）：
     - size：8 种序列相关或截面相关误差（iid、AR(0.6)、AR(0.9)、ARMA、持久+测量误差、截面相关、异质 AR、AR(2)）下全部在 **3.0–7.0%**。
     - 功效（κ=0.2）：JKV17 为 99.5%（T=240）和 100%（T=480）；Treasury8 为 70%（T=240）和 88%（T=480）。κ=0.3 时 Treasury8 为 90/96%；AR(0.9) 误差下 Treasury8 为 90/94%。
   - 原版 PSY 直接用在差分数据上（D-PSY）不行：因子差分的均值≈0，按 PSY 定理 3 没有功效。广义特征值的加权聚合和多带宽取最大也不行（见 `angles_summary.csv`）。
7. **D-score 的未解决问题：误差方差变化**（载荷不变、误差波动在 T/2 后变化）会造成误拒。`null_volslope_ar06`（误差波动从短端 ×1 到长端 ×2）下误拒为 JKV17 54–88%、Treasury8 14–26%；`null_vol15_ar03`（整体 ×1.5）下为 19–38%；截面相关变化 `null_crosschg_ar06` 下为 6–9%。
   - 试过相依 wild bootstrap 临界值（`code/dscore_wild.py`，在各期限共用乘子，Bartlett 带宽 3，B=99），**没有改善**（`results/dwild_summary.csv`）。说明这不是临界值的问题，而是统计量真的对波动变化有反应。很可能是小 N 下全局 PCA 的因子估计受到异方差误差影响，使估计载荷前后不同。wk12 也遇到过同一个识别问题。

## 2. 建议的下一步（按优先级）

1. **处理 D-score 对误差波动变化的敏感性**（最关键）。可以试的方向：
   - 先确认机制：在 `null_volslope_ar06` 下，比较前后两半的估计载荷和 score 局部均值，看信号来自因子估计还是残差本身。
   - 先对各期限做标准化：用全样本或滚动窗口的残差波动给 Δx_i 加权，再做 PCA 和 score。
   - 让 score 的标准化随时间变化：每期用局部估计的 σ̂_t 除 score，PSY 的 HAC 换成时变方差版本。
   - 和导师讨论：在小 N 下，"波动变化"和"载荷变化"本身是否可以区分。
2. **跑四国实证**：脚本 `code/empirical18.py` 已写好但**还没跑**（用户要求停在这里）。面板为美 GSW、英 BoE、日 MoF、德 Bundesbank，统一取 1–10 年 10 个期限，样本为全样本、1990–2007、2010–2026。检验为原版 PSY、D-score（iid 模拟临界值）、D-score（wild bootstrap）。4 核约 10–15 分钟。注意：在第 1 点解决之前，D-score 的拒绝可能部分来自波动变化，解读时要小心。
3. 补 D-score 在 N 梯度上的表现（`ngrad.py` 的设计），以及 T 变长的影响，用来回答导师的两个问题。
4. 写成论文段落：负面结果（PSY 框架内调参的上限）+ 机制 + D-score。要和导师确认 D-score 是否算"在 PSY 框架内的合理延伸"：它保留了 PSY 的核对比和模拟临界值，只是对数据做差分，并把聚合对象从 Σ_i ê_it 换成 f̂_t·Σ_i ê_it。

## 3. 文件地图（`wk18/`）

| 路径 | 内容 |
|---|---|
| `PLAN_ZH.md` | 本周初始计划 |
| `RESULTS_ZH.md` | 12-10/11 诊断：N 梯度、滞后扫描、score 版、可识别性（3b 节）、多国数据 |
| `SWEEP_ZH.md` | 12-12：框架内 840 种组合扫描（前半）+ 框架外 score 版调参（后半） |
| `HANDOVER_ZH.md` | 本文件 |
| `figures/fig18_ngrad.png` | N 梯度图 |
| `data/UK12.csv` `JP10.csv` `DE10.csv` | 月末收益率面板（见第 4 节）；`UK_GLC_full.csv`、`JP_MoF_full.csv` 为含缺失值的完整版 |
| `data/raw/` | 原始下载：BoE zip、MoF csv、Bundesbank 各期限 csv |
| `data/us_raw/` | 美国面板（从 wk16 复制）：JKV17、Tsy8、GSW17、CMT8 |
| `code/psy.py` `factor_models.py` | 从 wk17 复制（PSY 原版统计量、NS 校准） |
| `code/dgp.py` | wk17 的 DGP，改动：①数据路径改为 `TVTF_RAW`（见第 5 节）；②末尾**追加**了新情景（`alt_load_ar09_*`、`alt_load_meas_s1`、`alt_out_*`），旧情景的种子不变 |
| `code/psyfast.py` | 快速 PSY：多个 ℓ 同时算、逐期限、score 版、Andrews/NW 自动带宽 |
| `code/ngrad.py` | N 梯度 |
| `code/lagsweep.py` | HAC 滞后扫描（`means()`：把样本均值投影到载荷空间后加回，得到"原始水平"） |
| `code/cand.py` | 横截面求和 vs 逐期限聚合 |
| `code/score.py` `shiftboot.py` `score2.py` `score3.py` `score4.py` | 水平数据上的 score 版及循环平移、反射、交叉拟合 |
| `code/diag_signal.py` `diag2.py` | 可识别性诊断 |
| `code/sweep.py` `sweep2.py` `analyze_sweep2.py` `analyze_oracle.py` | 框架内逐项扫描和全组合扫描 |
| `code/angles.py` | 其他角度：D-PSY、D-score、广义特征值、多带宽 |
| `code/dscore_confirm.py` | **D-score 1000 次验证（当前主结果）** |
| `code/dscore_wild.py` | D-score + 相依 wild bootstrap |
| `code/empirical18.py` | 四国实证（未跑） |
| `code/build_intl.py` `build_de.py` | 英日德数据整理 |
| `code/fig_ngrad.py` | 画图 |
| `results/*_summary.csv` | 各实验汇总；`*_rows.csv.gz` 为逐次结果；`*.log` 为控制台输出 |

`results/sweep2_raw.npz`（86 MB）**没有推到 GitHub**，太大。需要时重跑 `python3 sweep2.py --reps 300 --B 400`（4 核约 10 分钟），再运行 `analyze_sweep2.py` 和 `analyze_oracle.py`。项目共享文件夹 `/mnt/project-files/wk18/results/` 里有原件。

## 4. 数据来源

| 面板 | 来源 | 期限 | 样本 | 说明 |
|---|---|---|---|---|
| UK12 | 英格兰银行 GLC 名义零息即期曲线，月末（`glcnominalmonthedata.zip`，工作表 "4. spot curve"） | 1–10 年，12 个（含 18、30 个月） | 1972-12 – 2026-11 | 6 个月期 1991 年前有缺口，未用 |
| JP10 | 日本财务省 JGB 收益率（`jgbcme_all.csv` + 当月 `jgbcme.csv`），每月最后一个交易日 | 1–10 年 | 1986-07 – 2026-11 | 已去掉不完整的 2026-12 |
| DE10 | 德国央行 BBSIS 序列 `M.I.ZST.ZI.EUR.S1311.B.A604.R{01..10}XX.R.A.A._Z._Z.A`（Svensson 零息，上市联邦证券） | 1–10 年 | 1972-09 – 2026-11 | 月度值；是月末值还是月均值没有核实 |
| 美国 | 沿用 wk16 的 JKV17 / GSW17 / Tsy8 / CMT8（`/mnt/project-files/wk16/data/raw/`） | | | 实证里用 GSW17 的 12–120 个月 |

云端环境的网络允许列表已加入 `www.bankofengland.co.uk`、`www.mof.go.jp`、`api.statistiken.bundesbank.de`、`www.bundesbank.de`、`www.bankofcanada.ca`（加拿大数据还没拉）。

## 5. 如何运行

- Python 3.13，需要 numpy、scipy、pandas、openpyxl（读 BoE）、matplotlib（画图，中文字体 WenQuanYi Zen Hei）。
- 所有模拟脚本都用 `ProcessPoolExecutor(os.cpu_count())`，并在开头把 BLAS 线程设为 1。
- 数据路径：美国面板（JKV17/Tsy8/GSW17/CMT8）已复制到 `wk18/data/us_raw/`。所有脚本通过环境变量 `TVTF_RAW` 找它们，默认是项目共享文件夹 `/mnt/project-files/wk16/data/raw`。在仓库里运行时先 `export TVTF_RAW=$PWD/wk18/data/us_raw`，再 `cd wk18/code && python3 <脚本>`。
- 种子：沿用 wk17 的规则 `7_000_000 + 10_000*情景序号 + rep`（T=480 再加 500_000），所以同一情景、同一 rep 在各脚本间是同一份数据。
- 运行时间（4 核）：`dscore_confirm.py` 约 8 分钟；`dscore_wild.py`（300 次）约 25 分钟；`sweep2.py` 约 10 分钟；`shiftboot`/`score2` 类约 20–40 分钟。
