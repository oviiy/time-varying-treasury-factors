# Time-Varying Treasury Factors

当前项目：美国国债收益率曲线的时变因子载荷检验。核心材料包括 Su–Wang（2017）检验实现、三套收益率数据、断点分析 notebook，以及会议确认的四项后续工作。

## 当前入口

- [最终文章 PDF](QianWang20260911.pdf)。
- [最终文章 LaTeX](QianWang20260911.tex)：当前研究方向和文章结构的权威文稿。
- [研究 notebook](treasury_curve_research.ipynb)：现有检验、图形和初步断点扫描。
- [最新会议 deck](meeting_deck.pptx)。
- [代码核查、数据状态与四项 TODO](SU_WANG_CODE_AND_DATA_PRELIMINARY_AUDIT.md)：当前工作的主要任务清单。
- [Su & Wang MATLAB 参考代码](references/matlab%20code-revised/)：来自 Su & Wang（2017）的参考实现。
- [当前参考材料说明](references/README.md)：列出非归档区保留的论文、代码和数据依据。

主要参考文献：Diebold and Li（2006）、Bai（2003）、Su and Wang（2017）。

## 初步结果

先检验问题二，再解释问题一。每个维数均比较相同维数的固定与局部模型，使用 9,999 次 bootstrap。

| 检验 | p 值 | 1% 下判断 |
|---|---:|---|
| 问题二：固定四因子 | 0.0001 | 拒绝 |
| 问题二：固定五因子 | 0.0842 | 不拒绝 |
| 问题一：固定三因子 | 0.0001 | 拒绝 |

问题二的综合 p 值为 max(p4,p5)=0.0842，前置排除条件未达成。因此，当前不能声称已排除更多固定因子的解释。这些结果依赖所用 Gaussian bootstrap；N=17 及残差持续性仍需有限样本校准验证。

## 数据与复现

- [月度面板](data/derived/monthly_yields_2006_2026.csv)：2006-09 至 2026-08，240 个月，17 个期限。
- [财政部官方日频 par yields](data/derived/treasury_par_yields_daily_1990_2026.csv)：1990-01-02 至 2026-09-15。
- [财政部官方月末 par yields](data/derived/treasury_par_yields_monthly_1990_2026.csv)：用于后续正式断点分析；期限起始日期和历史缺口见核查报告。
- [JKV 2014 Fama–Bliss yields](references/JKV2014-data/UnsmFB_70-09.csv)：1970-01 至 2009-12，480 个月、17 个期限。
- [数据说明](data/README.md)、[逐月来源日期](data/derived/monthly_source_dates.csv)、[原始数据 manifest](data/raw/manifest.json)。
- [结果](results/monthly_results.json)、[数值表](results/rank_tests.csv)、[实现说明](tool/replication_notes.md)。

从项目根目录运行，统计计算需要 NumPy 和 pandas：

```text
python tool/build_monthly_panel.py
python tool/build_treasury_panel.py
python tool/su_wang_monthly.py --reps 9999
python tool/check_replication.py
```

原始下载文件已保留，不需要重新联网。`results/validation.json` 记录公式和数据检查，不是统计 size 验证。

## 清理与归档

`references/` 保留导师 Word 建议、Su–Wang 原文和 JKV 示例；`data/`、`results/`、`tool/` 保留当前复现材料。

- `archive/2026-09-09-before-monthly-rewrite/`：原周度项目和原九页模板。
- `archive/2026-09-09-before-final-proposal/`：旧月度草稿、旧 working paper、旧生成脚本、试算结果与临时参考材料。
- `archive/2026-09-09-final-build-review/`：排版草稿、渲染预览和检查记录。
- `archive/2026-09-16-repo-cleanup/`：本次整理移入的可再生成构建缓存和已被新版核查/TODO 文档取代的旧 working review。
- `archive/2026-09-16-superseded-proposal/`：旧 `supervisor-research-proposal` 文稿、旧 proposal slides、讲稿、模板及其专用生成工具。
- `archive/2026-09-16-noncurrent-reference-material/`：旧 JKV 预测复现、生成结果、编译报告、重复下载和中间脚本。

旧 proposal 与 working review 已归档，避免和根目录的最终文章混淆。未删除原始文献或数据。`archive/` 只在本地保留，不上传 GitHub；历史文件仍可从 Git 历史恢复。
