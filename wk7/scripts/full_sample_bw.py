"""Week 7: does the full-sample test change when it uses a smaller effective bandwidth, like the scan's windows do?
Full-sample test (9,999 draws) at d = 3, 4, 5 with Silverman (T*h ~ 71 months, the wk4-6 result) and fixed T*h of
36, 24 and 12 months. Writes results/full_sample_bw.csv."""
from wk4_common import WK4, load_jkv, load_treasury_cmt_long, run_test
import pandas as pd

rows = []
for name, loader in (("JKV 1970-2009", load_jkv), ("Treasury 1981-2026", load_treasury_cmt_long)):
    _, y = loader()
    T = len(y)
    for d in (3, 4, 5):
        for label, h in (("silverman", None), ("Th=36", 36 / T), ("Th=24", 24 / T), ("Th=12", 12 / T)):
            obs, _, _ = run_test(y, d, 9999, 20261013 + d, h=h)
            rows.append({"data": name, "d": d, "bandwidth": label, "Th_months": round(obs["Th_months"], 1), "J": obs["J"],
                         "critical_99": obs["critical_99"], "p": obs["bootstrap_p_add_one"],
                         "reject_1pct": obs["bootstrap_p_add_one"] < 0.01})
            print(rows[-1], flush=True)
pd.DataFrame(rows).to_csv(WK4 / "results/full_sample_bw.csv", index=False)
