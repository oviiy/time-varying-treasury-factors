# wk14：BT-GLS J 定稿（公式核对、bootstrap 修正、模拟和实证定稿）

- [BT_GLS_SUWANG_FINAL_ZH.md](BT_GLS_SUWANG_FINAL_ZH.md)：**主文档，自成一体**。结论（§0）、BT 公式核对（§2）、最终检验（§3）、wk13 两个弱点的诊断（§4）、理论草稿（§5）、模拟总表 A–D（§6）、实证表 E–G（§7）、自审（§8）、复现（§9）
- `code/bt14.py`：最终检验 `test(x, r, B, seed, factors="bt_wp", prep="std")` 和所有试过的变体
- `code/run_wk14.py`：Monte Carlo（与 wk13 同 DGP、同 seed）；`code/empirical14.py`、`code/empirical_data14.py`：实证网格（JKV17、Tsy8，新增 CMT8 1982–2026、GSW17 1981–2026）
- `code/diag_quantiles.py`：bootstrap 分位数诊断（§4.1）；`code/md_tables14.py`、`code/md_empirical14.py`、`code/assemble_doc.py`：生成表格和文档
- `code/claude_lib/`：`Claude/code/` 中 `dgp.py`、`serial_suwang.py` 的副本（`Claude/` 不在 git 里）
- `results/`：`*_panels.jsonl` 逐次记录；`tables14.md`、`empirical14.md` 表格；`final14_*.csv`、`empirical14.csv` 定稿数值；`queue14.sh` 运行队列

和 wk13 相比的三处改动：(1) 因子步改成 BT 工作论文的 (18)(21)；(2) bootstrap 对每个样本重复数据的去均值和标准化；(3) 实证用标准化数据（wk13 用的是未中心化的水平数据）。wk13 关于"1970–2009 不再被稳健拒绝"和"BT 因子降低 power"的结论都已撤回，见主文档 §4、§7。
