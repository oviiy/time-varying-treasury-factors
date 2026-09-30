"""Build and execute wk4/treasury_curve_research_wk4.ipynb, a results notebook reading wk4/results/.

No Jupyter install is needed: the cells run in one namespace here, and their text, table and figure
outputs are written into the .ipynb (nbformat v4) so the notebook opens with results in place.
"""
import ast
import base64
import contextlib
import io
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("MPLBACKEND", "Agg")
import matplotlib.pyplot as plt  # noqa: E402

WK4 = Path(__file__).resolve().parents[1]
OUT = WK4 / "treasury_curve_research_wk4.ipynb"

CELLS = [
    ("md", """# Are fixed-loading factor models adequate for the U.S. Treasury curve? Week 4 results

Results notebook for the week-4 follow-up to the 24 September meeting. It **reads** the outputs in
`wk4/results/` and `wk4/figures/`; it does not recompute them (the full pipeline is `wk4/scripts/run_all.sh`,
about 6–7 hours). Talking points (中文 / English): `wk4/WK4_TALKING_POINTS_ZH_EN.md`.

1. Data sources and verification
2. Full-sample tests and bandwidth sensitivity on the accepted panels
3. The JKV 1970 vs 1980 puzzle
4. Multi-break sequential scan
5. Small-N size and power (Tables 3–4), and reconciling with the paper"""),
    ("code", """import json, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
warnings.filterwarnings("ignore")
WK4 = Path.cwd() if (Path.cwd() / "results").exists() else Path.cwd() / "wk4"
R, F = WK4 / "results", WK4 / "figures"
sys.path.insert(0, str(WK4 / "scripts"))
from wk4_common import load_jkv, load_treasury, load_treasury_cmt_long
pd.set_option("display.width", 160, "display.max_columns", 30)

def show_png(path, width=13):
    img = plt.imread(path)
    fig, ax = plt.subplots(figsize=(width, width * img.shape[0] / img.shape[1]))
    ax.imshow(img); ax.axis("off"); plt.tight_layout()"""),
    ("md", """## 1. Data sources and verification

Three sources: JKV (CRSP unsmoothed Fama–Bliss zero yields), the official Treasury par curve (treasury.gov, and the
same rates published by the Fed in H.15), and the Fed's GSW fitted curve (retired to a comparison role).
Zero and par yields are never pooled. Every coverage date was re-checked against the official sites."""),
    ("code", """panels = {"JKV Fama–Bliss (zero)": load_jkv(), "Treasury 1990–2026 (treasury.gov)": load_treasury(),
          "Treasury 1981–2026 (spliced)": load_treasury_cmt_long()}
pd.DataFrame([{"panel": k, "start": d.iloc[0].date(), "end": d.iloc[-1].date(), "T": y.shape[0], "N": y.shape[1]}
              for k, (d, y) in panels.items()])"""),
    ("code", """print((R / "data_verification.txt").read_text())"""),
    ("code", """fig, ax = plt.subplots(figsize=(12, 3.6))
for (name, (d, y)), col in zip(panels.items(), (16, 7, 7)):
    ax.plot(d, y[:, col], lw=1, label=name)
ax.set(title="10-year yield in each panel (%)", ylabel="%"); ax.legend(frameon=False); plt.tight_layout()"""),
    ("md", """## 2. Full-sample tests (d = 3, 4, 5; 9,999 bootstrap draws)

Both Treasury panels reject fixed loadings at every rank; JKV rejects only d = 3 (see Section 3 for why d = 4 does
not reject). With N = 8, d = 5 is a flexible fit and is read with caution."""),
    ("code", """h = pd.read_csv(R / "headline_tests.csv")
h[["panel", "T", "N", "d", "J", "critical_99", "p", "reject_1pct"]]"""),
    ("md", """### 2b. Bandwidth sensitivity on the accepted data

Last week's bandwidth check, redone on JKV and Treasury 1981–2026: h scaled by 0.5–2.0, each setting with its own
9,999-draw bootstrap. Entries are add-one p-values; reject when p < 0.01."""),
    ("code", """bw = pd.read_csv(R / "robust_bandwidth.csv")
bw.pivot_table(index=["panel", "d"], columns="h_mult", values="p").round(4)"""),
    ("code", """bw.pivot_table(index=["panel", "d"], columns="h_mult", values=["J", "critical_99"]).round(1)"""),
    ("md", """## 3. The JKV puzzle: 1970–2009 does not reject d = 4, 1980–2009 does

Bandwidth and scaling controls do not remove the 1980 rejection. The start-year sweep shows J / critical crossing 1
at a 1977 start. Mechanism: 1970–76 (18% of months) carries 30% of the fixed-model residual sum of squares; the
bootstrap turns that misfit into null noise (null median J 61 vs 20), so the full-sample test loses power."""),
    ("code", """pd.read_csv(R / "jkv_puzzle_controls.csv")[["spec", "T", "Th_months", "J", "critical_99", "null_median", "p", "reject"]].round(4)"""),
    ("code", """sw = pd.read_csv(R / "jkv_puzzle_sweep.csv")
sw["J/crit"] = (sw.J / sw.critical_99).round(2)
sw.pivot(index="start_year", columns="d", values=["J/crit", "p"])"""),
    ("code", """show_png(F / "jkv_puzzle.png")"""),
    ("md", """## 4. Multi-break sequential scan

Grow the window from each segment's start (minimum 100 months); the first month whose inclusion rejects at 1% is a
break; restart there. EDGE = the segment rejects at its first window, so the date is only a window edge. A p-value
is itself simulated (s.e. about 0.001 near 0.01 at 9,999 draws), so breaks with p between 0.008 and 0.01 are borderline (±1 month)."""),
    ("code", """rows = []
for ds in ("jkv", "treasury_cmt", "treasury"):
    for d in (3, 4, 5):
        for g in json.loads((R / f"multibreak_{ds}_d{d}.json").read_text())["segments"]:
            last = g["trajectory"][-1]
            rows.append({"panel": ds, "d": d, "segment_start": g["start_date"][:7],
                         "break": (g["break_date"] or "—")[:7],
                         "type": "EDGE" if g["rejected_at_min_window"] else ("real" if g["break_date"] else "no break"),
                         "J": round(last["J"], 1), "crit99": round(last["critical_99"], 1), "p": last["p"]})
pd.DataFrame(rows)"""),
    ("code", """real = pd.DataFrame(rows).query("type == 'real'").copy()
real["borderline (0.008 < p < 0.01)"] = real.p > 0.008
real[["panel", "d", "segment_start", "break", "J", "crit99", "p", "borderline (0.008 < p < 0.01)"]]"""),
    ("code", """show_png(F / "multibreak_jkv.png", 12)"""),
    ("code", """show_png(F / "multibreak_treasury_cmt.png", 12)"""),
    ("code", """show_png(F / "multibreak_treasury.png", 12)  # treasury.gov par, 1990-2026"""),
    ("code", """show_png(F / "multibreak_jkv_mw60.png", 12)  # JKV d = 3 with a 60-month minimum window"""),
    ("md", """## 5. Small-N size and power (Tables 3–4 of Su & Wang, 2017)

Paper DGPs 1–7, true R = 2, 500 replications, B = 199, one loading draw per cell. Rejection rates in % at the 5% level."""),
    ("code", """sim = pd.read_csv(R / "sim_size_power.csv", dtype={"dgp": str})
rate = sim.groupby(["dgp", "N", "T"])[["rej01", "rej05", "rej10"]].mean().mul(100).round(1).reset_index()
size = rate[rate.dgp.isin(["1", "2", "3"])]
size[size.N <= 20].pivot_table(index=["dgp", "T"], columns="N", values="rej05")"""),
    ("code", """show_png(F / "size_vs_N.png", 11)"""),
    ("code", """print("Our sample sizes, short T = 60 windows and the paper benchmark (size):")
size[(size.N == 100) | size["T"].isin([60, 480])][["dgp", "N", "T", "rej05", "rej01"]]"""),
    ("code", """power = rate[~rate.dgp.isin(["1", "2", "3"])]
power[(power["T"] == 200) & (power.N <= 20)].pivot_table(index="dgp", columns="N", values="rej05")"""),
    ("code", """print("Power at our sample sizes and at T = 60 (b = 1):")
power[power["T"].isin([60, 480, 540])].pivot_table(index="dgp", columns=["N", "T"], values="rej05")"""),
    ("code", """ld = pd.read_csv(R / "sim_loading_draws.csv", dtype={"dgp": str})
print("T = 100: rejection (%) under five independent loading draws")
ld.groupby(["dgp", "N", "T", "draw"]).rej05.mean().mul(100).round(1).unstack("draw")"""),
    ("md", """### Reconciling with the paper and the MATLAB code

At the paper's benchmark (DGP 1, N = T = 100) our size is 0.6% against the paper's 6.4%, while power matches. Switching
each of five implementation choices to the MATLAB reference, alone or together, does not close the gap, so the paper's
printed formulas are kept throughout. The one untested difference is IC-based selection of R."""),
    ("code", """dg = pd.read_csv(R / "diag_matlab_alignment.csv", dtype={"dgp": str})
order = ["ours", "stat", "restandardize", "cov", "h_rule", "boundary", "stat+restandardize+cov+h_rule+boundary"]
dg.groupby(["config", "N", "T"]).rej05.mean().mul(100).round(1).unstack(["N", "T"]).reindex(order)"""),
    ("code", """null = sim[sim.dgp == "1"]
pd.DataFrame([{"N": n, "T": t, "true null 95% quantile of J": round(float(np.quantile(g.J, .95)), 2),
               "mean bootstrap 95% critical value": round(float(g.q95.mean()), 2)}
              for (n, t), g in null.groupby(["N", "T"]) if (n, t) in {(100, 100), (17, 480), (17, 200)}])"""),
    ("md", """## Reproduce

From `wk4/scripts/`: `zsh run_all.sh` (everything, about 6–7 hours) or `zsh run_all.sh --skip-sim` (reuse the simulation
CSVs). Tests: `for t in ../tests/test_*.py; do python3 $t; done`. This notebook: `python3 build_notebook.py`."""),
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
    for num in plt.get_fignums():
        png = io.BytesIO()
        plt.figure(num).savefig(png, format="png", dpi=100, bbox_inches="tight")
        outputs.append({"output_type": "display_data", "metadata": {},
                        "data": {"image/png": base64.b64encode(png.getvalue()).decode(), "text/plain": ["<Figure>"]}})
    plt.close("all")
    if value is not None:
        data = {"text/plain": src(repr(value))}
        if hasattr(value, "to_html"):
            data["text/html"] = src(value.to_html())
        outputs.append({"output_type": "execute_result", "execution_count": None, "metadata": {}, "data": data})
    return outputs


def main():
    os.chdir(WK4)
    sys.path.insert(0, str(WK4 / "scripts"))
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
