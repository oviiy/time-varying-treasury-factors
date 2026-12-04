# wk15 — GLS 版 Su–Wang 时变载荷检验（论文初稿 + 实验 + PPT）

**一句话**：把 Breitung–Tenhofen 两步 GLS 嵌入 Su–Wang 检验。在 Su–Wang 模型中只把误差改为异质 AR(p)，统计量在原假设下仍是 N(0,1)；原检验在误差序列相关时 size 接近 100%，新检验在 2.4–7.4% 之间。

| 内容 | 路径 |
|---|---|
| 英文论文（29 页） | `paper/main.pdf`，源文件 `paper/*.tex`，表格 `paper/tables/` |
| 中文笔记（贡献、与 wk14 的差别、证明状态、结果、待办） | `PAPER_NOTES_ZH.md` |
| 给导师的 pitch 幻灯片（12 页） | `slides/Pitch_SuWang_BT_GLS_wk15.pptx`（PDF 预览同名；生成脚本 `build_pitch15.js`） |
| 完整版幻灯片（41 页：模型、证明、MC、实证、结论、附录） | `slides/Overall_SuWang_BT_GLS_wk15.pptx`（PDF 预览同名；生成脚本 `build_overall15.js`） |
| 旧版 11 页幻灯片（已被上面两套取代） | `slides/archive/` |
| 代码 | `code/`（`bt15.py` 是最终检验；其余文件说明见笔记第 6 节） |
| 结果 | `results/`（逐次重复的 jsonl 和汇总 csv） |
| 图 | `figures/` |

**复现**：`cd code && python3 sim15.py size --reps 500` 等，命令见 `results/queue15c.sh`。之后运行 `python3 make_tables15.py && python3 deck_data.py`，再在 `paper/` 下运行 `pdflatex main.tex`（运行两次）。
DGP 和实证代码需要 `time-varying-treasury-factors` 仓库（环境变量 `TVTF_ROOT`）和 wk10 数据。

**状态**：所有实验都已完成，论文中不再有待填的位置。代码没有提交到仓库。
