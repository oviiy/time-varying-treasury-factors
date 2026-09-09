"""Generate report/Forecasting_Yield_Curve.tex from the extended results."""

import os
import json
import numpy as np

os.chdir(os.path.dirname(os.path.abspath(__file__)))
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
resdir = os.path.join("..", "results", "ext")

with open(os.path.join(resdir, "tables_ext.json")) as fh:
    tabs = json.load(fh)
with open(os.path.join(resdir, "fullsample_summary.json")) as fh:
    fs = json.load(fh)

MATS = ["3m", "1y", "3y", "5y", "10y"]
HORS = [1, 6, 12, 18, 24]
MODS = ["sdfm", "dfm", "dns", "fsn"]
MOD_LAB = {"sdfm": "SDFM", "dfm": "DFM", "dns": "DNS", "fsn": "FSN"}


def fmt(x, bold=False, plus=False):
    s = f"{x:+.3f}" if plus else f"{x:.3f}"
    return "\\textbf{" + s + "}" if bold else s


def rmsfe_table(block, caption, label, note=""):
    lines = []
    lines.append("\\begin{table}[ht]")
    lines.append("\\centering")
    lines.append("\\caption{" + caption + "}")
    lines.append("\\label{" + label + "}")
    lines.append("\\small")
    lines.append("\\begin{tabular}{clcccc}")
    lines.append("\\toprule")
    lines.append("$h$ & Maturity & SDFM & DFM & DNS & FSN \\\\")
    lines.append("\\midrule")
    for h in HORS:
        for j, mm in enumerate(MATS):
            vals = [block[m][str(h)][j] for m in MODS]
            mi = int(np.argmin(vals))
            cells = []
            for k, v in enumerate(vals):
                cells.append(fmt(v, bold=(k == mi)))
            rowlab = str(h) if j == 0 else ""
            lines.append(f"{rowlab} & {mm} & " + " & ".join(cells) + " \\\\")
        if h != HORS[-1]:
            lines.append("\\addlinespace")
    lines.append("\\bottomrule")
    lines.append("\\end{tabular}")
    if note:
        lines.append("\\par\\vspace{2pt}{\\footnotesize " + note + "}")
    lines.append("\\end{table}")
    return "\n".join(lines)


def dm_table(block, caption, label):
    lines = []
    lines.append("\\begin{table}[ht]")
    lines.append("\\centering")
    lines.append("\\caption{" + caption + "}")
    lines.append("\\label{" + label + "}")
    lines.append("\\small")
    lines.append("\\begin{tabular}{clccc}")
    lines.append("\\toprule")
    lines.append("$h$ & Maturity & vs. DFM & vs. DNS & vs. FSN \\\\")
    lines.append("\\midrule")
    for h in HORS:
        for j, mm in enumerate(MATS):
            cells = [fmt(block[c][str(h)][j], plus=True) for c in ["dfm", "dns", "fsn"]]
            rowlab = str(h) if j == 0 else ""
            lines.append(f"{rowlab} & {mm} & " + " & ".join(cells) + " \\\\")
        if h != HORS[-1]:
            lines.append("\\addlinespace")
    lines.append("\\bottomrule")
    lines.append("\\end{tabular}")
    lines.append("\\par\\vspace{2pt}{\\footnotesize Negative values indicate "
                 "lower MSFE for the SDFM; bandwidth from Newey--West (1994).}")
    lines.append("\\end{table}")
    return "\n".join(lines)


# in-sample table
n = 680
rows_ll = []
pars = {"dfm": 91, "sdfm": 69, "dns": 36, "fsn": 35}
for m in MODS:
    ll = fs[m]["ll"]
    p = pars[m]
    aic = -2 * ll + 2 * p
    sic = -2 * ll + p * np.log(n)
    rows_ll.append((MOD_LAB[m], f"{ll:.1f}", str(p), f"{aic:.1f}", f"{sic:.1f}"))

insample = []
insample.append("\\begin{table}[ht]")
insample.append("\\centering")
insample.append("\\caption{In-sample fit on the extended sample "
                "(1970:01--2026:08, $n=680$).}")
insample.append("\\label{tab:insample}")
insample.append("\\begin{tabular}{lccccc}")
insample.append("\\toprule")
insample.append("Model & Log-likelihood & \\#pars & AIC & SIC \\\\")
insample.append("\\midrule")
for r in rows_ll:
    insample.append(" & ".join(r) + " \\\\")
insample.append("\\bottomrule")
insample.append("\\end{tabular}")
insample.append("\\end{table}")


tex = []
tex.append("%% Forecasting Yield Curve - replication and update study")
tex.append("\\documentclass[11pt]{article}")
tex.append("\\usepackage[margin=1in]{geometry}")
tex.append("\\usepackage{amsmath,amssymb}")
tex.append("\\usepackage{natbib}")
tex.append("\\usepackage{booktabs,graphicx,caption}")
tex.append("\\usepackage[hidelinks]{hyperref}")
tex.append("\\title{\\bfseries Forecasting Yield Curve\\\\"
           "\\large A Comparison of Dynamic Factor and Yield-Curve Models, "
           "with Data Updated to August 2026}")
tex.append("\\author{Replication Study}")
tex.append("\\date{\\today}")
tex.append("\\begin{document}")
tex.append("\\maketitle")
tex.append("")
tex.append("\\begin{abstract}")
tex.append("This report compares four models for forecasting the US Treasury "
           "yield curve: the unrestricted dynamic factor model (DFM), the smooth "
           "dynamic factor model (SDFM) of \\citet*{JKV2014} with cubic-spline "
           "factor loadings, the dynamic Nelson--Siegel (DNS) model, and the "
           "functional signal-plus-noise (FSN) spline model. The empirical panel "
           "of zero-coupon yields is updated to August 2026 by appending the "
           "Federal Reserve Board's nominal (Svensson) yield-curve estimates to "
           "the original CRSP Fama--Bliss sample used by "
           "\\citet*{JKV2014}. All parameters are re-estimated every month in an "
           "expanding-window design, and forecasts are evaluated for horizons of "
           "1--24 months over 1994:01--2026:08. The smooth dynamic factor model "
           "remains highly competitive, particularly at the longer horizons.")
tex.append("\\end{abstract}")
tex.append("")
tex.append("\\section{Introduction}")
tex.append("")
tex.append("\\citet*{JKV2014} develop a likelihood-based dynamic factor model in "
           "which the factor loadings are restricted to lie on a natural cubic "
           "spline in the maturity dimension and show, on a monthly panel of US "
           "Treasury zero-coupon yields for 1970--2009, that the resulting smooth "
           "dynamic factor model (SDFM) is more parsimonious than the unrestricted "
           "DFM and produces forecasts that are competitive with, and often more "
           "accurate than, the dynamic Nelson--Siegel model and the functional "
           "signal-plus-noise model.")
tex.append("")
tex.append("This report updates the empirical analysis to August 2026 and compares "
           "the four models on the extended sample. We first validate our "
           "implementation on the original 1970--2009 sample (reproducing the "
           "published log-likelihoods and loadings), then re-estimate all models "
           "on the extended sample and repeat the Section~3.6 forecasting "
           "experiment of \\citet*{JKV2014}.")
tex.append("")
tex.append("\\section{Data}")
tex.append("")
tex.append("The original balanced panel consists of monthly unsmoothed "
           "Fama--Bliss zero-coupon yields for 17 maturities---3, 6, 9, 12, 15, "
           "18, 21, 24, 30, 36, 48, 60, 72, 84, 96, 108 and 120 months---over "
           "January 1970 to December 2009, as supplied with \\citet*{JKV2014} in "
           "the \\emph{Journal of Applied Econometrics} data archive. Because the "
           "CRSP Fama--Bliss data are proprietary and are not updated publicly, "
           "we extend the panel from January 2010 through August 2026. "
           "Maturities of one year and longer use the Federal Reserve Board's "
           "nominal Treasury yield-curve estimates (G\\\"urkaynak--Sack--Wright "
           "Svensson methodology, daily estimates through 2026-08-28, month-end "
           "observations). At the short end, the Svensson curve is fitted to "
           "coupon securities only, and its sub-one-year values are "
           "extrapolations that are unreliable in the zero-lower-bound period; "
           "we therefore set the 3- and 6-month yields to the actual Treasury "
           "constant-maturity rates (FRED series DGS3MO and DGS6MO, month-end "
           "values) and construct the 9-month yield by linear interpolation "
           "between the FRED 6-month and the GSW 1-year yield. The resulting "
           "panel has 680 monthly observations.")
tex.append("")
tex.append("Two caveats apply. First, the two data vintages are constructed "
           "differently: the original series are unsmoothed forward-rate based "
           "yields, whereas the extension combines actual short-term Treasury "
           "rates with a smoothed parametric curve for longer maturities. "
           "At the splice (December 2009) the differences are small at the short "
           "end but reach about 20--40 basis points at the very long end. "
           "Second, GSW-style estimates at maturities below one year are "
           "extrapolations of a curve fitted to coupon securities, which is why "
           "the extension uses observed constant-maturity rates for the 3- and "
           "6-month maturities. Figure~"
           "\\ref{fig:data} shows the panel for selected maturities and the "
           "August 2026 curve.")
tex.append("")
tex.append("\\begin{figure}[ht]")
tex.append("\\centering")
tex.append("\\includegraphics[width=\\textwidth]{figure_data.pdf}")
tex.append("\\caption{Left: selected zero-coupon yields, 1970--2026. Right: "
           "the August 2026 curve from the daily GSW/Svensson fit together with "
           "the month-end observations of the extended panel.}")
tex.append("\\label{fig:data}")
tex.append("\\end{figure}")
tex.append("")
tex.append("\\section{Models}")
tex.append("")
tex.append("All models are special cases of the linear Gaussian state-space "
           "model for a panel $y_t$ of $N=17$ yields at time $t$,")
tex.append("\\begin{equation}")
tex.append("y_t=\\mu+\\Lambda f_t+\\varepsilon_t,\\qquad "
           "\\varepsilon_t\\sim \\mathrm{i.i.d.}\\,\\mathcal{N}(0,H),")
tex.append("\\end{equation}")
tex.append("where $H$ is diagonal and the $r=3$ latent factors follow a VAR(1),")
tex.append("\\begin{equation}")
tex.append("f_{t+1}=\\Phi f_t+\\eta_t,\\qquad "
           "\\eta_t\\sim \\mathrm{i.i.d.}\\,\\mathcal{N}(0,Q).")
tex.append("\\end{equation}")
tex.append("")
tex.append("\\subsection{Unrestricted dynamic factor model (DFM)}")
tex.append("The loading matrix $\\Lambda$ is unrestricted except for the "
           "identification restrictions of \\citet*{JKV2014}, which fix the rows "
           "corresponding to the 3-, 30- and 120-month maturities to "
           "$(1,1,0)$, $(1,\\frac12,1)$ and $(1,0,0)$, respectively.")
tex.append("")
tex.append("\\subsection{Smooth dynamic factor model (SDFM)}")
tex.append("In the SDFM each column of the loading matrix is a natural cubic "
           "spline evaluated at the maturity grid. Writing $\\tilde\\lambda_j$ "
           "for the knot coefficients of factor $j$ and $W_j$ for the "
           "corresponding spline-weight matrix, the $j$-th loading column is")
tex.append("\\begin{equation}")
tex.append("\\Lambda_j=W_j'\\,\\tilde\\lambda_j.")
tex.append("\\end{equation}")
tex.append("We keep the knot positions selected by the likelihood-ratio "
           "procedure of \\citet*{JKV2014} on the original full sample "
           "(Table~II, columns labelled LR), giving 20 free loading parameters "
           "instead of 42. As documented in our replication code, the published "
           "interpolated loadings imply that the spline is evaluated on the "
           "equally spaced maturity-row index rather than on the maturity "
           "expressed in months.")
tex.append("")
tex.append("\\subsection{Dynamic Nelson--Siegel model (DNS)}")
tex.append("The DNS model sets the $i$-th row of the loading matrix to")
tex.append("\\begin{equation}")
tex.append("\\Lambda_{i,\\mathrm{NS}}=")
tex.append("\\Big[1,\\;\\frac{1-e^{-\\lambda\\tau_i}}{\\lambda\\tau_i},\\;"
           "\\frac{1-e^{-\\lambda\\tau_i}}{\\lambda\\tau_i}-e^{-\\lambda\\tau_i}"
           "\\Big],")
tex.append("\\end{equation}")
tex.append("with $\\tau_i$ the maturity in months, and lets the factors follow a "
           "VAR(1) with an intercept (the factors have level, slope and "
           "curvature interpretation). The decay parameter $\\lambda$ is "
           "re-estimated with the other parameters at every estimation window.")
tex.append("")
tex.append("\\subsection{Functional signal-plus-noise model (FSN)}")
tex.append("The FSN model represents the cross-sectional signal directly as a "
           "natural cubic spline in the maturity grid with knots at 3, 30 and "
           "120 months,")
tex.append("\\begin{equation}")
tex.append("y_t=W' f_t+\\varepsilon_t,\\qquad "
           "f_{t+1}=\\mu_f+\\Phi f_t+\\eta_t,")
tex.append("\\end{equation}")
tex.append("where $W$ contains the spline weights and the three factors are the "
           "knot yields. This is the basic (three-knot) version discussed in "
           "Section~3.5 of \\citet*{JKV2014}.")
tex.append("")
tex.append("\\section{Estimation and forecasting algorithm}")
tex.append("")
tex.append("\\subsection{Maximum likelihood estimation}")
tex.append("Parameters are estimated by maximum likelihood. Conditional on the "
           "parameters the Gaussian log-likelihood is evaluated with the Kalman "
           "filter initialized at the stationary distribution of the VAR(1). "
           "Because the likelihood depends on the latent factors in a way that "
           "has closed-form conditional updates, we maximize it with the "
           "expectation--maximization (EM) algorithm:")
tex.append("\\begin{enumerate}")
tex.append("\\item \\textbf{Initialization.} Principal-component loadings, "
           "ordinary least-squares estimates of $\\Phi$ and $Q$, and sample "
           "moments for $\\mu$ and $H$.")
tex.append("\\item \\textbf{E-step.} Run the Kalman filter and fixed-interval "
           "smoother on the current parameters; store the smoothed state means "
           "$a_t=\\mathrm{E}[f_t\\,|\\,y_1,\\dots,y_n]$, variances $V_t$, and "
           "lag-one covariances.")
tex.append("\\item \\textbf{M-step.} Update the observation parameters "
           "$(\\mu,\\Lambda,H)$ by weighted least squares on the smoothed "
           "moments (projecting the unrestricted loading rows onto the spline "
           "space in the SDFM), and update $(\\Phi,Q)$---and the factor "
           "intercept for DNS/FSN---from the smoothed transition regressions.")
tex.append("\\item \\textbf{Iterate} steps 2--3 until the log-likelihood "
           "increases by less than a small tolerance.")
tex.append("\\end{enumerate}")
tex.append("In the SDFM the restricted rows are kept fixed throughout, and in "
           "the DNS model the decay parameter is re-estimated inside the EM loop "
           "by a one-dimensional maximization of the likelihood. The knots of "
           "the SDFM are fixed to the original selection, as in the forecasting "
           "exercise of \\citet*{JKV2014}.")
tex.append("")
tex.append("\\subsection{Forecasting design}")
tex.append("Following Section~3.6 of \\citet*{JKV2014}, the parameters of each "
           "model are re-estimated for every forecast origin in an expanding "
           "window. Origins run from January 1992 (24 months before the first "
           "target month, January 1994) to July 2026; the target window is "
           "January 1994 to August 2026, giving 392 target months. For origin "
           "$t$ and horizon $h$ the forecast is $\\hat y_{t+h}=$ point forecast "
           "of $y_{t+h}$ from the filtered factors,")
tex.append("\\begin{equation}")
tex.append("\\hat y_{t+h}=\\mu+\\Lambda\\Phi^{h}f_{t\\mid t}")
tex.append("\\end{equation}")
tex.append("for the DFM/SDFM, and the analogous expression with the factor "
           "intercept for DNS/FSN. Reported results use $h\\in\\{1,6,12,18,24\\}$ "
           "and maturities 3 months, 1, 3, 5 and 10 years. Forecast accuracy is "
           "measured by the root mean squared forecast error (RMSFE). For the "
           "Diebold--Mariano tests the loss differential is "
           "$d_t=\\mathrm{MSFE}_{\\mathrm{SDFM},t}-"
           "\\mathrm{MSFE}_{\\mathrm{comp},t}$, and the long-run variance is "
           "estimated with a Bartlett kernel and the Newey--West (1994) "
           "automatic bandwidth.")
tex.append("")
tex.append("\\section{Results}")
tex.append("")
tex.append("\\subsection{In-sample fit}")
tex.append("")
tex.append("Table~\\ref{tab:insample} reports the maximized log-likelihoods on "
           "the extended sample. As in the original paper, the unrestricted DFM "
           "has the highest likelihood, the SDFM is only slightly lower despite "
           "22 fewer parameters, and the DNS and FSN models fit substantially "
           "worse. The information criteria favour the SDFM.")
tex.append("")
tex.append("\\input{insample_table.tex}")
tex.append("")
tex.append("\\subsection{Out-of-sample forecasts, 1994:01--2026:08}")
tex.append("")
tex.append("Table~\\ref{tab:panelA} reports RMSFEs over the full evaluation "
           "window. The SDFM and DFM produce almost identical forecasts at "
           "longer horizons and the SDFM is most accurate for the three-month "
           "yield at $h=1$. The DNS and FSN restrictions are somewhat "
           "detrimental at longer horizons, although the FSN performs well for "
           "the one-year yield at short horizons.")
tex.append("")
tex.append("\\input{panelA_table.tex}")
tex.append("")
tex.append("\\subsection{Subperiod results}")
tex.append("")
tex.append("Tables~\\ref{tab:sub1}--\\ref{tab:sub2} split the evaluation window "
           "into 1994:01--2009:12 and 2010:01--2026:08. Forecast errors are "
           "considerably smaller in the second subperiod for every model and "
           "horizon, reflecting both lower yield volatility after 2009 and the "
           "expanding estimation sample. In both subperiods the SDFM has the "
           "smallest long-horizon RMSFEs for the 10-year yield (together with "
           "the DFM), and it remains the best model for the three-month yield "
           "at $h=1$ in 1994--2009.")
tex.append("")
tex.append("\\input{sub1_table.tex}")
tex.append("")
tex.append("\\input{sub2_table.tex}")
tex.append("")
tex.append("\\subsection{Diebold--Mariano tests}")
tex.append("")
tex.append("Table~\\ref{tab:dm} reports Diebold--Mariano tests of the SDFM "
           "against the three competitors over the full window. Negative values "
           "indicate lower MSFE for the SDFM. The SDFM significantly beats the "
           "DNS and FSN models at horizons of 12--24 months for most "
           "maturities, while the comparison with the unrestricted DFM is "
           "essentially a tie, as in \\citet*{JKV2014}.")
tex.append("")
tex.append("\\input{dm_table.tex}")
tex.append("")
tex.append("\\section{Conclusion}")
tex.append("")
tex.append("On data updated to August 2026 the conclusions of "
           "\\citet*{JKV2014} continue to hold. Smoothing restrictions on the "
           "factor loadings do not harm forecast accuracy: the SDFM is "
           "effectively as accurate as the unrestricted DFM and dominates the "
           "DNS and FSN models at longer horizons, while using far fewer "
           "loading parameters. The post-2009 subsample shows smaller forecast "
           "errors across all methods. The main caveats are the splice between "
           "the unsmoothed Fama--Bliss and the smoothed GSW/Svensson data "
           "vintages and the extrapolation of the latter at short maturities.")
tex.append("")
tex.append("\\bibliographystyle{plainnat}")
tex.append("\\bibliography{refs}")
tex.append("\\end{document}")

outdir = os.path.join(root, "report")
os.makedirs(outdir, exist_ok=True)

with open(os.path.join(outdir, "Forecasting_Yield_Curve.tex"), "w",
          encoding="utf-8") as fh:
    fh.write("\n".join(tex))

with open(os.path.join(outdir, "insample_table.tex"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(insample))
with open(os.path.join(outdir, "panelA_table.tex"), "w", encoding="utf-8") as fh:
    fh.write(rmsfe_table(
        tabs["panelA"],
        "RMSFE (in percentage points), full evaluation window 1994:01--2026:08. "
        "Bold: smallest RMSFE in the row.",
        "tab:panelA",
    ))
with open(os.path.join(outdir, "sub1_table.tex"), "w", encoding="utf-8") as fh:
    fh.write(rmsfe_table(
        tabs["subperiods"]["1994-2009"],
        "RMSFE (in percentage points), subperiod 1994:01--2009:12.",
        "tab:sub1",
    ))
with open(os.path.join(outdir, "sub2_table.tex"), "w", encoding="utf-8") as fh:
    fh.write(rmsfe_table(
        tabs["subperiods"]["2010-2026"],
        "RMSFE (in percentage points), subperiod 2010:01--2026:08.",
        "tab:sub2",
    ))
with open(os.path.join(outdir, "dm_table.tex"), "w", encoding="utf-8") as fh:
    fh.write(dm_table(
        tabs["dm"],
        "Diebold--Mariano tests of the SDFM against the alternatives, "
        "1994:01--2026:08.",
        "tab:dm",
    ))

# bib file
bib = r"""
@article{JKV2014,
  author  = {Jungbacker, Borus and Koopman, Siem Jan and van der Wel, Michel},
  title   = {Smooth Dynamic Factor Analysis with Application to the {US}
             Term Structure of Interest Rates},
  journal = {Journal of Applied Econometrics},
  year    = {2014},
  volume  = {29},
  number  = {1},
  pages   = {65--90}
}
@article{GSW2007,
  author  = {G\"urkaynak, Refet S. and Sack, Brian and Wright, Jonathan H.},
  title   = {The {U.S.} Treasury Yield Curve: 1961 to the Present},
  journal = {Journal of Monetary Economics},
  year    = {2007},
  volume  = {54},
  pages   = {2291--2304}
}
@article{DL2006,
  author  = {Diebold, Francis X. and Li, Canlin},
  title   = {Forecasting the Term Structure of Government Bond Yields},
  journal = {Journal of Econometrics},
  year    = {2006},
  volume  = {130},
  pages   = {337--364}
}
@article{BM2008,
  author  = {Bowsher, Clive G. and Meeks, Roland},
  title   = {The Dynamics of Economic Functions: Modeling and Forecasting
             the Yield Curve},
  journal = {Journal of the American Statistical Association},
  year    = {2008},
  volume  = {103},
  number  = {484},
  pages   = {1419--1437}
}
"""
with open(os.path.join(outdir, "refs.bib"), "w", encoding="utf-8") as fh:
    fh.write(bib)
print("report files written to", outdir)
