"""Real data: BT-GLS Su-Wang J (asymptotic and wild bootstrap, B=999) next to the current
sieve-AR GLS-J p-values, same samples / AIC order (pmax 6 and 12) / h x2 as Claude/code/empirical.py."""
import os
for v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = "1"
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "Claude" / "code")]
import pandas as pd
from empirical_data import SAMPLES
import bt_gls_suwang as bt

rows = []
for name, x in SAMPLES.items():
    for r in (3, 4):
        for pmax in (6, 12):
            row = dict(sample=name, T=len(x), N=x.shape[1], rank=r, pmax=pmax)
            for fac in ("pca", "bt"):
                a = bt.test_bt(x, r, 0, 0, pmax=pmax, factors=fac, asymptotic=True)
                row[f"J_{fac}"] = a["stat"]; row[f"p_asy_{fac}"] = a["p_lb"]; row["ar_order"] = a["p_ar"]
            b = bt.test_bt(x, r, 999, 20261126 + r, pmax=pmax, factors="bt", early=False)
            row["p_boot_bt"] = b["p_lb"]
            rows.append(row)
            print(row, flush=True)
pd.DataFrame(rows).to_csv(HERE.parent / "results" / "empirical_bt.csv", index=False, float_format="%.4f")
print("DONE")
