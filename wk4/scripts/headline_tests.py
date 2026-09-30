"""Full-sample fixed-loading tests (d = 3, 4, 5; 9,999 draws) on the week-4 panels."""
import pandas as pd

from wk4_common import WK4, load_jkv, load_treasury, load_treasury_cmt_long, run_test

PANELS = {"JKV 1970-2009": load_jkv, "Treasury CMT (H.15) 1981-09-2026-08": load_treasury_cmt_long,
          "Treasury par 1990-2026": load_treasury}
rows = []
for i, (label, loader) in enumerate(PANELS.items()):
    dates, y = loader()
    for rank in (3, 4, 5):
        obs, _, _ = run_test(y, rank, 9999, seed=88_000_000 + i * 10 + rank)
        rows.append({"panel": label, "T": len(y), "N": y.shape[1], "d": rank, "Th_months": round(obs["Th_months"], 1),
                     "J": round(obs["J"], 2), "critical_99": round(obs["critical_99"], 2),
                     "p": obs["bootstrap_p_add_one"], "reject_1pct": obs["reject_1pct"],
                     "resid_lag1_median": round(obs["local_residual_lag1_median"], 2)})
        print(rows[-1], flush=True)
pd.DataFrame(rows).to_csv(WK4 / "results/headline_tests.csv", index=False)
