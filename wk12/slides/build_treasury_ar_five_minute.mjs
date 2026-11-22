import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {Presentation,PresentationFile} from '@oai/artifact-tool';

const root=process.cwd(),skill=process.env.PRESENTATIONS_SKILL_DIR;
if(!skill||!process.env.RUNTIME_PYTHON) throw new Error('Missing presentation runtime environment');
const build=path.join(root,'wk12','.slide-build');
const output=path.join(root,'wk12','slides','Treasury_AR_Five_Minute_Update.pptx');
const assets=path.join(root,'wk12','slides','assets');
const pics={};
for(const n of ['dgp_error_eq_short.png','ar_eq_short.png','yield_curves.png','bandwidth_grid_short.png','bandwidth_kernel_mini.png','bandwidth_original_eq_short.png','targeted_fourth_shape.png']) pics[n]=new Uint8Array(await fs.readFile(path.join(assets,n)));
const C={paper:'#F6F3EC',navy:'#172554',teal:'#0F766E',ink:'#152033',muted:'#5E6878',white:'#FFFFFF',mist:'#E7ECF3',pale:'#D8EAE7',red:'#AA4D43'};
const P=Presentation.create({slideSize:{width:1280,height:720}});
function rect(s,x,y,w,h,fill,stroke='none'){return s.shapes.add({geometry:'rect',position:{left:x,top:y,width:w,height:h},fill,line:{style:'solid',fill:stroke,width:stroke==='none'?0:1}})}
function txt(s,v,x,y,w,h,size=21,color=C.ink,bold=false,face='Arial',align='left'){
 const z=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{style:'solid',fill:'none',width:0}});
 z.text=v;z.text.style={typeface:face,fontSize:size,color,bold,alignment:align,verticalAlignment:'middle',wrap:'square',autoFit:'none',insets:0};return z;
}
function image(s,n,x,y,w,h){s.images.add({blob:pics[n],contentType:'image/png',position:{left:x,top:y,width:w,height:h},fit:'contain',alt:n})}
function slide(kicker,title,sub,num,take,notes){
 const s=P.slides.add();s.background.fill=C.paper;
 txt(s,kicker.toUpperCase(),52,18,1115,31,17,C.teal,true);
 rect(s,52,54,1176,2,C.navy);
 txt(s,title,52,68,1174,59,33,C.navy,true);
 txt(s,sub,52,128,1162,43,20,C.muted);
 rect(s,52,629,1176,50,C.navy);txt(s,take,69,637,1135,34,19,C.white);
 txt(s,String(num).padStart(2,'0')+' / 05',1143,684,84,20,13,C.muted,false,'Arial','right');
 s.speakerNotes.text=notes;return s;
}
function section(s,v,x,y,w){txt(s,v.toUpperCase(),x,y,w,28,18,C.teal,true);rect(s,x,y+29,w,2,C.teal)}
function cell(s,v,x,y,w,h,shade=false,fs=19,bold=false){rect(s,x,y,w,h,shade?C.mist:C.white,C.paper);txt(s,v,x+11,y+5,w-22,h-10,Math.max(fs,18),bold?C.navy:C.ink,bold)}
function sig(s){txt(s,'5% level · reject if bootstrap p < 0.05',826,19,393,27,17,C.muted,false,'Arial','right')}
// 1 — data, model, and the meaning of residual autoregression
{
 const s=slide('1 · Research setting','Two yield panels; one stability question','Can a fixed three- or four-factor model describe the curve over time?',1,'A persistent residual can look like changing loadings; test calibration must come first.',
 'JKV: Jungbacker, Koopman and van der Wel (2014) CRSP unsmoothed Fama–Bliss zero yields, 17 maturities, 1970–2009, references/JKV2014-data/README.md. Treasury bandwidth diagnostics use Federal Reserve H.15 CMT par yields, eight complete maturities from 1981–2026, wk10/data/treasury_cmt_h15_monthly_1962_2026.csv. Treasury8 size/power simulations instead calibrate to official Treasury monthly par yields over 1990–2009; see wk10/bootstrap_study.py read_models and wk10/data/treasury_par_yields_monthly_1990_2026.csv. The two Treasury sources are related but not identical datasets. Figure is descriptive illustration from the long deck.');
 image(s,'yield_curves.png',52,195,633,321);
 section(s,'What the labels mean',715,189,493);
 txt(s,'JKV 17',716,239,162,34,21,C.navy,true);
 txt(s,'CRSP / Fama–Bliss zero-coupon yields; 17 maturities, 1970–2009.',716,273,477,58,18,C.ink);
 txt(s,'Treasury 8',716,343,178,34,21,C.navy,true);
 txt(s,'Eight par-yield maturities. Bandwidth fit: H.15 CMT, 1981–2026. Simulations: official Treasury, 1990–2009.',716,377,477,76,18,C.ink);
 rect(s,716,466,491,125,C.pale);
 txt(s,'Model: yield = shared factors + residual',732,477,461,31,19,C.navy,true);
 txt(s,'AR = autoregressive: this month’s residual partly follows earlier months. AR(3) uses the previous three months.',732,512,459,68,18,C.ink);
 txt(s,'Three factors summarize level, slope, and curvature. Fixed loadings mean each maturity responds to them in the same way over time.',54,534,622,66,18,C.ink);
}
// 2 — full fitted-residual grid and the paper's kernel rule
{
 const s=slide('2 · Advisor question','How much bandwidth did we explore?','Seven values of c = h / h0; three- and four-factor fits on JKV and Treasury CMT.',2,'Narrower h lowers fitted residual AR; the holdout check does not always select it.',
 'Advisor message 18 Nov 2026. Source wk11/results/bandwidth_real_grid.csv: c=.25,.5,.75,1,1.5,2,3 across 12 panels and both ranks. Plot displays JKV full17 1970–2009 and H.15 CMT full8 1981–2026. JKV h_original=.148657 (T480,N17), half-window ±71.36 months; CMT h_original=.156563 (T540,N8), ±84.54 months. Su–Wang (2017) Section 5 uses Epanechnikov and Silverman h=(2.35/sqrt12)T^-1/5 N^-1/10 in simulations; Assumption A.3 requires h→0 as N,T grow, plus further rate conditions. Boundary weights are adjusted in implementation; the kernel plot shows the interior. Six-month blocked CV source wk11/results/bandwidth_cv_selection.csv: JKV d3/d4 picks c=.5/3; CMT d3/d4 picks c=1/1.5. CV is a reconstruction diagnostic, not a test p-value.');
 image(s,'bandwidth_original_eq_short.png',54,179,456,49);
 txt(s,'Su–Wang: compact kernel, h → 0; simulations use this Silverman rule.',54,222,755,29,19,C.navy,true);
 txt(s,'JKV h0 = 0.149 (±71 months)     Treasury h0 = 0.157 (±85 months)',54,247,756,31,19,C.ink);
 image(s,'bandwidth_kernel_mini.png',862,177,197,86);
 txt(s,'Original window',1065,186,147,28,18,C.navy,true);
 txt(s,'Half window',1065,223,147,28,18,C.teal,true);
 section(s,'Median residual lag-1 correlation across all seven bandwidths',52,282,1156);
 image(s,'bandwidth_grid_short.png',52,316,1156,270);
 txt(s,'Six-month holdout check: JKV picks c = 0.5 (3 factors) or 3 (4 factors); Treasury picks 1 or 1.5.',54,585,1149,35,19,C.ink);
}
// 3 — complete tested size grid under serial errors
{
 const s=slide('3 · Size check','Changing h alone did not calibrate size','Known truth: fixed loadings, correct three- or four-factor rank, no structural change.',3,'Across c=0.5, 1, and 2, AR-null false rejection stays far above the nominal 5%.',
 'wk11/results/bandwidth_test_summary.csv; JKV N17, Treasury N8; T240, R200 panels per cell, up to B199 draws, nominal5%. Tested c=.5,1,2 on the same simulated panels across fixed bandwidths. Null3/null4 match the rank used in the test. AR0.3 DGP changes error persistence while holding its marginal variance fixed. JKV iid rank3 size 3.5/3.5/2.5 for c=.5/1/2. AR-null size: JKV rank3 98.5/92/62.5, rank4 97.5/91/73; Treasury rank3 89.5/60/28.5, rank4 55.5/49/29.5. Power under 3-to-4 arrival was also evaluated across c; it is apparent detection because size is highly inflated. Current test is an equation-based Su–Wang-style Python implementation, not exact author MATLAB replication; see wk12/SIZE_SIMULATION_AUDIT.md.');
 sig(s);
 image(s,'dgp_error_eq_short.png',54,184,426,47);
 txt(s,'ρ = 0.3; scaling keeps the error’s marginal variance unchanged.',508,183,684,50,20,C.ink);
 section(s,'At AR(0.3): size / apparent 3→4 power (%)',52,264,1156);
 const widths=[400,252,252,252],xs=[52,452,704,956];
 ['Panel','c = 0.5','c = 1 (original)','c = 2'].forEach((v,i)=>cell(s,v,xs[i],307,widths[i],43,true,18,i===0));
 [['JKV 17','98.5 / 100','92.0 / 99.5','62.5 / 93.0'],['Treasury 8','89.5 / 98.5','60.0 / 88.5','28.5 / 65.0']].forEach((r,j)=>r.forEach((v,i)=>cell(s,v,xs[i],350+j*68,widths[i],68,j%2===1,i?21:20,i===0)));
 rect(s,52,500,1156,72,C.pale);
 txt(s,'Read 98.5 / 100 as: 98.5% false alarms with no change; 100% detection with a planted fourth factor. High size makes that detection hard to trust.',68,506,1122,58,18,C.navy);
 txt(s,'Four-factor nulls also over-reject. The 3→4 power scenario is different from Su–Wang’s fixed-rank loading change.',54,580,1148,40,18,C.ink);
}
// 4 — what the AR bootstrap does to size and power
{
 const s=slide('4 · AR bootstrap','AR bootstrap: what happens to size and power?','Same full-sample statistic; the bootstrap now preserves error persistence.',4,'AR bootstrap lowers false alarms; loading-shift power still needs a paper-aligned test.',
 'Fit check: wk12/results/joint_forecast_summary.csv, AR(1)–AR(3) per-maturity residual forecasts in three 48-month holdout folds. Ratios previously displayed (e.g. JKV rank3 AR1=0.976 relative to AR0=1) are forecast MSE ratios, not size/power; AR2/3 gave no stable additional gain and are omitted from this short size/power report. Bootstrap test: wk10/results/bootstrap_study_summary.csv, true error rho0.3, T240, R200, B199, nominal5%, half-strength fourth factor at T/2. Global AR1 fitted on fixed-rank residuals; local AR1 on local-fit residuals. The tests and fit check are distinct experiments.');
 sig(s);
 image(s,'ar_eq_short.png',54,184,312,45);
 txt(s,'Bootstrap creates no-change reference data. AR(1) preserves one-month error persistence; AR(2)–AR(3) gave no consistent extra fit, so we use AR(1) here.',388,177,817,74,19,C.ink);
 section(s,'True error AR(0.3): size / our 3→4 power (%)',52,260,1156);
 const w=[480,338,338],x=[52,532,870];
 ['Bootstrap','JKV 17 size / power','Treasury 8 size / power'].forEach((v,i)=>cell(s,v,x[i],303,w[i],49,true,18,i===0));
 [['Independent months','95 / 100','62.5 / 89'],['AR(1) on fixed-fit residuals','3 / 17','4.5 / 13'],['AR(1) on local-fit residuals','11 / 43.5','9 / 28.5']].forEach((r,j)=>r.forEach((v,i)=>cell(s,v,x[i],352+j*65,w[i],65,j%2===1,i?22:19,i===0)));
 rect(s,52,558,1156,51,C.pale);
 txt(s,'Size = false alarms. “Power” here detects our added fourth factor, not Su–Wang’s fixed-rank loading change.',69,564,1123,40,19,C.navy,true);
}
// 5 — conditional fourth-curvature candidate, compared honestly with the original question
{
 const s=slide('5 · Candidate method','Target a new fourth curvature after month 120','Fit a stable three-factor baseline first; test whether a new maturity shape emerges later.',5,'Promising conditional size / power; ask whether the stable baseline and noise assumptions hold.',
 'Method: wk12/ns_shape_refined.py. Estimate the first three Nelson–Siegel maturity shapes and AR noise from a prespecified stable first 120 months. Orthogonalize a candidate fourth Nelson–Siegel–Svensson curvature direction to the first three. Over later candidate cut dates (120,132,...,180), compare projected post-versus-pre directional variance, with an AR bootstrap under no new factor and full refitting. This is not the Su–Wang full-sample J statistic or the same hypothesis: Su–Wang keeps factor rank fixed and tests changing loadings; here we ask whether a fourth maturity shape appears. Figure wk12/slides/assets/targeted_fourth_shape.png is illustrative normalized JKV-calibrated NS/NSS loadings; the actual candidate direction is orthogonalized. Simulation: wk12/results/ns_shape_refined_summary_start1000.csv, T240, R500, B199, nominal5%, half-strength fourth factor, AR rho .3 or .6. Targeted JKV rho.3 size4.0 power90.4; Treasury rho.3 size5.4 power72.6; rho.6 JKV 4.8/73.4, Treasury 5.6/58.4. Full-sample J + global AR-bootstrap comparison: wk10/results/bootstrap_study_summary.csv, separate Monte Carlo run, T240, R200, B199, rho.3 JKV size3 power17, Treasury 4.5/13; rho.6 JKV 1/8.5, Treasury 1.5/6.5. These are indicative comparisons, not a paired head-to-head because statistics, assumptions, code paths, and random draws differ. Crucial limitation: wk12/results/ns_shape_refined_volshift_summary.csv shows a pure 1.5x noise-volatility shift without factor change produces 93–99% rejection. The candidate assumes stable first120 baseline and stable noise covariance/volatility. Ask advisor whether those assumptions are defensible on real Treasury yields and whether this narrower fourth-factor question belongs as an extension rather than a replacement for the Su–Wang analysis.');
 sig(s);
 rect(s,52,184,450,66,C.mist);
 txt(s,'Months 1–120: estimate 3 shapes + AR noise',65,193,423,48,18,C.navy,true);
 rect(s,510,184,698,66,C.pale);
 txt(s,'Later months: scan candidate dates; AR bootstrap p-value',524,193,670,48,18,C.navy,true);
 section(s,'What “fourth curvature” means',52,267,548);
 image(s,'targeted_fourth_shape.png',52,304,548,234);
 txt(s,'Project residuals onto this candidate shape; compare variation before and after a candidate date. The shape is across maturities, not the time kernel h.',54,540,545,43,16,C.ink);
 section(s,'Size / power (%)',620,267,588);
 const x=[620,874,1042],w=[254,168,166];
 ['Method · error AR','JKV 17','Treasury 8'].forEach((v,i)=>cell(s,v,x[i],306,w[i],43,true,17,i===0));
 [['J + AR boot · 0.3','3 / 17','4.5 / 13'],['Fourth shape · 0.3','4.0 / 90.4','5.4 / 72.6'],['J + AR boot · 0.6','1 / 8.5','1.5 / 6.5'],['Fourth shape · 0.6','4.8 / 73.4','5.6 / 58.4']].forEach((r,j)=>r.forEach((v,i)=>cell(s,v,x[i],349+j*47,w[i],47,j%2===1,i?18:17,i===0)));
 txt(s,'Different statistics and assumptions; separate simulation runs.',621,541,583,39,16,C.muted);
 rect(s,52,584,1156,34,C.pale);
 txt(s,'Advisor question: a noise-volatility shift alone causes 93–99% false rejections. Is a stable early baseline and stable noise plausible?',63,589,1134,25,17,C.navy,true);
}

await fs.mkdir(build,{recursive:true});
for(const [i,s] of P.slides.items.entries()){
 const png=await P.export({slide:s,format:'png',scale:1});
 await fs.writeFile(path.join(build,`five-minute-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await png.arrayBuffer()));
}
const candidate=path.join(build,'five-minute-candidate.pptx');
await (await PresentationFile.exportPptx(P)).save(candidate);
try{await fs.rename(output,path.join(build,`superseded-${Date.now()}-${path.basename(output)}`))}catch(e){if(e.code!=='ENOENT')throw e}
const {finalizePresentation}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')).href);
const result=await finalizePresentation({workspaceDir:root,candidatePath:candidate,finalPath:output,pythonExecutable:process.env.RUNTIME_PYTHON,integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit'],explicitTotalSlideCount:5,fontPolicy:{basis:'design',families:['Arial']},verifyArtifactToolImport:true,receiptPath:path.join(build,`validation-five-minute-${Date.now()}.json`)});
console.log(JSON.stringify({output,slideCount:P.slides.items.length,result},null,2));
