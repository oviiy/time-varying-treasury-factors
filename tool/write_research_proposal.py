"""Build the review proposal and render its LaTeX equations offline.

Uses the existing local matplotlib installation only for mathematical typesetting.
Statistical results are read from the current 9,999-draw replication.
"""
from pathlib import Path
import json, html, re
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
BUILD=ROOT/'.build'
EQ=BUILD/'equations'
EQ.mkdir(parents=True,exist_ok=True)
plt.rcParams['mathtext.fontset']='stix'
FORMULAS={
'model':r'X_{it}=\lambda_i(u_t)^{\prime}F_t+e_{it},\qquad u_t=t/T,\quad F_t\in\mathbb{R}^{3}',
'null':r'H_{0,q}:\ C_t=\Lambda_q^0G_{q,t}\quad\mathrm{for\ all}\ t,\qquad q\in\{3,4,5\}',
'q2null':r'H_0^{(2)}=H_{0,4}\cup H_{0,5},\qquad H_1^{(2)}=H_{1,4}\cap H_{1,5}',
'q2p':r'p^{(2)}=\max\{p_4,p_5\},\qquad\mathrm{reject}\ H_0^{(2)}\ \mathrm{if}\ p^{(2)}<0.01',
'q1':r'H_0^{(1)}=H_{0,3},\qquad H_1^{(1)}=H_{1,3},\qquad p^{(1)}=p_3',
'chain':r'\max\{p_3,p_4,p_5\}<0.01',
'size':r'\Pr_{H_{0,q}}\!\left(\max\{p_4,p_5\}<\alpha\right)\leq\Pr_{H_{0,q}}(p_q<\alpha)\leq\alpha',
'counter':r'C_t=(A+u_tbe_3^{\prime})F_t=AF_t+b(u_tF_{3t})',
'local':r'\widehat\Sigma_t=\frac{1}{T}\sum_{s=1}^{T}k_{st}X_sX_s^{\prime}',
'bandwidth':r'h=\frac{2.35}{\sqrt{12}}T^{-1/5}N^{-1/10}=0.17076',
'm':r'\widehat M_q=\frac{1}{NT}\sum_{i=1}^{N}\sum_{t=1}^{T}(\widehat C_{it,q}-\widetilde C_{it,q})^2',
'j':r'J_q=\frac{T\sqrt{Nh}\,\widehat M_q-\widehat B_q}{\sqrt{\widehat V_q}}\ \xrightarrow{d}\ N(0,1)',
'bias':r'\widehat B_q=\frac{\sqrt{h}}{T^2\sqrt{N}}\sum_{s,t}\left(k_{st}\widehat F_{s,q}^{\prime}\widehat F_{t,q}-\widetilde F_{s,q}^{\prime}\widetilde F_{t,q}\right)^2\sum_i\widehat e_{is,q}^{\,2}',
'variance':r'\widehat V_q=\frac{2}{T^2Nh}\sum_{s\ne r}\overline{K}\!\left(\frac{s-r}{Th}\right)^2\left(\widehat F_{s,q}^{\prime}\widehat\Sigma_{F,q}\widehat F_{r,q}\right)^2\left(\widehat e_{r,q}^{\prime}\widehat e_{s,q}\right)^2',
'moment':r'\widehat\Sigma_{F,q}=\frac{1}{T}\sum_t\widehat F_{t,q}\widehat F_{t,q}^{\prime},\qquad\widehat e_{t,q}=X_t-\widehat C_{t,q}',
'boot':r'X_t^*=\widetilde C_{t,q}+S_q^{1/2}z_t,\qquad z_t\overset{\mathrm{iid}}{\sim}N(0,I_N)',
'cov':r'(S_q)_{ij}=0.99^{|i-j|}\frac{1}{T}\sum_t\widetilde e_{it,q}\widetilde e_{jt,q}',
'p':r'p_q=\frac{1+\sum_{b=1}^{B}\mathbf{1}\{J_{q,b}^*\geq J_q\}}{B+1},\qquad B=9{,}999',
'short':r'y_t(9\mathrm{M})=\frac{y_t(6\mathrm{M})+y_t^{\mathrm{GSW}}(12\mathrm{M})}{2}',
'standard':r'X_{it}=\frac{y_{it}-\overline{y}_i}{s_i},\qquad s_i^2=\frac{1}{T-1}\sum_t(y_{it}-\overline{y}_i)^2',
'dns':r'y_t(\tau)=\beta_{1t}+\beta_{2t}a(\kappa\tau)+\beta_{3t}[a(\kappa\tau)-e^{-\kappa\tau}],\quad a(x)=\frac{1-e^{-x}}{x}',
}

def render_equations():
    for key,tex in FORMULAS.items():
        fig=plt.figure(figsize=(15,1.2))
        fig.text(.01,.5,'$'+tex.replace(r'\xrightarrow{d}',r'\overset{d}{\longrightarrow}')+'$',fontsize=29,color='#122D36',va='center')
        for ext in ['png','svg']:
            fig.savefig(EQ/f'{key}.{ext}',dpi=190,bbox_inches='tight',pad_inches=.12,transparent=True)
        plt.close(fig)
    (EQ/'latex.json').write_text(json.dumps(FORMULAS,indent=2),encoding='utf8')

def build():
    d=json.loads((ROOT/'results/monthly_results.json').read_text())
    assert all(r['B']==9999 for r in d['tests'])
    R={r['R']:r for r in d['tests']}
    pq=d['decisions']['p_question_2']
    assert not d['decisions']['question_2_rejected'], 'Rewrite interpretation for changed evidence'
    blocks=[]
    def heading(t): blocks.append(('h',t))
    def para(t): blocks.append(('p',t))
    def eq(k): blocks.append(('eq',k))
    heading('1. Research aim and contribution')
    para('This study asks whether the loadings of a three-factor representation of the U.S. Treasury yield curve change over time. It applies Su and Wang (2017) to twenty years of monthly yield data. Before interpreting a rejection of fixed three-factor loadings as evidence requiring time variation, the study tests whether fixed four- or five-factor representations remain plausible. The contribution is a focused empirical application and replication of the published estimation and testing framework.')
    para('Diebold and Li (2006) motivate the familiar level, slope and curvature representation. With a fixed decay parameter, their three loading functions remain constant while the three factor values change each month. Bai (2003) provides the large-dimensional PCA estimation foundation. Su and Wang (2017) provide local PCA and the loading-stability test used here. Their article is a general factor-model paper, rather than a Treasury yield-curve application. PCA coordinates do not automatically identify the economic level, slope and curvature factors.')
    eq('dns')
    para('The Nelson–Siegel expression above supplies economic motivation only. The empirical tests below use unrestricted PCA common components. The proposed study does not estimate a changing Nelson–Siegel decay parameter or evaluate forecasting performance.')
    heading('2. Model and the fixed-factor explanation')
    eq('model')
    para('Here i indexes maturities, t indexes months, X is the standardized yield, F is the common factor vector, and e is the residual. A loading measures how a maturity responds to a factor. The common component C contains the factor contribution across maturities. Fixed loadings still allow factors to change every month. Because factors and loadings admit rotations, individual loading paths alone cannot establish instability. The formal test compares estimated common components.')
    eq('null')
    para('For each q, the null states that the common component has a constant N by q loading matrix and q effective factors, under the maintained identification, factor-strength and error conditions. Effective factors exclude zero-padding and rank-deficient representations. H1,q is the absence of this fixed q-factor representation within the maintained model class. The smoothly varying alternatives against which the Su–Wang test is consistent also require the paper’s regularity and separation conditions.')
    para('A simple counterexample explains why the higher-dimensional check matters. Let A contain three fixed loading columns, b be another fixed loading vector, and e3 select the third coordinate. Then a varying three-factor representation can admit a fixed four-factor representation:')
    eq('counter')
    para('If the columns of [A,b] and the augmented factors are sufficiently independent, the right-hand side has four effective fixed factors. A changing three-factor loading plot therefore does not, by itself, exclude a fixed higher-dimensional explanation. Su–Wang Section 4.5, Assumption A.9 and Theorem 4.4 motivate this separation issue. Theorem 4.4 establishes consistency under assumptions, so an empirical rejection cannot prove A.9 or reverse the theorem.')
    heading('3. Question 2 first: can more fixed factors explain the apparent variation?')
    eq('q2null')
    para('The composite null says that at least one of the fixed four- and five-factor candidates is valid. Rejecting it requires rejecting both candidates. For q=4 and q=5 separately, estimate the fixed and local models at the same rank and compute the Su–Wang statistic and its own null bootstrap distribution. Comparing local three-factor and fixed five-factor fits directly would not be the published same-rank test.')
    eq('q2p')
    para('This intersection-union decision rule is specified for this application. It is not a separate theorem or statistic attributed to Su and Wang. If each component p-value is valid, it controls rejection of the composite null at 1% without requiring independence. For either true component q in {4,5}:')
    eq('size')
    para('There is no additional standard-normal assumption for the maximum p-value. Failure to reject this composite null means the selected fixed-factor explanation has not been excluded. It does not establish that the non-rejected model is true. The scope is explicitly limited to four and five effective fixed factors, rather than every possible higher dimension.')
    heading('4. Question 1: do three-factor loadings vary over time?')
    eq('q1')
    para('Reject H0,(1) when p3<0.01. The reference alternative allows smoothly changing loadings under the Su–Wang assumptions. Report this test even if Question 2 fails, but reserve the stronger interpretation for cases where Question 2 also rejects. The complete required chain is:')
    eq('chain')
    para('Even a successful chain would support instability relative to the specified fixed candidates, conditional on valid calibration. It would not identify the true factor count as exactly three, establish unique loading coordinates, prove Assumption A.9, or exclude all higher-dimensional fixed models. The 1% level is a predeclared decision threshold. The analysis tests null hypotheses using a null distribution, rather than “rejecting a distribution at p=0.01.”')
    heading('5. Twenty-year monthly yield panel')
    para('The sample contains 240 monthly observations from September 2006 through August 2026 and 17 maturities: 3, 6, 9, 12, 15, 18, 21, 24, 30, 36, 48, 60, 72, 84, 96, 108 and 120 months. Select the last available GSW parameter date in each month. The resulting observation dates run from 29 September 2006 through 31 August 2026. Standardize each maturity once over the full sample using the sample standard deviation. All estimation is retrospective.')
    eq('standard')
    para('Following the supervisor’s Word note and the JKV example, reconstruct maturities of twelve months and longer from the published Gürkaynak–Sack–Wright (GSW) Svensson parameters. Replace the first two maturities with FRED DGS3MO and DGS6MO, then interpolate the nine-month point as below. These rules apply throughout this standalone sample. The 2010 boundary in the example belongs to its historical-panel splice and does not create a 2010 break in this panel.')
    eq('short')
    para('FRED observations match the selected GSW date in all 240 months. A same-month backward fallback is specified for missing source dates but was not needed. The completed panel has no missing values. Reconstructed annual-maturity GSW yields agree with the published values within 0.000051 percentage point, consistent with their reporting precision. Source URLs, download times and file hashes are retained with the data.')
    para('The result is a GSW+FRED yield panel. GSW long maturities are fitted continuously compounded zero-coupon yields, while the two FRED short rates use an investment-basis convention. The interpolated nine-month rate inherits that mixture. This construction follows the supplied advice but is not a homogeneous zero-coupon dataset. Its seventeen maturities also share a fitted-curve construction and are not seventeen independent bond prices.')
    heading('6. Estimation, null distribution and rejection rule')
    para('For each q=3,4,5, use global PCA for the fixed common component and local PCA for the varying common component. Local PCA uses the Epanechnikov kernel with Su–Wang’s boundary normalization. The bandwidth is fixed before interpreting the tests:')
    eq('local'); eq('bandwidth')
    para('The resulting bandwidth corresponds to about 40.98 months on either side of an interior date. kst denotes the boundary-adjusted kernel weight. Factor normalization follows the published PCA construction and signs use the first maturity row convention. No date-dependent Procrustes rotation enters the statistic. Both sides of every comparison retain q factors.')
    eq('m'); eq('j')
    para('M is the average squared difference between the local and fixed common components. B-hat corrects smoothing bias, and V-hat studentizes the discrepancy. The displayed standard-normal limit applies under the original null and regularity assumptions as N and T grow. Its one-sided 1% critical value is approximately 2.326. The primary empirical decision uses a rank-specific bootstrap distribution because the approximation need not be accurate in this sample. The appendix specifies the implemented corrections.')
    eq('boot'); eq('cov'); eq('p')
    para('Follow Section 4.6 with Gaussian innovations independent across dates and a shrunken cross-maturity covariance from fixed-model residuals. Re-estimate both PCA models and J in each of 9,999 draws per rank. Seeds are 20170003, 20170004 and 20170005. The primary p-value uses the displayed add-one upper-tail formula. Report the empirical 99th percentile as a descriptive critical-value cross-check, while the exact decision uses p<0.01. With no exceedances the reported p-value is 0.0001, not zero.')
    heading('7. Preliminary results under the specified bootstrap')
    blocks.append(('table',None))
    para(f'Question 2 does not reject: max(p4,p5)={pq:.4f}>0.01. The fixed five-factor candidate remains unexcluded. Question 1 rejects the fixed three-factor null under this calibration, with p3={R[3]["bootstrap_p_add_one"]:.4f}. The joint requirement is therefore not met. The preliminary conclusion is that a fixed three-factor representation is challenged, but the current results do not establish time variation beyond the selected higher-dimensional fixed alternatives.')
    para(f'The static three-factor fit explains {100*R[3]["static_variance_share"]:.4f}% of standardized yield variation. This is descriptive compression, not a loading-stability test. These are newly computed monthly-panel results, rather than results carried over from the earlier weekly analysis.')
    heading('8. Conditions for a final empirical conclusion')
    para('These results are preliminary and conditional on the specified Gaussian bootstrap. The published theory requires large dimensions and restrictions on residual dependence. Here N=17, and the median lag-one local-residual correlations are approximately '+', '.join(f'{R[q]["local_residual_lag1_median"]:.3f}' for q in [3,4,5])+' for q=3,4,5. The implemented bootstrap does not reproduce serial residual dependence. This is a material calibration concern. More bootstrap draws and a 1% threshold do not correct invalid assumptions.')
    para('The next required step is a focused finite-sample null simulation at N=17 and T=240 to assess empirical rejection frequencies at the nominal 1% level. It should include a fixed-factor design with the residual persistence seen in this application, and state any needed calibration change before giving confirmatory interpretations. This validation has not yet been completed. The current implementation has passed equation-level and data-provenance checks, which cannot certify statistical size.')
    para('The final study will report the same two questions and the same candidate ranks regardless of outcome. A non-rejection of the five-factor candidate is a substantive result. The present scope remains estimation and stability testing, with no additional forecasting exercise or complex collection of secondary methods.')
    heading('Appendix. Feasible statistic and implementation conventions')
    eq('bias'); eq('variance'); eq('moment')
    para('These expressions follow the feasible statistic on Su–Wang p. 92. The local residual vector is e-hat, while the null bootstrap uses fixed-model residuals e-tilde. The kernel convolution K-bar(v) is the integral of K(w)K(w+v). Both ordered off-diagonal pairs enter the variance sum. Sigma-F-hat is the implemented sample second-moment plug-in. This is a new equation-based implementation, rather than a verified run of the authors’ original program.')
    heading('References')
    refs=[('Su, L., and Wang, X. (2017). On time-varying factor models: Estimation and testing. Journal of Econometrics, 198(1), 84–101.','https://doi.org/10.1016/j.jeconom.2016.12.004'),('Diebold, F. X., and Li, C. (2006). Forecasting the term structure of government bond yields. Journal of Econometrics, 130(2), 337–364.','https://doi.org/10.1016/j.jeconom.2005.03.005'),('Bai, J. (2003). Inferential theory for factor models of large dimensions. Econometrica, 71(1), 135–171.','https://doi.org/10.1111/1468-0262.00392'),('Gürkaynak, R. S., Sack, B., and Wright, J. H. (2007). The U.S. Treasury yield curve: 1961 to the present. Journal of Monetary Economics, 54(8), 2291–2304. Data documentation.','https://www.federalreserve.gov/data/nominal-yield-curve.htm'),('Federal Reserve Bank of St. Louis. DGS3MO and DGS6MO, Treasury constant-maturity rates.','https://fred.stlouisfed.org/series/DGS3MO')]
    for title,url in refs: blocks.append(('ref',(title,url)))
    para('Local construction guidance: references/关于收益率曲线数据.docx and references/JKV2014-data/. Su–Wang page references refer to the supplied published article. Data and preliminary results were generated on 9 September 2026.')
    css=(ROOT/'tool/proposal_style.css').read_text(encoding='utf8')
    css+=' .eq svg{max-width:100%;height:auto;max-height:110px} .eq{margin:24px 0} .eq.large svg{max-height:140px} @media print{h2{break-after:avoid}.eq{break-inside:avoid}}'
    out=['<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Research Proposal — Monthly Treasury Factor Loadings</title><style>'+css+'</style></head><body><main><header class="title"><div class="kicker">Research proposal and preliminary results</div><h1>Time-Varying Factor Loadings in the U.S. Treasury Yield Curve</h1><div class="subtitle">A monthly application of Su and Wang (2017)</div><div class="date">Supervisor review · 9 September 2026 · 1% significance level</div></header><div class="executive"><b>Current finding.</b> The three-factor stability test rejects under the specified bootstrap, but the fixed five-factor explanation remains unexcluded. The required higher-factor exclusion step therefore fails.</div>']
    tex=[r'\documentclass[11pt]{article}',r'\usepackage[margin=1in]{geometry}',r'\usepackage{amsmath,amssymb,booktabs,hyperref}',r'\usepackage[T1]{fontenc}',r'\title{Time-Varying Factor Loadings in the U.S. Treasury Yield Curve}',r'\author{Research proposal and preliminary results}',r'\date{9 September 2026}',r'\begin{document}\maketitle']
    def esc(t):
        return t.replace('&',r'\&').replace('%',r'\%').replace('_',r'\_').replace('–','--').replace('’',"'").replace('“','``').replace('”',"''").replace('Gürkaynak',r'G\"urkaynak')
    for kind,value in blocks:
        if kind=='h': out.append('<h2>'+html.escape(value)+'</h2>'); tex.append(r'\section*{'+esc(value)+'}')
        elif kind=='p':
            out.append('<p>'+html.escape(value)+'</p>')
            if not value.startswith('Local construction'): tex.append(esc(value)+'\n')
            else: tex.append('Local construction guidance: the supplied supervisor Word note and JKV2014-data reference folder. Data and results generated 9 September 2026.')
        elif kind=='eq':
            svg=(EQ/f'{value}.svg').read_text(); svg=svg[svg.index('<svg'):]
            out.append('<div class="eq" role="math" aria-label="'+html.escape(FORMULAS[value],quote=True)+'">'+svg+'</div>')
            tex.append('\\[\n'+FORMULAS[value]+'\n\\]')
        elif kind=='table':
            heads=['Question / rank','Observed J','99% critical value','Bootstrap p','Decision at 1%']
            rows=[[f'Q2 / q={q}' if q!=3 else 'Q1 / q=3',f'{R[q]["J"]:.3f}',f'{R[q]["critical_99"]:.3f}',f'{R[q]["bootstrap_p_add_one"]:.4f}','Reject' if R[q]['reject_1pct'] else 'Do not reject'] for q in [4,5,3]]
            out.append('<table><thead><tr>'+''.join('<th>'+h+'</th>' for h in heads)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+c+'</td>' for c in row)+'</tr>' for row in rows)+'</tbody></table><p class="caption">9,999 draws per rank. Primary decisions use the add-one upper-tail p-value. Conditional bootstrap results, with finite-sample size still to be validated.</p>')
            tex.extend([r'\begin{center}\small\begin{tabular}{lrrrr}\toprule',r'Question / rank & $J$ & 99\% critical & $p$ & Decision \\ \midrule']+[' & '.join(esc(c) for c in row)+r' \\' for row in rows]+[r'\bottomrule\end{tabular}\end{center}'])
        else:
            title,url=value
            out.append('<p class="caption">'+html.escape(title)+' <a href="'+url+'">Source</a></p>')
            tex.append(esc(title)+r' \url{'+url+'}\n\n')
    out.append('<div class="footer">Reproducible inputs and results: data/derived/monthly_yields_2006_2026.csv and results/monthly_results.json. Earlier research drafts are retained in archive.</div></main></body></html>')
    tex.append(r'\end{document}')
    (ROOT/'supervisor-research-proposal.html').write_text('\n'.join(out),encoding='utf8')
    (ROOT/'supervisor-research-proposal.tex').write_text('\n'.join(tex),encoding='utf8')
    print('Wrote proposal HTML and LaTeX source')

if __name__=='__main__':
    import sys
    render_equations()
    if '--equations-only' not in sys.argv: build()

