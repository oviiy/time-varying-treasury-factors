# wk16 — Su–Wang 检验的 GLS 版本（论文框架 + 幻灯片）

## 文件夹内容
| 路径 | 内容 |
|---|---|
| `paper/main.pdf`, `paper/*.tex` | 论文草稿（结构沿用 Su & Wang 2017）。**橙色框 = AI 生成的文字，需要你用自己的话重写**；青色框 = 计算出的结果（由 notebook 生成）。 |
| `paper/tables/`, `paper/figures/` | 论文中所有表格和图（notebook 自动生成）。 |
| `slides/wk16_SuWang_GLS_deck.pptx` | 13 页正文 + 4 页附录。每页的备注栏里有中文讲解。 |
| `slides/wk16_SuWang_GLS_deck.pdf` | 幻灯片的 PDF 版本。 |
| `slides/wk16_pitch_5slides.pptx` / `.pdf` | 5 页 pitch：问题、参考文献、方法和理论、模拟、相对 Su–Wang 和 PSY 的改进，每页有中文备注。 |
| `REVIEW_ZH.md` | 审稿式自查记录：已修正的问题、新增内容、留给作者的待检查项。 |
| `notebook/wk16_results.ipynb` | 先自动核对模拟结果（重复次数、缺失、跨来源一致性），再读取 `data/results/` 中的模拟结果，生成全部表格、图和 `slides/slide_data.json`。 |
| `data/raw/` | 美债收益率面板：JKV17, Tsy8, CMT8, GSW17。 |
| `data/results/` | 蒙特卡洛结果（`mc_*.csv.gz`，每次复制一行）和实证结果；`MANIFEST.csv` 说明每个文件的内容。 |

## 运行
```
cd notebook && jupyter nbconvert --to notebook --execute --inplace wk16_results.ipynb
cd ../paper && pdflatex main.tex && pdflatex main.tex
```
生成模拟数据的代码在 `wk15/code/`（`sim16.py`, `swdgp.py`），不在本文件夹内，目的是保持轻量。

## 写作约定
- 每个 AI 起草的段落都在橙色 `\AIbox{}` 里，框内附有写作提示。
- 证明（附录 A）也是 AI 起草的，需要逐步对照 Su–Wang 附录 A 检查。
- 竞争检验：Su–Wang（2017），Peng–Su–Yan（2025, JoE 251:106042）。实证部分只使用美债收益率曲线数据。
