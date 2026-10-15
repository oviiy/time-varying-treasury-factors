"""Build and execute wk7/treasury_curve_research_wk7.ipynb: the week-6 results notebook plus the week-7 sections.

Sections 1-8 are the week-6 notebook unchanged (they read wk5/results/ and wk6/results/ and import wk6/scripts);
sections 9-12 read wk7/results/ only, as tables, and import nothing from wk7/scripts. Keep it that way: wk6/scripts and
wk7/scripts both hold sim_regime_break.py and wk4_common.py, and the week-6 cells must get the week-6 versions (the wk7
make_model defaults to the Svensson design). Cells run here and their outputs are written into the .ipynb.

Usage: python3 build_wk7_notebook.py
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WK7 = ROOT / "wk7"
sys.path.insert(0, str(ROOT / "wk6" / "scripts"))  # week-6 modules only, see the docstring
import build_wk6_notebook as nb6  # noqa: E402
import build_notebook as nb5  # noqa: E402

OUT = WK7 / "treasury_curve_research_wk7.ipynb"

INTRO = ("md", """# Are fixed-loading factor models adequate for the U.S. Treasury curve? Results notebook (week 7)

Reads saved outputs; it does not recompute them. Sections 1–6 read `wk5/results/`, sections 7–8 `wk6/results/`;
sections 9–12 are new this week and read `wk7/results/` (scripts in `wk7/scripts/`; the acceptance check
`check_runs.py` passes on all of them). Deck: `wk7/treasury_pca.pptx`. Talking points (中文 / English):
`wk7/WK7_TALKING_POINTS_ZH_EN.md`. Plan: `wk7/docs/WK7_WORK_PLAN_ZH_EN.md`.

1. Full-sample tests, sub-periods and bandwidth
2. What a rejection looks like, and the 1970s
3. Break scan (60-month windows, retreat, 60-month restart) and candidate events
4. Small-N simulations with the printed bootstrap
5. Replicating the paper: the code's bootstrap, Table 3, DGP 3
6. Which bootstrap for our data
7. Week 6: break-scan robustness grid (first window × restart window, α = 1%)
8. Week 6: a planted 3 → 4 factor break in fake data (PCA loadings)
9. **Week 7:** the scan's bandwidth, window by window
10. **Week 7:** the full-sample test at four bandwidths
11. **Week 7 (extra check):** real-data breaks under 0.5× and 1.5× Silverman
12. **Week 7:** Svensson fake data with the real-data test; the extra bandwidth comparison""")

SETUP7 = ("code", """R7 = ROOT / "wk7" / "results"   # week-7 outputs (tables only; no wk7 modules are imported here)""")

WEEK7 = [
    ("md", """## 9. Week 7: the scan's bandwidth, window by window

Silverman's rule in `tool/su_wang_monthly.py`: h = 2.35/√12 · T^(−1/5) · N^(−1/10), with T the length of the data passed
in. The scan passes each window, so each window gets its own h. Effective bandwidth T·h (months each side) over every
window test of the week-6 grid, by window length:"""),
    ("code", """aud = pd.read_csv(R7 / "bandwidth_audit.csv")
print(f"window tests: {aud['count'].sum():,}; T·h from {aud['min'].min():.1f} to {aud['max'].max():.1f} months")
aud"""),
    ("code", """th = lambda t, n: t * (2.35 / np.sqrt(12)) * t ** -.2 * n ** -.1
pd.DataFrame({"T (months)": [60, 120, 240, 480], "T·h, JKV (N = 17)": [th(t, 17) for t in (60, 120, 240, 480)],
              "T·h, Treasury (N = 8)": [th(t, 8) for t in (60, 120, 240, 480)]}).round(1)"""),
    ("md", """The full sample's 71 months (JKV) is never used inside the scan. No code change was needed.

## 10. Week 7: the full-sample test at four bandwidths

Each test with its own 9,999-draw bootstrap; reject when the add-one p < 0.01. `silverman` is the rule used so far
(T·h ≈ 71 months for JKV, 84 for Treasury)."""),
    ("code", """fs = pd.read_csv(R7 / "full_sample_bw.csv")
fs.pivot_table(index=["data", "d"], columns="bandwidth", values="p")[["silverman", "Th=36", "Th=24", "Th=12"]]"""),
    ("md", """JKV d = 4 rejects once T·h is 24 months or less (borderline at 36: p = 0.011, cf. appendix A6's 0.0095 at 0.5× h);
Treasury rejects at every bandwidth. The full test's size at narrow bandwidths has not been simulated. Section 12 shows the
scan's chance breaks are only 4–5% at the true rank with no break (full test 0–1%), too rare to explain the gap alone:
the main reason is the full sample's much wider bandwidth.

## 11. Week 7 (extra check, deck appendix A13): real-data breaks under three bandwidths

60/60 scan at α = 1% (999 + 9,999 draws). `silverman` is the week-6 scan; `scale0.5` and `scale1.5` use 0.5× and 1.5×
the Silverman h of each window (capped at 0.5, where the kernel's boundary correction stops normalising). An earlier
comparison with a fixed T·h of 36 months and a fixed h = 0.149 was withdrawn: the first puts h above 0.5 in short windows,
the second is barely different from Silverman (`wk7/results/superseded_bw_rules/`). `in_all_three`: the date is within
±3 months of a break under both other rules."""),
    ("code", """bwc = pd.read_csv(R7 / "bw_compare.csv")
bwc.groupby(["data", "d", "rule"])["break"].apply(lambda s: " ".join(s)).unstack("rule")[["silverman", "scale0.5", "scale1.5"]]"""),
    ("code", """print("breaks found under all three rules (±3 months):", int(bwc["in_all_three"].sum()))"""),
    ("md", """## 12. Week 7: Svensson fake data with the real-data test

Design: Nelson–Siegel loadings (λ1 = 0.0636 per month, fitted on JKV 1970–2009) for months 1–240, Nelson–Siegel–Svensson
after (the same λ1, λ2 = 0.0359 fitted with λ1 fixed, so the first three loadings are identical and three factors are
nested in four). AR(1) factors (as the advisor specified on 6 October) and residual noise from the real fits. 100
replications per setup. Rows `Silverman`: exactly the real-data scan test (999-draw screen, 9,999-draw confirmation,
add-one p < 1%), as the advisor asked ("the same detection method", compared against 1%), plus the full-sample test in
every replication (999 draws). Rows marked `(199 draws)`: the extra bandwidth check (deck appendix A12), 199-draw screens
without confirmation, so each window is tested at 0.5% (no draw may exceed J); compare them only with each other.
Rows `wk6 PCA` are week 6's fake data, summarised the same way. `median_lag_all` is week 6's delay definition (first
break at or after truth − 12, no cap); `found_within_36m` and `median_lag_36m` cap it at 36 months."""),
    ("code", """sim = pd.read_csv(R7 / "sim_summary.csv")
sim.round(2)"""),
    ("md", """Extra bandwidth check (appendix A12, 199-draw runs): false alarms at the true rank and the planted break, by rule."""),
    ("code", """pick = lambda setup, d, col: sim[(sim.setup == setup) & (sim.d == d)].set_index("rule")[col]
pd.DataFrame({"false alarm, 3 factors, d = 3": pick("null3", 3, "scan_any_break"),
              "false alarm, 4 factors, d = 4": pick("null4", 4, "scan_any_break"),
              "found within 3 years, d = 3": pick("break", 3, "found_within_36m"),
              "median delay (months)": pick("break", 3, "median_lag_all")}).loc[lambda x: x.index.str.endswith("(199 draws)")]"""),
    ("md", """Every rule dates a break after the planted one in every run (`found_after` = 1). No rule does clearly better (a rate has
about 2 points of standard error with 100 runs), so Silverman stays. d = 4
'finds' the planted break in 95% of runs (real-data test) but in only 14% when both halves have the same noise: it reacts
to the noise change, as in week 6. The early-stopped bootstrap used for the simulations gives the same decisions as the full one
(`wk7/scripts/verify_early_stop.py`: 15 of 15 stored replications identical)."""),
]

CELLS = [INTRO, nb6.SETUP] + nb6.OLD + nb6.WEEK6 + [SETUP7] + WEEK7


def main():
    os.chdir(WK7)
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
