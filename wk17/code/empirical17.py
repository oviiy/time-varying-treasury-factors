"""wk17 empirical: PSY (original, simulated CV) and layered extensions on the 15 Treasury samples (raw yield
levels, no demeaning, as in PSY), merged with wk16 Su-Wang J and BT-GLS J-hat bootstrap p-values."""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, os.environ.get("WK15_CODE", "/mnt/project-files/wk15/code"))
import numpy as np, pandas as pd
from scipy.stats import norm
import empirical_data as ed, psy, psyx

OUT = HERE.parent / "results"
B = 999
rows, nulls = [], {}
for name, (pan, a, b) in ed.SAMPLES.items():
    x = ed.window(ed.panels()[pan], a + "-01-01", b)
    T, N = x.shape
    for r in (3, 4):
        if (T, N, r) not in nulls:
            nulls[(T, N, r)] = psy.simulated_cv(T, N, r, B, seed=2025 + r)
        d = psyx.all_stats(x, r)
        E = psy.residuals(x, r)
        rho1 = np.median([np.corrcoef(E[:-1, i], E[1:, i])[0, 1] for i in range(N)])
        eb = E.sum(1); rho_bar = np.corrcoef(eb[:-1], eb[1:])[0, 1]
        rows.append(dict(sample=name, T=T, N=N, r=r, rho1_med=rho1, rho1_avgresid=rho_bar,
                         PSY0=d["PSY0"], p_PSY0_sim=(1 + np.sum(nulls[(T, N, r)] >= d["PSY0"])) / (1 + B),
                         p_PSY0_norm=1 - norm.cdf(d["PSY0"]), PSYG=d["PSYG"], p_PSYG=1 - norm.cdf(d["PSYG"]),
                         PSYGT=d["PSYGT"], p_PSYGT=1 - norm.cdf(d["PSYGT"])))
        print(name, r, {k: round(v, 3) for k, v in rows[-1].items() if isinstance(v, float)}, flush=True)
df = pd.DataFrame(rows)
gls = pd.read_csv(os.environ.get("WK16_EMP", "/mnt/project-files/wk16/data/results/empirical_gls.csv"))
gls = gls[(gls.lag == "aic6") & (gls.hmult == 2)][["sample", "r", "SW_J", "Jc", "pboot_Jc"]]
df = df.merge(gls, on=["sample", "r"], how="left")
df.to_csv(OUT / "empirical17.csv", index=False)
print(df.round(3).to_string())
