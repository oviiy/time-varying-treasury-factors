# wk14：BT-GLS J 定稿（公式核对、bootstrap 修正、模拟和实证定稿）

- [BT_GLS_SUWANG_FINAL_ZH.md](BT_GLS_SUWANG_FINAL_ZH.md)：**主文档，自成一体**。结论（§0）、BT 公式核对（§2）、最终检验（§3）、wk13 两个弱点的诊断（§4）、理论草稿（§5）、模拟总表 A–D（§6）、实证表 E–G（§7）、自审（§8）、复现（§9）
- [treasury_curve_research_wk14.ipynb](treasury_curve_research_wk14.ipynb)：**本周结果 notebook**（已运行），从 `results/` 重现表 A–G 和图 12–14，最后现场重算一次 Tsy8 1990–2009 的统计量
- `slides/`：[Weekly_Report_2026-12-01.pptx](slides/Weekly_Report_2026-12-01.pptx)（给导师的周报，5 页）和 [Research_Update_Full_Storyline.pptx](slides/Research_Update_Full_Storyline.pptx)（总 deck，30 页，4 个部分）；两者由公共仓库 `slides/build_slides.py` 生成
- `figures/`：图 12–14（size、power、实证 p 值），由公共仓库 `code/run.py` 从同一组数字画出
- `code/bt14.py`：最终检验 `test(x, r, B, seed, factors="bt_wp", prep="std")` 和所有试过的变体
- `code/run_wk14.py`：Monte Carlo（与 wk13 同 DGP、同 seed）；`code/empirical14.py`、`code/empirical_data14.py`：实证网格（JKV17、Tsy8，新增 CMT8 1982–2026、GSW17 1981–2026）
- `code/diag_quantiles.py`：bootstrap 分位数诊断（§4.1）；`code/md_tables14.py`、`code/md_empirical14.py`、`code/assemble_doc.py`：生成表格和文档
- `code/claude_lib/`：`Claude/code/` 中 `dgp.py`、`serial_suwang.py` 的副本（`Claude/` 不在 git 里）
- `results/`：`*_panels.jsonl` 逐次记录；`tables14.md`、`empirical14.md` 表格；`final14_*.csv`、`empirical14.csv` 定稿数值；`queue14.sh` 运行队列

和 wk13 相比的三处改动：(1) 因子步改成 BT 工作论文的 (18)(21)；(2) bootstrap 对每个样本重复数据的去均值和标准化；(3) 实证用标准化数据（wk13 用的是未中心化的水平数据）。wk13 关于"1970–2009 不再被稳健拒绝"和"BT 因子降低 power"的结论都已撤回，见主文档 §4、§7。


复现说明：`empirical14.py` 的种子含 `hash(lag)`，Python 字符串哈希每次运行随机，所以表 E 的 bootstrap p 值只能在 Monte Carlo 误差内复现（统计量和 N(0,1) p 值是确定的）；正式运行前应改成固定种子。

## BT 的贡献，分步评估（载荷不变时的 size，%）

| 情形 | JKV 无 BT | JKV 有 BT | Tsy8 无 BT | Tsy8 有 BT |
|---|---|---|---|---|
| **载荷步（准差分）** AR(0.6) | 100 | 3.0 | 100 | 4.0 |
| 载荷步：AR 系数随期限 0.2–0.7 | 100 | 6.0 | 97 | 6.5 |
| **因子步（加权因子）** 期限波动不同，AR(0.3) | 26.0 | 8.5 | 15.0 | 14.5 |
| 因子步：期限波动不同，AR(0.6) | 30.0 | 5.0 | 15.0 | 15.5 |
| 因子步：波动整体 ×1.5 | 8.0 | 5.0 | 10.0 | 7.0 |

同等 size 下 power：JKV 36 vs 32，Tsy8 61 vs 53。载荷步去掉 AR 误报，因子步去掉期限波动不同的误报。
