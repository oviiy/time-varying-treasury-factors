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
for(const n of ['bandwidth_eq.png','dgp_error_eq.png','ar_eq.png']) pics[n]=new Uint8Array(await fs.readFile(path.join(assets,n)));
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
 txt(s,String(num).padStart(2,'0')+' / 04',1143,684,84,20,13,C.muted,false,'Arial','right');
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

// 1 — advisor's bandwidth question and what the real data say
{
 const s=slide('1 · Advisor question','Does a smaller bandwidth remove residual AR?','Su–Wang local PCA, with the number of factors held fixed at three or four.',1,'Result: h affects fitted residuals, but a lower residual AR is only a fit diagnostic.',
 'Advisor message 18 Nov 2026. Exact real-data rows: wk11/results/bandwidth_real_grid.csv. JKV full 17 maturities 1970–2009; Treasury CMT full 8 maturities 1981–2026. Residual lag-one correlation is the maturity median after local fit. A 6-month blocked CV assesses withheld reconstruction, not a test p-value.');
 image(s,'bandwidth_eq.png',58,186,245,41);
 txt(s,'c = 1: paper rule     c = 0.5: half the local window',335,184,846,48,21,C.ink);
 section(s,'Median residual lag-1 correlation',52,262,1156);
 cell(s,'Panel / fixed rank',52,305,442,45,true,18,true);cell(s,'c = 1',494,305,354,45,true,18);cell(s,'c = 0.5',848,305,360,45,true,18);
 const rows=[['JKV 17 · three factors','0.452','0.355'],['JKV 17 · four factors','0.331','0.259'],['Treasury 8 · three factors','0.619','0.517'],['Treasury 8 · four factors','0.474','0.315']];
 rows.forEach((r,i)=>{const y=350+i*48,shade=i%2===1;cell(s,r[0],52,y,442,48,shade,19,true);cell(s,r[1],494,y,354,48,shade,20);cell(s,r[2],848,y,360,48,shade,20)});
 txt(s,'Smaller h borrows from fewer nearby months. It can follow real loading changes—but can also fit persistent noise.',54,555,1140,53,19,C.ink);
}
// 2 — known-truth size under serial errors
{
 const s=slide('2 · Size check','Better fit did not fix false rejection','Known truth: fixed loadings, correct three- or four-factor rank, no structural change.',2,'At AR(0.3), halving h reduced fitted AR but raised the iid-bootstrap false-rejection rate.',
 'wk11/results/bandwidth_test_summary.csv; N=17 JKV or N=8 Treasury; T=240; 200 panels/cell, up to B=199 draws, nominal 5%. Null3 and null4 match the rank used by the test. Only error persistence is imposed by the AR(0.3) DGP; its marginal variance is held fixed. Current test is an equation-based Su–Wang-style Python implementation, not exact author-MATLAB replication; see wk12/SIZE_SIMULATION_AUDIT.md.');
 image(s,'dgp_error_eq.png',54,184,426,47);
 txt(s,'ρ = 0.3; innovations keep the same marginal error variance.',508,183,684,50,20,C.ink);
 section(s,'False rejection at nominal 5%; n = 200 panels per cell',52,265,1156);
 rect(s,775,310,20,14,C.navy);txt(s,'paper h (c = 1)',803,302,177,29,17,C.muted);
 rect(s,997,310,20,14,C.teal);txt(s,'half h (c = 0.5)',1025,302,180,29,17,C.muted);
 hbar(s,'JKV · rank 3',341,92,98.5,303,755);
 hbar(s,'JKV · rank 4',397,91,97.5,303,755);
 hbar(s,'Treasury · rank 3',453,60,89.5,303,755);
 hbar(s,'Treasury · rank 4',509,49,55.5,303,755);
 txt(s,'This is our Treasury-calibrated Su–Wang-style Python test; it is not a numerical replication of the authors’ MATLAB.',54,569,1145,43,17,C.muted);
}
// 3 — AR fit and bootstrap tradeoff
{
 const s=slide('3 · AR models','AR modeling improves size, but weak power falls','We checked AR(1)–AR(3) on held-out yields, then reran the whole test with AR-aware bootstrap.',3,'Global AR is near nominal size; local AR recovers some power but still over-rejects.',
 'Fit: wk12/results/joint_forecast_summary.csv, three 48-month holdout folds; d=3 AR1/AR0 joint MSE ratio 0.976 JKV17 and 0.973 Treasury8; AR2/3 no stable additional gain. Bootstrap: wk10/results/bootstrap_study_summary.csv, AR0.3, T240, R200, B199, nominal5%, half-strength fourth factor T/2. Global AR1 fitted from fixed-fit residuals; local AR1 from local-fit residuals. These are separate fit and test experiments.');
 image(s,'ar_eq.png',54,184,312,45);
 txt(s,'Whole-curve holdout MSE: AR(1) / AR(0) = 0.976 (JKV), 0.973 (Treasury). AR(2)–AR(3) add no stable gain.',387,180,815,68,19,C.ink);
 section(s,'Size / power at AR(0.3); weak fourth factor at T/2',52,273,1156);
 const widths=[342,208,208,199,199],xs=[52,394,602,810,1009];
 ['Bootstrap','JKV size','JKV power','Treasury size','Treasury power'].forEach((v,i)=>cell(s,v,xs[i],316,widths[i],47,true,17,i===0));
 const rows=[['IID-month','95%','100%','62.5%','89%'],['AR(1), global','3%','17%','4.5%','13%'],['AR(1), local','11%','43.5%','9%','28.5%']];
 rows.forEach((r,j)=>r.forEach((v,i)=>cell(s,v,xs[i],363+j*64,widths[i],64,j%2===1,i?20:19,i===0)));
 txt(s,'Size = false rejection without change. Power = detection with the planted weak factor. A high power number is not useful if size is badly inflated.',54,561,1140,53,19,C.ink);
}
// 4 — targeted conditional progress and its boundary
{
 const s=slide('4 · Current result','A targeted test improves the conditional tradeoff','Fit three factors and AR errors on a prespecified stable first half; test a later fourth curvature.',4,'Progress under stable AR errors; changing noise volatility still prevents a real-data claim.',
 'Candidate implementation wk12/ns_shape_refined.py; outcomes wk12/results/ns_shape_refined_summary_start1000.csv: R500 per cell, B199, nominal5%, half-strength factor. First 120 of T240 months prespecified stable, candidate dates 120..180, complete procedure refit per bootstrap. At rho0.3/0.6: JKV size4.0/4.8 and power90.4/73.4; Treasury size5.4/5.6 and power72.6/58.4. Volatility-only null with post-baseline scale×1.5 rejects JKV99/99 and Treasury99/93 at rho0.3/0.6, R100: wk12/results/ns_shape_refined_volshift_summary.csv. This is a new narrower statistic, not a repair of the Su–Wang test.');
 txt(s,'Score: max over later dates of log[ variance in fourth shape after / before ]',54,181,1150,43,22,C.navy,false,'Georgia');
 section(s,'Stable-AR simulation: size / weak-factor power (%)',52,247,1156);
 const ww=[290,215,215,215,221],xx=[52,342,557,772,987];
 ['Panel','AR .3 size','AR .3 power','AR .6 size','AR .6 power'].forEach((v,i)=>cell(s,v,xx[i],290,ww[i],47,true,17,i===0));
 [['JKV 17','4.0','90.4','4.8','73.4'],['Treasury 8','5.4','72.6','5.6','58.4']].forEach((r,j)=>r.forEach((v,i)=>cell(s,v,xx[i],337+j*68,ww[i],68,j%2===1,i?21:20,i===0)));
 rect(s,52,499,1156,94,C.pale);
 txt(s,'Limit: no factor change, only noise volatility ×1.5 → false rejection 93–99%.',69,510,1124,37,21,C.navy,true);
 txt(s,'Next: assess noise stability before interpreting real-data rejection or searching for a date.',69,548,1124,32,19,C.ink);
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
const result=await finalizePresentation({workspaceDir:root,candidatePath:candidate,finalPath:output,pythonExecutable:process.env.RUNTIME_PYTHON,integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit'],explicitTotalSlideCount:4,fontPolicy:{basis:'design',families:['Georgia','Arial']},verifyArtifactToolImport:true,receiptPath:path.join(build,`validation-five-minute-${Date.now()}.json`)});
console.log(JSON.stringify({output,slideCount:P.slides.items.length,result},null,2));
