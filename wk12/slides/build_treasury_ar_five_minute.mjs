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
 image(s,'dgp_error_eq_short.png',54,184,426,47);
 txt(s,'ρ = 0.3; scaling keeps the error’s marginal variance unchanged.',508,183,684,50,20,C.ink);
 section(s,'AR(0.3): size and apparent power (%); 200 panels per cell',52,264,1156);
 const widths=[460,232,232,232],xs=[52,512,744,976];
 ['Scenario','c = 0.5','c = 1 (original)','c = 2'].forEach((v,i)=>cell(s,v,xs[i],307,widths[i],40,true,17,i===0));
 [['JKV · 3-factor null: size','98.5','92.0','62.5'],['JKV · 4-factor null: size','97.5','91.0','73.0'],['JKV · 3→4 factor: detection*','100.0','99.5','93.0'],['Treasury · 3-factor null: size','89.5','60.0','28.5'],['Treasury · 4-factor null: size','55.5','49.0','29.5'],['Treasury · 3→4 factor: detection*','98.5','88.5','65.0']].forEach((r,j)=>r.forEach((v,i)=>cell(s,v,xs[i],347+j*39,widths[i],39,j%2===1,i?19:17,i===0)));
 txt(s,'* Detection is not reliable power while size is inflated. Under IID noise, JKV three-factor size is 2.5–3.5% across this grid.',54,586,1148,34,18,C.ink);
}
// 4 — what the AR bootstrap does to size and power
{
 const s=slide('4 · AR bootstrap','AR bootstrap: what happens to size and power?','True errors have AR(0.3); power adds a half-strength fourth factor at month 120.',4,'Global AR controls size, but weak-factor power falls to 13–17%.',
 'Fit check: wk12/results/joint_forecast_summary.csv, AR(1)–AR(3) per-maturity residual forecasts in three 48-month holdout folds. Ratios previously displayed (e.g. JKV rank3 AR1=0.976 relative to AR0=1) are forecast MSE ratios, not size/power; AR2/3 gave no stable additional gain and are omitted from this short size/power report. Bootstrap test: wk10/results/bootstrap_study_summary.csv, true error rho0.3, T240, R200, B199, nominal5%, half-strength fourth factor at T/2. Global AR1 fitted on fixed-rank residuals; local AR1 on local-fit residuals. The tests and fit check are distinct experiments.');
 image(s,'ar_eq_short.png',54,184,312,45);
 txt(s,'Bootstrap creates no-change reference data. AR(1) preserves one-month error persistence; AR(2)–AR(3) gave no consistent extra fit, so we use AR(1) here.',388,177,817,74,19,C.ink);
 section(s,'Rejection at nominal 5%: size / weak-factor power (%)',52,260,1156);
 const w=[356,200,200,200,200],x=[52,408,608,808,1008];
 ['Bootstrap','JKV size','JKV power','Treasury size','Treasury power'].forEach((v,i)=>cell(s,v,x[i],303,w[i],49,true,18,i===0));
 [['Independent months','95','100','62.5','89'],['AR(1) on fixed-fit residuals','3','17','4.5','13'],['AR(1) on local-fit residuals','11','43.5','9','28.5']].forEach((r,j)=>r.forEach((v,i)=>cell(s,v,x[i],352+j*65,w[i],65,j%2===1,i?22:19,i===0)));
 rect(s,52,558,1156,51,C.pale);
 txt(s,'Size = false alarms with no change. Power = detection with a planted fourth factor.',69,564,1123,40,19,C.navy,true);
}
// 5 — explain the conditional targeted method with a timeline and shape plot
{
 const s=slide('5 · Targeted candidate','A targeted fourth-shape test is promising','Prespecify months 1–120 as stable; then test for a new maturity pattern later.',5,'Best conditional size/power so far; a volatility change still causes false rejection.',
 'Method: wk12/ns_shape_refined.py. BASE=120 of T240 months, candidate cut dates 120,132,...,180; estimate three Nelson–Siegel loading shapes and AR errors on baseline, project residuals onto candidate fourth NSS curvature directions and compare pre/post variance, with full refitting in each bootstrap draw. The maturity plot uses JKV-calibrated rank4 loadings from wk10/bootstrap_study.py read_models, normalized only for visual shape comparison; the actual statistic removes the component spanned by the first three loadings. Results wk12/results/ns_shape_refined_summary_start1000.csv: R500, B199, nominal5%, half-strength factor; JKV rho.3 size4.0 power90.4, rho.6 size4.8 power73.4; Treasury rho.3 size5.4 power72.6, rho.6 size5.6 power58.4. Volatility-only null scale×1.5 produces 93–99% false rejection across JKV/Treasury rho .3/.6, wk12/results/ns_shape_refined_volshift_summary.csv, R100. This narrower test is not a validated real-data break test or a repair of Su–Wang.');
 rect(s,52,182,535,88,C.pale);
 txt(s,'Months 1–120 · assumed stable',68,190,505,36,22,C.navy,true);
 txt(s,'Fit three factors and persistent errors.',68,227,505,31,19,C.ink);
 rect(s,587,182,621,88,C.mist);
 txt(s,'Months 121–240 · look for change',605,190,590,36,22,C.navy,true);
 txt(s,'Candidate dates are 120, 132, …, 180.',605,227,590,31,19,C.ink);
 section(s,'Extra curvature across maturities',52,287,548);
 image(s,'targeted_fourth_shape.png',52,324,548,212);
 txt(s,'Illustrative JKV loadings. The time kernel weights months; this fourth shape weights maturities.',54,536,543,46,18,C.ink);
 section(s,'Stable-AR simulation: size / power (%)',638,287,570);
 const wx=[638,818,1013],ww=[180,195,195];
 ['Panel','AR(0.3)','AR(0.6)'].forEach((v,i)=>cell(s,v,wx[i],330,ww[i],48,true,18,i===0));
 [['JKV 17','4.0 / 90.4','4.8 / 73.4'],['Treasury 8','5.4 / 72.6','5.6 / 58.4']].forEach((r,j)=>r.forEach((v,i)=>cell(s,v,wx[i],378+j*64,ww[i],64,j%2===1,20,i===0)));
 txt(s,'Each cell: false alarms / weak-factor detection.',640,514,566,49,18,C.ink);
 txt(s,'Limit: noise volatility ×1.5 alone → 93–99% false rejection.',640,564,566,43,18,C.navy,true);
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
