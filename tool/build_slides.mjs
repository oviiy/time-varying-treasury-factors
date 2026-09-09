import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import {pathToFileURL,fileURLToPath} from 'node:url';
const {PresentationFile,FileBlob}=await import(pathToFileURL(path.join(process.env.RUNTIME_NODE_MODULES,'@oai/artifact-tool/dist/artifact_tool.mjs')));
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const skill=process.env.PRESENTATIONS_SKILL_DIR || 'C:/Users/wangx/.codex/plugins/cache/openai-primary-runtime/presentations/26.905.11957/skills/presentations';
const {finalizePresentation,applyPresentationChartFont}=await import(pathToFileURL(skill+'/container_tools/artifact_tool_utils.mjs'));
const source=root+'/presentation/template/supervisor-template.pptx';
const sourceBytes=await fs.readFile(source);
const p=await PresentationFile.importPptx(await FileBlob.load(source));
const d=JSON.parse(await fs.readFile(root+'/results/monthly_results.json','utf8'));
const formulas=JSON.parse(await fs.readFile(root+'/.build/equations/latex.json','utf8'));
const r=Object.fromEntries(d.tests.map(v=>[v.R,v]));
if(d.tests.some(v=>v.B!==9999))throw Error('Expected 9999 draws');
const ink='#122D36',teal='#237B80',rust='#B65C42',paper='#FAF8F2',muted='#617178';
const notes=[];
let n=0;
function txt(s,t,x,y,w,h,size=25,color=ink,bold=false){
 const a=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
 a.text=t;a.text.style={typeface:'Arial',fontSize:size,color,bold,autoFit:'none',verticalAlignment:'middle'};return a;
}
function slide(title,note){
 const s=p.slides.items[n++];
 // Reuse each template slide, its master, title and page marker.
 const [titleShape,pageShape,...rest]=s.shapes.items;
 for(const a of rest)a.delete();
 for(const key of ['images','charts','tables'])for(const a of [...s[key].items])s[key].deleteById(a.id);
 titleShape.text=title;titleShape.text.style={typeface:'Arial',fontSize:42,color:ink,bold:true,autoFit:'none',verticalAlignment:'middle'};
 pageShape.text=n+' / 9';
 s.background.fill=paper;
 const citations='Su and Wang (2017), On time-varying factor models: Estimation and testing, Journal of Econometrics 198, 84–101, DOI 10.1016/j.jeconom.2016.12.004. Bai (2003), DOI 10.1111/1468-0262.00392. Diebold and Li (2006), DOI 10.1016/j.jeconom.2005.03.005. Current computation: results/monthly_results.json and tool/su_wang_monthly.py. Data: https://www.federalreserve.gov/data/nominal-yield-curve.htm; https://fred.stlouisfed.org/series/DGS3MO; https://fred.stlouisfed.org/series/DGS6MO. Local supervisor note: references/关于收益率曲线数据.docx.';
 s.speakerNotes.textFrame.setText(note+'\n\nSources: '+citations);
 notes.push({title,note});
 return s;
}
async function eq(s,key,x,y,w,h){s.images.add({blob:new Uint8Array(await fs.readFile(root+'/.build/equations/'+key+'.png')),contentType:'image/png',position:{left:x,top:y,width:w,height:h},fit:'contain',alt:'LaTeX: '+formulas[key]});}
{
const s=slide('Do Treasury factor loadings change over time?', 'This project applies Su and Wang’s loading-stability test to twenty years of monthly Treasury yields. Question 1 is the main research aim. The interpretation must first pass Question 2: the selected four- and five-factor fixed candidates must both reject. Diebold and Li motivate three factors, while Bai supplies the static PCA foundation. The paper tests factor representations and does not identify each PCA axis automatically as level, slope or curvature.');
txt(s,'A monthly application of Su and Wang (2017)',70,163,1110,55,30,teal,true);
txt(s,'Q1   Do three-factor loadings vary over time?',70,284,1120,64,32);
txt(s,'Q2   Can four or five fixed factors explain the variation?',70,393,1120,66,30);
txt(s,'Interpretation requires Q2 first. All tests use a 1% threshold.',70,528,1120,55,27,ink,true);
txt(s,'Diebold & Li (2006): three-factor motivation     Bai (2003): PCA foundation\nSeptember 2006–August 2026     240 months     17 maturities',70,610,1100,50,20,muted);
}
{
const s=slide('Model and fixed-loading null', 'X is standardized monthly yield and C is its common component. Loadings measure maturity sensitivity, whereas factor values may change even under a fixed-loading model. For each q, the null requires q effective factors and a constant loading representation under the maintained identification and error conditions. Adding zero factors is not an effective higher-rank representation. The local alternative allows smooth loading variation subject to the original assumptions. Common-component comparisons avoid conclusions based only on arbitrary coordinate changes.');
await eq(s,'model',65,158,1120,85);
await eq(s,'null',65,299,1120,85);
txt(s,'Meaning of the symbols',75,423,520,36,26,teal,true);
txt(s,'Xᵢₜ: standardized yield at maturity i, month t\nFₜ: three common factor values\nλᵢ(uₜ): maturity response to the factors\neᵢₜ: residual, with uₜ = t/T',75,470,550,160,23);
txt(s,'Meaning of the null',705,423,500,36,26,teal,true);
txt(s,'Cₜ: common component across maturities\nΛ⁰q: constant N × q loading matrix\nGq,ₜ: q effective factors, free to vary monthly\nq = 3, 4 or 5 in separate tests',705,470,505,160,23);
}
{
const s=slide('Q2: the higher fixed-factor explanation', 'A changing three-factor model can admit a fixed four-factor representation. In the example, A has three columns, b is another loading vector, and e3 selects the third coordinate. The fourth factor is u times the third factor. Under sufficient independence it is an effective additional fixed factor. This illustrates the separation issue in Su–Wang Section 4.5, Assumption A.9 and Theorem 4.4. The composite null is a union. The proposed intersection-union reporting rule requires both individual rejections, with no independence assumption if component p-values are valid. Each test compares fixed q with local q, never local 3 directly with fixed 5.');
await eq(s,'counter',65,155,1120,80);
txt(s,'A changing three-factor representation can use four fixed loading columns.',75,243,1120,46,25,teal,true);
await eq(s,'q2null',65,322,1120,70);
await eq(s,'q2p',65,417,1120,80);
txt(s,'Null: at least one fixed four- or five-factor candidate is valid.\nReject only when both rank-specific tests reject at 1%.',75,533,1120,77,27);
txt(s,'A.9 and Theorem 4.4 motivate separation. Empirical rejection cannot prove their assumptions.',75,628,1110,30,18,rust);
}

{
const s=slide('Q1: stability of the three-factor representation', 'Question 1 tests the fixed three-factor representation using the same-rank Su–Wang statistic. We report p3 regardless of the Question 2 outcome. The stronger statement that variation is required beyond the selected fixed alternatives needs all three tests to reject at 1 percent. This does not establish the true factor number, uniqueness of the loading paths, or exclusion of ranks above five. The statistical rule concerns the null hypothesis, rather than rejecting the null distribution itself.');
await eq(s,'q1',65,172,1120,80);
txt(s,'Reject the fixed three-factor null when p₃ < 0.01.',75,292,1120,50,29,teal,true);
txt(s,'Required chain for the stronger interpretation',75,391,1120,40,27,ink,true);
await eq(s,'chain',215,450,820,74);
txt(s,'If Q2 fails, report Q1 as conditional evidence.\nThe selected higher-dimensional fixed explanation remains open.',75,568,1120,74,27);
}
{
const s=slide('Data: twenty years of monthly yields', 'The 240-month sample covers September 2006 through August 2026. Use the last actual GSW parameter row in each month and matched-date FRED short rates. There are no missing values and no fallback dates in the completed panel. Evaluate the Svensson curve at twelve months and above, replace three and six months with FRED, and interpolate nine months. Apply this throughout the new sample. The 2010 splice in the reference example is not a rule to change this standalone panel after 2010. The mixed conventions are a measurement limitation. The panel is a GSW+FRED yield panel, not a homogeneous zero-coupon curve.');
txt(s,'240 observations     17 maturities     September 2006–August 2026',70,153,1135,60,30,teal,true);
txt(s,'12 months and longer: reconstruct the GSW Svensson curve.\n3 and 6 months: use matched-date FRED DGS3MO and DGS6MO.',75,259,1120,86,27);
await eq(s,'short',125,380,1010,82);
txt(s,'Use the last available GSW date in each month. Standardize each maturity.\nApply the short-end rule throughout the sample. No missing values.',75,503,1120,83,26);
txt(s,'Mixed conventions: investment-basis short rates and continuously compounded long zero yields.',75,632,1110,30,19,rust);
}
{
const s=slide('Su–Wang statistic and null distribution', 'For each q, M is the average squared common-component gap between local and global PCA. J includes the published bias correction and variance studentization, specified in the proposal appendix and checked with explicit sums. The standard-normal limit holds under the original assumptions as N and T grow. We use the rank-specific Section 4.6 Gaussian bootstrap for primary inference, with 9999 draws and epsilon .01 covariance shrinkage. Both models and J are re-estimated in every draw. The bandwidth is .1707616, about 40.98 months on either side at interior dates. The bootstrap uses independent innovations across dates and therefore does not preserve serial residual correlation.');
await eq(s,'m',65,150,1120,87);
await eq(s,'j',65,273,680,102);
txt(s,'J: bias-corrected, studentized gap\nB̂q: bias correction   V̂q: variance estimate\nNormal limit requires the paper’s assumptions.',790,265,425,115,21);
await eq(s,'p',65,421,1120,95);
txt(s,'Primary rule: bootstrap p < 0.01. Report the 99% critical value.\n9,999 draws per rank. Gaussian null bootstrap, Su–Wang §4.6.',75,555,1120,75,25);
txt(s,'The normal 1% cutoff is 2.326. Finite-sample bootstrap validity at N = 17 remains to be assessed.',75,643,1110,28,18,rust);
}
{
const s=slide('Preliminary results at the 1% level', 'The table follows the interpretation order: Question 2 at ranks four and five, then Question 1 at rank three. Rank four and rank three have zero exceedances in 9999 bootstrap draws, so their reported add-one p-values are .0001, not zero. Rank five has 841 exceedances and p=.0842. The Question 2 composite p-value is therefore .0842, which does not reject at .01. The complete chain fails. These are conditional results from the specified bootstrap, not a finite-sample size certification.');
txt(s,'Same-rank fixed versus local PCA, with 9,999 draws per rank',75,151,1110,46,26,teal,true);
const values=[['Question / rank','Observed J','99% critical','p-value','At 1%'],...[4,5,3].map(q=>[q===3?'Q1 / q = 3':'Q2 / q = '+q,r[q].J.toFixed(3),r[q].critical_99.toFixed(3),r[q].bootstrap_p_add_one.toFixed(4),r[q].reject_1pct?'Reject':'Do not reject'])];
const tb=s.tables.add({rows:4,columns:5,left:75,top:242,width:1120,height:235,columnWidths:[260,205,230,175,250],values});
for(let row=0;row<4;row++)for(let col=0;col<5;col++){
const c=tb.getCell(row,col);c.fill=row===0?ink:paper;c.text.style={typeface:'Arial',fontSize:24,color:row===0?'#FFFFFF':ink,bold:row===0};}
txt(s,'Q2: max(p₄, p₅) = '+d.decisions.p_question_2.toFixed(4)+' > 0.01. The exclusion step fails.',75,523,1120,58,28,rust,true);
txt(s,'Q1 rejects under this calibration, but fixed five-factor loadings remain unexcluded.',75,608,1120,50,24);
}
{
const s=slide('Five fixed factors remain unexcluded', 'The chart divides each observed statistic by its own 99th percentile, ordered as Question 2 then Question 1. The ratio is below one for five factors. The exact decisions still use the add-one p-values rather than quantile interpolation. The right-hand side summarizes material limitations. Median lag-one local residual correlations are about .598, .455, and .125 for ranks three, four, and five. The bootstrap does not retain this serial dependence. Seventeen fitted maturities also limit reliance on large-N theory. Rejection at rank three does not show that exactly three time-varying factors are the true model.');
const chart=s.charts.add('bar',{position:{left:65,top:182,width:730,height:367},categories:['Q2: q = 4','Q2: q = 5','Q1: q = 3'],series:[{name:'Observed / 99% critical',values:[4,5,3].map(q=>+(r[q].J/r[q].critical_99).toFixed(3)),fill:teal},{name:'Critical ratio = 1',values:[1,1,1],fill:rust}],hasLegend:true,legend:{position:'bottom',textStyle:{fontSize:17}},xAxis:{visible:true,textStyle:{fontSize:17}},yAxis:{visible:true,min:0,max:18,title:'Ratio',textStyle:{fontSize:16},majorGridlines:{fill:'#DFE4E3',width:1}},barOptions:{direction:'column',grouping:'clustered'},dataLabels:{showValue:true,position:'outEnd',numberFormatCode:'0.00',textStyle:{fontSize:17}}});
applyPresentationChartFont(chart,{fontFamily:'Arial'});
txt(s,'Limits on interpretation',830,184,380,43,27,rust,true);
txt(s,'Only 17 fitted maturities\n\nResidual persistence remains\n\nGaussian bootstrap uses\nindependent dates\n\nNo proof of a unique\nthree-factor explanation',830,250,380,298,24);
txt(s,'A 1% threshold and more draws do not correct invalid calibration.',75,610,1120,50,27,ink,true);
}
{
const s=slide('Preliminary conclusion and next step', 'The honest preliminary conclusion is narrower than the original motivating hypothesis. The specified calibration challenges the fixed three-factor model, but the selected higher-factor exclusion requirement fails because fixed five factors do not reject. The next necessary task is a focused finite-sample null validation at N17,T240, including the residual persistence observed here. This is future work and is not claimed as completed. Keep the same ranks and report all results regardless of the outcome. This is a focused replication application, without a new forecasting or changing-decay exercise.');
txt(s,'Current evidence',75,164,530,45,29,teal,true);
txt(s,'The fixed three-factor model rejects\nunder the chosen bootstrap.\n\nThe fixed five-factor candidate\nremains unexcluded.\n\nThe full interpretation requirement fails.',75,240,570,276,28);
txt(s,'Required next step',720,164,480,45,29,rust,true);
txt(s,'Assess false rejections at the\nnominal 1% level with N = 17, T = 240.\n\nInclude the observed residual persistence.\n\nFinite-sample size validation\nhas not yet been completed.',720,241,480,269,25);
txt(s,'Research aim remains focused: loading stability and the fixed-factor explanation.',75,573,1120,65,27,ink,true);
}
const stage=root+'/.build/validation';await fs.mkdir(stage,{recursive:true});
const out=process.argv[2]?path.resolve(process.argv[2]):root+'/presentation/treasury-factors-monthly-proposal.pptx';
const candidatePath=stage+'/candidate.pptx';
await(await PresentationFile.exportPptx(p)).save(candidatePath);
await finalizePresentation({workspaceDir:root,candidatePath,finalPath:out,pythonExecutable:process.env.RUNTIME_PYTHON,integrityValidatorPath:skill+'/container_tools/inspect_presentation_package_integrity.py',layoutValidatorPath:skill+'/container_tools/inspect_presentation_layout_geometry.py',layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit','--require-native-table-slide','7'],fontPolicy:{basis:'reference',families:['Arial'],referencePath:source,referenceSha256:crypto.createHash('sha256').update(sourceBytes).digest('hex')},explicitTotalSlideCount:9,requiredNativeTableOwnerSlides:[7],requiredNativeChartOwnerSlides:[8],materializeLiteralChartWorkbooks:true,verifyArtifactToolImport:true,receiptPath:stage+'/slides.validation.json'});
const final=await PresentationFile.importPptx(await FileBlob.load(out));
const render=root+'/.build/render';await fs.mkdir(render,{recursive:true});
for(let i=0;i<9;i++){const png=await final.export({slide:final.slides.items[i],format:'png',scale:1});await fs.writeFile(render+'/slide-'+(i+1)+'.png',new Uint8Array(await png.arrayBuffer()));}
const esc=t=>t.replaceAll('&','&amp;').replaceAll('<','&lt;');
await fs.writeFile(root+'/presentation/talking-points.html','<!doctype html><html lang="en"><meta charset="utf-8"><title>Monthly Treasury factors: talking points</title><style>body{font:19px/1.65 Georgia;background:#FAF8F2;color:#122D36;max-width:900px;margin:50px auto;padding:20px}h1,h2{font-family:Arial}h2{color:#237B80;margin-top:44px}</style><h1>Talking points</h1><p>Nine-slide supervisor presentation. These notes also appear in the PowerPoint speaker notes.</p>'+notes.map((v,i)=>'<h2>'+String(i+1)+'. '+esc(v.title)+'</h2><p>'+esc(v.note)+'</p>').join('')+'</html>');
console.log('Final deck, 9 rendered slides and talking points written.');


