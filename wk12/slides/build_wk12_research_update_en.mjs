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
 txt(s,title,52,68,1170,57,35,C.navy,true,'Georgia');
 txt(s,sub,52,124,1170,46,18,C.grey);
 box(s,52,629,1176,50,C.navy);txt(s,take,70,637,1138,34,19,C.white);
 txt(s,String(n).padStart(2,'0'),1184,682,43,20,13,C.grey,false,'Arial','right');
 s.speakerNotes.text=sources;return s;
}
function heading(s,t,x,y,w){txt(s,t.toUpperCase(),x,y,w,28,18,C.teal,true);box(s,x,y+30,w,2,C.teal)}
function metric(s,x,y,w,label,value,note,color=C.teal){box(s,x,y,w,125,C.white);txt(s,label,x+14,y+10,w-28,23,15,C.grey,true);txt(s,value,x+14,y+35,w-28,56,37,color,true,'Georgia');txt(s,note,x+14,y+93,w-28,23,14,C.grey)}
function row(s,y,cells,widths,x=52,h=44,shade=false,fs=17){let xx=x;cells.forEach((v,i)=>{box(s,xx,y,widths[i],h,shade?C.mist:C.white,C.paper);txt(s,String(v),xx+8,y+4,widths[i]-16,h-8,fs,i===0?C.navy:C.ink,i===0);xx+=widths[i]})}
function bars(s,x,y,w,h,labels,vals,colors,max=100){const gap=12,bw=(w-gap*(labels.length-1))/labels.length;labels.forEach((lab,i)=>{const bh=h*vals[i]/max;box(s,x+i*(bw+gap),y+h-bh,bw,bh,colors[i]);txt(s,`${vals[i]}%`,x+i*(bw+gap),y+h-bh-29,bw,24,16,C.navy,true,'Arial','center');txt(s,lab,x+i*(bw+gap)-5,y+h+7,bw+10,40,14,C.grey,false,'Arial','center')})}

// 1 — cover
{
 const s=P.slides.add();s.background.fill=C.navy;box(s,58,58,97,5,C.teal);
 txt(s,'WEEK 12 · RESEARCH UPDATE',58,87,1100,36,19,'#9FD7D0',true);
 txt(s,'When do fixed factor loadings\nstop describing Treasury yields?',58,169,1140,164,48,C.white,true,'Georgia');
 txt(s,'From the original size–power benchmark to serially robust inference',60,378,1065,75,25,C.white);
 box(s,60,504,1146,1,'#526188');
 txt(s,'JKV zero-coupon yields  ·  Treasury CMT yields  ·  Su–Wang test  ·  Week 12 candidate',60,529,1100,44,19,'#D9E4EE');
 txt(s,'21 November 2026',60,650,1100,23,14,'#B8C6D5');
 s.speakerNotes.text='Project summary. Sources and exact simulation records are in wk9, wk11 and wk12 of this repository.';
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
 s.speakerNotes.text='Local sources: wk11 source deck slides 2–3; wk11 results. JKV full panel T=480, Treasury matched panel T=240. The plot is from the original deck.';
}
// 3 — model
{
 const s=base('I · Original framework','Su–Wang tests fixed versus varying loadings','The statistic compares global PCA with kernel-local PCA over the full sample.',3,'The test answers “reject fixed loadings?”; our later dating exercise is a separate step.','Su and Wang (2017), https://ink.library.smu.edu.sg/context/soe_research/article/2778/viewcontent/Time_VaryingFactorModels_JoE2017_Su_Wang.pdf');
 txt(s,'yᵢₜ = wᵢᵀ βₜ + εᵢₜ',64,194,525,75,44,C.navy,false,'Georgia');img(s,'h0_eq.png',52,293,540,60);img(s,'h1_eq.png',52,364,540,60);
 heading(s,'How the comparison works',648,190,560);
 row(s,239,['Global PCA','one loading matrix Λ for all t'],[170,390],648,52,true,17);
 row(s,291,['Local PCA','Λ varies smoothly around each t'],[170,390],648,52,false,17);
 row(s,343,['Bootstrap','critical value under fixed Λ'],[170,390],648,52,true,17);
 txt(s,'The original bootstrap retains contemporaneous cross-maturity covariance but draws shocks independently over months.',648,423,560,115,19,C.ink);
 txt(s,'Rank d is fixed for each test (d = 3, 4, 5).',648,555,560,30,18,C.teal,true);
}
// 4 — original evidence
{
 const s=base('I · Motivation','Original rejections need calibration','Exploratory JKV and Treasury results motivated a known-truth simulation before interpretation.',4,'A rejection in real data is informative only if its false-rejection rate is credible.');
 img(s,'real_test.png',52,185,570,340);heading(s,'Exploratory full-sample result',652,188,556);
 row(s,232,['Panel','d = 3','d = 4','d = 5'],[230,108,108,110],652,43,true,16);
 row(s,275,['JKV zero-coupon','Reject','No','No'],[230,108,108,110],652,52,false,17);
 row(s,327,['Treasury CMT','Reject','Reject','Reject'],[230,108,108,110],652,52,true,17);
 txt(s,'The pattern may reflect loading instability, too few factors, or persistent model error. The Week 9 and Week 12 simulations separate these concerns.',654,409,550,133,19,C.ink);
 s.speakerNotes.text='Original empirical results from Week 9/11 deck. These are exploratory because the serial-null calibration is unresolved.';
}
// 5 — benchmark
{
 const s=base('II · Known-truth benchmark','Week 9: size and power looked strong under i.i.d. errors','JKV-calibrated NS3 baseline; false rejections under no change, detection after adding a fourth factor.',5,'Good conditional calibration under independent monthly errors does not establish calibration for real yields.');
 img(s,'dgp_eq.png',52,185,710,92);img(s,'dgp_error_eq.png',52,282,650,82);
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
 const s=base('II · Diagnostic','Persistence turns the original null into a false signal','Residuals remain correlated across months after the three-factor fit.',6,'At ρ = 0.3 with no break, the original 5% test rejected almost every simulated panel.');
 img(s,'autocorr_eq.png',52,184,630,65);
 heading(s,'Matched 1990–2009 residual AR(1)',52,280,555);
 row(s,323,['Panel','d = 3','d = 4'],[271,142,142],52,43,true,17);
 row(s,366,['JKV 8 tenors','0.717','0.554'],[271,142,142],52,45,false,18);
 row(s,411,['Treasury 8 tenors','0.694','0.513'],[271,142,142],52,45,true,18);
 heading(s,'False rejection under no break',648,281,558);
 bars(s,676,360,500,130,['ρ = 0','ρ = .3','ρ = .5','ρ = .7'],[3,100,100,100],[C.teal,C.red,C.red,C.red]);
 txt(s,'A run of positive errors resembles sustained change. An i.i.d.-month bootstrap treats that run as too rare.',52,528,1150,68,21,C.ink);
 s.speakerNotes.text='Matched residual AR from wk11/results/real_ar_diagnostic or slide26. False rejection values from original Week9 AR stress, 200 panels; rho 0 size 3%, rho 0.3/0.5/0.7 all 100%. Distinguish matched d3 values from full JKV480 values.';
}
// 7 — advisor hypothesis
{
 const s=base('III · What we tried','Can bandwidth and AR dynamics repair the fit?','Advisor hypothesis: with fixed d, tune kernel bandwidth before treating persistence as structural.',7,'Narrower h reduces residual AR, but bandwidth alone does not repair an i.i.d.-month null.');
 img(s,'bandwidth_eq.png',52,191,450,74);img(s,'ar_eq.png',680,185,500,72);
 heading(s,'Bandwidth: narrower helps fit, hurts size',52,281,548);
 row(s,323,['Panel','c','Resid. AR','Null size'],[165,71,158,154],52,43,true,15);
 row(s,366,['JKV','1.0','0.452','92.0%'],[165,71,158,154],52,44,false,17);
 row(s,410,['JKV','0.5','0.355','98.5%'],[165,71,158,154],52,44,true,17);
 row(s,454,['Treasury','1.0','0.619','60.0%'],[165,71,158,154],52,44,false,17);
 row(s,498,['Treasury','0.5','0.517','89.5%'],[165,71,158,154],52,44,true,17);
 heading(s,'AR(1)–AR(3): modest joint gain',648,281,560);
 row(s,323,['Joint holdout','JKV d=3','Treasury d=3'],[206,177,177],648,43,true,16);
 row(s,366,['AR(1) / AR(0) MSE','0.976','0.973'],[206,177,177],648,45,false,18);
 row(s,411,['AR(2), AR(3)','no stable gain','no stable gain'],[206,177,177],648,45,true,17);
 txt(s,'Lower bandwidth leaves fewer effective observations; AR fits improve one-step prediction only slightly and innovations still persist.',54,560,1150,41,18,C.ink);
 s.speakerNotes.text='wk11/results/bandwidth_real_grid.csv and bandwidth_test_summary.csv; wk12/results/joint_forecast_summary.csv. JKV narrower h c=.25 reaches rho .216 with effective N~14. Original bootstrap null size in AR.3 simulations: c=1 92%, c=.5 98.5%. Joint out-of-sample full-curve MSE ratios use contemporaneous factor forecast; do not confuse with residual-only AR MSE ratio ~.366.';
}
// 8 — prior repair attempts
{
 const s=base('III · Bootstrap attempts','Generic AR bootstraps traded size for power','Under a half-strength fourth factor at T/2 and AR(0.3), repair methods changed both error rates.',8,'Serial calibration is necessary; a generic AR bootstrap was not sufficient for useful power.');
 heading(s,'Week 11: 5% test, AR(0.3)',52,190,1158);
 row(s,233,['Method','JKV size','JKV power','Treasury size','Treasury power'],[380,194,194,194,194],52,44,true,16);
 row(s,277,['Original i.i.d. bootstrap','95%','100%','62.5%','89%'],[380,194,194,194,194],52,55,false,19);
 row(s,332,['AR(1), global','3%','17%','4.5%','13%'],[380,194,194,194,194],52,55,true,19);
 row(s,387,['AR(1), local','11%','43.5%','9%','28.5%'],[380,194,194,194,194],52,55,false,19);
 heading(s,'Another Week 12 comparison',52,474,1158);
 txt(s,'A flexible cross-covariance scan controlled size at AR(0.3) (JKV 4%, Treasury 5.2%) but had only 30.6% / 25.2% power. It searched broadly for change, so a weak fourth direction was diluted.',54,517,1148,85,19,C.ink);
 s.speakerNotes.text='wk11 source slide28, R=200. Adaptive crosscov scan from wk12/results/crosscov_adaptive_ar_summary_start1000.csv, R=500. These statistics have different alternatives and not directly comparable on all dimensions.';
}
// 9 — new approach
{
 const s=base('IV · Week 12 candidate','Prespecify the stable baseline, then test one new shape','A targeted alternative addresses the research question “does a fourth curvature appear later?”',9,'The added structure can improve power; the candidate is narrower than Su–Wang’s general loading test.');
 const steps=[['1','Stable baseline','Use the first 120 months to fit NS3 loadings and AR(1) residual dynamics.'],['2','Specific alternative','Construct an NS fourth-curvature direction orthogonal to the first three.'],['3','Date scan','Compare projected residual variance before/after candidate dates 120–180.'],['4','Honest bootstrap','Simulate under the fitted null and refit the entire search in every draw.']];
 steps.forEach((a,i)=>{const y=187+i*101;box(s,52,y,1158,87,i%2?C.mist:C.white);box(s,66,y+18,49,49,C.teal);txt(s,a[0],66,y+20,49,42,25,C.white,true,'Georgia','center');txt(s,a[1],136,y+8,325,31,20,C.navy,true);txt(s,a[2],460,y+12,715,63,18,C.ink)});
 txt(s,'Test statistic: max over candidate dates of log[ post / pre residual variance in the new shape ].',58,590,1135,27,16,C.grey);
 s.speakerNotes.text='Implementation wk12/ns_shape_refined.py. First 120 months prespecified stable, post-baseline search tau=120..180. Noise-weighted orthogonalized fourth NS shape. Each bootstrap refits the baseline and scan. This is not the Su–Wang statistic; it cannot detect changes before the baseline or generic arbitrary loading change.';
}
// 10 — candidate results
{
 const s=base('IV · Simulation result','Size near 5% with useful weak-factor power','R = 500 panels per cell; 199 bootstrap draws; nominal 5%; half-strength fourth factor.',10,'Under a stable-baseline AR DGP, the targeted candidate improves the size–power balance.');
 heading(s,'Null rejection: size (%)',52,185,555);
 bars(s,75,258,505,143,['JKV .3','JKV .6','CMT .3','CMT .6'],[4.0,4.8,5.4,5.6],[C.teal,C.teal,C.navy,C.navy],10);
 heading(s,'Fourth-factor detection: power (%)',648,185,558);
 bars(s,667,258,514,143,['JKV .3','JKV .6','CMT .3','CMT .6'],[90.4,73.4,72.6,58.4],[C.teal,C.teal,C.navy,C.navy]);
 row(s,469,['Panel','AR(0.3) size / power','AR(0.6) size / power'],[350,403,403],52,45,true,17);
 row(s,514,['JKV 17','4.0% / 90.4%','4.8% / 73.4%'],[350,403,403],52,45,false,19);
 row(s,559,['Treasury 8','5.4% / 72.6%','5.6% / 58.4%'],[350,403,403],52,45,true,19);
 s.speakerNotes.text='wk12/results/ns_shape_refined_summary_start1000.csv; R=500 each, B=199. Exact scenarios JKV17 and Treasury8, 240-month baseline 120. Monte Carlo standard error for size about 0.9-1.0 percentage point. Targeted candidate versus flexible scan is not apples-to-apples due to prespecified stable baseline and direction.';
}
// 11 — robustness
{
 const s=base('IV · Boundary checks','What can also trigger the new statistic?','The new shape test is sensitive to some changes in the error process.',11,'Current evidence supports a conditional simulated result, not yet a real-data structural claim.');
 heading(s,'No factor change; only noise changes',52,188,1156);
 row(s,234,['Scenario','JKV false rejection','Treasury false rejection','Interpretation'],[335,246,265,310],52,46,true,16);
 row(s,280,['Stable AR(0.3)','4.0%','5.4%','well calibrated'],[335,246,265,310],52,50,false,18);
 row(s,330,['Volatility ×1.5 after month 120','99%','93–99%','confounds factor signal'],[335,246,265,310],52,62,true,18);
 row(s,392,['Correlation-normalized version','—','8.6% at AR(0.6)','partial scale repair'],[335,246,265,310],52,61,false,18);
 txt(s,'A changed fixed loading matrix can also be detected (JKV 78.7% and Treasury 53% power under AR(0.3)); rejection alone does not identify which kind of structure changed.',54,487,1148,99,19,C.ink);
 s.speakerNotes.text='Sources: wk12/results/ns_shape_refined_volshift_summary.csv R100; ns_shape_refined_loading_summary_start1000.csv R300; correlation version result from research log. Volatility-only null is a stress test outside the stable-error DGP. The range 93–99% refers variants. Correlation-normalized Treasury AR0.6 size 8.6% at R500. Full identification may require additional restrictions.';
}
// 12 — literature and next step
{
 const s=base('V · Synthesis','Where the literature leaves this project','Three-factor curve modeling and serially robust change inference answer related but distinct questions.',12,'Next: characterize real error stability, lock the null design, then report calibrated rejection and dating.');
 row(s,185,['Reference','What it contributes','Our use'],[300,430,426],52,43,true,16);
 row(s,228,['Diebold–Li (2006)','Dynamic level / slope / curvature','Three-factor economic baseline'],[300,430,426],52,66,false,17);
 row(s,294,['Hamilton–Wu (2014)','Serially correlated yield measurement error','Motivation to model residual dynamics'],[300,430,426],52,66,true,17);
 row(s,360,['Su–Wang (2017)','Global vs local loading stability test','Original full-sample benchmark'],[300,430,426],52,66,false,17);
 row(s,426,['Breitung–Eickmeier (2011)','Break test allowing serial components','Related inference route; small N needs validation'],[300,430,426],52,66,true,17);
 txt(s,'Project conclusion',54,510,375,31,20,C.teal,true);
 txt(s,'The first clear gain is calibrated size with substantial weak-factor power under stable AR errors. The remaining task is to distinguish factor change from changing noise before interpreting empirical rejections.',54,545,1135,73,19,C.ink);
 s.speakerNotes.text='Diebold & Li (2006) https://elearning.unito.it/sme/pluginfile.php/473145/course/section/81686/DieboldLi_JoE06.pdf ; Hamilton & Wu (2014) https://www.sciencedirect.com/science/article/abs/pii/S0304407613001887 ; Su & Wang (2017) https://ink.library.smu.edu.sg/context/soe_research/article/2778/viewcontent/Time_VaryingFactorModels_JoE2017_Su_Wang.pdf ; Breitung & Eickmeier (2011) https://www.bundesbank.de/resource/blob/703490/0cb8e654b7bbdfcb84033cf10c4a7d18/mL/2009-03-16-dkp-05-data.pdf .';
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
const result=await finalizePresentation({workspaceDir:root,candidatePath:candidate,finalPath:out,pythonExecutable:process.env.RUNTIME_PYTHON,integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit'],explicitTotalSlideCount:12,fontPolicy:{basis:'design',families:['Georgia','Arial']},verifyArtifactToolImport:true,receiptPath:path.join(build,'validation-en-final.json')});
console.log(JSON.stringify({out,result},null,2));
