"""Build and execute wk5/treasury_curve_research_wk5.ipynb, a results notebook that reads wk5/results/.

No Jupyter install is needed: the cells run in one namespace here, and their outputs are written into the .ipynb
(nbformat v4) so the notebook opens with results in place. Tables only; the charts live in the deck.
"""
import ast
import contextlib
import io
import json
import os
import sys
from pathlib import Path

WK5 = Path(__file__).resolve().parents[1]
OUT = WK5 / "treasury_curve_research_wk5.ipynb"

CELLS = [
    ("md", """# Are fixed-loading factor models adequate for the U.S. Treasury curve? Results notebook

Reads the outputs in `wk5/results/`; it does not recompute them (full pipeline: `wk5/scripts/run_all.sh`, about
5 hours). Deck: `wk5/treasury_pca.pptx`. Talking points (中文 / English): `wk5/WK5_TALKING_POINTS_ZH_EN.md`.

1. Full-sample tests, sub-periods and bandwidth
2. What a rejection looks like, and the 1970s
3. Break scan (60-month windows, retreat, 60-month restart) and candidate events
4. Small-N simulations with the printed bootstrap
5. Replicating the paper: the code's bootstrap, Table 3, DGP 3
6. Which bootstrap for our data"""),
    ("code", """import json, sys, glob, warnings
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
W = Path.cwd() if (Path.cwd() / "results").exists() else Path.cwd() / "wk5"
R = W / "results"
sys.path.insert(0, str(W / "scripts"))
pd.set_option("display.width", 160, "display.max_columns", 30)"""),
    ("md", """## 1. Full-sample tests, sub-periods and bandwidth

Full-sample tests on JKV (1970–2009, N = 17) and the two Treasury panels (N = 8), 9,999 bootstrap draws."""),
    ("code", """pd.read_csv(R / "headline_tests.csv")[["panel", "d", "J", "critical_99", "p", "reject_1pct"]].round(4)"""),
    ("md", "The same test on eight sub-periods (each a separate test with its own bandwidth, 1,999 draws): J / 99% critical."),
    ("code", """pr = pd.read_csv(R / "period_replication.csv")
pr.assign(ratio=pr.J / pr.critical_99).pivot(index="d", columns="period", values="ratio").round(2)"""),
    ("code", """rb = pd.read_csv(R / "robust_bandwidth.csv")
rb.pivot_table(index=["panel", "d"], columns="h_mult", values="p").round(4)"""),
    ("md", """## 2. What a rejection looks like, and the 1970s

RMS fit error (bp) of the fixed and the local three-factor fit on four JKV dates."""),
    ("code", """fc = pd.read_csv(R / "jkv_fit_curves.csv")
fc.groupby("date").apply(lambda g: pd.Series({"fixed_bp": 100 * np.sqrt(((g.observed - g.fixed) ** 2).mean()),
                                              "local_bp": 100 * np.sqrt(((g.observed - g.local) ** 2).mean())})).round(1)"""),
    ("md", "JKV, d = 4: J / 99% critical by sample start year (all samples end 2009-12), and where the fixed model's misfit sits."),
    ("code", """sw = pd.read_csv(R / "jkv_puzzle_sweep.csv")
sw.assign(ratio=sw.J / sw.critical_99).pivot(index="start_year", columns="d", values="ratio").round(2).T"""),
    ("code", """pd.read_csv(R / "jkv_1970s_shares.csv").round(3)"""),
    ("code", """pd.concat([pd.read_csv(R / "jkv_1970s_null_obs.csv").set_index("sample"),
           pd.read_csv(R / "jkv_puzzle_controls.csv").set_index("spec")[["J", "critical_99", "null_median", "p"]]]).round(4)"""),
    ("md", """## 3. Break scan

Break dates (d = 3, 4, 5). Main scan: 60-month windows, retreat, 60-month restart. Also shown: a 12-month restart (with
a 60- or 100-month first window) and the earlier rule (100-month windows, no retreat). `edge` = breaks with no credible date."""),
    ("code", """rows = []
for ds in ("jkv", "treasury_cmt", "treasury"):
    for d in (3, 4, 5):
        for suf, rule in (("_mw60_restart60", "60 -> 60, retreat (main)"), ("_mw60_restart12", "60 -> 12, retreat"), ("_mw100_restart12", "100 -> 12, retreat"), ("", "100 -> 100, no retreat")):
            segs = json.loads((R / f"multibreak_{ds}_d{d}{suf}.json").read_text())["segments"]
            dated = [g["break_date"][:7] for g in segs if g["break_date"] and not g["rejected_at_min_window"]]
            rows.append({"panel": ds, "d": d, "rule": rule, "n_breaks": len(dated),
                         "edge": sum(g["rejected_at_min_window"] for g in segs), "breaks": " ".join(dated)})
scan = pd.DataFrame(rows)
scan.pivot_table(index=["panel", "d"], columns="rule", values="n_breaks")"""),
    ("code", """scan[scan.rule.str.contains("main")][["panel", "d", "breaks"]]"""),
    ("code", """print("edge breaks:", scan.groupby("rule").edge.sum().to_dict())"""),
    ("code", """ev = pd.read_csv(R / "wk5_break_events.csv")
ev[ev.d == 4]"""),
    ("md", """## 4. Small-N simulations with the printed (covariance) bootstrap

Rejection rates (%) at the 5% level, 500 replications, B = 199, true R = 2 (Su–Wang DGPs, paper numbering)."""),
    ("code", """sim = pd.read_csv(R / "sim_size_power.csv", dtype={"dgp": str})
g = sim.groupby(["dgp", "N", "T"]).rej05.mean().mul(100).round(1).reset_index()
g[g.dgp.isin(["1", "2", "3"])].pivot_table(index=["dgp", "T"], columns="N", values="rej05")"""),
    ("code", """g[g.dgp.str.contains("b") & (g["T"].isin([200, 480, 540]))].pivot_table(index="dgp", columns=["N", "T"], values="rej05")"""),
    ("md", """## 5. Replicating the paper with the code's bootstrap

The released `MultiNormal.m` keeps a diagonal square root whenever Cholesky succeeds, and the bootstrap adds a ridge,
so the code draws independent errors (diagonal bootstrap) and re-standardizes each draw. Rerun that way
(`matlab_eff`, 300 replications, B = 99) against the paper's J_h1. DGP 3 is shown twice: as the code generates it
("3c", whose errors also pass through MultiNormal and come out independent) and with real cross-correlation ("3")."""),
    ("code", """import wk5_code_tables as ct
code = ct.load_code()
rows = []
for (d, n, t), (p5, p10) in ct.PAPER_T3.items():
    for sim_, lab in ((d, "paper DGP"), ("3c", "as coded")) if d == "3" else ((d, "paper DGP"),):
        c5, reps = ct._get(code, sim_, n, t, "rej05"); c10, _ = ct._get(code, sim_, n, t, "rej10")
        rows.append({"dgp": d, "sim": lab, "N": n, "T": t, "paper_5": p5, "code_5": c5, "agree_5": ct._agree(p5, c5, reps, 5),
                     "paper_10": p10, "code_10": c10, "agree_10": ct._agree(p10, c10, reps, 10)})
t3 = pd.DataFrame(rows).round(1)
t3"""),
    ("code", """ok = t3[(t3.dgp != "3") | (t3.sim == "as coded")]
print("Table 3 cells within 2 s.e. of the paper:", int(ok.agree_5.sum() + ok.agree_10.sum()), "of", 2 * len(ok))
pd.DataFrame([{"dgp": d, "paper_5": p[0], "code_5": ct._get(code, d, 100, 100)[0]} for d, p in ct.PAPER_T4.items()]).round(1)"""),
    ("md", "The same code's bootstrap at small N and at our sample sizes (size should be 5%):"),
    ("code", """code[code.dgp.isin(["1", "2", "3"])].pivot_table(index=["dgp", "T"], columns="N", values="rej05").round(1)"""),
    ("md", """## 6. Which bootstrap for our data

Printed covariance bootstrap (ours) vs the diagonal one at our sample sizes, 500 replications, B = 199."""),
    ("code", """f = glob.glob(str(R / "diag5_bootstrap_errors_1_17_480*rep5000*.csv"))[0]
d = pd.read_csv(f, dtype={"dgp": str})
d.groupby(["dgp", "N", "T", "config"]).rej05.mean().mul(100).round(1).unstack("config")"""),
]


def src(text):
    lines = text.split("\n")
    return [l + "\n" for l in lines[:-1]] + [lines[-1]]


def run_code(code, ns):
    outputs = []
    tree = ast.parse(code)
    last = tree.body.pop() if tree.body and isinstance(tree.body[-1], ast.Expr) else None
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(compile(tree, "<cell>", "exec"), ns)
        value = eval(compile(ast.Expression(last.value), "<cell>", "eval"), ns) if last else None
    if buf.getvalue():
        outputs.append({"output_type": "stream", "name": "stdout", "text": src(buf.getvalue().rstrip("\n") + "\n")})
    if value is not None:
        data = {"text/plain": src(repr(value))}
        if hasattr(value, "to_html"):
            data["text/html"] = src(value.to_html())
        outputs.append({"output_type": "execute_result", "execution_count": None, "metadata": {}, "data": data})
    return outputs


def main():
    os.chdir(WK5)
    sys.path.insert(0, str(WK5 / "scripts"))
    ns, cells, count = {"__name__": "__main__"}, [], 0
    for kind, text in CELLS:
        if kind == "md":
            cells.append({"cell_type": "markdown", "metadata": {}, "source": src(text)})
            continue
        count += 1
        outs = run_code(text, ns)
        for o in outs:
            if o["output_type"] == "execute_result":
                o["execution_count"] = count
        cells.append({"cell_type": "code", "execution_count": count, "metadata": {}, "outputs": outs, "source": src(text)})
    nb = {"cells": cells, "nbformat": 4, "nbformat_minor": 5,
          "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                       "language_info": {"name": "python"}}}
    OUT.write_text(json.dumps(nb, indent=1, ensure_ascii=False))
    print(f"wrote {OUT.name}: {len(cells)} cells, {count} executed")


if __name__ == "__main__":
    main()
