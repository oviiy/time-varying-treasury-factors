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
for(const n of ['bandwidth_eq.png','dgp_error_eq.png','ar_eq.png','yield_curves.png']) pics[n]=new Uint8Array(await fs.readFile(path.join(assets,n)));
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
 txt(s,title,52,68,1174,59,35,C.navy,true,'Georgia');
 txt(s,sub,52,128,1162,43,20,C.muted);
 rect(s,52,629,1176,50,C.navy);txt(s,take,69,637,1135,34,20,C.white);
 txt(s,String(num).padStart(2,'0')+' / 05',1143,684,84,20,13,C.muted,false,'Arial','right');
 s.speakerNotes.text=notes;return s;
}
function section(s,v,x,y,w){txt(s,v.toUpperCase(),x,y,w,28,18,C.teal,true);rect(s,x,y+29,w,2,C.teal)}
function cell(s,v,x,y,w,h,shade=false,fs=19,bold=false){rect(s,x,y,w,h,shade?C.mist:C.white,C.paper);txt(s,v,x+11,y+5,w-22,h-10,fs,bold?C.navy:C.ink,bold)}
function hbar(s,label,y,v1,v2,x=290,w=823){
 txt(s,label,59,y-2,217,42,19,C.navy,true);
 const max=100,bh=16;
 rect(s,x,y,w*v1/max,bh,C.navy);rect(s,x,y+22,w*v2/max,bh,C.teal);
 txt(s,`${v1}%`,x+w*v1/max+9,y-4,80,23,18,C.navy,true);
 txt(s,`${v2}%`,x+w*v2/max+9,y+18,80,23,18,C.teal,true);
}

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
// 2 — advisor's bandwidth question and what the real data say
{
 const s=slide('2 · Advisor question','What changed when we halved the bandwidth?','Su–Wang local PCA, with the number of factors held fixed at three or four.',2,'Smaller h lowers residual AR, but this alone does not validate the test.',
 'Advisor message 18 Nov 2026. Exact real-data rows: wk11/results/bandwidth_real_grid.csv. JKV full 17 maturities 1970–2009; Treasury CMT full 8 maturities 1981–2026. Residual lag-one correlation is the maturity median after local fit. A 6-month blocked CV assesses withheld reconstruction, not a test p-value.');
 image(s,'bandwidth_eq.png',58,186,245,41);
 txt(s,'Paper rule → half: JKV h 0.149 → 0.074 (±71 → ±36 months); Treasury h 0.157 → 0.078 (±85 → ±42 months).',335,176,848,72,19,C.ink);
 section(s,'Median residual lag-1 correlation',52,262,1156);
 cell(s,'Panel / fixed rank',52,305,442,45,true,18,true);cell(s,'c = 1',494,305,354,45,true,18);cell(s,'c = 0.5',848,305,360,45,true,18);
 const rows=[['JKV 17 · three factors','0.452','0.355'],['JKV 17 · four factors','0.331','0.259'],['Treasury 8 · three factors','0.619','0.517'],['Treasury 8 · four factors','0.474','0.315']];
 rows.forEach((r,i)=>{const y=350+i*48,shade=i%2===1;cell(s,r[0],52,y,442,48,shade,19,true);cell(s,r[1],494,y,354,48,shade,20);cell(s,r[2],848,y,360,48,shade,20)});
 txt(s,'h controls the months used around each date. The figures above describe fitted residuals in the actual yield panels, not size.',54,551,1140,59,19,C.ink);
}
// 3 — known-truth size under serial errors
{
 const s=slide('3 · Size check','Better fit did not fix false rejection','Known truth: fixed loadings, correct three- or four-factor rank, no structural change.',3,'At AR(0.3), halving h reduced fitted AR but raised the iid-bootstrap false-rejection rate.',
 'wk11/results/bandwidth_test_summary.csv; N=17 JKV or N=8 Treasury; T=240; 200 panels/cell, up to B=199 draws, nominal 5%. Null3 and null4 match the rank used by the test. Only error persistence is imposed by the AR(0.3) DGP; its marginal variance is held fixed. Current test is an equation-based Su–Wang-style Python implementation, not exact author-MATLAB replication; see wk12/SIZE_SIMULATION_AUDIT.md.');
 image(s,'dgp_error_eq.png',54,184,426,47);
 txt(s,'ρ = 0.3; scaling keeps the error’s marginal variance unchanged.',508,183,684,50,20,C.ink);
 section(s,'False rejection at nominal 5%; n = 200 panels per cell',52,265,1156);
 rect(s,775,310,20,14,C.navy);txt(s,'paper h (c = 1)',803,302,177,29,17,C.muted);
 rect(s,997,310,20,14,C.teal);txt(s,'half h (c = 0.5)',1025,302,180,29,17,C.muted);
 hbar(s,'JKV · rank 3',341,92,98.5,303,755);
 hbar(s,'JKV · rank 4',397,91,97.5,303,755);
 hbar(s,'Treasury · rank 3',453,60,89.5,303,755);
 hbar(s,'Treasury · rank 4',509,49,55.5,303,755);
 txt(s,'This is our Treasury-calibrated Su–Wang-style Python test; it is not a numerical replication of the authors’ MATLAB.',54,569,1145,43,17,C.muted);
}
// 4 — AR(0) through AR(3), including JKV rank three and rank four
{
 const s=slide('4 · Error dynamics','What did AR(1)–AR(3) actually improve?','AR(p) predicts today’s residual using the previous p months, separately by maturity.',4,'AR(1) modestly improves whole-curve prediction; AR(3) adds no consistent gain.',
 'wk12/results/joint_forecast_summary.csv. Values are median ratios of joint one-step yield-curve MSE to AR(0), over three 48-month holdout folds. Lower is better; AR(0)=1 by construction. AR(3) JKV17 rank3 ratio 0.975, nearly identical to AR(1) 0.976, but rank4 AR(3) is worse than AR(1). Treasury8 rank3 AR(2) is 0.9727666, rounded to 0.973; rank4 AR(3) is worse than AR(1). This is fit evidence, not size or power.');
 image(s,'ar_eq.png',54,187,312,45);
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
 txt(s,'Global AR = fixed-fit residuals; local AR = locally fitted residuals. Neither AR bootstrap keeps both size and weak power.',54,395,1148,45,17,C.ink);
 section(s,'Targeted test: stable first 120 months, then fourth shape; size / power (%)',52,442,1156);
 const wx=[52,340,556,772,988],ww=[288,216,216,216,220];
 ['Panel','AR .3 size','AR .3 power','AR .6 size','AR .6 power'].forEach((v,i)=>cell(s,v,wx[i],483,ww[i],38,true,16,i===0));
 [['JKV 17','4.0','90.4','4.8','73.4'],['Treasury 8','5.4','72.6','5.6','58.4']].forEach((r,j)=>r.forEach((v,i)=>cell(s,v,wx[i],521+j*35,ww[i],35,j%2===1,i?18:17,i===0)));
 txt(s,'Limit: changing noise volatility alone (×1.5) causes 93–99% false rejection.',54,595,1147,28,17,C.navy,true);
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
const result=await finalizePresentation({workspaceDir:root,candidatePath:candidate,finalPath:output,pythonExecutable:process.env.RUNTIME_PYTHON,integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit'],explicitTotalSlideCount:5,fontPolicy:{basis:'design',families:['Georgia','Arial']},verifyArtifactToolImport:true,receiptPath:path.join(build,`validation-five-minute-${Date.now()}.json`)});
console.log(JSON.stringify({output,slideCount:P.slides.items.length,result},null,2));
