# Week 3 presentation notes / 第三周汇报讲稿

对应文件：`revised/meeting_deck_v11_consistent_progress_story.pptx`

## 1. Title / 标题页

**中文：** 本次汇报先重新说明固定载荷检验的识别逻辑，再汇报上次会议要求的四项稳健性检查。所有结果仍受到同一个重要限制：当前 bootstrap 没有保留残差的时间持续性。

**English:** This update restates the identification logic of the fixed-loading test and reports the four checks requested at the last meeting. Every result remains subject to one central limitation: the current bootstrap does not preserve serial persistence.

## 2. Motivation / 研究动机

**中文：** 两年期和十年期收益率经历了金融危机后的快速下行、长期低利率、疫情冲击和2022年后的加息周期。因子模型把整条收益率曲线压缩为少数共同力量，但通常还假设每个期限对这些力量的敏感度长期固定。研究问题是：在如此不同的宏观阶段中，这个固定映射是否仍然足够？

**English:** Two- and ten-year Treasury yields passed through the financial crisis, a long low-rate period, the pandemic, and the tightening cycle after 2022. Factor models compress the curve into a few common forces, but they usually assume a fixed mapping from those forces to each maturity. The question is whether that mapping remains adequate across very different regimes.

## 3. Research foundation / 研究基础

**中文：** 主要参考文献是 Su and Wang（2017）发表于 Journal of Econometrics 的《On time-varying factor models: Estimation and testing》。他们提出局部PCA估计和固定载荷检验。本项目没有声称提出新的检验，而是把该方法系统应用到美国国债收益率曲线，并检查rank、带宽、时期、序贯窗口和公式敏感性，同时识别残差持续性对p值的风险。

**English:** The main reference is Su and Wang's 2017 Journal of Econometrics paper, “On time-varying factor models: Estimation and testing.” They develop the local PCA estimator and fixed-loading test. This project applies their framework to the U.S. Treasury curve, extends the empirical audit across ranks and specifications, and identifies residual persistence as the main threat to the current p-values.

## 4. Loading-stability hypothesis / 载荷稳定性假设

**中文：** 原假设要求每个期限的载荷在整个样本期固定。拒绝 d=3 只能排除不超过三个因子的固定模型。更高维固定模型仍可能模仿表面上的载荷漂移，所以必须连续检验 d=3、4、5。

**English:** The null fixes each maturity's loading over the entire sample. Rejecting d=3 rules out fixed models with at most three factors, but a higher-rank fixed model may mimic apparent loading drift. This motivates the sequence d=3, 4, and 5.

## 5. Data / 数据

**中文：** 样本包含240个月和17个期限。之所以拼接两类数据，是因为GSW拟合曲线在一年及以上更可靠，而短端需要使用可观察的Treasury constant-maturity rates。3M、6M来自FRED，一年及以上来自GSW零息曲线，9M由6M和12M插值得到。热力图首先展示的是共同利率周期，不应直接解释为载荷变化；混合计息口径和确定性插值可能影响短端相关性，必须作为推断限制披露。

**English:** The panel contains 240 months and 17 maturities. The two sources are combined because the fitted GSW curve is most reliable from one year onward, while the short end is represented by observed Treasury constant-maturity rates. The heatmap shows the common rate-cycle background, not loading instability by itself. Mixed yield conventions and deterministic 9M interpolation may affect short-end dependence and are therefore inference caveats.

## 6. Global and local models / 全局与局部模型

**中文：** 全局PCA只估计一次载荷。局部PCA在每个月附近重新加权估计。基准带宽约为0.171，相当于单侧约41个月。宽带宽同时改变平滑程度和统计量归一化，因此解释时需要谨慎。

**English:** Global PCA estimates one set of loadings. Local PCA re-estimates them around each date. The baseline bandwidth is about 0.171, or roughly 41 months on either side. Wider bandwidths affect both smoothing and normalization.

## 7. Test statistic / 检验统计量

**中文：** M衡量局部拟合和固定拟合的平均平方差，J对M进行偏差修正和方差标准化。最终判断使用9,999次原假设模拟。add-one方法的最低可报告p值是0.0001，因此写作p≤0.0001。

**English:** M measures the average squared gap between local and fixed fits. J applies bias correction and variance scaling. Decisions use 9,999 null simulations. Under the add-one rule, the smallest reportable value is p≤0.0001.

## 8. Headline result / 核心结果

**中文：** 基准结果拒绝固定三因子和四因子模型，但不拒绝固定五因子模型。因此目前能说的是简约固定模型不够，不能说已经证明载荷必须随时间变化。

**English:** The baseline rejects fixed ranks three and four but does not reject fixed rank five. The evidence rules out parsimonious fixed models, but it does not yet establish that loadings must vary.

## 9. Loading estimates / 载荷估计

**中文：** 读图时先比较实线与同色虚线。第一因子中各期限在2007年后下降，2020年后短端明显回升；第二因子中10Y载荷持续为负且变化较大；第三因子中短端与中期期限在2018年后进一步分离。偏离具有持续性并且因期限而异，与简约d=3模型的不稳定一致。但这仍是描述性证据，不是识别证明，因为更高维固定模型可能产生相似图形。

**English:** Read each solid line against its same-color dotted reference. In factor one, all maturities fall after 2007 and the short end rises sharply after 2020. In factor two, the 10Y loading remains negative and shifts materially. In factor three, short and medium maturities separate further after 2018. These persistent, maturity-specific deviations are consistent with instability in a parsimonious d=3 representation, but the chart remains descriptive rather than an identification proof.

## 10. Follow-up checks / 后续检查

**中文：** 本周要求的四项工作已经全部完成。带宽部分运行了五个窗口宽度；历史时期部分完成了覆盖五个时期的六次运行；财政部序贯扫描检验了141个窗口；公式比较覆盖主统计量和四个MATLAB替代版本。四项工作回答不同的稳健性问题，但都沿用了当前Gaussian bootstrap。

**English:** All four requested Week 3 tasks are complete. The bandwidth analysis covers five windows, the period analysis contains six runs across five periods, the Treasury scan evaluates 141 windows, and the formula comparison covers the primary statistic plus four MATLAB variants. These checks answer different robustness questions while retaining the same Gaussian bootstrap.

## 11. Bandwidth sensitivity / 带宽敏感性

**中文：** d=3和d=4在所有带宽下拒绝。d=5在基准及更窄带宽下不拒绝，在1.2倍和2倍带宽下拒绝。由于J包含带宽归一化，这一翻转暂时只能作为诊断结果。

**English:** Ranks three and four reject at every bandwidth. Rank five rejects only at 1.2 and 2 times the baseline. Because J includes bandwidth normalization, the reversal remains a diagnostic result.

## 12. Period sensitivity / 时期敏感性

**中文：** d=3在六次运行中全部拒绝，d=4只有原始JKV长样本不拒绝。2010年以后d=5的p值为0.0058，是目前最有解释力的d=5敏感性结果。

**English:** Rank three rejects in all six runs. Rank four fails to reject only in the original long JKV sample. The post-2010 d=5 result, p=0.0058, is the most interpretable challenge to the baseline rank-five conclusion.

## 13. Sequential Treasury scan / 财政部序贯扫描

**中文：** d=3在每段第一个100个月窗口就拒绝，因此相关日期只是窗口终点。d=4在2022-02出现候选crossing，p=0.0077，但紧邻财政部方法变更。d=5没有crossing，不过五个因子相对于11条序列已经较灵活。

**English:** Rank three rejects at the first eligible window, so the dates are endpoints rather than identified breaks. Rank four crosses in February 2022 with p=0.0077, close to the Treasury methodology change. Rank five has no crossing, although five factors are flexible relative to 11 series.

## 14. Formula comparison / 公式比较

**中文：** 主统计量和MATLAB的四个替代公式给出相同的rank判断。这说明结果不依赖某一个bias或variance组合，但不能验证bootstrap本身。

**English:** The primary statistic and four MATLAB alternatives produce the same rank decisions. This reduces concern about one bias or variance construction, but it does not validate the bootstrap.

## 15. Validity boundary / 有效性边界

**中文：** d=3局部残差的一阶自相关中位数约为0.60，说明本月的残差往往会延续到下个月。当前bootstrap保留同一期限之间的截面相关，但没有复制这种时间记忆。若持续性导致检验过度拒绝，那么跨带宽和跨时期的拒绝可能重复同一个size distortion。下一步应按N=17和观察到的持续性校准有限样本size simulation，再实现block或其他自相关稳健bootstrap。

**English:** Median lag-one autocorrelation is about 0.60 for d=3 local residuals, indicating substantial month-to-month memory. The current bootstrap preserves contemporaneous cross-sectional correlation but not this serial persistence. If persistence causes over-rejection, results across bandwidths and periods may repeat the same size distortion. The next step is a matched finite-sample size study followed by a block or otherwise autocorrelation-robust bootstrap.

## 16. Conclusion / 总结

**中文：** 在当前校准下，d=3和d=4拒绝，d=5取决于时期和带宽。下一项里程碑是验证bootstrap的有限样本大小，而不是继续增加规格表。

**English:** Under the current calibration, ranks three and four reject while rank five depends on period and bandwidth. The next milestone is validation of finite-sample bootstrap size rather than another specification table.
