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
 const s=slide('3 · Bandwidth test','Why near-100% rejection is not good power','Same full-sample J test. True noise is IID or AR(0.3); power plants a weak fourth factor at month 120.',3,'Narrowing h does not fix the false rejection caused by serially correlated errors.',
 'Source wk11/results/bandwidth_test_summary.csv. Each pair is size under no factor/loading change followed by power under a half-strength fourth-factor arrival at T/2. Both size and power use the same stated true-error DGP, independent-month Gaussian null bootstrap, fixed rank 3, T=240, R=200 panels, B=199 maximum draws, alpha=.05. JKV17 IID size/power at c=.5,1,2: 3.5/51.0, 3.5/46.5, 2.5/40.5; AR(.3): 98.5/100, 92/99.5, 62.5/93. Treasury8 IID: 2.5/54.5, .5/36.5, 0/26.5; AR(.3): 89.5/98.5, 60/88.5, 28.5/65. Marginal error variance fixed across rho. Size tests fixed loadings with no change; power tests a new fourth factor, not Su–Wang fixed-rank loading change. Values are rejection percentages, not bootstrap p-values. This is a Su–Wang-style equation-based Python implementation, not exact author MATLAB replication; see wk12/SIZE_SIMULATION_AUDIT.md.');
 sig(s);
 image(s,'dgp_error_eq_short.png',54,184,426,47);
 txt(s,'Set ρ = 0 or 0.3 in the simulated errors; their marginal variance stays the same.',508,181,684,56,19,C.ink);
 section(s,'IID-month bootstrap: size / 3→4 power (%)',52,259,1156);
 const widths=[400,252,252,252],xs=[52,452,704,956];
 ['True noise · panel','c = 0.5','c = 1 (original)','c = 2'].forEach((v,i)=>cell(s,v,xs[i],302,widths[i],43,true,18,i===0));
 [['IID · JKV 17','3.5 / 51.0','3.5 / 46.5','2.5 / 40.5'],['AR(0.3) · JKV 17','98.5 / 100','92.0 / 99.5','62.5 / 93.0'],['IID · Treasury 8','2.5 / 54.5','0.5 / 36.5','0 / 26.5'],['AR(0.3) · Treasury 8','89.5 / 98.5','60.0 / 88.5','28.5 / 65.0']].forEach((r,j)=>r.forEach((v,i)=>cell(s,v,xs[i],345+j*51,widths[i],51,j%2===1,i?20:18,i===0)));
 rect(s,52,558,1156,57,C.pale);
 txt(s,'98.5 / 100 means 98.5% false alarms without change and 100% detection with change. Here the “power” is uninformative because size is already extreme.',68,562,1122,49,17,C.navy,true);
}
// 4 — what the AR bootstrap does to size and power
{
 const s=slide('4 · AR bootstrap','AR bootstrap: size improves, power falls','Same full-sample J statistic; the rows distinguish true simulated noise from bootstrap noise.',4,'AR bootstrap reduces false alarms, but weak fourth-factor detection falls sharply.',
 'Fit check: wk12/results/joint_forecast_summary.csv, AR(1)–AR(3) per-maturity residual forecasts in three 48-month holdout folds. AR2/3 gave no stable extra fit and are omitted from this short test comparison. Test source wk10/results/bootstrap_study_summary.csv: each pair is null size / half-strength fourth-factor-arrival power at T/2; JKV17 and Treasury8, T240, R200 panels, B199, nominal alpha=.05. All rows keep fixed rank3 and the same full-sample J statistic. First row true noise IID and independent-month bootstrap: JKV3.5/51.5, Treasury3.5/52.5. Remaining rows true noise AR(.3): independent-month bootstrap JKV95/100 Treasury62.5/89; AR(1) fixed-fit residual bootstrap JKV3/17 Treasury4.5/13; AR(1) local-fit residual bootstrap JKV11/43.5 Treasury9/28.5. These rejection percentages are not p-values. Slide 3 uses a separate Monte Carlo batch, so its c=1 AR(.3) rejection rates differ. This is a Su–Wang-style equation-based Python implementation, not exact MATLAB replication.');
 sig(s);
 image(s,'ar_eq_short.png',54,184,312,45);
 txt(s,'Bootstrap creates no-change reference data. AR(1) preserves one-month error persistence; AR(2)–AR(3) gave no consistent extra fit, so we use AR(1) here.',388,177,817,74,19,C.ink);
 section(s,'True noise and bootstrap: size / 3→4 power (%)',52,258,1156);
 const w=[480,338,338],x=[52,532,870];
 ['True noise; bootstrap','JKV 17','Treasury 8'].forEach((v,i)=>cell(s,v,x[i],301,w[i],45,true,18,i===0));
 [['IID; IID months','3.5 / 51.5','3.5 / 52.5'],['AR(0.3); IID months','95 / 100','62.5 / 89'],['AR(0.3); fixed-fit AR(1)','3 / 17','4.5 / 13'],['AR(0.3); local-fit AR(1)','11 / 43.5','9 / 28.5']].forEach((r,j)=>r.forEach((v,i)=>cell(s,v,x[i],346+j*51,w[i],51,j%2===1,i?21:18,i===0)));
 rect(s,52,558,1156,53,C.pale);
 txt(s,'Each pair is false alarms / detection across 200 simulations. The planted change adds a half-strength fourth factor; it does not change fixed-rank loadings.',69,563,1123,43,17,C.navy,true);
}
// 5 — conditional fourth-curvature candidate, compared honestly with the original question
{
 const s=slide('5 · Candidate method','Target a new fourth curvature after month 120','Fit a stable three-factor baseline first; test whether a new maturity shape emerges later.',5,'Advisor question: are the early baseline and noise covariance stable enough for this test?',
 'Method: wk12/ns_shape_refined.py. Estimate the first three Nelson–Siegel maturity shapes and AR noise from a prespecified stable first 120 months. Orthogonalize a candidate fourth Nelson–Siegel–Svensson curvature direction to the first three. Over later candidate cut dates (120,132,...,180), compare projected post-versus-pre directional variance, with an AR bootstrap under no new factor and full refitting. This is not the Su–Wang full-sample J statistic or the same hypothesis: Su–Wang keeps factor rank fixed and tests changing loadings; here we ask whether a fourth maturity shape appears. Figure wk12/slides/assets/targeted_fourth_shape.png is illustrative normalized JKV-calibrated NS/NSS loadings; the actual candidate direction is orthogonalized. Main simulation wk12/results/ns_shape_refined_summary_start1000.csv, T240, R500, B199, nominal5%, half-strength fourth factor: targeted IID null size JKV4.6 Treasury3.6; AR(.3) JKV size4.0 power90.4, Treasury5.4/72.6; AR(.6) JKV4.8/73.4, Treasury5.6/58.4. Newly completed IID factor-arrival power control wk12/results/ns_shape_refined_iid_power_summary_start1000.csv and corresponding panels/provenance, R500, B199: JKV94.4, Treasury81.0. Full-sample J comparison wk10/results/bootstrap_study_summary.csv, separate Monte Carlo run, T240, R200, B199: true IID errors with IID bootstrap JKV size3.5 power51.5, Treasury3.5/52.5; rho.3 global AR-bootstrap JKV3/17, Treasury4.5/13; rho.6 JKV1/8.5, Treasury1.5/6.5. These are indicative comparisons, not a paired head-to-head because statistics, assumptions, code paths, and random draws differ. Crucial limitation: wk12/results/ns_shape_refined_volshift_summary.csv shows a pure 1.5x noise-volatility shift without factor change produces 93–99% rejection. The candidate assumes stable first120 baseline and stable noise covariance/volatility. Ask advisor whether those assumptions are defensible on real Treasury yields and whether this narrower fourth-factor question belongs as an extension rather than a replacement for the Su–Wang analysis.');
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
 ['Method · true noise','JKV 17','Treasury 8'].forEach((v,i)=>cell(s,v,x[i],306,w[i],41,true,17,i===0));
 [['J + IID boot · IID','3.5 / 51.5','3.5 / 52.5'],['Fourth shape · IID','4.6 / 94.4','3.6 / 81.0'],['J + AR boot · 0.3','3 / 17','4.5 / 13'],['Fourth shape · 0.3','4.0 / 90.4','5.4 / 72.6'],['J + AR boot · 0.6','1 / 8.5','1.5 / 6.5'],['Fourth shape · 0.6','4.8 / 73.4','5.6 / 58.4']].forEach((r,j)=>r.forEach((v,i)=>cell(s,v,x[i],347+j*37,w[i],37,j%2===1,i?17:16,i===0)));
 txt(s,'Different tests and runs (J: 200 panels; shape: 500; B = 199). A 1.5× noise-volatility shift alone causes 93–99% false rejection in the shape test.',621,572,583,45,15,C.muted);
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
