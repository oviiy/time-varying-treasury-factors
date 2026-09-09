// Academic redesign of the nine-slide monthly research proposal.
import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL,fileURLToPath} from 'node:url';
import {createRequire} from 'node:module';
import {execFileSync} from 'node:child_process';
const modules=process.env.RUNTIME_NODE_MODULES;
const {PresentationFile,FileBlob}=await import(pathToFileURL(path.join(modules,'@oai/artifact-tool/dist/artifact_tool.mjs')));
const sharp=createRequire(path.join(modules,'__entry.cjs'))('sharp');
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const skill=process.env.PRESENTATIONS_SKILL_DIR || 'C:/Users/wangx/.codex/plugins/cache/openai-primary-runtime/presentations/26.905.11957/skills/presentations';
const {finalizePresentation,applyPresentationChartFont}=await import(pathToFileURL(skill+'/container_tools/artifact_tool_utils.mjs'));
const p=await PresentationFile.importPptx(await FileBlob.load(root+'/presentation/treasury-factors-monthly-proposal.pptx'));
const d=JSON.parse(await fs.readFile(root+'/results/monthly_results.json','utf8'));
const r=Object.fromEntries(d.tests.map(v=>[v.R,v]));
const formulas=JSON.parse(await fs.readFile(root+'/.build/equations/latex.json','utf8'));
execFileSync(process.env.RUNTIME_PYTHON,[root+'/tool/prepare_slide_distribution.py']);
const dist=JSON.parse(await fs.readFile(root+'/.build/academic/distribution.json','utf8'));
const ink='#142C44',accent='#914B53',muted='#65727D',paper='#FBFAF7',line='#DADEE1';
const serif='Georgia',sans='Arial';
const notes=[];
let index=0;
function text(s,t,x,y,w,h,size=26,color=ink,font=sans,bold=false){
 const a=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
 a.text=t;a.text.style={typeface:font,fontSize:size,color,bold,autoFit:'none',verticalAlignment:'middle'};return a;
}
function page(title,section,note,source='Su and Wang (2017), Sections 3–4'){
 const s=p.slides.items[index++];
 s.shapes.deleteAll();for(const k of ['images','charts','tables'])for(const a of [...s[k].items])s[k].deleteById(a.id);
 s.background.fill=paper;
 if(title){text(s,section.toUpperCase(),78,33,1080,27,15,accent,sans,true);text(s,title,75,79,1125,82,43,ink,serif);}
 text(s,source,78,666,1080,23,15,muted);
 text(s,String(index).padStart(2,'0'),1155,656,50,36,20,muted,serif);
 const sources='Sources: Su and Wang (2017), Journal of Econometrics 198, 84–101, DOI 10.1016/j.jeconom.2016.12.004. Diebold and Li (2006), DOI 10.1016/j.jeconom.2005.03.005. Bai (2003), DOI 10.1111/1468-0262.00392. GSW: https://www.federalreserve.gov/data/nominal-yield-curve.htm. FRED: https://fred.stlouisfed.org/series/DGS3MO and https://fred.stlouisfed.org/series/DGS6MO. Current results: results/monthly_results.json. Data construction follows the supplied supervisor Word note in references/.';
 s.speakerNotes.textFrame.setText(note+'\n\n'+sources);notes.push({title:title||'Time-Varying Treasury Factor Loadings',note});return s;
}
async function eq(s,key,x,y,maxW,fontPx=38){
 const original=await fs.readFile(root+'/.build/equations/'+key+'.svg','utf8');
 const png=await sharp(Buffer.from(original.replaceAll('#122d36',ink).replaceAll('#122D36',ink)),{density:190}).png().toBuffer();
 const meta=await sharp(png).metadata();
 const scale=Math.min(fontPx/(29*190/72),maxW/meta.width);
 s.images.add({blob:new Uint8Array(png),contentType:'image/png',position:{left:x,top:y,width:meta.width*scale,height:meta.height*scale},alt:'LaTeX: '+formulas[key],fit:'contain'});
}
{
const s=page(null,'','The study applies Su and Wang (2017) to twenty years of monthly Treasury yields. Its main question concerns three-factor loading stability. A prior interpretation requirement asks whether four or five effective fixed factors remain an explanation. The presentation reports preliminary evidence under the specified bootstrap.','Research proposal · September 2026');
text(s,'TERM STRUCTURE ECONOMETRICS',80,89,1090,36,17,accent,sans,true);
text(s,'Time-Varying Treasury\nFactor Loadings',74,193,1130,181,66,ink,serif);
text(s,'A monthly application of Su and Wang (2017)',80,420,1090,50,29,muted);
text(s,'Loading stability and the higher fixed-factor explanation',80,532,1090,48,25,ink);
}
{
const s=page('The object of inference','Model','X is a standardized monthly yield and u=t/T. The baseline time-varying representation has three factors. Fixed loadings allow factor values to change every month. The null for each q requires an effective full-rank fixed representation, excluding zero-padding. Tests compare common components to avoid treating arbitrary rotations as economic instability. Diebold and Li motivate three factors but do not identify the unrestricted PCA axes automatically.','Diebold and Li (2006) · Bai (2003) · Su and Wang (2017)');
text(s,'A maturity’s response to common factors may change over time.',80,178,1100,50,27,muted);
await eq(s,'model',82,258,1000,32);
await eq(s,'null',82,373,1000,28);
text(s,'Fixed loadings, changing factors',80,510,540,38,26,ink,serif);
text(s,'The null restricts the maturity mapping.\nFactor values may change every month.',80,565,550,60,23,muted);
text(s,'Effective rank q ∈ {3, 4, 5}',716,510,485,38,26,ink,serif);
text(s,'Compare common components at the same rank.\nEffective factors exclude zero-padding.',716,565,485,60,21,muted);
}

{
const s=page('Why more fixed factors matter','Identification','Let A have three loading columns, b be a fourth fixed loading vector, and e3 select the third coordinate. If the augmented loadings and factors have sufficient independence, the displayed time-varying three-factor model also admits an effective fixed four-factor model. Su–Wang Assumption A.9 and Theorem 4.4 explain the fixed-approximation separation issue. Rejection cannot prove those assumptions. This motivates testing the four- and five-factor fixed candidates before giving the stronger interpretation of the three-factor result.','Su and Wang (2017), Assumption A.9 and Theorem 4.4');
text(s,'A varying three-factor representation can admit four fixed factors.',80,181,1110,52,27,muted);
await eq(s,'counter',83,290,980,33);
text(s,'Time-varying loading matrix',82,422,515,43,27,ink,serif);
text(s,'The third loading changes with uₜ.\nThe model still uses three factors at each date.',82,475,540,82,24,muted);
text(s,'Fixed augmented representation',713,422,490,43,27,ink,serif);
text(s,'[A, b] supplies four constant loading columns.\nThe additional factor is uₜF₃ₜ.',713,475,490,82,24,muted);
text(s,'A changing loading path alone cannot exclude the fixed-factor explanation.',82,600,1110,39,24,accent);
}
{
const s=page('Two hypotheses, one interpretation rule','Testing sequence','Question 2 is the intersection-union exclusion test. Its null is that at least one fixed four- or five-factor model holds. Reject only if both component p-values are below .01. This reporting rule controls the composite-null size if the component p-values are valid and does not require independence. Question 1 tests fixed three-factor loadings. Report p3 even if Question 2 fails, but the stronger interpretation requires all three rejections. The conclusion concerns only these specified ranks.','Decision rule: α = 0.01, conditional on valid component p-values');
text(s,'01',82,202,66,53,38,accent,serif);
text(s,'Q2 · Exclude the selected fixed alternatives',177,202,1020,49,29,ink,serif);
await eq(s,'q2null',181,267,850,26);
text(s,'Reject only if max(p₄, p₅) < 0.01.',184,346,995,38,25,muted);
text(s,'02',82,431,66,53,38,accent,serif);
text(s,'Q1 · Test fixed three-factor loadings',177,431,1020,49,29,ink,serif);
await eq(s,'q1',181,493,850,26);
text(s,'Stronger interpretation requires every test to reject: max(p₃, p₄, p₅) < 0.01.',184,599,1010,41,24,accent);
}
{
const s=page('Twenty years of monthly Treasury yields','Data','The sample contains 240 months from September 2006 through August 2026 and 17 maturities from three to 120 months. The full maturity list is 3,6,9,12,15,18,21,24,30,36,48,60,72,84,96,108,120 months. Reconstruct GSW Svensson zero yields at twelve months and longer. Use matched-date FRED short rates at three and six months and interpolate nine months. The rule applies throughout this standalone sample. The 2010 boundary in the example only belongs to its old-panel splice. There are no missing values and no same-month fallback dates in this panel. Standardize each maturity once.','GSW Svensson parameters · FRED DGS3MO / DGS6MO · Supervisor construction note');
text(s,'240',80,186,300,92,65,ink,serif);
text(s,'monthly observations',83,278,320,34,23,muted);
text(s,'17',485,186,260,92,65,ink,serif);
text(s,'maturities, 3M–10Y',488,278,335,34,23,muted);
text(s,'2006–2026',860,199,346,65,40,ink,serif);
text(s,'September to August',865,278,330,34,23,muted);
text(s,'12M and longer',83,368,300,40,26,ink,serif);
text(s,'Evaluate the published GSW Svensson curve.',418,368,782,40,25,muted);
text(s,'3M and 6M',83,428,300,40,26,ink,serif);
text(s,'Use FRED rates on the selected GSW date.',418,428,782,40,25,muted);
text(s,'9M',83,489,300,40,26,ink,serif);
await eq(s,'short',419,479,575,23);
text(s,'Month-end observations; no missing values. Short- and long-end yield conventions differ.',83,603,1110,42,22,accent);
}
{
const s=page('The Su–Wang stability test','Estimation and calibration','For each q use fixed and local PCA at the same rank. M is the average squared discrepancy between common components. J corrects the smoothing bias and studentizes the discrepancy. Under the original null assumptions it converges to standard normal, with the one-sided 1% cutoff 2.326. Primary inference uses Section 4.6 Gaussian bootstrap with 9999 draws at each rank, epsilon .01 covariance shrinkage, and re-estimation each draw. The h value is .1707616, equivalent to 40.98 months on either side at an interior date, with the original boundary normalization. Independent innovations across dates do not preserve serial residual dependence.','Su and Wang (2017), feasible J statistic and Section 4.6 bootstrap');
await eq(s,'m',82,195,580,24);
await eq(s,'j',82,341,570,27);
text(s,'Calibration under H₀',827,201,385,42,27,ink,serif);
text(s,'Fixed and local PCA at each q\n\nBias correction and studentization\n\n9,999 Gaussian bootstrap draws\n\n99th-percentile critical value',827,264,375,244,23,muted);
await eq(s,'p',82,492,560,24);
text(s,'α = 0.01     h = 0.17076     T = 240     N = 17',83,607,1090,38,23,accent);
}
{
const s=page('Preliminary evidence at the 1% level','Results','The rows follow the interpretation sequence, with ranks four and five first. Rank three and four each have zero exceedances, giving an add-one p-value of .0001 rather than zero. Rank five has 841 exceedances and p=.0842. The Q2 maximum p-value is .0842, which does not reject. Q1 rejects under this calibration, but the joint interpretation condition fails. These results are conditional on the Gaussian bootstrap and do not certify finite-sample size.','Monthly GSW+FRED panel · 9,999 draws per rank · Add-one upper-tail p-values');
text(s,'The fixed five-factor candidate remains unexcluded.',81,184,1118,45,29,accent,serif);
const values=[['Hypothesis','J statistic','99% critical','p-value','At 1%'],...[4,5,3].map(q=>['Fixed '+q+' factors',r[q].J.toFixed(3),r[q].critical_99.toFixed(3),r[q].bootstrap_p_add_one.toFixed(4),r[q].reject_1pct?'Reject':'Do not reject'])];
const tb=s.tables.add({rows:4,columns:5,left:83,top:280,width:1110,height:252,columnWidths:[320,185,225,165,215],values});
tb.borders.assign({fill:paper,width:0});
for(let row=0;row<4;row++)for(let col=0;col<5;col++){
const c=tb.getCell(row,col);c.fill=row===0?'#E9EDF0':row===2?'#F4EBE9':paper;c.text.style={typeface:sans,fontSize:24,color:row===2?accent:ink,bold:row===0||row===2};}
text(s,'Q2',82,579,85,52,29,accent,serif);
text(s,'max(p₄, p₅) = 0.0842 > 0.01',186,579,650,52,30,ink,serif);
text(s,'Exclusion condition not met',831,587,375,40,23,muted);
}
{
const s=page('The five-factor null distribution','Interpreting non-rejection','This figure is a frequency polygon of the actual 9999 bootstrap J statistics for q5. Two-unit bins cover every draw, from zero to 68. It is a binned empirical density, not a fitted parametric density. The observed J=30.103868 lies below the empirical 99th-percentile threshold 41.285233. Exactly 841 draws are at least the observed value, giving (1+841)/10000=.0842. The graph explains the non-rejection but cannot establish validity of the chosen bootstrap.','Empirical bootstrap density, q = 5 · Two-unit bins · No additional estimation');
const ymax=Math.ceil(Math.max(...dist.density)*100)/100;
const chart=s.charts.add('scatter',{position:{left:75,top:206,width:785,height:393},series:[{name:'Bootstrap density',xValues:dist.centers,values:dist.density.map(v=>+v.toFixed(8)),line:{fill:ink,width:2.8},marker:{symbol:'none'}},{name:'Observed J',xValues:[+r[5].J.toFixed(6),+r[5].J.toFixed(6)],values:[0,ymax],line:{fill:accent,width:2.1},marker:{symbol:'none'}},{name:'99% critical',xValues:[+r[5].critical_99.toFixed(6),+r[5].critical_99.toFixed(6)],values:[0,ymax],line:{fill:muted,width:1.6,style:'dashed'},marker:{symbol:'none'}}],hasLegend:true,legend:{position:'bottom',textStyle:{fontSize:17}},scatterOptions:{style:'line'},xAxis:{min:0,max:68,majorUnit:10,title:'J statistic',textStyle:{fontSize:17},majorGridlines:null,line:{fill:line,width:1}},yAxis:{min:0,max:ymax,majorUnit:.02,numberFormatCode:'0.00',title:'Density',textStyle:{fontSize:16},majorGridlines:{fill:line,width:.7},line:{fill:line,width:1}},chartFill:paper,plotAreaFill:paper});
applyPresentationChartFont(chart,{fontFamily:sans});
text(s,'0.0842',927,217,285,88,58,accent,serif);
text(s,'Bootstrap p-value',932,305,275,38,23,muted);
text(s,'Observed J',932,398,275,35,21,muted);
text(s,r[5].J.toFixed(3),928,432,280,48,34,ink,serif);
text(s,'99% critical value',932,505,275,35,21,muted);
text(s,r[5].critical_99.toFixed(3),928,538,280,48,34,ink,serif);
}
{
const s=page('What the evidence supports','Conclusion','The specified bootstrap challenges fixed three-factor loadings, but the five-factor candidate remains unexcluded. This is the preliminary conclusion. It does not imply that fixed five factors are true or that exactly three varying factors are identified. N is only 17 and the median lag-one local residual correlations are .598,.455,.125 across ranks three,four,five. The iid Gaussian bootstrap omits this persistence. The next required work is a focused null-size experiment at N17,T240 with realistic persistence, before a confirmatory interpretation. The current proposal remains focused on stability and fixed-factor alternatives.','Preliminary inference is conditional on the specified bootstrap calibration');
text(s,'Three-factor stability is challenged.\nThe higher fixed-factor explanation remains open.',79,194,1118,123,38,ink,serif);
text(s,'Interpretation',83,389,500,43,27,accent,serif);
text(s,'Q1 rejects under the chosen calibration.\nQ2 does not reject at the 1% level.\nThe complete interpretation rule fails.',83,450,532,124,25,muted);
text(s,'Required validation',720,389,485,43,27,accent,serif);
text(s,'Assess null rejection rates at N = 17, T = 240.\nInclude residual persistence.\nFinite-sample size remains unvalidated.',720,450,485,124,22,muted);
}
const stage=root+'/.build/academic/validation';await fs.mkdir(stage,{recursive:true});
const out=process.argv[2]?path.resolve(process.argv[2]):root+'/presentation/treasury-factors-academic-final.pptx';
const candidatePath=stage+'/candidate.pptx';await(await PresentationFile.exportPptx(p)).save(candidatePath);
execFileSync(process.env.RUNTIME_PYTHON,[root+'/tool/style_academic_table.py',candidatePath]);
await finalizePresentation({workspaceDir:root,candidatePath,finalPath:out,pythonExecutable:process.env.RUNTIME_PYTHON,integrityValidatorPath:skill+'/container_tools/inspect_presentation_package_integrity.py',layoutValidatorPath:skill+'/container_tools/inspect_presentation_layout_geometry.py',layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit','--require-native-table-slide','7'],fontPolicy:{basis:'design',families:[serif,sans]},explicitTotalSlideCount:9,requiredNativeTableOwnerSlides:[7],requiredNativeChartOwnerSlides:[8],materializeLiteralChartWorkbooks:true,verifyArtifactToolImport:true,receiptPath:stage+'/'+path.basename(out)+'.validation.json'});
const final=await PresentationFile.importPptx(await FileBlob.load(out));
const render=root+'/.build/academic/render';await fs.mkdir(render,{recursive:true});
for(let i=0;i<9;i++){const png=await final.export({slide:final.slides.items[i],format:'png',scale:1});await fs.writeFile(render+'/slide-'+(i+1)+'.png',new Uint8Array(await png.arrayBuffer()));}
await fs.writeFile(root+'/.build/academic/notes.json',JSON.stringify(notes,null,2));
const escapeHtml=t=>t.replaceAll('&','&amp;').replaceAll('<','&lt;');
await fs.writeFile(root+'/presentation/academic-talking-points.html','<!doctype html><html lang="en"><meta charset="utf-8"><title>Academic presentation: speaker notes</title><style>body{max-width:900px;margin:60px auto;padding:24px;background:#FBFAF7;color:#142C44;font:19px/1.7 Georgia}h1{font-size:36px}h2{font-size:27px;color:#914B53;margin-top:44px}</style><h1>Academic presentation: speaker notes</h1><p>Nine slides. The same notes are included in the PowerPoint file.</p>'+notes.map((v,i)=>'<h2>'+String(i+1)+'. '+escapeHtml(v.title)+'</h2><p>'+escapeHtml(v.note)+'</p>').join('')+'</html>');
console.log('Academic deck and nine previews written.');



