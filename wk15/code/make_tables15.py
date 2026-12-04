"""Build the LaTeX tables and figures of the wk15 paper from wk15/results/*.jsonl (+ wk14 inputs).
Writes paper/tables/*.tex, figures/*.png and results/summary15_*.csv."""
from pathlib import Path
import json
import numpy as np, pandas as pd

W = Path(__file__).resolve().parents[1]
RES, TAB, FIG = W / "results", W / "paper" / "tables", W / "figures"
TAB.mkdir(parents=True, exist_ok=True); FIG.mkdir(exist_ok=True)
Z = 1.6448536269514722

ERR_LABEL = {
    "iid": r"\iid", "ar03": "AR(1), $\\rho=0.3$", "ar06": "AR(1), $\\rho=0.6$", "ar09": "AR(1), $\\rho=0.9$",
    "hetar": "Heterog.\\ AR, $\\rho_i\\sim U(0,.8)$, $\\sigma_i\\sim U(.5,1.5)$", "ar06x": "AR(0.6) + cross-sec.\\ dep.",
    "ar2": "AR(2), $(0.5,0.2)$", "garch": "AR(0.6) + GARCH(1,1)", "arma": "ARMA(1,1), $(0.6,0.3)$",
    "iid_fiid": r"\iid, \iid\ factors", "ar06_fiid": "AR(0.6), \\iid\\ factors", "ar09_fiid": "AR(0.9), \\iid\\ factors",
}
ERR_ORDER = ["iid", "ar03", "ar06", "ar09", "hetar", "ar06x", "ar2", "garch", "arma"]
SIZES = [(100, 100), (100, 200), (200, 100), (200, 200)]


def load(name):
    p = RES / f"{name}_rows.jsonl"
    return pd.read_json(p, lines=True) if p.exists() and p.stat().st_size else pd.DataFrame()


def rej(s, crit=Z):
    return 100 * (np.asarray(s) > crit).mean()


def f1(x):
    return "--" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.1f}"


def write(name, txt):
    (TAB / f"{name}.tex").write_text(txt)


# ------------------------------------------------------------------ Table 1: size, asymptotic
def table_size():
    d = load("size")
    if d.empty:
        return
    rows, recs = [], []
    for e in ERR_ORDER:
        cells = []
        for n, t in SIZES:
            g = d[(d.N == n) & (d["T"] == t) & (d.error == e)]
            vals = [rej(g.SW), rej(g.J), rej(g.Jc)] if len(g) else [np.nan] * 3
            recs.append(dict(N=n, T=t, error=e, reps=len(g), SW=vals[0], J0=vals[1], Jc=vals[2],
                             Jc_mean=g.Jc.mean(), Jc_sd=g.Jc.std(), SW_mean=g.SW.mean(), J0_mean=g.J.mean()))
            cells += [f1(v) for v in vals]
        rows.append(ERR_LABEL[e] + " & " + " & ".join(cells) + r" \\")
    reps = int(d.groupby(["N", "T", "error"]).size().min())
    pd.DataFrame(recs).to_csv(RES / "summary15_size.csv", index=False, float_format="%.3f")
    head = " & ".join([rf"\multicolumn{{3}}{{c}}{{$N={n},\,T={t}$}}" for n, t in SIZES])
    cm = "".join([rf"\cmidrule(lr){{{2 + 3 * k}-{4 + 3 * k}}}" for k in range(4)])
    sub = " & ".join(["SW & $\\hat J_0$ & $\\hat J$"] * 4)
    write("size", rf"""\begin{{table}}[t]\centering\footnotesize
\begin{{threeparttable}}
\caption{{Size in Su--Wang's designs: asymptotic tests (\% rejections at the 5\% level)}}\label{{tab:size}}
\setlength{{\tabcolsep}}{{2.5pt}}
\begin{{tabular}}{{l*{{12}}{{r}}}}
\toprule
Idiosyncratic errors & {head} \\
{cm}
 & {sub} \\
\midrule
{chr(10).join(rows)}
\bottomrule
\end{{tabular}}
\begin{{tablenotes}}\footnotesize
\item Notes: $R=2$ factors with AR coefficients $0.6$ and $0.3$ and loadings $\lambda_{{i0}}\sim N(0,I_2)$ as in \citet{{SuWang2017}}, DGPs 1--3; errors as listed, scaled to unit variance (times $\sigma_i$ where indicated). SW: Su--Wang $\hat J_{{NT}}$ with their rule-of-thumb bandwidth and $N(0,1)$ critical value. $\hat J_0$: GLS statistic centered at the diagonal (no leverage correction). $\hat J$: proposed statistic \eqref{{eq:J}}. Both GLS statistics use $h=2h_{{\rm RoT}}$, pooled AIC with $\bar p=6$, $N(0,1)$ critical values. {reps} replications per cell.
\end{{tablenotes}}
\end{{threeparttable}}
\end{{table}}
""")


# ------------------------------------------------------------------ Table 2: bootstrap + factor-iid check
def table_boot():
    b1, b2, sb, fi = load("boot100"), load("boot200"), load("swboot"), load("faciid")
    if b1.empty and sb.empty:
        table_prop1(fi)
        return
    rows, recs = [], []
    for e in ERR_ORDER:
        def cell(df, col, n=100):
            if df.empty:
                return np.nan, 0
            g = df[(df.error == e) & (df.alt == "null")]
            if col == "pboot_SW":
                g = g[g.N == n]
            return (100 * (g[col] < .05).mean(), len(g)) if len(g) else (np.nan, 0)
        sw, nsw = cell(sb, "pboot_SW")
        j0, n1 = cell(b1, "pboot_J")
        jc, _ = cell(b1, "pboot_Jc")
        jc2, n2 = cell(b2, "pboot_Jc")
        recs.append(dict(error=e, SW_boot_100=sw, n_sw=nsw, J0_boot_100=j0, Jc_boot_100=jc, n100=n1, Jc_boot_200=jc2, n200=n2))
        rows.append(ERR_LABEL[e] + " & " + " & ".join(f1(v) for v in (sw, j0, jc, jc2)) + r" \\")
    prow = []
    for e in ("iid", "ar06"):
        for bb in (.1, .2):
            g = b1[(b1.error == e) & (b1.alt == "break") & (b1.b == bb)] if not b1.empty else pd.DataFrame()
            if len(g):
                prow.append(f"Break $b={bb}$, {ERR_LABEL[e]} & -- & {f1(100 * (g.pboot_J < .05).mean())} & {f1(100 * (g.pboot_Jc < .05).mean())} & -- \\\\")
                recs.append(dict(error=f"break{bb}_{e}", J0_boot_100=100 * (g.pboot_J < .05).mean(),
                                 Jc_boot_100=100 * (g.pboot_Jc < .05).mean(), n100=len(g)))
    pd.DataFrame(recs).to_csv(RES / "summary15_boot.csv", index=False, float_format="%.2f")
    n_sw_iid = recs[0]["n_sw"]
    n100 = int(b1[b1.alt == "null"].groupby("error").size().min()) if not b1.empty else 0
    n200 = int(b2.groupby("error").size().min()) if not b2.empty else 0
    write("boot", rf"""\begin{{table}}[t]\centering\small
\begin{{threeparttable}}
\caption{{Bootstrap tests in Su--Wang's designs (\% rejections at the 5\% level)}}\label{{tab:boot}}
\begin{{tabular}}{{lrrrr}}
\toprule
 & \multicolumn{{3}}{{c}}{{$N=T=100$}} & $N=T=200$ \\ \cmidrule(lr){{2-4}}\cmidrule(lr){{5-5}}
Idiosyncratic errors & SW bootstrap & $\hat J_0$ & $\hat J$ & $\hat J$ \\
\midrule
\multicolumn{{5}}{{l}}{{\emph{{Size}}}}\\
{chr(10).join(rows)}
\midrule
\multicolumn{{5}}{{l}}{{\emph{{Power, single break in all loadings (DGP 4)}}}}\\
{chr(10).join(prow)}
\bottomrule
\end{{tabular}}
\begin{{tablenotes}}\footnotesize
\item Notes: SW bootstrap: Su and Wang's Gaussian bootstrap (their Section~4.6, covariance shrinkage $\epsilon=0.01$), with the same standardization applied to each bootstrap sample. $\hat J_0,\hat J$: wild sieve bootstrap of Section~\ref{{sec:boot}}. $B=199$. Replications: SW bootstrap {n_sw_iid} (\iid) and {n_sw_iid // 2} (serially correlated cells); GLS tests {n100} ($N=T=100$) and {n200} ($N=T=200$). Rows with -- were not run.
\end{{tablenotes}}
\end{{threeparttable}}
\end{{table}}
""")
    table_prop1(fi)


def table_prop1(fi):
    if not fi.empty:
        r2 = []
        for e in ["iid_fiid", "ar06_fiid", "ar09_fiid"]:
            cells = []
            for n, t in [(100, 100), (200, 200)]:
                g = fi[(fi.error == e) & (fi.N == n)]
                cells += [f"{g.SW.mean():.2f}", f1(rej(g.SW)), f1(rej(g.Jc))]
            r2.append(ERR_LABEL[e] + " & " + " & ".join(cells) + r" \\")
        sz = load("size")
        for e in ["iid", "ar06", "ar09"]:
            cells = []
            for n, t in [(100, 100), (200, 200)]:
                g = sz[(sz.error == e) & (sz.N == n) & (sz["T"] == t)]
                cells += [f"{g.SW.mean():.2f}", f1(rej(g.SW)), f1(rej(g.Jc))]
            r2.append(ERR_LABEL[e] + ", AR factors & " + " & ".join(cells) + r" \\")
        nfi = int(fi.groupby(["N", "error"]).size().min())
        write("prop1", rf"""\begin{{table}}[t]\centering\small
\begin{{threeparttable}}
\caption{{Proposition~\ref{{prop:sw}}: the Su--Wang statistic with serially uncorrelated factors}}\label{{tab:prop1}}
\begin{{tabular}}{{lrrrrrr}}
\toprule
 & \multicolumn{{3}}{{c}}{{$N=T=100$}} & \multicolumn{{3}}{{c}}{{$N=T=200$}} \\ \cmidrule(lr){{2-4}}\cmidrule(lr){{5-7}}
Design & mean SW $\hat J$ & SW & $\hat J$ & mean SW $\hat J$ & SW & $\hat J$ \\
\midrule
{chr(10).join(r2)}
\bottomrule
\end{{tabular}}
\begin{{tablenotes}}\footnotesize
\item Notes: ``\iid\ factors'': as in Table~\ref{{tab:size}} but with serially uncorrelated factors ($\Gamma_F(\ell)=0$, $\ell\ge1$), so $\vartheta=0$ in Proposition~\ref{{prop:sw}}. Rejection rates (\%) use $N(0,1)$ critical values at 5\%. {nfi} replications (\iid-factor rows).
\end{{tablenotes}}
\end{{threeparttable}}
\end{{table}}
""")


# ------------------------------------------------------------------ Table 3: power (asymptotic, raw + size-adjusted)
ALT_LABEL = {"break": "Single break (DGP 4)", "multi": "Multiple breaks (DGP 5)", "smooth": "Smooth change (DGP 6)"}


def table_power():
    d = load("power")
    if d.empty:
        return
    sz = load("size")
    rows, recs = [], []
    for alt in ("break", "multi", "smooth"):
        rows.append(rf"\multicolumn{{9}}{{l}}{{\emph{{{ALT_LABEL[alt]}}}}}\\")
        bs = sorted(d[d.alt == alt].b.unique())
        for e in ("iid", "ar06", "hetar"):
            for bb in bs:
                if bb == 0:
                    continue
                cells = []
                for n in (100, 200):
                    g = d[(d.alt == alt) & (d.error == e) & (d.N == n) & (d.b == bb)]
                    g0 = d[(d.alt == alt) & (d.error == e) & (d.N == n) & (d.b == 0)]
                    if alt == "smooth":   # DGP6 with b=0 has a zero second loading (rank 1): use the DGP1-type null
                        g0 = sz[(sz.error == e) & (sz.N == n) & (sz["T"] == n)]
                    if not len(g) or not len(g0):
                        cells += ["--"] * 4; continue
                    q_sw, q_jc = np.quantile(g0.SW, .95), np.quantile(g0.Jc, .95)
                    vals = [rej(g.SW), rej(g.SW, q_sw), rej(g.Jc), rej(g.Jc, q_jc)]
                    recs.append(dict(alt=alt, error=e, b=bb, N=n, reps=len(g), SW_raw=vals[0], SW_sa=vals[1],
                                     Jc_raw=vals[2], Jc_sa=vals[3], SW_null=rej(g0.SW), Jc_null=rej(g0.Jc)))
                    cells += [f1(v) for v in vals]
                rows.append(f"{ERR_LABEL[e]}, $b={bb:g}$ & " + " & ".join(cells) + r" \\")
    pd.DataFrame(recs).to_csv(RES / "summary15_power.csv", index=False, float_format="%.2f")
    reps = int(d.groupby(["N", "error", "alt", "b"]).size().min())
    write("power", rf"""\begin{{table}}[t]\centering\small
\begin{{threeparttable}}
\caption{{Power in Su--Wang's designs (\% rejections at the 5\% level; raw and size-adjusted)}}\label{{tab:power}}
\setlength{{\tabcolsep}}{{4pt}}
\begin{{tabular}}{{l*{{8}}{{r}}}}
\toprule
 & \multicolumn{{4}}{{c}}{{$N=T=100$}} & \multicolumn{{4}}{{c}}{{$N=T=200$}} \\ \cmidrule(lr){{2-5}}\cmidrule(lr){{6-9}}
 & SW & SW s.a. & $\hat J$ & $\hat J$ s.a. & SW & SW s.a. & $\hat J$ & $\hat J$ s.a. \\
\midrule
{chr(10).join(rows)}
\bottomrule
\end{{tabular}}
\begin{{tablenotes}}\footnotesize
\item Notes: DGPs 4--6 of \citet{{SuWang2017}} with the listed errors; $b$ is the size of the change. ``s.a.'': size-adjusted, using the 95\% quantile of the same statistic in the same design with $b=0$; for DGP 6, whose second loading is identically zero when $b=0$, the null design of Table~\ref{{tab:size}} with the same errors (an infeasible benchmark; the SW test has no valid critical value under serial correlation). Asymptotic tests; {reps} replications per cell.
\end{{tablenotes}}
\end{{threeparttable}}
\end{{table}}
""")


# ------------------------------------------------------------------ Table 4: yield-calibrated designs
Y_LABEL = {
    "null_iid": r"\iid", "null_ar06": "AR(0.6)", "null_ar09": "AR(0.9)", "null_hetero": "Heterogeneous AR(0.2--0.7)",
    "null_ar2": "AR(2)", "null_arma11": "ARMA(1,1)", "null_meas": "Persistent comp.\\ + meas.\\ error",
    "null_cross_ar06": "Cross-maturity corr.\\ (constant)", "null_crosschg_ar06": "Cross-maturity corr.\\ changes",
    "null_vol15_ar03": "Volatility $\\times1.5$ (all maturities)", "null_volslope_ar03": "Vol.\\ change by maturity, AR(0.3)",
    "null_volslope_ar06": "Vol.\\ change by maturity, AR(0.6)", "null_r4_iid": "True rank 4, $R=4$, \\iid",
    "null_r4_ar06": "True rank 4, $R=4$, AR(0.6)",
    "alt_load_ar06_s025": "Loading shift, 0.25, AR(0.6)", "alt_load_ar06": "Loading shift, 0.5, AR(0.6)",
    "alt_load_ar06_s075": "Loading shift, 0.75, AR(0.6)", "alt_load_ar06_s1": "Loading shift, 1.0, AR(0.6)",
    "alt_load_hetero_s075": "Loading shift, 0.75, heterog.\\ AR", "alt_load_vol_s1": "Loading shift + vol.\\ $\\times1.5$",
    "alt_fac_ar06_s1": "4th factor appears, 1.0, AR(0.6)", "alt_fac_ar03": "4th factor appears, 0.5, AR(0.3)",
}


def table_yield():
    y = load("yield")
    w = pd.read_csv(RES / "wk14_inputs" / "final14_rejections_long.csv")
    piv = w.pivot_table(index=["scenario", "dataset"], columns="method", values="rej")
    rows, recs = [], []
    for kind in ("null", "alt"):
        rows.append(rf"\multicolumn{{9}}{{l}}{{\emph{{{'Size (loadings constant)' if kind == 'null' else 'Power (loadings change at mid-sample unless noted)'}}}}}\\")
        for sc in [s for s in Y_LABEL if s.startswith(kind)]:
            cells = []
            for ds in ("JKV17", "Treasury8"):
                pc = piv.loc[(sc, ds), "pca+std"] if (sc, ds) in piv.index and "pca+std" in piv.columns else np.nan
                j0 = piv.loc[(sc, ds), "bt_wp+std"] if (sc, ds) in piv.index else np.nan
                g = y[(y.scenario == sc) & (y.dataset == ds)] if not y.empty else pd.DataFrame()
                jcb = 100 * (g.pboot_Jc < .05).mean() if len(g) else np.nan
                jca = 100 * (g.pasy_Jc < .05).mean() if len(g) else np.nan
                if len(g):
                    recs.append(dict(scenario=sc, dataset=ds, reps=len(g), Jc_boot=jcb, Jc_asy=jca,
                                     J0_boot_rerun=100 * (g.pboot_J < .05).mean(), J0_boot_wk14=j0, pca_wk14=pc))
                cells += [f1(pc), f1(j0), f1(jcb), f1(jca)]
            rows.append(Y_LABEL[sc] + " & " + " & ".join(cells) + r" \\")
    pd.DataFrame(recs).to_csv(RES / "summary15_yield.csv", index=False, float_format="%.2f")
    ny = int(y.groupby(["scenario", "dataset"]).size().min()) if not y.empty else 0
    write("yield", rf"""\begin{{table}}[t]\centering\small
\begin{{threeparttable}}
\caption{{Yield-curve calibrated designs, $T=240$ (\% rejections at the 5\% level)}}\label{{tab:yield}}
\setlength{{\tabcolsep}}{{4pt}}
\begin{{tabular}}{{l*{{8}}{{r}}}}
\toprule
 & \multicolumn{{4}}{{c}}{{JKV17 ($N=17$)}} & \multicolumn{{4}}{{c}}{{Treasury8 ($N=8$)}} \\ \cmidrule(lr){{2-5}}\cmidrule(lr){{6-9}}
 & PC fac. & $\hat J_0$ & $\hat J$ & $\hat J$ & PC fac. & $\hat J_0$ & $\hat J$ & $\hat J$ \\
 & boot & boot & boot & $N(0,1)$ & boot & boot & boot & $N(0,1)$ \\
\midrule
{chr(10).join(rows)}
\bottomrule
\end{{tabular}}
\begin{{tablenotes}}\footnotesize
\item Notes: Three-factor Nelson--Siegel(--Svensson) model calibrated to the JKV17 and Treasury8 panels (persistent VAR factors), $T=240$, $R=3$ unless noted; volatility, correlation and loading changes occur at $T/2$. ``PC fac.'': GLS statistic with principal-component factors instead of the BT factor step (100 replications). $\hat J_0$ boot: wk14 statistic with the wild sieve bootstrap (200 replications; re-run here with identical seeds, the statistic agrees replication by replication). $\hat J$: proposed statistic, bootstrap and $N(0,1)$ ({ny} replications; -- = not re-run). $B=199$.
\end{{tablenotes}}
\end{{threeparttable}}
\end{{table}}
""")


# ------------------------------------------------------------------ Tables 5-6: empirical
def pv(p, B):
    return f"$<${1 / (B + 1):.3f}" if p <= 1 / (B + 1) + 1e-12 else f"{p:.3f}"


def table_emp():
    e = load("empirical15")
    if e.empty:
        return
    e.to_csv(RES / "empirical15.csv", index=False, float_format="%.4f")
    main = e[(e.lag == "aic6") & (e.hmult == 2.)]
    order = ["JKV17 1970-1989", "JKV17 1980-1999", "JKV17 1985-2007", "JKV17 1990-2009", "JKV17 1970-2009",
             "CMT8 1982-1999", "CMT8 1982-2007", "CMT8 1990-2009", "Tsy8 1990-2007", "Tsy8 1990-2009",
             "Tsy8 1990-2026", "Tsy8 2010-2026", "GSW17 1982-2007", "GSW17 1990-2009", "GSW17 2010-2026"]
    rows = []
    for s in order:
        g = main[main["sample"] == s]
        if g.empty:
            continue
        a = g[g.r == 3].iloc[0] if (g.r == 3).any() else None
        b = g[g.r == 4].iloc[0] if (g.r == 4).any() else None
        def part(x):
            return ["--"] * 5 if x is None else [f"{x.SW_J:.1f}", f"{x.Jc:.2f}", f"{x.pasy_Jc:.3f}", pv(x.pboot_Jc, x.B), str(int(x.p_ar))]
        ref = a if a is not None else b
        rows.append(f"{s.replace('-', '--')} & {int(ref['T'])} & {ref.rho1_med:.2f} & " + " & ".join(part(a)[:4]) + " & " + " & ".join(part(b)[:4]) + r" \\")
    write("emp", rf"""\begin{{table}}[t]\centering\small
\begin{{threeparttable}}
\caption{{U.S.\ Treasury yields: tests of constant factor loadings}}\label{{tab:emp}}
\setlength{{\tabcolsep}}{{3.5pt}}
\begin{{tabular}}{{lrr rrrr rrrr}}
\toprule
 & & & \multicolumn{{4}}{{c}}{{$R=3$}} & \multicolumn{{4}}{{c}}{{$R=4$}} \\ \cmidrule(lr){{4-7}}\cmidrule(lr){{8-11}}
Panel, sample & $T$ & $\bar\rho_1$ & SW $\hat J$ & $\hat J$ & $p_{{N(0,1)}}$ & $p_{{\rm boot}}$ & SW $\hat J$ & $\hat J$ & $p_{{N(0,1)}}$ & $p_{{\rm boot}}$ \\
\midrule
{chr(10).join(rows)}
\bottomrule
\end{{tabular}}
\begin{{tablenotes}}\footnotesize
\item Notes: Monthly yields, each maturity demeaned and standardized. JKV17: unsmoothed Fama--Bliss zero yields, 17 maturities (3 months--10 years) from \citet{{JungbackerKoopmanVanderWel2014}}. CMT8: H.15 constant-maturity yields, 8 maturities (3m, 6m, 1y, 2y, 3y, 5y, 7y, 10y). Tsy8: Treasury par yield curve, same maturities. GSW17: \citet{{GSW2007}} Svensson zero yields (1--10 years) with 3- and 6-month constant-maturity yields. $\bar\rho_1$: median first-order autocorrelation of the three-factor PC residuals. SW $\hat J$: \citet{{SuWang2017}} statistic (rule-of-thumb bandwidth). $\hat J$: proposed statistic, $h=2h_{{\rm RoT}}$, pooled AIC with $\bar p=6$, wild sieve bootstrap with $B=999$.
\end{{tablenotes}}
\end{{threeparttable}}
\end{{table}}
""")
    # sensitivity
    sens = ["JKV17 1970-1989", "JKV17 1990-2009", "JKV17 1970-2009", "CMT8 1982-2007", "CMT8 1990-2009", "GSW17 1982-2007"]
    rows = []
    for s in sens:
        for r in (3, 4):
            g = e[(e["sample"] == s) & (e.r == r)]
            def get(lag, hm):
                x = g[(g.lag == lag) & (g.hmult == hm)]
                return "--" if x.empty else f"{pv(x.iloc[0].pboot_Jc, x.iloc[0].B)} ({int(x.iloc[0].p_ar)})"
            rows.append(f"{s.replace('-', '--')} & {r} & " + " & ".join([get("aic6", 2.), get("aic12", 2.), get("bic12", 2.), get("aic6", 1.), get("aic6", 3.)]) + r" \\")
    write("emp_sens", rf"""\begin{{table}}[t]\centering\small
\begin{{threeparttable}}
\caption{{Sensitivity of bootstrap $p$-values to the lag rule and the bandwidth}}\label{{tab:emp_sens}}
\begin{{tabular}}{{lr rrr rr}}
\toprule
 & & \multicolumn{{3}}{{c}}{{AR order rule ($h=2h_{{\rm RoT}}$)}} & \multicolumn{{2}}{{c}}{{Bandwidth (AIC, $\bar p=6$)}} \\ \cmidrule(lr){{3-5}}\cmidrule(lr){{6-7}}
Panel, sample & $R$ & AIC, $\bar p=6$ & AIC, $\bar p=12$ & BIC, $\bar p=12$ & $h_{{\rm RoT}}$ & $3h_{{\rm RoT}}$ \\
\midrule
{chr(10).join(rows)}
\bottomrule
\end{{tabular}}
\begin{{tablenotes}}\footnotesize
\item Notes: Bootstrap $p$-values of $\hat J$; selected AR order in parentheses. Main specification ($B=999$) in the first column; other columns $B=499$.
\end{{tablenotes}}
\end{{threeparttable}}
\end{{table}}
""")


# ------------------------------------------------------------------ figures
def figures():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
    s = RES / "summary15_size.csv"
    if s.exists():
        d = pd.read_csv(s)
        g = d[(d.N == 200) & (d["T"] == 200)].set_index("error").loc[ERR_ORDER]
        lab = ["iid", "AR .3", "AR .6", "AR .9", "het. AR", "AR .6 +\ncross", "AR(2)", "AR .6 +\nGARCH", "ARMA"]
        x = np.arange(len(g)); wdt = .38
        fig, ax = plt.subplots(figsize=(10, 4.2))
        ax.bar(x - wdt / 2, g.SW, wdt, color="#B0413E", label="Su–Wang Ĵ (N(0,1))")
        ax.bar(x + wdt / 2, g.Jc, wdt, color="#2F6690", label="GLS Ĵ (this paper, N(0,1))")
        ax.axhline(5, color="k", lw=1, ls="--")
        ax.set_xticks(x, lab, fontsize=9.5); ax.set_ylabel("rejection rate under H0 (%)"); ax.set_ylim(0, 105)
        for xi, v in zip(x, g.Jc):
            ax.text(xi + wdt / 2, v + 2, f"{v:.1f}", ha="center", fontsize=8.5, color="#2F6690")
        ax.legend(frameon=False, loc="center right"); ax.set_title("Size at 5%, Su–Wang designs, N = T = 200", loc="left")
        fig.tight_layout(); fig.savefig(FIG / "fig_size_sw.png", dpi=200); plt.close(fig)
    s = RES / "summary15_yield.csv"
    if s.exists():
        d = pd.read_csv(s)
        d = d[d.scenario.str.startswith("null")]
        if len(d):
            fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
            for ax, ds in zip(axes, ("JKV17", "Treasury8")):
                g = d[d.dataset == ds]
                lab = [Y_LABEL[c].replace("\\", "").replace("$", "").replace("times", "×") for c in g.scenario]
                y = np.arange(len(g))
                ax.barh(y + .2, g.pca_wk14, .38, color="#BBBBBB", label="PC factors (boot)")
                ax.barh(y - .2, g.Jc_boot, .38, color="#2F6690", label="BT factors, Ĵ (boot)")
                ax.axvline(5, color="k", ls="--", lw=1); ax.set_yticks(y, lab, fontsize=9); ax.set_title(ds, loc="left")
                ax.set_xlabel("size (%)")
            axes[0].legend(frameon=False, fontsize=9, loc="lower right")
            fig.tight_layout(); fig.savefig(FIG / "fig_size_yield.png", dpi=200); plt.close(fig)
    e = RES / "empirical15.csv"
    if e.exists():
        d = pd.read_csv(e)
        d = d[(d.lag == "aic6") & (d.hmult == 2.) & (d.r == 3)]
        if len(d):
            d = d.sort_values("pboot_Jc")
            fig, ax = plt.subplots(figsize=(9, 4.8))
            y = np.arange(len(d))
            ax.barh(y, -np.log10(np.maximum(d.pboot_Jc, 1e-3)), color=["#2F6690" if p < .01 else ("#7FA7C9" if p < .05 else "#BBBBBB") for p in d.pboot_Jc])
            ax.axvline(2, color="k", ls="--", lw=1); ax.axvline(-np.log10(.05), color="k", ls=":", lw=1)
            ax.set_yticks(y, d["sample"], fontsize=9); ax.set_xlabel("−log10 bootstrap p-value (R = 3); dashed: 1%, dotted: 5%")
            ax.set_title("Constant three-factor loadings, robust GLS test", loc="left")
            fig.tight_layout(); fig.savefig(FIG / "fig_empirical.png", dpi=200); plt.close(fig)


if __name__ == "__main__":
    for f in (table_size, table_boot, table_power, table_yield, table_emp, figures):
        try:
            f(); print("ok", f.__name__)
        except Exception as ex:  # keep building the rest
            print("FAILED", f.__name__, repr(ex))
