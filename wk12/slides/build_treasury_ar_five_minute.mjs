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
for(const n of ['dgp_error_eq_short.png','ar_eq_short.png','yield_curves.png','bandwidth_grid_short.png','bandwidth_kernel_short.png','bandwidth_original_eq_short.png']) pics[n]=new Uint8Array(await fs.readFile(path.join(assets,n)));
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
 'JKV: Jungbacker, Koopman and van der Wel (2014) CRSP unsmoothed Fama–Bliss zero yields, 17 maturities, 1970–2009, references/JKV2014-data/README.md. Treasury: Federal Reserve H.15 constant-maturity par yields, 8 common maturities, 1981–2026, wk10/data/treasury_cmt_h15_monthly_1962_2026.csv and wk10/diagnose_residuals.py. They have distinct yield definitions and are analyzed separately. Figure is an illustration from the existing long advisor deck, not a pooled dataset.');
 image(s,'yield_curves.png',52,195,633,321);
 section(s,'What the labels mean',715,189,493);
 txt(s,'JKV 17',716,239,162,34,21,C.navy,true);
 txt(s,'CRSP / Fama–Bliss zero-coupon yields; 17 maturities, 1970–2009.',716,273,477,58,18,C.ink);
 txt(s,'Treasury 8',716,343,178,34,21,C.navy,true);
 txt(s,'Federal Reserve H.15 constant-maturity par yields; 8 common maturities, 1981–2026.',716,377,477,70,18,C.ink);
 rect(s,716,466,491,125,C.pale);
 txt(s,'Model: yield = shared factors + residual',732,477,461,31,19,C.navy,true);
 txt(s,'AR = autoregressive: this month’s residual partly follows earlier months. AR(3) uses the previous three months.',732,512,459,68,18,C.ink);
 txt(s,'Three factors summarize level, slope, and curvature. Fixed loadings mean each maturity responds to them in the same way over time.',54,534,622,66,18,C.ink);
}
// 2 — full fitted-residual grid and the paper's kernel rule
{
 const s=slide('2 · Advisor question','How much bandwidth did we explore?','Fixed factor counts: three or four. The real-data fit grid covers seven values of c = h / h0.',2,'Narrower h lowers fitted residual AR; blocked CV does not always select it.',
 'Advisor message 18 Nov 2026. Source wk11/results/bandwidth_real_grid.csv: c=.25,.5,.75,1,1.5,2,3 across 12 panels and both ranks. Plot displays JKV full17 1970–2009 and H.15 CMT full8 1981–2026. JKV h_original=.148657 (T480,N17), half-window ±71.36 months; CMT h_original=.156563 (T540,N8), ±84.54 months. Su–Wang (2017) Section 5 uses Epanechnikov and Silverman h=(2.35/sqrt12)T^-1/5 N^-1/10 in simulations; Assumption A.3 requires h→0 as N,T grow, plus further rate conditions. Boundary weights are adjusted in implementation; the kernel plot shows the interior. Six-month blocked CV source wk11/results/bandwidth_cv_selection.csv: JKV d3/d4 picks c=.5/3; CMT d3/d4 picks c=1/1.5. CV is a reconstruction diagnostic, not a test p-value.');
 image(s,'bandwidth_original_eq_short.png',54,184,470,53);
 txt(s,'Su–Wang: compact kernel, h → 0 as N and T grow; simulations use Epanechnikov + Silverman’s rule. Here h = c × h0 (original).',534,178,667,74,18,C.ink);
 section(s,'Fitted residual AR across c = 0.25, 0.5, 0.75, 1, 1.5, 2, 3',52,251,1156);
 image(s,'bandwidth_grid_short.png',52,288,817,265);
 image(s,'bandwidth_kernel_short.png',876,300,332,243);
 txt(s,'At c=1: JKV h0=0.149 (±71 months), CMT h0=0.157 (±85). Six-month blocked cross-validation selects c=0.5/3 (JKV d=3/4) and 1/1.5 (CMT d=3/4).',54,554,1149,58,18,C.ink);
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
// 4 — AR(0) through AR(3), including JKV rank three and rank four
{
 const s=slide('4 · Error dynamics','What did AR(1)–AR(3) actually improve?','AR(p) predicts today’s residual using the previous p months, separately by maturity.',4,'AR(1) modestly improves whole-curve prediction; AR(3) adds no consistent gain.',
 'wk12/results/joint_forecast_summary.csv. Values are median ratios of joint one-step yield-curve MSE to AR(0), over three 48-month holdout folds. Lower is better; AR(0)=1 by construction. AR(3) JKV17 rank3 ratio 0.975, nearly identical to AR(1) 0.976, but rank4 AR(3) is worse than AR(1). Treasury8 rank3 AR(2) is 0.9727666, rounded to 0.973; rank4 AR(3) is worse than AR(1). This is fit evidence, not size or power.');
 image(s,'ar_eq_short.png',54,187,312,45);
 txt(s,'AR(1) uses one lag; AR(2) and AR(3) use two and three. We compare the full yield-curve forecast, not just residual prediction.',388,178,817,72,19,C.ink);
 section(s,'Holdout yield MSE / AR(0), lower is better',52,264,1156);
 const widths=[354,200,200,200,202],xs=[52,406,606,806,1006];
 ['Panel / fixed rank','AR(0)','AR(1)','AR(2)','AR(3)'].forEach((v,i)=>cell(s,v,xs[i],307,widths[i],47,true,17,i===0));
 const rows=[['JKV 17 · three factors','1.000','0.976','0.977','0.975'],['JKV 17 · four factors','1.000','0.992','0.993','0.995'],['Treasury 8 · three factors','1.000','0.973','0.973','0.978'],['Treasury 8 · four factors','1.000','0.992','0.992','0.993']];
 rows.forEach((r,j)=>r.forEach((v,i)=>cell(s,v,xs[i],354+j*47,widths[i],47,j%2===1,i?19:18,i===0)));
 txt(s,'Example: JKV three factors, AR(3) = 0.975 versus AR(1) = 0.976. The tiny difference does not solve the test-calibration problem.',54,548,1140,62,18,C.ink);
}
// 5 — bootstrap tradeoff and the conditional targeted candidate
{
 const s=slide('5 · Test results','AR bootstrap improves size, but weak power falls','Size: false rejection without change. Power: detection of a weak fourth factor at T/2.',5,'The targeted candidate helps under stable AR errors; noise-volatility shifts remain a serious limit.',
 'Bootstrap: wk10/results/bootstrap_study_summary.csv, AR0.3, T240, R200, B199, nominal5%, half-strength fourth factor at T/2. Global AR1 is estimated from fixed-fit residuals; local AR1 from local-fit residuals. Targeted candidate: wk12/ns_shape_refined.py and results/ns_shape_refined_summary_start1000.csv, R500, B199, nominal5%, first 120 months assumed stable. Targeted results are a different test and cannot be read as a direct repair of the Su–Wang statistic. Volatility-only null scale×1.5: wk12/results/ns_shape_refined_volshift_summary.csv, R100, false rejection 93–99%.');
 section(s,'Generic bootstrap under AR(0.3): size / power (%)',52,179,1156);
 const w=[342,208,208,199,199],x=[52,394,602,810,1009];
 ['Bootstrap','JKV size','JKV power','Treasury size','Treasury power'].forEach((v,i)=>cell(s,v,x[i],221,w[i],41,true,16,i===0));
 [['IID-month','95','100','62.5','89'],['AR(1), global','3','17','4.5','13'],['AR(1), local','11','43.5','9','28.5']].forEach((r,j)=>r.forEach((v,i)=>cell(s,v,x[i],262+j*43,w[i],43,j%2===1,i?19:18,i===0)));
 txt(s,'Global AR = fixed-fit residuals; local AR = locally fitted residuals. Neither AR bootstrap keeps both size and weak power.',54,395,1148,45,18,C.ink);
 section(s,'Targeted test: stable first 120 months, then fourth shape; size / power (%)',52,442,1156);
 const wx=[52,340,556,772,988],ww=[288,216,216,216,220];
 ['Panel','AR .3 size','AR .3 power','AR .6 size','AR .6 power'].forEach((v,i)=>cell(s,v,wx[i],483,ww[i],38,true,16,i===0));
 [['JKV 17','4.0','90.4','4.8','73.4'],['Treasury 8','5.4','72.6','5.6','58.4']].forEach((r,j)=>r.forEach((v,i)=>cell(s,v,wx[i],521+j*35,ww[i],35,j%2===1,i?18:17,i===0)));
 txt(s,'Limit: changing noise volatility alone (×1.5) causes 93–99% false rejection.',54,595,1147,28,18,C.navy,true);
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
