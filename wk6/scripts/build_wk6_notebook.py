"""Build and execute wk6/treasury_curve_research_wk6.ipynb: the week-5 results notebook plus the week-6 sections.

Sections 1-6 are the week-5 notebook unchanged, reading wk5/results/; sections 7-8 read wk6/results/ (the break-scan
robustness grid and the planted-break simulation). Cells run here and their outputs are written into the .ipynb, so it
opens with results in place. Tables only; the charts live in the deck.

Usage: python3 build_wk6_notebook.py
"""
import json
import os
import sys
from pathlib import Path

import build_notebook as nb5

WK6 = Path(__file__).resolve().parents[1]
OUT = WK6 / "treasury_curve_research_wk6.ipynb"

INTRO = ("md", """# Are fixed-loading factor models adequate for the U.S. Treasury curve? Results notebook (week 6)

Reads saved outputs; it does not recompute them. Sections 1–6 read `wk5/results/` (pipeline: `wk5/scripts/run_all.sh`);
sections 7–8 are new this week and read `wk6/results/` (pipeline: `wk6/scripts/run_all.sh`). Deck: `wk6/treasury_pca.pptx`.
Talking points (中文 / English): `wk6/WK6_TALKING_POINTS_ZH_EN.md`. Plan and results log: `wk6/docs/WK6_WORK_PLAN_ZH_EN.md`.

1. Full-sample tests, sub-periods and bandwidth
2. What a rejection looks like, and the 1970s
3. Break scan (60-month windows, retreat, 60-month restart) and candidate events
4. Small-N simulations with the printed bootstrap
5. Replicating the paper: the code's bootstrap, Table 3, DGP 3
6. Which bootstrap for our data
7. **Week 6:** break-scan robustness grid (first window × restart window, α = 1%)
8. **Week 6:** a planted 3 → 4 factor break in fake data""")

SETUP = ("code", """import json, sys, glob, warnings
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
ROOT = next(p for p in (Path.cwd(), *Path.cwd().parents) if (p / "wk5" / "results").exists())
R, R6 = ROOT / "wk5" / "results", ROOT / "wk6" / "results"   # week-5 outputs; week-6 outputs
sys.path.insert(0, str(ROOT / "wk6" / "scripts"))
pd.set_option("display.width", 160, "display.max_columns", 30)""")

WEEK6 = [
    ("md", """## 7. Week 6: break-scan robustness grid

Every scan is at α = 1% (add-one bootstrap p < 0.01, 999-draw screen, 9,999-draw confirmation) — the week-5 scans were
too. 32 settings: first window 24, 36, 60, 100 months × restart window 12, 24, 36, 60 months, for JKV (1970–2009) and
Treasury CMT (1981–2026) at d = 3, 4, 5. Number of breaks:"""),
    ("code", """cfg = pd.read_csv(R6 / "grid_configs.csv").fillna("")
cfg.pivot_table(index=["dataset", "d", "mw"], columns="restart", values="n_breaks")"""),
    ("md", """The first window hardly matters; the restart window sets the count. Does a break found with a 60-month restart (first
window 60) also appear with the other restarts (within ±3 months)? A break found under all four is called robust."""),
    ("code", """def months(s): return [pd.Period(x, "M") for x in s.split()]
rows = []
for (ds, d), g in cfg[cfg.mw == 60].groupby(["dataset", "d"]):
    b = {r.restart: months(r.breaks) for r in g.itertuples()}
    for x in b[60]:
        hits = [rs for rs in (12, 24, 36, 60) if any(abs((x - y).n) <= 3 for y in b[rs])]
        rows.append({"dataset": ds, "d": d, "break (restart 60)": str(x), "also found with restart": hits,
                     "robust": len(hits) == 4})
rob = pd.DataFrame(rows)
rob"""),
    ("code", """print("robust d = 4 breaks:", rob[(rob.d == 4) & rob.robust][["dataset", "break (restart 60)"]].values.tolist())"""),
    ("md", """## 8. Week 6: a planted 3 → 4 factor break

Fake JKV-shaped curves (17 maturities): loadings from a PCA of the real panel (3 factors for months 1–240, 4 for
241–480), AR(1) factors with real-data persistence and shock size, plus i.i.d. maturity noise sized like the real fit
residual. Same scan as the real data (α = 1%, 60-month first and restart windows). 199-draw screens, no confirmation.

Setups: `break` (planted break at month 240), `null3` / `null4` (3 or 4 factors throughout, no break), `same4` (the
planted break with equal noise in both halves). Share of replications with any break, and when the first break comes:"""),
    ("code", """def load(setup, tag=""):
    return json.loads((R6 / "sim_planted_break.json").read_text())[f"{setup}_f0.5_mw60_restart60{tag}_quick"]
runs = {"break": load("break"), "same4": load("break", "_same4"), "null3": load("null3"), "null4": load("null4")}
rows = []
for name, res in runs.items():
    bm = res["true_break"] if name in ("break", "same4") else None
    for d in (3, 4):
        br = [r[f"d{d}"] for r in res["reps"]]
        row = {"setup": name, "d": d, "reps": len(br), "any break": np.mean([len(b) > 0 for b in br]),
               "mean # breaks": np.mean([len(b) for b in br])}
        if bm:
            first = [min((x for x in b if x >= bm - 12), default=None) for b in br]
            hit = [x - bm for x in first if x is not None]
            row.update({"false break before truth-12": np.mean([any(x < bm - 12 for x in b) for b in br]),
                        "found after truth": len(hit) / len(br), "median lag (months)": np.median(hit) if hit else np.nan})
        rows.append(row)
pd.DataFrame(rows).round(2)"""),
    ("md", """Reading: with no break, false alarms are 3% (null3, d = 3) and 5% (null4, d = 4). The planted break is found in every
replication at d = 3, a median 33 months late (21 with equal noise). d = 4 rejects in 99% of `break` runs but only 8%
of `same4` runs: the jump in noise variance at the break, not the loadings, triggers it.

Why the noise: without it each half is exactly rank 3 or 4 and the residuals are rounding error. One 120-month
three-factor window, J with and without noise:"""),
    ("code", """from wk4_common import load_jkv, run_test
from sim_regime_break import make_model, simulate_curve
_, y = load_jkv()
model = make_model(y)
x, _ = simulate_curve(model, 240, "null3", None, np.random.default_rng(1), resid="none")
rng = np.random.default_rng(2)
out = []
for noise in (0.0, 0.02, 0.1):
    obs, _, _ = run_test(x[:120] + noise * rng.standard_normal(x[:120].shape), 3, 199, 5)
    out.append({"noise s.d. (pp)": noise, "J": obs["J"], "p": obs["bootstrap_p_add_one"],
                "local residual MSE": obs["local_residual_mse"]})
pd.DataFrame(out)"""),
]

# section 5's helper module reads its results folder from wk4_common (now wk6); point it back at wk5's outputs
OLD = [(k, t.replace("import wk5_code_tables as ct\n", "import wk5_code_tables as ct\nct.R = R\n")) for k, t in nb5.CELLS[2:]]
assert sum("ct.R = R" in t for _, t in OLD) == 1
CELLS = [INTRO, SETUP] + OLD + WEEK6


def main():
    os.chdir(WK6)
    sys.path.insert(0, str(WK6 / "scripts"))
    ns, cells, count = {"__name__": "__main__"}, [], 0
    for kind, text in CELLS:
        if kind == "md":
            cells.append({"cell_type": "markdown", "metadata": {}, "source": nb5.src(text)})
            continue
        count += 1
        outs = nb5.run_code(text, ns)
        for o in outs:
            if o["output_type"] == "execute_result":
                o["execution_count"] = count
        cells.append({"cell_type": "code", "execution_count": count, "metadata": {}, "outputs": outs,
                      "source": nb5.src(text)})
    nb = {"cells": cells, "nbformat": 4, "nbformat_minor": 5,
          "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                       "language_info": {"name": "python"}}}
    OUT.write_text(json.dumps(nb, indent=1, ensure_ascii=False))
    print(f"wrote {OUT.name}: {len(cells)} cells, {count} executed")


if __name__ == "__main__":
    main()
