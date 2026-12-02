# wk13：Breitung–Tenhofen (2011) GLS 改进 Su–Wang 检验

> 已由 [wk14](../wk14/README.md) 定稿版本取代。

- [BT_GLS_SUWANG_ZH.md](BT_GLS_SUWANG_ZH.md)：主文档。BT (2011) 的内容、和已有 sieve-AR GLS-J 的关系、新检验 BT-GLS J、size/power 和实证结果、下一步
- `code/bt_gls_suwang.py`：BT 两步 GLS 因子、GLS 形式的中心化/标准化 Su–Wang J、bootstrap 和 N(0,1) 检验。`python wk13/code/bt_gls_suwang.py` 自检（和原 M_GLS 一致）
- `code/run_wk13.py`：Monte Carlo（与 `Claude/code/run_pilot.py` 同 DGP、同 seed），默认 3 个进程
- `code/empirical_bt.py`：JKV17 / Treasury8 实证
- `results/`：`*_panels.jsonl` 逐次记录；`size_power_table.csv`、`size_adjusted_power.csv`、`empirical_bt.csv`、`empirical_pca_boot_check.txt`

依赖：`Claude/code/`（`serial_suwang.py`、`dgp.py`、`empirical_data.py`）和 `wk10/`（`su_wang_monthly.py`、数据）。从项目根目录运行：

```
python wk13/code/run_wk13.py --tag boot --reps 100 --boot 199 --jobs 3 --methods gls_aic_h2,btJ_bt_boot
python wk13/code/run_wk13.py --tag boot --summary-only
python wk13/code/empirical_bt.py
```

同一检验已经移植到 `treasury-yield-curve-factor-stability` 仓库：`code/serial_robust.py::bt_gls_j_test`，命令 `python code/run.py serial-benchmark --method bt`、`python code/run.py serial-empirical --method bt`。
