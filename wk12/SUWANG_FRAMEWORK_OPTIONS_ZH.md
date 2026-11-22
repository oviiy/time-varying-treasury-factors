# 留在 Su–Wang 框架内：改善 size / power 的一次复核

**结论先说。** 保持固定因子数、全样本 (J) 统计量和 bootstrap 决策，把**共同 AR(1) 预白化**作为检验前的一步，是现有结果中最值得继续核查的简单方案。在各期限误差确实共享一个 AR 系数的仿真里，它比直接用固定拟合残差做 AR bootstrap 有更高的载荷变化检出率，同时 size 没有明显高于 5%。但各期限 AR 系数不同时，JKV 的 size 达 **12%**，所以这不是已解决真实数据问题的方法，也不能称为 Su–Wang 原方法的理论结论。

## 1. 我们要保持什么不变

Su–Wang 的核心问题是：**给定同一个因子数 (r=3) 或 (4)，载荷是否随时间变化？** 全样本 (J) 比较固定载荷与局部载荷估计，再用固定载荷原假设下的 bootstrap 决定是否拒绝。这里的 power 只用**固定三因子、在中点改变载荷**的模拟；与“中点加入第四因子”的 power 分开。以下数字来自我们的方程版 Python 实现，**不是作者 MATLAB 的逐行复现**；见 [size 模拟审计](SIZE_SIMULATION_AUDIT.md)。Su–Wang 原文的 A.7(i) 要求误差为 martingale difference；§4.6 的 Gaussian bootstrap 使误差在月份之间独立，但允许通过协方差矩阵模拟同月跨期限相关。我们对时间 AR 的处理超出其原定理的直接保证。[原论文，§§4.3、4.6](https://ink.library.smu.edu.sg/context/soe_research/article/2778/viewcontent/Time_VaryingFactorModels_JoE2017_Su_Wang.pdf)

## 2. 现有同一批模拟面板的对照

下表每格为 **size / 固定三因子载荷变化 power**，百分比。真相已知，(T=240)，每格 200 次模拟、最多 199 次 bootstrap，名义水平 α=0.05，bootstrap (p<0.05) 时拒绝。载荷变化幅度为现有“半强度”设定；同一数据集、误差情景里的方法使用相同模拟面板。*固定拟合 AR bootstrap* 保留原始全样本 (J)；*共同 AR 预白化* 先变换整条曲线，再对变换后的数据运行同一个 (J) 与独立月份 bootstrap。

| 误差 DGP | 方法 | JKV 17 size / power | Treasury 8 size / power |
|---|---|---:|---:|
| 共同 AR(0.3) | 固定拟合 AR bootstrap | 3.0 / 18.0 | 4.5 / 35.0 |
| 共同 AR(0.3) | **共同 AR 预白化** | **2.5 / 25.0** | **4.0 / 44.0** |
| 共同 AR(0.6) | 固定拟合 AR bootstrap | 1.0 / 7.5 | 1.5 / 23.0 |
| 共同 AR(0.6) | **共同 AR 预白化** | **3.0 / 27.5** | **4.5 / 40.0** |

按同一面板配对计算，预白化相对固定拟合 AR bootstrap 的 power 提升分别是：共同 AR(0.3) 下 JKV **+7**、Treasury **+9** 个百分点；AR(0.6) 下 **+20**、**+17** 个百分点。仅 200 次试验，单个比例在 5% 附近的 95% Wilson 区间约跨 **1%–9%**；这些数字足以选下一步试验，不能当成精确的最终性能。逐格区间与配对差标准误在 [复核表](results/suwang_framework_options_reanalysis.csv)，可由 [复核脚本](analyze_suwang_framework_options.py) 从原逐次模拟记录重算。

**关键失败格。** 没有载荷变化、但各期限 AR 系数由 0.2 到 0.7 不同时，预白化 size 为 JKV **12.0%**、Treasury **7.0%**；固定拟合 AR bootstrap 为 **3.5% / 3.5%**。所以共同预白化的好结果只在“各期限共享一个 AR 系数”附近成立。我们还试过局部拟合残差的 AR bootstrap：共同 AR(0.3) 的 size / power 为 JKV **11.0 / 43.5**、Treasury **9.0 / 55.0**。它看似更有 power，却已经明显误报，不能作为改进。其他办法没有凭现有数据同时通过全部 size 与 power 检验。

## 3. 为什么这个改动还算接近原问题

若所有期限误差满足同一系数的 (e_t=\rho e_{t-1}+u_t)，对**整条收益率曲线**作同一个变换：

\[
y_t^{\dagger}=y_t-\rho y_{t-1}
=\Lambda(f_t-\rho f_{t-1})+u_t\qquad (\Lambda\text{ 固定时}).
\]

于是，固定载荷仍是固定载荷，误差 (u_t) 在正确的 AR 模型下更接近逐月独立；然后运行原来的固定与局部载荷 (J) 比较。这比“仅把 bootstrap 噪声改成 AR”多了一个数据变换，但仍在回答固定因子数下的**载荷稳定性**问题，且统计量本身仍是 (J)。若各期限的 \(\rho_i\) 不同，一个共同系数无法消掉所有残差的持续性，表中的 size 失败正符合这个机制。估计 \(\rho\) 的不确定性及数据变换也未得到 Su–Wang 原渐近理论保证。

直接 AR bootstrap 仍应作为参照：它不变换观察到的 (J)，但用固定模型的全样本残差估计 AR 噪声。真实变化可混入这批残差，使 null bootstrap 偏保守；这只是对低 power 的**可能解释**，现有结果不能分离出其贡献。预白化的 power 优势也部分可能来自其 size 不那么保守，必须按相近的实际 size 比较，不能只看 power。

## 4. 下一步最小、可汇报的检验

1. **先核代码。** 在同一输入矩阵上对齐作者 MATLAB 的 (J) 中间量、边界核、协方差和 bootstrap 口径；目前 95% AR 误报只能归于我们的 Python 实现。
2. **锁定两条候选，不临时挑方法。** 固定拟合 AR bootstrap 和共同 AR 预白化；在 JKV 17、Treasury 8、固定 (r=3,4) 下，用未参与选择的随机种子重做无变化 size 和固定秩载荷变化 power。共同 AR(0.3/0.6)、期限异质 AR、同月跨期限相关和波动变化都要覆盖；带宽 (h/h_{original}=0.5,1,2) 的选择也纳入整套模拟。报告每格的 Monte Carlo 区间。
3. **决定是否可用于真实数据。** 先检查真实残差的各期限 AR 系数是否足够接近、创新是否仍有时间/跨期限相关；如果不满足，不能因为共同 AR 的模拟好看就将预白化用于真实数据的断点解释。

这一步的导师提问可以很直接：**“保持 Su–Wang 的全样本 (J) 与固定秩载荷问题，共同 AR 预白化在模拟中提高了 power，但异质 AR 下误报。您觉得应先投入精力核实共同 AR 近似，还是优先设计能容许期限异质性的原 (J) bootstrap？”**

数据来源：[逐次模拟记录](../wk10/results/bootstrap_panel_results.jsonl)、[汇总](../wk10/results/bootstrap_study_summary.csv)、[复核表](results/suwang_framework_options_reanalysis.csv)。
