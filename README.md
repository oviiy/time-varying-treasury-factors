# Time-Varying Treasury Factors（研究仓库）

美国国债收益率曲线的因子载荷是否随时间变化：用 Su–Wang (2017) 的局部 vs 固定载荷 J 检验，并用 Breitung & Tenhofen (2011) 的两步 GLS 修正误差的序列相关和期限间异方差。

## 当前结论（2026-12-01，wk14 定稿）

把 BT 的两步嵌进 Su–Wang 检验（**BT-GLS J**）：先对误差做准差分滤掉 AR 部分（载荷步），再按期限噪声方差加权估计因子（因子步）。

| 情形（载荷不变，名义 5%） | 原 Su–Wang 检验 | BT-GLS J |
|---|---|---|
| AR(0.6) 误差 | 100% | 3–4% |
| 期限波动不同（JKV） | 约 26–30% | 5–8.5% |

- power 不变差：载荷真有变化时，同等 size 下检出率不低于原检验（JKV 36 vs 32，Tsy8 61 vs 53）。
- 两步各自有用：载荷步去掉 AR 误报，因子步去掉期限波动不同带来的误报。
- 实证：跨制度（如 1970–2009 全样本）稳健拒绝；1990–2009 内部不再稳健拒绝。wk13 的"15%→1–3%"等数字已撤回。
- 下一步讨论题：断点扫描（尚无结果）。

## 从哪里看

- 主文档：[wk14/BT_GLS_SUWANG_FINAL_ZH.md](wk14/BT_GLS_SUWANG_FINAL_ZH.md)
- 结果 notebook：[wk14/treasury_curve_research_wk14.ipynb](wk14/treasury_curve_research_wk14.ipynb)
- 幻灯片：[周报 5 页](wk14/slides/Weekly_Report_2026-12-01.pptx)、[总 deck 30 页](wk14/slides/Research_Update_Full_Storyline.pptx)
- 公开整理版：`oviiy/treasury-yield-curve-factor-stability`

## 各周目录

| 目录 | 内容 |
|---|---|
| wk2–wk9 | Su–Wang 实现、数据、断点分析、早期 slides 和导师会议记录 |
| wk10 | 序列相关与全样本检验 |
| wk11 | 带宽与推断 |
| wk12 | 曲线能识别什么；sieve-AR GLS-J（已被 wk14 取代） |
| wk13 | BT-GLS 初版（**已被 wk14 取代**，数字作废） |
| wk14 | BT-GLS J 定稿：公式核对、bootstrap 修正、模拟和实证 |
| `data/`、`references/`、`working paper/`、`handover/` | 数据、文献、论文稿、交接材料 |
