'use strict';
// Browser and node share these deterministic checks. No model, subprocess, or network access.
const acceptanceCore=(()=>{
 const CODE=/\.(py|m|r|rmd|jl|java|js|ts|cpp|c|ipynb|sql|sas|do|stan|mod|gms|ampl|lp)$/i;
 const PROSE=/\.(md|markdown|txt|rst|tex|log|yaml|yml|toml|bib)$/i;
 const IMAGE=/\.(png|jpe?g|gif|svg|webp|pdf|eps|tiff?)$/i;
 const riskType={error:'检测异常',review:'需复核',gap:'待补材料',ok:'局部通过',ask:'人工核验'};
 const q=(v,max=145)=>String(v??'').trim().slice(0,max);
 const clean=v=>q(v,128).toLowerCase().replace(/[\s_.()（）\-²^]/g,c=>c==='²'?'2':'');
 const fmt=n=>Number.isFinite(n)?Number(n.toPrecision(7)).toString():'无定义';
 const missing=v=>/^(?:|na|n\/a|nan|none|null|[-+]?inf(?:inity)?|[-+]?∞|#(value!|n\/a|div\/0!))$/i.test(String(v??'').trim());
 function num(v){
  const s=String(v??'').trim().replace('−','-');
  if(!/^[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?%?$/.test(s))return NaN;
  const n=parseFloat(s)/(s.endsWith('%')?100:1);return Number.isFinite(n)?n:NaN;
 }
 const tabular=/\.(csv|tsv|json|jsonl|xlsx)$/i;
 const temporal=new Set('time_series state_space ets arima kalman grey lstm prophet'.split(' '));
 const supervised=new Set('tree glm ols regression mixed_effects random_forest svm xgboost mlp knn logistic ridge lasso naive_bayes wls gpr'.split(' '));
 const random=new Set('ga simulated_annealing pso aco nsga2 bayes_opt monte_carlo morris sobol bootstrap hypothesis simulation_optimization random_forest mlp lstm xgboost kmeans agent_based queue'.split(' '));
 const weights=new Set('ahp entropy critic fuzzy topsis gra vikor'.split(' '));
 const aliases={
  y:['ytrue','actual','observed','truth','yactual','target','真实','真实值','实测','实测值','实际','实际值','观测值','真实标签','实际标签'],
  pred:['ypred','pred','prediction','predicted','forecast','yhat','ypredict','预测','预测值','拟合值','预测标签'],
  baseline:['baseline','basepred','naive','基线','基准预测','基准值'],
  part:['split','dataset','partition','subset','set','划分','集合','数据集','分组类型'],
  date:['date','datetime','timestamp','time','日期','时间','时刻'],
  id:['id','sampleid','recordid','样本id','样本编号','记录号'],
  prob:['prob','probability','yprob','yproba','概率','预测概率','概率值'],
  weight:['weight','weights','权重','指标权重'],
  edge:['weight','distance','cost','边权','边长','距离'],
  cap:['capacity','容量','上限容量'],flow:['flow','流量','load','载荷'],
  lo:['lower','low','cilower','lowerbound','下界','下限'],hi:['upper','high','ciupper','upperbound','上界','上限']
 };
 function splitRows(text,sep){
  // Retain physical starting line even when fields contain newlines.
  if(!sep){const first=text.split(/\r?\n/,1)[0];sep=[',','\t',';'].sort((a,b)=>first.split(b).length-first.split(a).length)[0]}
  let rows=[],cells=[],v='',quoted=false,post=false,start=1,line=1,ncells=0;
  const end=()=>{if(++ncells>600000)throw Error('表格超过 60 万格，请拆分后再试。');cells.push(v.trim());v='';post=false};
  const push=()=>{end();if(cells.length>1||cells[0])rows.push({at:start,c:cells});cells=[]};
  for(let i=0;i<text.length;i++){
   let ch=text[i];
   if(ch==='\r'){if(text[i+1]==='\n')i++;ch='\n'}
   if(quoted){
    if(ch==='"'){if(text[i+1]==='"'){v+='"';i++}else{quoted=false;post=true}}
    else {if(ch==='\n')line++;v+=ch}
   }else if(ch===sep)end();
   else if(ch==='\n'){push();start=++line}
   else if(ch==='"'&&!v&&!post)quoted=true;
   else if(post){if(!/\s/.test(ch))throw Error('第 '+line+' 行引号后的字符不符合分隔格式。')}
   else v+=ch;
  }
  if(quoted)throw Error('第 '+start+' 行开始的引号未闭合。');
  push();return rows;
 }
 function readData(f){
  const {name,text}=f;
  if(f.tables)return f.tables;
  if(!/\.jsonl?$/i.test(name))return [{src:name,unit:'行',rows:splitRows(text,/\.tsv$/i.test(name)?'\t':null)}];
  const tables=[];
  function add(x,key,ats){
   if(!Array.isArray(x)||!x.length||!x.every(v=>v&&typeof v==='object'&&!Array.isArray(v)))return;
   const fields=new Set();
   for(const row of x)for(const k of Object.keys(row)){fields.add(k);if(fields.size>500||fields.size*x.length>600000)throw Error('JSON 表格过宽，请只导出所需列。')}
   const keys=[...fields];
   tables.push({src:name+key,unit:ats?'行':'项',rows:[{at:0,c:keys},...x.map((o,i)=>({at:ats?.[i]??i+1,c:keys.map(k=>Object.hasOwn(o,k)?String(o[k]??''):'')}))]});
  }
  if(/\.jsonl$/i.test(name)){
   const keep=text.split(/\r?\n/).map((s,i)=>[s,i+1]).filter(([s])=>s.trim());
   add(keep.map(([s])=>JSON.parse(s)),'',keep.map(x=>x[1]));
  }else{
   const obj=JSON.parse(text);
   if(Array.isArray(obj))add(obj,'');
   else if(obj&&typeof obj==='object')for(const k of ['predictions','rows','data','records','results'])add(obj[k],' → '+k);
  }
  return tables;
 }
 function metricValues(rows,iy,ip){
  if(!rows.length||rows.some(r=>missing(r.c[iy])||missing(r.c[ip])))return {};
  let correct=0,err=0,sq=0,mean=0,m2=0,n=0,allNumbers=true;
  for(const r of rows){
   const y=num(r.c[iy]),p=num(r.c[ip]);
   if(!Number.isFinite(y)||!Number.isFinite(p)){allNumbers=false;correct+=+(r.c[iy]===r.c[ip]);continue}
   correct+=+(y===p);
   const e=y-p;err+=Math.abs(e);sq+=e*e;
   n++;const delta=y-mean;mean+=delta/n;m2+=delta*(y-mean);
  }
  const v={};
  if(allNumbers){v.MAE=err/n;v.RMSE=Math.sqrt(sq/n);v.MSE=sq/n;if(m2>0)v.R2=1-sq/m2}
  v.Accuracy=correct/rows.length;
  return Object.fromEntries(Object.entries(v).filter(([,z])=>Number.isFinite(z)));
 }
 const partName=x=>/^(train|training|训练集?|拟合集)$/i.test(x)?'train':/^(test|holdout|testing|测试集?|留出集)$/i.test(x)?'test':/^(valid|val|validation|dev|验证集?)$/i.test(x)?'valid':'';
 function parseMoment(x){
  const v=num(x);if(Number.isFinite(v))return v;
  if(!/^\d{4}[-/]\d{1,2}([-\/]\d{1,2})?(?:[T ].*)?$/.test(x))return NaN;
  return Date.parse(x.replaceAll('/','-'));
 }
 const iterative=new Set('ga pso aco simulated_annealing heuristic bayes_opt nonlinear simulation_optimization nsga2'.split(' '));
 function spec(id){
  if(id==='topsis')return {
   name:'TOPSIS 贴近度',fields:'d_plus,d_minus,closeness',
   help:'每行一个方案。依次填到正理想点的距离、到负理想点的距离和报告贴近度。按 d_minus / (d_plus + d_minus) 复算，绝对容差 0.000001。两距离同为零时无法区分方案。',
   example:'3,1,0.25\n2,2,0.5'
  };
  if(id==='markov')return {
   name:'转移概率行和',fields:'from_state,to_state,probability',
   help:'每行一条起点到终点的转移，概率用 0–1 或百分数。每个起点的概率和应为 1，绝对容差 0.000001。多个转移矩阵须增加 matrix_id 列分组。未列出的转移视为零，未出现的起点无法核对。',
   example:'A,A,0.7\nA,B,0.3\nB,A,0.4\nB,B,0.6'
  };
  if(iterative.has(id))return {
   name:'历史最优单调性',fields:'seed,iteration,direction,best_so_far',
   help:'每行写种子、非负整数轮次、方向 min 或 max 和截至本轮的最优值。按种子和可选 run_id 分组，轮次升序。min 不应回升，max 不应回落。容差为相邻尺度与 1 中较大者的十亿分之一。只核查保留历史纪录的同一标量目标，不将当前值、当代最优或帕累托集当成历史最优。',
   example:'7,0,min,8\n7,1,min,5\n11,0,min,9\n11,1,min,8'
  };
  return null;
 }
 // Require method-specific long-table schemas. Never infer an incumbent from a current score.
 function specialTable({add,method},h,rows,ref,src){
  const id=method.id,s=spec(id);
  if(!s)return;
  const idx=(...names)=>h.findIndex(v=>names.includes(v));
  const details=[];
  let problems=0,first=null;
  function flag(r,why){
   if(!first)first=r;
   problems++;if(details.length<3)details.push(ref(r)+' · '+why);
  }
  const report=(evidence,advice)=>{
   add(problems?'review':'ok',s.name+(problems?'需复核':'已核对'),problems?ref(first):src,
    evidence+(problems?'。'+problems+' 处待复核\n'+details.join('\n'):''),advice);
  };
  if(id==='topsis'){
   const pos=idx('dplus','d+','d⁺','dpositive','positiveidealdistance','distancetopositiveideal','正理想距离','正理想点距离','正距离'),
     neg=idx('dminus','d−','d⁻','dnegative','negativeidealdistance','distancetonegativeideal','负理想距离','负理想点距离','负距离'),
     score=idx('closeness','relativecloseness','贴近度','相对贴近度');
   if(pos<0||neg<0||score<0)return;
   let n=0,worst=0;
   for(const r of rows){
    const [a,b,c]=[pos,neg,score].map(i=>num(r.c[i]));
    if(!(a>=0&&b>=0&&Number.isFinite(c))){flag(r,'距离应非负，三列均需有限数值');continue}
    const scale=Math.max(a,b);
    if(!scale){flag(r,'正负距离都为零，贴近度无定义');continue}
    const value=(b/scale)/(a/scale+b/scale);
    n++;worst=Math.max(worst,Math.abs(value-c));
    if(Math.abs(value-c)>1e-6)flag(r,'填报 '+fmt(c)+'，复算 '+fmt(value)+'（正距离 '+fmt(a)+'，负距离 '+fmt(b)+'）');
   }
   report('有效配对 '+n+' / '+rows.length+(n?' · 最大绝对差 '+fmt(worst):''),'检查正负理想点是否对调，优先用未舍入的实际距离。'+s.help);
   return;
  }
  if(id==='markov'){
   const from=idx('fromstate','startstate','from','起点','起始状态','当前状态','源状态'),
    to=idx('tostate','endstate','to','终点','目标状态','下一状态','转入状态'),
    p=idx('transitionprobability','probability','prob','转移概率','概率','p'),
    mat=idx('matrixid','矩阵编号','矩阵id');
   if(from<0||to<0||p<0)return;
   const byOrigin=new Map();
   for(const r of rows){
    const v=num(r.c[p]),a=r.c[from],b=r.c[to],key=mat>=0?r.c[mat]:'';
    if(missing(a)||missing(b)||mat>=0&&missing(key)){flag(r,'缺少起点、终点或矩阵编号');continue}
    const group=JSON.stringify([key,a]);
    if(!byOrigin.has(group))byOrigin.set(group,{first:r,sum:0,to:new Set(),title:(key?q(key,35)+' / ':'')+q(a,35),invalid:false});
    const g=byOrigin.get(group);
    if(g.to.has(b)){flag(r,g.title+' → '+q(b,35)+' 重复，需确认是否有多个矩阵');g.invalid=true}
    g.to.add(b);
    if(!(v>=0&&v<=1)){flag(r,g.title+' → '+q(b,35)+' 的转移概率不在 0–1 之间');g.invalid=true}
    else g.sum+=v;
   }
   let good=0;
   for(const g of byOrigin.values()){
    if(g.invalid)continue;
    if(Math.abs(g.sum-1)>1e-6)flag(g.first,g.title+' 的 '+g.to.size+' 条转移概率合计 '+fmt(g.sum));
    else good++;
   }
   report('已提供的起点组 '+byOrigin.size+' · 行和通过 '+good+' 组','检查遗漏的自转移、重复目的地和舍入误差。'+s.help);
   return;
  }
  const seed=idx('seed','randomseed','种子','随机种子'),step=idx('iteration','iter','generation','轮次','迭代','迭代次数','代数'),
    best=idx('bestsofar','historicalbest','incumbentvalue','历史最优','历史最优值','累计最优值'),dir=idx('direction','objective_direction','objectivedirection','优化方向','方向'),run=idx('runid','运行编号');
  if(best<0||step<0)return;
  if(seed<0||dir<0){
   add('gap','历史最优缺少分组或方向',src,'请明确提供 '+[seed<0?'seed':'',dir<0?'direction':''].filter(Boolean).join(' 和 ')+'。',s.help);
   return;
  }
  const series=new Map();
  for(const r of rows){
   const k=r.c[seed],key=run>=0?r.c[run]:'';
   if(missing(k)||run>=0&&missing(key)){flag(r,'缺少种子或运行编号');continue}
   const name=(key?q(key,24)+' / ':'')+'种子 '+q(k,24),group=JSON.stringify([key,k]);
   if(!series.has(group))series.set(group,{name,first:r,steps:[],invalid:false});
   const g=series.get(group),n=num(r.c[step]),v=num(r.c[best]),d=r.c[dir].toLowerCase();
   const sign=['min','minimize','minimise','最小化'].includes(d)?1:['max','maximize','maximise','最大化'].includes(d)?-1:0;
   if(!sign||g.sign&&sign!==g.sign){flag(r,name+' 的优化方向不明或前后不一致');g.invalid=true;continue}
   if(!Number.isSafeInteger(n)||n<0||!Number.isFinite(v)){flag(r,name+' 的轮次或历史最优无效');g.invalid=true;continue}
   g.sign=sign;g.steps.push({n,v,r});
  }
  let pairs=0;
  for(const g of series.values()){
   if(g.invalid)continue;
   g.steps.sort((a,b)=>a.n-b.n);
   const dup=g.steps.find((v,i,a)=>i&&v.n===a[i-1].n);
   if(dup){flag(dup.r,g.name+' 的第 '+dup.n+' 轮重复，需区分运行编号');continue}
   if(g.steps.length<2){flag(g.first,g.name+' 仅有一轮，无法比较');continue}
   for(let i=1;i<g.steps.length;i++){
    const a=g.steps[i-1],b=g.steps[i];
    pairs++;
    if((b.v-a.v)*g.sign>1e-9*Math.max(1,Math.abs(a.v),Math.abs(b.v)))
     flag(b.r,g.name+(g.sign===1?' · min':' · max')+' · 第 '+a.n+' → '+b.n+' 轮，'+fmt(a.v)+' → '+fmt(b.v));
   }
  }
  report('运行组 '+series.size+' · 已比较相邻轮次 '+pairs+' 对','先核对重启、目标方向与日志定义。单调不能证明收敛或全局最优。'+s.help);
 }

 function tableCheck(ctx,table){
  const {add,method,opt}=ctx,{src,rows,unit}=table;
  const ref=r=>src+' · 第 '+r.at+' '+unit;
  if(rows.length<2){add('gap','表格缺少观测',src,'未见表头后的观测值。','提供保留表头的非空长表。');return}
  const head=rows[0].c,body=rows.slice(1),h=head.map(x=>/^d\^?-$/i.test(x)?'dminus':clean(x));
  if(head.length>1000)throw Error('表格超过 1000 列，请先转成长表。');
  const col=Object.fromEntries(Object.entries(aliases).map(([k,v])=>[k,h.findIndex(x=>v.includes(x))]));
  for(const k of ['y','pred'])if(opt[k]?.trim())col[k]=head.indexOf(opt[k].trim());
  const bad=body.filter(r=>r.c.length!==head.length);
  if(bad.length){add('error','表格列数不齐',ref(bad[0]),bad.length+' 条记录与表头列数不同，表头 '+head.length+' 列，首处 '+bad[0].c.length+' 列。','检查字段中的分隔符及引号。该表暂不复算。');return}
  if(h.includes('')||new Set(h).size!==h.length){
   add('review','表头无法唯一识别',src,head.slice(0,10).map(x=>q(x,26)||'（空）').join(' · '),'为每列指定唯一名称，避免仅靠空格、大小写或标点区分。该表暂不复算。');return
  }
  specialTable(ctx,h,body,ref,src);
  const cols=head.map(()=>({n:0,at:null})),dups=[],seen=new Set();
  for(const r of body){
   r.c.forEach((v,i)=>{if(missing(v)){cols[i].n++;cols[i].at??=r}});
   const s=JSON.stringify(r.c);if(seen.has(s))dups.push(r);else seen.add(s);
  }
  const gaps=cols.map((c,i)=>({...c,name:q(head[i],32)})).filter(c=>c.n);
  if(gaps.length)add('review','缺失或非有限值',ref(gaps[0].at),gaps.slice(0,8).map(c=>c.name+' × '+c.n).join('，')+'，共涉及 '+gaps.length+' 列。','区分缺测、未定义和计算溢出，披露处理规则与排除数。');
  if(dups.length)add('review','存在完全相同的记录',ref(dups[0]),dups.length+' 行与之前的整行相同。','确认是否为合法重复测量，避免重复计入同一观测。');
  add('ok','列数与表头一致',src,body.length+' 条记录 · '+head.length+' 列 · '+head.slice(0,10).map(x=>q(x,25)).join(' / '),'这里只检查列结构，未推断字段语义。');
  function bounds(i,test,title,why){
   if(i<0)return;
   const fail=body.filter(r=>!missing(r.c[i])&&!test(num(r.c[i]),r));
   if(fail.length)add('review',title,ref(fail[0]),q(head[i])+' = '+q(fail[0].c[i],32)+'，共 '+fail.length+' 处。',why);
  }
  bounds(col.prob,x=>x>=0&&x<=1,'概率列超出范围或无法解析','概率请使用 0–1 或带百分号的写法，确认该列不是评分。');
  if(col.hi>=0)bounds(col.lo,(v,r)=>missing(r.c[col.hi])||v<=num(r.c[col.hi]),'区间上下界需核对','同一记录的下限应不大于上限。');
  if(col.cap>=0&&['max_flow','flow','route','facility'].includes(method.id))bounds(col.flow,(v,r)=>v>=0&&(missing(r.c[col.cap])||v<=num(r.c[col.cap])),'流量或载荷可能越界','确认方向定义并按每条边或车辆的可用容量重新核算。');
  if(method.id==='dijkstra')bounds(col.edge,x=>x>=0,'发现疑似负边权','Dijkstra 的定案证明依赖非负边权。核对边表，含负边时改用允许负边的方法。');
  if(method.id==='pca')bounds(lookup(['explainedvarianceratio','贡献率','方差解释率']),x=>x>=0&&x<=1,'方差解释率需复算','使用特征值除以特征值总和，百分数请保留 %。');
  if(method.id==='entropy')bounds(lookup(['entropy','熵','归一化熵']),x=>x>=-1e-9&&x<=1+1e-9,'标准化熵可能越界','确认使用了样本数的对数标准化，常量列单独处理。');
  if(method.id==='topsis')bounds(lookup(['closeness','贴近度','相对贴近度']),x=>x>=0&&x<=1,'贴近度需核对','理想与负理想的距离均非负，检查距离和为零的情形。');
  if(['kmeans','clustering','dbscan'].includes(method.id))bounds(lookup(['silhouette','轮廓系数']),x=>x>=-1&&x<=1,'轮廓系数需核对','检查组内与最近外组平均距离、单点簇、噪声和分母。');
  function lookup(names){return h.findIndex(x=>names.includes(x))}
  if(weights.has(method.id)&&col.weight>=0){
   const a=body.map(r=>num(r.c[col.weight])),s=a.reduce((p,v)=>p+v,0);
   add(a.every(x=>x>=0&&x<=1)&&Math.abs(1-s)<=1e-6?'ok':'review','权重归一性（按单组）',src,'合计 '+fmt(s)+' · 负权 '+a.filter(x=>x<0).length+' · 无法解析 '+a.filter(x=>!Number.isFinite(x)).length,'检查未舍入值。多组或层次权重须分组复算，单组容差 0.000001。');
  }
  const split=col.part>=0,groups={train:[],test:[],valid:[]},other=[];
  if(split)for(const r of body)(groups[partName(r.c[col.part])]||other).push(r);
  if(other.length)add('review','未识别部分数据分区',ref(other[0]),'未识别 '+other.length+' 行，如 '+q(other[0].c[col.part],50)+'。','用 train、valid、test 标明角色，复算时不会自动把未知分区算作测试。');
  if(split&&groups.train.length&&(groups.test.length||groups.valid.length)){
   const held=groups.test.concat(groups.valid);
   if(col.id>=0){
    const trainIds=new Map(groups.train.filter(r=>!missing(r.c[col.id])).map(r=>[r.c[col.id],r]));
    const dup=held.find(r=>trainIds.has(r.c[col.id]));
    add(dup?'review':'ok','训练与留出样本编号',dup?ref(trainIds.get(dup.c[col.id]))+' ↔ '+ref(dup):src,dup?'两处分区共用 '+q(head[col.id],40)+' = '+q(dup.c[col.id],45)+'。':'已识别编号未发现跨区重复。','确认编号的统计单位，排查重复样本与同源观测泄漏。');
   }
   if(temporal.has(method.id)&&col.date>=0){
    const last=(rows,sign)=>rows.reduce((p,r)=>{const n=parseMoment(r.c[col.date])*sign;return Number.isFinite(n)&&n>p.n?{n,r}:p},{n:-Infinity});
    const tr=last(groups.train,1),te=last(held,-1);
    if(tr.r&&te.r)add(tr.n>=-te.n?'review':'ok','训练与留出时间边界',ref(tr.r)+' ↔ '+ref(te.r),'训练最晚 '+q(tr.r.c[col.date],32)+' · 留出最早 '+q(te.r.c[col.date],32)+'。','按每个滚动窗口分别验证先训练后预测，并检查特征发布日期。仅比较可解析时间。');
   }
  }
  if(col.y<0||col.pred<0||col.y===col.pred)return;
  const use=split?groups.test:body;
  if(!use.length){add('gap','未找到独立测试分区',src,'识别到划分列，但没有 test 行。','标明 test 记录；不以训练或调参记录冒充最终测试。');return}
  const v=metricValues(use,col.y,col.pred);
  if(!Object.keys(v).length){add('gap','预测配对不完整',src,'实测或预测列存在缺失，无法对所有选中行复算。','补全配对，或明确排除依据并重新导出。');return}
  const scope=split?'test 分区':'整表，未验证划分';
  const at=src+' · '+scope+' · '+use.length+' 行';
  const mode=opt.mode||'auto',numeric='MAE'in v;
  const labels=mode==='labels'||(mode==='auto'&&(!numeric||['logistic','naive_bayes'].includes(method.id)&&use.every(r=>[0,1].includes(num(r.c[col.pred])))));
  const keys=labels?['Accuracy']:['MAE','RMSE','MSE','R2'];
  if(!labels&&!numeric){add('gap','数值模式下存在非数值配对',src,'无法复算连续误差。','如提交的是类别标签，请改用分类模式。');return}
  if(labels&&col.prob===col.pred){add('gap','概率不能直接当标签',src,'当前预测列被识别为概率。','根据决策阈值先导出类别标签。');return}
  const values=Object.fromEntries(keys.filter(k=>k in v).map(k=>[k,v[k]]));
  if(!Object.keys(values).length){add('gap','误差超出数值范围',src,'指标计算溢出。','检查数据量级。');return}
  const names=keys.filter(k=>k in values).map(k=>k+' '+fmt(values[k])).join('   ·   ');
  ctx.results.push({at,values});
  if(split&&groups.train.length){
   const train=metricValues(groups.train,col.y,col.pred),metric=labels?'Accuracy':'RMSE';
   if(metric in train&&metric in values){
    const diff=values[metric]-train[metric];
    add('ask','训练与留出表现的差距',src,metric+' · 训练 '+fmt(train[metric])+' · 测试 '+fmt(values[metric])+' · 测试减训练 '+fmt(diff),'核对样本量、任务难度和分布变化，结合多次划分或时间窗口的波动判断过拟合。差距本身不足以下结论。','人工 / Agent');
   }
  }
  add('ok','已按行复算指标',at,names,q(head[col.y],32)+' ↔ '+q(head[col.pred],32)+(labels?'，比较标签相等的比例。':'，按等权原尺度计算。'+('R2'in values?'':'实测恒定或方差计算溢出，未报告 R²。'))+'请核对分组、尺度和样本口径。');
  if(col.baseline>=0){
   const base=metricValues(use,col.y,col.baseline),metric=labels?'Accuracy':'RMSE';
   if(metric in base&&metric in values){
    const better=labels?values[metric]>base[metric]:values[metric]<base[metric];
    add(better?'ok':'review','同一批记录的基准比较',at,metric+' · 当前 '+fmt(values[metric])+' · 基准 '+fmt(base[metric]),'单次点估计不能证明显著性。核对训练预算、预测时点与测试样本。');
   }
  }
 }

 function compareClaims(ctx,lines){
  const {results,add}=ctx;
  if(!results.length)return;
  const claims=[];
  const metric=/(?:^|[^A-Za-z0-9_])(RMSE|MAE|MSE|Accuracy|R(?:²|\^?2)|准确率|均方根误差|平均绝对误差|决定系数)["'*$\s]*?(?:[:：=]|达到|约为|为|\bis\b|\bof\b)\s*[$*"']*([-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?%?)/gi;
  const names={RMSE:'RMSE',MAE:'MAE',MSE:'MSE',ACCURACY:'Accuracy',准确率:'Accuracy',均方根误差:'RMSE',平均绝对误差:'MAE',决定系数:'R2'};
  for(const t of lines){
   if(claims.length>=40)break;
   for(const [,raw,v] of t.s.matchAll(metric)){
    const key=names[raw.toUpperCase()]||'R2';
    if(!Number.isFinite(num(v)))continue;
    const options=results.filter(x=>key in x.values);
    if(!options.length)continue;
    const [base,e]=v.replace('%','').toLowerCase().split('e');
    const precision=(base.split('.')[1]||'').length;
    const tol=.5*10**(Number(e||0)-precision)/(v.endsWith('%')?100:1);
    const match=options.find(x=>Math.abs(x.values[key]-num(v))<=tol+1e-10);
    const best=match||options[0];
    const skip=/(?:train|valid|baseline|naive|训练|验证|基准|基线)/i.test(t.s)&&!/(?:test|测试)/i.test(t.s);
    if(skip)continue;
    claims.push({key,v,best,match,t});
    if(claims.length===40)break;
   }
  }
  if(!claims.length){add('gap','缺少可比对的论文数值','报告 / 指标文件','已复算，但未匹配到与结果表同名的指标声明。','在报告中使用 “RMSE = 0.52” 等明确写法，或另附 metrics.json。最多核对前 40 处可匹配声明。');return}
  for(const {key,v,best,match,t} of claims){
   add(match?'ok':'review',key+(match?' 与复算值相容':' 未对上复算值'),t.at+' ↔ '+best.at,'原文 '+v+' · 复算 '+fmt(best.values[key])+' ｜ '+q(t.s,100),'按原文末位半单位容差对照。'+(match?'须确认引用的就是这批记录。':'核对模型版本、指标定义、样本、加权和取整。')+'多个表中任一匹配即相容，未做语义归属。');
  }
 }
 function scan(files,method,opt={}){
  const findings=[],results=[],sources=[],reports=[],texts=[];
  const add=(status,title,where,detail,action,owner='程序')=>findings.push({id:'V'+String(findings.length+1).padStart(3,'0'),status,title,where,detail,action,owner});
  const ctx={add,method,opt,results};
  let resultFiles=0;
  for(const f of files){
   if(f.error){add('gap','未解析文件',f.name,q(f.error),'转换为纯文本或 CSV 后补充，不能将此项视为通过。');continue}
   if(f.info)add('review','读取范围有限',f.name,f.info,'请人工核对未提取的图形、公式、工作表或扫描页。');
   if(f.attachment){add('ask','附件需核对原件',f.name,'已登记文件名，未核验图像内容。','对照源数据、刻度、单位、图注、误差带与导出脚本。','人工 / Agent');continue}
   const isData=tabular.test(f.name),isCode=CODE.test(f.name),isReport=PROSE.test(f.name)||f.pages;
   try{
    if(isData){
     const tables=readData(f);
     if(tables.length){resultFiles++;for(const t of tables)tableCheck(ctx,t)}
     else if(!/\.json$/i.test(f.name))add('gap','无法识别数据表',f.name,'没有找到记录对象数组或工作表。','提供含表头的 CSV 或对象数组。');
    }
    if(!isData||/\.json$/i.test(f.name)){
     const items=[];
     function append(text,at){
      const lines=text.split(/\r?\n/);
      for(let i=0;i<lines.length;i++){
       if(!lines[i].trim())continue;
       if(items.length>=30000){add('gap','文本扫描达到行数限制',f.name,'已读到前 30,000 个非空行。','请分段复核剩余内容。');return false}
       items.push({s:lines[i],at:at+(lines.length>1?' · 第 '+(i+1)+' 行':'')});
      }
      return true;
     }
     if(f.pages)f.pages.every((v,i)=>append(v,f.name+' · 第 '+(i+1)+(f.unit||' 页')));
     else if(/\.ipynb$/i.test(f.name)){
      const book=JSON.parse(f.text);if(!Array.isArray(book.cells))throw Error('缺少可读的 cells。');
      book.cells.every((cell,i)=>cell.cell_type!=='code'||append(Array.isArray(cell.source)?cell.source.join(''):String(cell.source??''),f.name+' · 单元 '+(i+1)));
     }else append(f.text||'',f.name);
     if(isCode)sources.push(...items);
     if(isReport&&!/\.(log|yaml|yml|toml|bib)$/i.test(f.name)&&!/(requirements|environment|dependencies)\./i.test(f.name))reports.push(...items);
     texts.push(...items);
    }
   }catch(e){add('gap','内容无法完整解析',f.name,q(e.message),'请核对文件编码和格式；对未解析的内容另行复核。')}
  }
  const code=sources.filter(t=>!(/^\s*(#|\/\/|%)/).test(t.s)),token=(pattern,lines=texts)=>lines.find(t=>pattern.test(t.s));
  const prediction=temporal.has(method.id)||supervised.has(method.id);
  if(!code.length)add('gap','缺少可读的实现','实现与复现','未提供可读代码，无法核对模型实现。','补充代码入口、版本与运行步骤。纯推导任务请说明为何不适用。');
  if(!reports.length)add('gap','缺少文字报告','论证链','未识别到报告或论文正文。','补充 MD、TXT、TeX、DOCX 或带文字层的 PDF，注明数据来源、评价指标和最终结论。');
  if(!resultFiles)add('gap','没有可读的结果表','结果文件','未发现可按行检查的结果。','导入 CSV、TSV、XLSX 或 JSON 记录数组，含样本编号、分区与模型输出。');
  if(prediction&&!results.length)add('gap','缺少可复算的实测和预测配对','指标复算','需要真实值、预测值和明确的评估范围。','提供 y_true、y_pred 两列，或在列名设置中指定。分区列 split 使用 test。');
  const signal=(title,re,fix,lines=texts)=>{
   const t=token(re,lines);
   add(t?'ask':'gap',title,t?.at||'未检出对应记录',t?'线索 ｜ '+q(t.s):'未匹配到常见写法，也可能采用了其他表述。',fix,t?'人工 / Agent':'材料');
  };
  if(code.length){
   const seed=token(/\b(?:random_state|seed|set\.seed|rng|default_rng|manual_seed|set_seed)\b/i,code);
   const randomUse=token(/\b(?:random|randn?|rnorm|sample|shuffle|train_test_split|bootstrap)\b/i,code);
   if(random.has(method.id)||randomUse)add(seed?'ask':'gap','随机性与复现',seed?.at||randomUse?.at||method.title,seed?'线索 ｜ '+q(seed.s):'此任务可能含有随机过程，未见常用种子设置。','列明算法和数据划分使用的种子，检查多次独立运行的误差与离散度。','人工 / Agent');
   const standardize=token(/\b(?:fit_transform|StandardScaler|MinMaxScaler|SimpleImputer|normalize|scale)\s*\(/,code);
   const split=token(/\b(?:train_test_split|TimeSeriesSplit|GroupKFold|cross_val_score)\s*\(/,code);
   if(standardize&&split&&code.indexOf(standardize)<code.indexOf(split)&&standardize.at.split(' · ')[0]===split.at.split(' · ')[0])
    add('review','预处理与切分顺序可疑',standardize.at+' ↔ '+split.at,q(standardize.s,83)+' → '+q(split.s,83),'检查执行顺序，任何数据驱动的变换都应在训练集或每折内部拟合。静态行序无法证明泄漏。');
   const fit=token(/\b(?:fit|fit_transform|fit_predict|train)\s*\(\s*(?:x_?test|test_?\w*|x_?val)\b/i,code);
   if(fit)add('review','拟合调用疑似引用留出数据',fit.at,q(fit.s),'确认实参来自哪一份数据。用于最终评估的记录不要参与拟合、选参或早停。');
   const randomSplit=token(/(?:train_test_split\s*\((?!.*shuffle\s*=\s*False)|shuffle\s*=\s*True|random_split\s*\()/i,code);
   if(randomSplit&&temporal.has(method.id))add('review','时序问题疑似随机切分',randomSplit.at,q(randomSplit.s),'查明运行时是否打乱时间顺序，按预测起点滚动留出。');
  }
  signal('运行环境与依赖',/(?:\b(?:python|matlab|numpy|pandas|scipy|R|julia|torch|sklearn|scikit-learn)\s*(?:[=<~>]+|v|version|版本)?\s*\d+\.\d+|conda env|pip freeze)/i,'补充实际使用的语言版本、依赖锁定文件和复现命令。');
  if(prediction)signal('训练与留出的边界',/train_test_split|timeseriessplit|hold.?out|划分|留出|滚动|测试集|test set|cross.validation|GroupKFold/i,'核对同源记录、时间先后及训练内拟合。仅有文本或调用名无法证明独立。');
  signal('基准或独立校验',/baseline|benchmark|na[iï]ve|ground truth|基准|基线|对照|解析解|独立验证|留出|实测值/i,'检查同一数据、约束、评价预算下的对照，或用小规模可手算结果验证。');
  signal('敏感性与稳定性',/sensitivity|robustness|sensitive|ablation|bootstrap|perturb|敏感|稳健|鲁棒|扰动|消融|重复试验/i,'给出扰动的现实范围、运行次数及决定是否翻转。');
  if(/^(lp|milp|nonlinear|route|facility|lagrange|flow|robust|max_flow|ga|pso|aco|simulated_annealing|nsga2|multiobjective)$/.test(method.id))
   signal('约束残差与可行性',/slack|feasib|constraint|violation|可行|违反|约束|残差|松弛/i,'按未舍入变量复算每条约束、目标和上下界。');
  for(const [re,title,action] of [
   [/significantly|显著(?:优|提|差|降|增)/i,'显著性结论','说明比较对象、样本量、效应量和不确定性。统计显著需要相应的检验依据。'],
   [/caus(?:es?|al(?:ly)?)\b|导致|因果/i,'因果措辞','核对识别设计、混杂因素与反事实假设，单纯相关应改写为关联。'],
   [/globally optimal|global optimum|全局最优/i,'最优性断言','查找全局界、证明或精确求解证书。启发式多次收敛不能单独证明全局最优。']
  ]){const t=token(re,reports);if(t)add('ask',title,t.at,q(t.s),action+'先核实原文语境和否定词。','人工 / Agent')}
  const pics=files.filter(f=>IMAGE.test(f.name)).map(f=>f.name.toLowerCase());
  const figRefs=new Map();
  for(const t of reports){
   if(figRefs.size>=30)break;
   for(const m of t.s.matchAll(/\\includegraphics(?:\[[^\]]*\])?\{([^}\r\n]+)\}|!\[[^\]]*\]\(([^)\r\n]+)\)/g)){
    const path=(m[1]||m[2]).trim().split(/[\\\/]/).pop().toLowerCase();
    if(path&&!figRefs.has(path)&&figRefs.size<30)figRefs.set(path,t.at);
   }
  }
  for(const [path,at] of figRefs){
   const found=pics.some(x=>x===path||x.replace(/\.[^.]+$/,'')===path);
   add(found?'ask':'gap','图表引用 · '+q(path,70),at,found?'找到了同名附件，仅核对文件名。':'本次材料中未找到同名附件。','核对原图数据、单位、坐标轴及图注，嵌入图片或远程地址请人工定位。','人工 / Agent');
  }
  compareClaims(ctx,reports.concat(texts.filter(t=>/\.json\b/i.test(t.at))));
  const t=method.theory;
  if(t){
   t.ask.forEach((question,i)=>add('ask',question,method.title+' · 专项 '+(i+1),'请从这次交付中指明可复查的证据。',i===t.ask.length-1?t.check:'记录文件、页码或行号，并说明推导、实现和论文表述能否互相印证。','人工 / Agent'));
  }
  return findings;
 }


 // Resolve only XML members needed by OOXML; never render document markup or follow external relationships.
 async function office(file,bytes){
  const v=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
  const u16=i=>v.getUint16(i,true),u32=i=>v.getUint32(i,true);
  let end=bytes.length-22;
  while(end>=Math.max(0,bytes.length-65557)&&u32(end)!==0x06054b50)end--;
  if(end<0||u32(end)!==0x06054b50)throw Error('请使用未加密的标准 DOCX 或 XLSX 文件。');
  let pos=u32(end+16),size=0;
  const ents=new Map(),decoder=new TextDecoder();
  for(let i=0;i<u16(end+10);i++){
   if(u32(pos)!==0x02014b50)throw Error('文件目录损坏。');
   const n=u16(pos+28),name=decoder.decode(bytes.subarray(pos+46,pos+46+n));
   const loc=u32(pos+42);
   if(u32(loc)!==0x04034b50)throw Error('文件内数据不完整。');
   const start=loc+30+u16(loc+26)+u16(loc+28);
   ents.set(name,{method:u16(pos+10),size:u32(pos+24),start,len:u32(pos+20)});
   pos+=46+n+u16(pos+30)+u16(pos+32);
  }
  async function load(k){
   const e=ents.get(k);
   if(!e||![0,8].includes(e.method)||e.start+e.len>bytes.length)throw Error('缺少可读的 '+k);
   const max=16*1024*1024;
   if(size+e.size>max)throw Error('表格或文档展开后超过 16 MB，请分段导出纯文本。');
   let s=new Blob([bytes.subarray(e.start,e.start+e.len)]).stream();
   if(e.method===8)s=s.pipeThrough(new DecompressionStream('deflate-raw'));
   const r=s.getReader(),out=new Uint8Array(e.size);let count=0;
   try{while(true){const {done,value}=await r.read();if(done)break;out.set(value,count);count+=value.length}}finally{await r.cancel()}
   if(count!==e.size)throw Error('文件解压不完整。');
   size+=count;
   const text=decoder.decode(out);
   if(/<!DOCTYPE|<!ENTITY/i.test(text))throw Error('文档包含未支持的 XML 声明。');
   const doc=new DOMParser().parseFromString(text,'application/xml');
   if(doc.querySelector('parsererror'))throw Error('XML 数据异常。');
   return doc;
  }
  const nodes=(root,name)=>Array.from(root.getElementsByTagNameNS('*',name));
  const content=e=>nodes(e,'t').map(x=>x.textContent).join('');
  if(/\.docx$/i.test(file.name)){
   const pages=nodes(await load('word/document.xml'),'p').map(content);
   if(!pages.some(t=>t.trim()))throw Error('DOCX 中未发现文字段落。');
   return {pages,unit:' 段',info:'仅扫描正文段落和表格文字，未检查页眉、图片或排版。'};
  }
  const shared=ents.has('xl/sharedStrings.xml')?nodes(await load('xl/sharedStrings.xml'),'si').map(content):[];
  const sheets=[...ents.keys()].filter(n=>/^xl\/worksheets\/sheet\d+\.xml$/.test(n)).sort();
  const tables=[];
  let units=0;
  for(const sheet of sheets.slice(0,12)){
   const rows=[];
   for(const row of nodes(await load(sheet),'row')){
    const cells=[];
    for(const c of nodes(row,'c')){
     const letters=c.getAttribute('r')?.match(/^[A-Z]+/)?.[0];
     const i=letters?[...letters].reduce((n,x)=>26*n+x.charCodeAt(0)-64,0)-1:cells.length;
     if(i>1000)throw Error('工作表过宽，请裁去空列后重新导出。');
     const ty=c.getAttribute('t'),val=nodes(c,'v')[0]?.textContent;
     cells[i]=String(ty==='s'?shared[Number(val)]??'':ty==='inlineStr'?content(c):val??'').trim();
    }
    if(cells.some(Boolean)){
     units+=cells.length;
     if(units>600000)throw Error('展开结果超过 60 万格。');
     rows.push({at:Number(row.getAttribute('r'))||rows.length+1,c:cells});
    }
   }
   if(!rows.length)continue;
   const width=rows.reduce((n,r)=>Math.max(n,r.c.length),0);
   if(width*rows.length>600000)throw Error('工作表过宽或过稀疏，请先导出需要的列。');
   rows.forEach(r=>r.c=Array.from({length:width},(_,i)=>r.c[i]??''));
   tables.push({src:file.name+' · '+sheet.split('/').pop(),rows,unit:'行'});
  }
  return {tables,info:'读取前 '+Math.min(12,sheets.length)+' / '+sheets.length+' 张工作表的原始值与公式缓存，未重算公式或转换日期格式。'};
 }
 async function read(file){
  const name=file.name;
  const item={name};
  try{
   if(/\.pdf$/i.test(name)){
    const pages=await window.readPdfPages(file);
    if(!pages.some(t=>t.trim()))throw Error('PDF 无可读文字层。请 OCR 后提供纯文本报告。');
    const empty=pages.filter(t=>!t.trim()).length;
    return {name,pages,info:'仅提取文字层，读取 '+pages.length+' / '+(pages.totalPages||pages.length)+' 页，空文本 '+empty+' 页。未对图表和扫描件做 OCR。'};
   }
   if(IMAGE.test(name))return {name,attachment:true};
   if(!CODE.test(name)&&!PROSE.test(name)&&!tabular.test(name)&&!/\.(docx|ipynb)$/i.test(name))throw Error('未知格式，请先转换为文本、CSV 或 JSON。');
   const bytes=new Uint8Array(await file.arrayBuffer());
   if(/\.(xlsx|docx)$/i.test(name))return {name,...await office(file,bytes)};
   const u16=bytes[0]===255&&bytes[1]===254?'utf-16le':bytes[0]===254&&bytes[1]===255?'utf-16be':'utf-8';
   try{item.text=new TextDecoder(u16,{fatal:true}).decode(bytes)}
   catch{item.text=new TextDecoder('gb18030',{fatal:true}).decode(bytes);item.info='按 GB18030 解码，请确认中文内容。'}
   if(!item.text.trim()||item.text.includes('\0'))throw Error('空文件或无法识别的二进制内容。');
  }catch(e){item.error=q(e.message)||'读取失败。'}
  return item;
 }
 function methodChecks(m){
  const schema=spec(m.id);
  return [m.theory.title,'### 适用前提',m.theory.symbols,...m.theory.ask.map((x,i)=>(i+1)+'. '+x),
   ...(schema?['### 结构化复算 · '+schema.name,'请索取长表，CSV 首行使用 '+schema.fields+'。',schema.help,'不可将字段缺失、无法解析或未提供的数据视为通过。']:[]),
   '### 验证要点',m.theory.check,'### 从讲义借鉴的核对方向','以下给出基准、验证方式、常见误区与敏感性检查的备选思路。以本次研究的实际约束替换示例条件，不照搬示例数据。',
   m.baseline,m.validation,m.pitfalls,m.sensitivity,'### 核查推导',m.theory.steps.map(s=>s.title).join(' / ')].filter(Boolean).join('\n\n');
 }
 return {scan,read,riskType,methodChecks,splitRows,metricValues,spec};
})();
if(typeof module!=='undefined'&&module.exports)module.exports=acceptanceCore;
