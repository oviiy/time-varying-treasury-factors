import fs from 'node:fs/promises';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { Presentation, PresentationFile } from '@oai/artifact-tool';

const root=process.cwd(), skill=process.env.PRESENTATIONS_SKILL_DIR;
const out=path.join(root,'wk12','slides','Week12_Research_Update_EN_Final.pptx');
const build=path.join(root,'wk12','.slide-build');
const assets=path.join(root,'wk12','slides','assets');
const imageBytes={};
for(const name of ['yield_curves.png','h0_eq.png','h1_eq.png','real_test.png','dgp_eq.png','dgp_error_eq.png','autocorr_eq.png','bandwidth_eq.png','ar_eq.png']) imageBytes[name]=new Uint8Array(await fs.readFile(path.join(assets,name)));
const C={paper:'#F6F3EC',navy:'#172554',teal:'#0F766E',grey:'#5E6878',ink:'#152033',mist:'#E7ECF3',white:'#FFFFFF',red:'#A44A42',pale:'#D8EAE7'};
const P=Presentation.create({slideSize:{width:1280,height:720}});
function box(s,x,y,w,h,fill=C.white,stroke='none'){return s.shapes.add({geometry:'rect',position:{left:x,top:y,width:w,height:h},fill,line:{style:'solid',fill:stroke,width:stroke==='none'?0:1}})}
function txt(s,t,x,y,w,h,size=20,color=C.ink,bold=false,face='Arial',align='left'){
 const q=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{style:'solid',fill:'none',width:0}});
 q.text=t;q.text.style={typeface:face,fontSize:size,color,bold,alignment:align,verticalAlignment:'middle',wrap:'square',autoFit:'none',insets:0};return q;
}
function img(s,name,x,y,w,h){s.images.add({blob:imageBytes[name],contentType:'image/png',position:{left:x,top:y,width:w,height:h},fit:'contain',alt:name.replace('.png','')})}
function base(kicker,title,sub,n,take,sources=''){
 const s=P.slides.add();s.background.fill=C.paper;
 txt(s,kicker.toUpperCase(),52,19,950,30,16,C.teal,true);
 box(s,52,54,1176,2,C.navy);
 txt(s,title,52,68,1170,57,33,C.navy,true,'Georgia');
 txt(s,sub,52,124,1170,46,20,C.grey);
 box(s,52,629,1176,50,C.navy);txt(s,take,70,637,1138,34,20,C.white);
 txt(s,String(P.slides.items.length).padStart(2,'0'),1184,682,43,20,13,C.grey,false,'Arial','right');
 s.speakerNotes.text=sources;return s;
}
function heading(s,t,x,y,w){txt(s,t.toUpperCase(),x,y,w,28,18,C.teal,true);box(s,x,y+30,w,2,C.teal)}
function metric(s,x,y,w,label,value,note,color=C.teal){box(s,x,y,w,125,C.white);txt(s,label,x+14,y+10,w-28,23,15,C.grey,true);txt(s,value,x+14,y+35,w-28,56,37,color,true,'Georgia');txt(s,note,x+14,y+93,w-28,23,14,C.grey)}
function row(s,y,cells,widths,x=52,h=44,shade=false,fs=18){let xx=x;cells.forEach((v,i)=>{box(s,xx,y,widths[i],h,shade?C.mist:C.white,C.paper);txt(s,String(v),xx+8,y+4,widths[i]-16,h-8,Math.max(fs,17),i===0?C.navy:C.ink,i===0);xx+=widths[i]})}
function bars(s,x,y,w,h,labels,vals,colors,max=100){const gap=12,bw=(w-gap*(labels.length-1))/labels.length;labels.forEach((lab,i)=>{const bh=h*vals[i]/max;box(s,x+i*(bw+gap),y+h-bh,bw,bh,colors[i]);txt(s,`${vals[i]}%`,x+i*(bw+gap),y+h-bh-29,bw,24,17,C.navy,true,'Arial','center');txt(s,lab,x+i*(bw+gap)-5,y+h+7,bw+10,40,16,C.grey,false,'Arial','center')})}

// 1 — cover
{
 const s=P.slides.add();s.background.fill=C.navy;box(s,58,58,97,5,C.teal);
 txt(s,'TREASURY FACTOR STABILITY · RESEARCH UPDATE',58,87,1100,36,19,'#9FD7D0',true);
 txt(s,'When do fixed factor loadings\nstop describing Treasury yields?',58,169,1140,164,48,C.white,true,'Georgia');
 txt(s,'Bandwidth, residual persistence, and valid size–power inference',60,378,1065,75,25,C.white);
 box(s,60,504,1146,1,'#526188');
 txt(s,'JKV zero-coupon yields  ·  Treasury CMT yields  ·  Su–Wang-style test  ·  AR diagnostics',60,529,1100,44,19,'#D9E4EE');
 txt(s,'21 November 2026',60,650,1100,23,14,'#B8C6D5');
 s.speakerNotes.text='Project summary. Sources and exact simulation records are in wk9, wk11 and wk12 of this repository.';
}
// Executive result — orient the reader before the methods
{
 const s=base('Highlights','What the evidence now says','The full-sample test comes first; break dates are downstream of a valid rejection.',0,'Main unresolved question: can we distinguish changing loadings from changing residual covariance?');
 const cards=[
  [52,184,'01  The AR problem','With no loading change, adding error AR(0.3) moves false rejection from 3.5% to 95% for JKV (T=240).'],
  [646,184,'02  Bandwidth is diagnostic','Smaller h reduces fitted residual AR, but JKV false rejection rises from 92% to 98.5% in the AR size experiment.'],
  [52,393,'03  AR modeling tradeoff','AR(1)–AR(3) fit checks and AR bootstraps reduce false rejection; weak-factor detection then falls sharply.'],
  [646,393,'04  Conditional progress','A targeted fourth-shape test reaches size 4.0–5.6% and weak-factor power 58–90% under stable AR errors.']
 ];
 for(const [x,y,h,b] of cards){box(s,x,y,560,175,C.white);box(s,x,y,7,175,C.teal);txt(s,h,x+23,y+15,520,34,21,C.navy,true);txt(s,b,x+23,y+56,515,105,19,C.ink)}
 s.speakerNotes.text='Results all from existing repository files. JKV T240 iid and AR0.3 cells: wk10/results/bootstrap_study_summary.csv. Bandwidth null AR0.3: wk11/results/bandwidth_test_summary.csv. Targeted test: wk12/results/ns_shape_refined_summary_start1000.csv. These results come from different designs; cards are a roadmap, not a pooled comparison.';
}
// 2 — context
{
 const s=base('I · Research question','What is stable in the yield curve?','A three-factor fit can be excellent while its residuals invalidate a stability test.',2,'Research sequence: fit the curve → calibrate the test → interpret rejection → locate a date.');
 img(s,'yield_curves.png',52,185,555,335);heading(s,'Two distinct yield panels',638,183,590);
 row(s,228,['Panel','Maturities','Analysis window'],[190,190,210],638,42,true,15);
 row(s,270,['JKV zero-coupon','17','1970–2009'],[190,190,210],638,46,false,17);
 row(s,316,['Treasury par CMT','8','1990–2009'],[190,190,210],638,46,true,17);
 txt(s,'Yield definitions differ; we analyze panels separately. For matched AR diagnostics, both use 1990–2009.',640,389,566,79,18,C.ink);
 txt(s,'Core question: can loadings remain fixed over time at a chosen rank d? A rejection is not itself a break date.',640,488,566,88,19,C.navy,true);
 txt(s,'12 Nov meeting priority: calibrate the full-sample test first.',640,566,566,31,17,C.teal,true);
 s.speakerNotes.text='Local sources: wk11 source deck slides 2–3; wk11 results. JKV full panel T=480, Treasury matched panel T=240. The plot is from the original deck.';
}
// 3 — model
{
 const s=base('I · Reference framework','Su–Wang asks whether loadings stay fixed','The full-sample statistic compares global PCA with kernel-local PCA.',3,'A full-sample rejection answers “did something change?”, not “when did it change?”.','Su and Wang (2017), https://ink.library.smu.edu.sg/context/soe_research/article/2778/viewcontent/Time_VaryingFactorModels_JoE2017_Su_Wang.pdf');
 txt(s,'yᵢₜ = wᵢᵀ βₜ + εᵢₜ',74,215,430,47,28,C.navy,false,'Georgia');img(s,'h0_eq.png',74,305,315,37);img(s,'h1_eq.png',74,372,315,37);
 heading(s,'How the comparison works',648,190,560);
 row(s,239,['Global PCA','one loading matrix Λ for all t'],[170,390],648,52,true,17);
 row(s,291,['Local PCA','Λ varies smoothly around each t'],[170,390],648,52,false,17);
 row(s,343,['Bootstrap','critical value under fixed Λ'],[170,390],648,52,true,17);
 txt(s,'The paper’s Gaussian bootstrap allows same-month cross-maturity covariance, but its simulated shocks are independent across months.',648,423,560,115,20,C.ink);
 txt(s,'Our applications test d = 3, 4, 5 separately.',648,555,560,30,19,C.teal,true);
}
// Explicit comparison with the published Monte Carlo design and author code
{
 const s=base('I · Replication boundary','Is our size experiment identical to the paper?','No. The question is the same; the yield-calibrated DGP and Python implementation are different.',0,'Report “Su–Wang-style Python test under AR errors,” not a replication of the authors’ size table.');
 heading(s,'Published Monte Carlo',52,184,557);
 box(s,52,225,557,239,C.white);
 txt(s,'• Two factors; N and T mainly 100 or 200\n• Factors have AR(0.6) and AR(0.3) dynamics\n• Null errors are independent across months\n• Power changes loadings at fixed factor rank',70,239,518,210,20,C.ink);
 heading(s,'Our yield-curve experiment',650,184,558);
 box(s,650,225,558,239,C.white);
 txt(s,'• Three or four yield-calibrated factors; N = 8 or 17\n• Error AR(0.3/0.6) is the new stress test\n• Same factor count and loadings under size null\n• Marginal error variance held constant',668,239,521,210,20,C.ink);
 box(s,52,485,1156,112,C.pale);
 txt(s,'Code audit',68,494,240,30,21,C.navy,true);
 txt(s,'Our equation-based Python J is not numerically matched to the supplied MATLAB SM variants. Boundary handling, covariance/standardization, and the active h formula differ. A same-input MATLAB–Python check remains open.',68,526,1120,60,19,C.ink);
 s.speakerNotes.text='Primary paper Su & Wang (2017) §§4.6–5 and A.7; local references/su_wang_2017.txt. Supplied MATLAB references/matlab code-revised/main_mod_test_bootstrap.m and test_common_component.m. Static audit wk3/SU_WANG_CODE_AND_DATA_PRELIMINARY_AUDIT.md; current source wk10/su_wang_monthly.py. Paper h=(2.35/sqrt12)T^-1/5 N^-1/10; supplied MATLAB bootstrap main active h omits N factor. No numeric same-input reproduction completed.';
}
// 4 — original evidence
{
 const s=base('I · Motivation','Real-data rejections need calibration','Exploratory JKV and Treasury results motivated known-truth simulation before interpretation.',4,'A rejection in real data is informative only if its false-rejection rate is credible.');
 img(s,'real_test.png',52,185,570,340);heading(s,'Exploratory full-sample result',652,188,556);
 row(s,232,['Panel','d = 3','d = 4','d = 5'],[230,108,108,110],652,43,true,16);
 row(s,275,['JKV zero-coupon','Reject','No','No'],[230,108,108,110],652,52,false,17);
 row(s,327,['Treasury CMT','Reject','Reject','Reject'],[230,108,108,110],652,52,true,17);
 txt(s,'The pattern could reflect loading instability, too few factors, or persistent model error. The simulations test these mechanisms separately; they do not yet identify the cause of a real-data rejection.',654,409,550,149,20,C.ink);
 s.speakerNotes.text='Original empirical results from Week 9/11 deck. These are exploratory because the serial-null calibration is unresolved.';
}
// 5 — benchmark
{
 const s=base('II · Independent-error benchmark','The initial size and power looked good','JKV-calibrated NS3 baseline; size uses no change, power adds a fourth factor.',5,'Good calibration under independent monthly errors does not establish calibration for real yields.');
 img(s,'dgp_eq.png',58,206,495,51);img(s,'dgp_error_eq.png',58,292,425,47);
 txt(s,'ρ = 0 here; the later stress test changes error persistence.',58,347,710,29,19,C.grey);
 metric(s,792,186,185,'No break','3.8%','size at nominal 5%');
 metric(s,995,186,215,'Strong fourth','≈100%','power; three dates');
 heading(s,'What was simulated',52,390,1156);
 row(s,432,['Sample','N = 17; T = 480 months','JKV-calibrated loadings and noise'],[180,365,611],52,46,false,17);
 row(s,478,['Break dates','T/3, T/2, 2T/3','Known in the DGP; unknown to the test'],[180,365,611],52,46,true,17);
 row(s,524,['Alternative','three → four factors','Su–Wang varies loadings at fixed rank'],[180,365,611],52,46,false,17);
 s.speakerNotes.text='Week 9 final size R=500: 3.8%. Strong fourth factor power approximately 100% at T/3,T/2,2T/3. Half-strength T/2 power 87.5%. Su–Wang original power DGP changes loadings at fixed factor count, so numerical power is not directly comparable.';
}
// 6 — AR issue
{
 const s=base('II · Diagnostic','Persistent residuals meet a fragile null','Matched yields have serial residuals; we then generate fixed-loading panels with controlled error AR.',6,'With no loading change, AR(0.3) errors cause severe false rejection in our Python test.');
 img(s,'autocorr_eq.png',52,202,355,38);
 heading(s,'Matched 1990–2009 residual AR(1)',52,280,555);
 row(s,323,['Panel','d = 3','d = 4'],[271,142,142],52,43,true,17);
 row(s,366,['JKV 8 tenors','0.717','0.554'],[271,142,142],52,45,false,18);
 row(s,411,['Treasury 8 tenors','0.694','0.513'],[271,142,142],52,45,true,18);
 heading(s,'Size (%) under fixed loadings; T = 240',648,281,558);
 bars(s,660,355,530,135,['J .0','C .0','J .3','C .3','J .6','C .6'],[3.5,3.5,95,62.5,100,100],[C.teal,C.navy,C.teal,C.navy,C.teal,C.navy]);
 txt(s,'J = JKV 17; C = Treasury 8. Same factor rank and loading structure across error settings; no break is planted.',54,529,1144,67,20,C.ink);
 s.speakerNotes.text='Matched residual AR from wk11 source slide26, 1990–2009. Size bars from wk10/results/bootstrap_study_summary.csv: JKV17 3.5/95/100 and Treasury8 3.5/62.5/100 at rho 0/.3/.6, R200, B199, T240, nominal5%. Separate calibration panels; only the DGP error persistence changes across scenario definitions. Factor paths remain sampled from the same calibrated law, not identical realized paths across separately seeded cells.';
}
// Controlled explanation of the large size distortion
{
 const s=base('II · Causal check','Why does false rejection rise so much?','We inspected the stored panel-level statistic, not only the rejection percentages.',0,'This identifies a major driver in our implementation; it is not proof about the authors’ MATLAB code.');
 row(s,186,['JKV17 fixed-loading null','Error ρ = 0','Error ρ = 0.3','Error ρ = 0.6'],[380,258,258,260],52,47,true,18);
 row(s,233,['Median observed J','1.03','7.43','19.63'],[380,258,258,260],52,66,false,21);
 row(s,299,['False rejection at 5%','3.5%','95.0%','100%'],[380,258,258,260],52,66,true,21);
 heading(s,'What is held fixed?',52,394,555);
 txt(s,'Three true factors, fixed loadings, the factor law, and each maturity’s marginal error variance. The DGP changes the error’s persistence, not its overall scale.',53,438,552,121,20,C.ink);
 heading(s,'What checks point to AR?',648,394,560);
 txt(s,'The iid-error control is near 5%; the observed J shifts sharply as ρ rises. A bootstrap using the simulation’s true AR parameters removes over-rejection, though it becomes conservative.',649,438,549,121,20,C.ink);
 s.speakerNotes.text='Fresh tabulation from wk10/results/bootstrap_panel_results.jsonl and bootstrap_study_summary.csv: R200, B199, JKV17, T240, nominal5%. Median J=1.025421,7.425669,19.628319 at rho0,.3,.6. Oracle-AR bootstrap size=2.5%,1.0%,0.5%, which is conservative and diagnostic only. Error rescaling sqrt(1-rho^2) is in wk10/factor_models.py. Separate scenario seeds mean a distributional controlled comparison, not paired realized panels. Other contributors including small N, factor persistence and Python/MATLAB differences are not excluded.';
}
// 7 — advisor's new hypothesis
{
 const s=base('III · Advisor hypothesis','First check the bandwidth h with rank fixed','The 18 November advice: persistent Su–Wang residuals may indicate an overly wide h or too few factors.',7,'We treated h and rank as diagnostic hypotheses, then checked whether the test size actually improved.');
 img(s,'bandwidth_eq.png',54,188,282,43);
 txt(s,'c = 1 uses the paper rule; c < 1 uses fewer nearby months to estimate each local loading.',414,185,780,55,18,C.ink);
 heading(s,'Observed local-fit diagnostic',52,266,561);
 row(s,309,['Panel; d = 3','c = 1','c = 0.5'],[265,145,151],52,43,true,16);
 row(s,352,['JKV 17 residual AR(1)','0.452','0.355'],[265,145,151],52,53,false,18);
 row(s,405,['Treasury 8 residual AR(1)','0.619','0.517'],[265,145,151],52,53,true,18);
 heading(s,'What h selection actually asks',647,266,561);
 txt(s,'In-sample residual persistence falls as h narrows. A six-month blocked CV checks reconstruction of withheld months; it does not choose the h that whitens residuals or validate a p-value.',649,316,554,140,18,C.ink);
 box(s,647,478,561,91,C.pale);txt(s,'At c = 0.25, JKV residual AR falls to 0.216, but the median effective local sample is only about 14.',663,491,532,65,18,C.navy,true);
 s.speakerNotes.text='Advisor message 18 Nov 2026 and meeting transcript 12 Nov 2026, 15:25 onward. Sources: wk11/WEEK11_BANDWIDTH_AND_INFERENCE.md §§1–2; wk11/results/bandwidth_real_grid.csv. JKV full 17, Treasury full historical 8, not matched panel. CV excludes a six-month block plus six-month gaps on each side.';
}
// 8 — separate the mechanisms in a known-truth experiment
{
 const s=base('III · Mechanism check','A persistent residual has more than one cause','With the true factor count and error process known, we varied rank, h and AR separately.',8,'Narrow h can hide genuine error AR; a white-looking fitted residual is not proof of a valid null.');
 heading(s,'No loading change in any row',52,186,1156);
 row(s,230,['Truth / fit','h / paper rule','JKV residual AR','Treasury residual AR'],[420,220,258,258],52,46,true,16);
 row(s,276,['3 factors, i.i.d. error / fit 3','1.0','−0.057','−0.049'],[420,220,258,258],52,55,false,17);
 row(s,331,['3 factors, AR(0.3) error / fit 3','1.0','0.223','0.231'],[420,220,258,258],52,55,true,17);
 row(s,386,['4 factors, i.i.d. error / fit 3','1.0','0.070','0.322'],[420,220,258,258],52,55,false,17);
 row(s,441,['3 factors, AR(0.3) error / fit 3','0.25','0.050','0.075'],[420,220,258,258],52,55,true,17);
 row(s,496,['4 factors, AR(0.3) error / fit 4','1.0','0.200','0.207'],[420,220,258,258],52,55,false,17);
 txt(s,'Missing a factor can create persistence, but a correctly fitted three- or four-factor model with AR errors does too. A very narrow h can hide that genuine persistence.',54,555,1147,55,18,C.ink);
 s.speakerNotes.text='wk11/results/bandwidth_truth_summary.csv; 60 simulated T=240 panels per cell. Values are averages over panels of maturity-median residual AR(1). The error AR0.3 and iid scenarios have the same marginal error variance. The c=.25 window is diagnostic and has small effective N.';
}
// 9 — bandwidth times inference
{
 const s=base('III · Inference check','A narrower h did not rescue the iid-month bootstrap','Same no-break AR(0.3) DGP; nominal 5%; 200 panels per cell and up to 199 bootstrap draws.',9,'Choosing h and calibrating the null are separate tasks; the full selection pipeline must be resampled.');
 row(s,187,['Panel','c','IID-bootstrap size','AR-bootstrap size','AR-bootstrap power'],[242,130,256,265,263],52,45,true,18);
 row(s,232,['JKV 17','0.5','98.5%','3.0%','20.5%'],[242,130,256,265,263],52,48,false,18);
 row(s,280,['JKV 17','1.0','92.0%','1.0%','19.5%'],[242,130,256,265,263],52,48,true,18);
 row(s,328,['JKV 17','2.0','62.5%','2.0%','20.0%'],[242,130,256,265,263],52,48,false,18);
 row(s,376,['Treasury 8','0.5','89.5%','3.0%','21.0%'],[242,130,256,265,263],52,48,true,18);
 row(s,424,['Treasury 8','1.0','60.0%','1.0%','15.5%'],[242,130,256,265,263],52,48,false,18);
 row(s,472,['Treasury 8','2.0','28.5%','2.0%','11.0%'],[242,130,256,265,263],52,48,true,18);
 txt(s,'“Power” here detects a half-strength fourth factor at T/2. The iid-month bootstrap’s high detection is not useful because it also rejects many no-break panels.',54,541,1138,62,20,C.ink);
 s.speakerNotes.text='wk11/results/bandwidth_test_summary.csv and bandwidth_ar_test_summary.csv. R200 each. Same panels across fixed bandwidths within each study. The AR bootstrap is per-tenor AR1 fitted from fixed-rank residuals, with factor/statistic refitting in each draw. Selected-bandwidth bootstrap also repeated blocked CV in each draw, but tended to choose the widest grid and remained low-power; wk11/results/selected_bandwidth_summary.csv.';
}
// 10 — fit AR models before claiming inference repair
{
 const s=base('III · Error dynamics','AR(1) predicts residuals; AR(2)–AR(3) add little','We checked held-out months, then asked the harder question: does the whole-curve model improve?',10,'A better forecast does not, by itself, give a correctly sized loading-stability test.');
 img(s,'ar_eq.png',53,189,345,48);
 txt(s,'φᵢ is estimated by maturity from training residuals; AR(2) and AR(3) add two or three lags.',430,181,757,64,18,C.ink);
 heading(s,'Residual-only 48-month holdouts',52,275,560);
 row(s,319,['AR(1) / AR(0) MSE','JKV 0.366','CMT 0.386'],[258,150,152],52,48,true,17);
 txt(s,'The residual itself is predictable. This diagnostic uses contemporaneous yield information to recover factor scores.',54,385,550,123,18,C.ink);
 heading(s,'Joint one-step yield-curve holdouts',647,275,561);
 row(s,319,['AR(1) / AR(0) MSE','JKV 0.976','CMT 0.973'],[259,150,152],647,48,true,17);
 txt(s,'After forecasting factors as well as errors, the improvement is only about 2–3%. Innovation AR remains positive; extra lags bring no stable gain.',649,385,551,123,18,C.ink);
 box(s,52,532,1156,70,C.pale);txt(s,'We therefore model serial dependence in the bootstrap, but do not treat AR(1) fit or higher AR order as a stand-alone solution.',67,546,1126,43,18,C.navy,true);
 s.speakerNotes.text='Meeting transcript 12 Nov 2026, 10:45–15:14: compare global/local AR and more lags. Residual-only three rolling 48-month folds: wk10/results/ar_rolling_folds.csv. Joint curve forecast: wk12/results/joint_forecast_summary.csv, 3 folds. The two MSE ratios have different targets and cannot be compared as the same forecast. AR2-3 do not consistently improve joint MSE or whiten innovations.';
}
// 11 — prior repair attempts
{
 const s=base('III · Bootstrap attempts','Generic AR bootstraps traded size for power','For a half-strength fourth factor at T/2 and AR(0.3), both false rejections and detection changed.',11,'Serial calibration is necessary; generic AR repairs did not retain useful weak-factor power.');
 heading(s,'Global = fixed-fit residual AR; local = local-fit residual AR',52,190,1158);
 row(s,233,['Method','JKV size','JKV power','Treasury size','Treasury power'],[380,194,194,194,194],52,44,true,16);
 row(s,277,['IID-month bootstrap','95%','100%','62.5%','89%'],[380,194,194,194,194],52,55,false,19);
 row(s,332,['AR(1), global','3%','17%','4.5%','13%'],[380,194,194,194,194],52,55,true,19);
 row(s,387,['AR(1), local','11%','43.5%','9%','28.5%'],[380,194,194,194,194],52,55,false,19);
 heading(s,'Why the tradeoff?',52,474,1158);
 txt(s,'Global AR absorbs some real changes into the fitted noise process; local AR follows the data more closely but can understate the null variation. A flexible cross-covariance scan controlled AR(0.3) size (JKV 4%, CMT 5.2%) but detected only 30.6% / 25.2% of weak factor arrivals.',54,517,1148,90,18,C.ink);
 s.speakerNotes.text='Meeting transcript 12 Nov 2026, 10:45–15:14. wk11 source slide28 R200; adaptive crosscov scan from wk12/results/crosscov_adaptive_ar_summary_start1000.csv R500. The global/local interpretation is an inference from their construction, not a mathematical proof of the power-size tradeoff. Statistics and DGPs differ between tables; no head-to-head numerical superiority claim.';
}
// 12 — new approach
{
 const s=base('IV · Targeted candidate','Prespecify the stable baseline, then test one new shape','After bandwidth and generic AR repairs fell short, we tested a more specific fourth-curvature alternative.',12,'This is a new, narrower statistic; it does not claim to fix Su–Wang’s general test.');
 const steps=[['1','Stable baseline','Use the first 120 months to fit NS3 loadings and AR(1) residual dynamics.'],['2','Specific alternative','Construct an NS fourth-curvature direction orthogonal to the first three.'],['3','Date scan','Compare projected residual variance before/after candidate dates 120–180.'],['4','Honest bootstrap','Simulate under the fitted null and refit the entire search in every draw.']];
 steps.forEach((a,i)=>{const y=187+i*101;box(s,52,y,1158,87,i%2?C.mist:C.white);box(s,66,y+18,49,49,C.teal);txt(s,a[0],66,y+20,49,42,25,C.white,true,'Georgia','center');txt(s,a[1],136,y+8,325,31,20,C.navy,true);txt(s,a[2],460,y+12,715,63,18,C.ink)});
 txt(s,'S = max₍τ,λ₄₎ log [ Var(q₄ᵀeₜ | t > τ) / Var(q₄ᵀeₜ | t ≤ τ) ]',58,584,1135,35,21,C.navy,false,'Georgia');
 s.speakerNotes.text='Implementation wk12/ns_shape_refined.py. First 120 months prespecified stable, post-baseline search tau=120..180. Noise-weighted orthogonalized fourth NS shape. Each bootstrap refits the baseline and scan. This is not the Su–Wang statistic; it cannot detect changes before the baseline or generic arbitrary loading change.';
}
// 13 — candidate results
{
 const s=base('IV · Simulation result','Size near 5% with useful weak-factor power','Stable early baseline and error covariance; R = 500 panels per cell, 199 draws, nominal 5%.',13,'Under this AR DGP, the targeted candidate has a better size–power balance.');
 heading(s,'Null rejection: size (%)',52,185,555);
 bars(s,75,258,505,143,['JKV .3','JKV .6','CMT .3','CMT .6'],[4.0,4.8,5.4,5.6],[C.teal,C.teal,C.navy,C.navy],10);
 heading(s,'Fourth-factor detection: power (%)',648,185,558);
 bars(s,667,258,514,143,['JKV .3','JKV .6','CMT .3','CMT .6'],[90.4,73.4,72.6,58.4],[C.teal,C.teal,C.navy,C.navy]);
 row(s,469,['Panel','AR(0.3) size / power','AR(0.6) size / power'],[350,403,403],52,45,true,17);
 row(s,514,['JKV 17','4.0% / 90.4%','4.8% / 73.4%'],[350,403,403],52,45,false,19);
 row(s,559,['Treasury 8','5.4% / 72.6%','5.6% / 58.4%'],[350,403,403],52,45,true,19);
 s.speakerNotes.text='wk12/results/ns_shape_refined_summary_start1000.csv; R=500 each, B=199. Exact scenarios JKV17 and Treasury8, 240-month baseline 120. Monte Carlo standard error for size about 0.9-1.0 percentage point. Targeted candidate versus flexible scan is not apples-to-apples due to prespecified stable baseline and direction.';
}
// 14 — robustness
{
 const s=base('IV · Boundary checks','What can also trigger the new statistic?','The alternative is a new common shape, but the statistic can respond to changes in measurement error.',14,'Current evidence supports a conditional simulated result, not yet a real-data structural claim.');
 heading(s,'No factor change; only noise changes',52,188,1156);
 row(s,234,['Scenario','JKV rejection','Treasury rejection','What it means'],[335,246,265,310],52,46,true,16);
 row(s,280,['Stable AR(0.3); no change','4.0%','5.4%','calibrated null'],[335,246,265,310],52,50,false,17);
 row(s,330,['Noise volatility ×1.5; no factor change','99% at AR .3/.6','99% / 93% at AR .3/.6','false structural signal'],[335,246,265,310],52,62,true,16);
 row(s,392,['Correlation-normalized statistic','—','8.6% null size at AR .6','partial scale repair'],[335,246,265,310],52,61,false,16);
 txt(s,'A fixed-rank loading change also triggers the candidate (AR .3 power: JKV 78.7%, CMT 53%). We cannot identify the mechanism from rejection alone; real-data use needs a noise-stability check or a revised null.',54,487,1148,102,18,C.ink);
 s.speakerNotes.text='Sources: wk12/results/ns_shape_refined_volshift_summary.csv R100; ns_shape_refined_loading_summary_start1000.csv R300; correlation version result from research log. Volatility-only null is a stress test outside the stable-error DGP. The range 93–99% refers variants. Correlation-normalized Treasury AR0.6 size 8.6% at R500. Full identification may require additional restrictions.';
}
// 15 — literature and next step
{
 const s=base('V · Synthesis','What the literature suggests we do next','Treasury factor papers document persistent pricing errors; serial-robust tests use different assumptions.',15,'Next: verify noise stability, lock the null, then revisit real-data rejection; dating remains downstream.');
 row(s,185,['Reference','Specific lesson','Implication here'],[300,430,426],52,42,true,16);
 row(s,227,['Diebold–Li (2006)','Three yield-curve factors; persistent pricing errors','AR is plausible even after a good 3-factor fit'],[300,430,426],52,58,false,16);
 row(s,285,['Dempster–Tang (2011)','Yield measurement error may be serial and cross-correlated','Model error structure, not only factor rank'],[300,430,426],52,58,true,16);
 row(s,343,['Su–Wang (2017)','Fixed vs time-varying loadings; MDS error assumption','Reference framework needs new null calibration'],[300,430,426],52,58,false,16);
 row(s,401,['Mikkelsen (2017)','GLS route for a different loading test under serial error','Related option, not an off-the-shelf small-N fix'],[300,430,426],52,58,true,16);
 row(s,459,['Peng–Su–Yan (2025)','Dependent-error factor test; block bootstrap caveat','Replicate size/power at N = 8 and 17'],[300,430,426],52,58,false,16);
 txt(s,'Project decision',54,529,340,31,20,C.teal,true);
 txt(s,'Keep the iid-error result as a benchmark. Treat the targeted test as conditional progress. Before applying either to real yields, check whether residual covariance itself changes.',54,560,1135,58,20,C.ink);
 s.speakerNotes.text='Meeting transcript 12 Nov 2026, 20:04–20:41 specifically requests Treasury yield-factor literature. Sources: Diebold & Li (2006) https://elearning.unito.it/sme/pluginfile.php/473145/course/section/81686/DieboldLi_JoE06.pdf ; Dempster & Tang (2011) https://doi.org/10.1016/j.jbankfin.2010.08.012 ; Su & Wang (2017) https://ink.library.smu.edu.sg/context/soe_research/article/2778/viewcontent/Time_VaryingFactorModels_JoE2017_Su_Wang.pdf ; Mikkelsen (2017) https://pure.au.dk/ws/portalfiles/portal/114184566/rp17_22.pdf ; Peng, Su & Yan (2025) https://arxiv.org/pdf/2406.00941 . Literature interpretation also in wk11/WEEK11_BANDWIDTH_AND_INFERENCE.md §8.';
}

await fs.mkdir(build,{recursive:true});
for(const [i,s] of P.slides.items.entries()){
 const p=await P.export({slide:s,format:'png',scale:1});
 await fs.writeFile(path.join(build,`en-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await p.arrayBuffer()));
}
const candidate=path.join(build,'candidate-en.pptx');
await (await PresentationFile.exportPptx(P)).save(candidate);
for(const old of [out,path.join(root,'wk12','slides','Week12_Research_Update_EN.pptx')]){
 try { await fs.rename(old,path.join(build,`superseded-${Date.now()}-${path.basename(old)}`)); }
 catch(e){if(e.code!=='ENOENT') throw e;}
}
const {finalizePresentation}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')).href);
const result=await finalizePresentation({workspaceDir:root,candidatePath:candidate,finalPath:out,pythonExecutable:process.env.RUNTIME_PYTHON,integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit'],explicitTotalSlideCount:18,fontPolicy:{basis:'design',families:['Georgia','Arial']},verifyArtifactToolImport:true,receiptPath:path.join(build,`validation-en-${Date.now()}.json`)});
console.log(JSON.stringify({out,result},null,2));
