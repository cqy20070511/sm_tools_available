'use strict';
const anatomy=(()=>{
 const roles={
  summary:['摘要','读结论前先圈出研究对象，再核对数量、单位和比较条件是否在正文得到解释。','For [population], [method] estimated [outcome] at [value and unit] under [conditions].'],
  contents:['目录','核对题面各问如何对应各级标题，记录正文与附录的分界。'],
  intro:['问题重述','把要完成的决策、可观察量和交付形式写成一句可验证的任务。','We seek to determine [decision] from [observations], subject to [constraints].'],
  assume:['假设依据','逐条对应简化条件、现实理由、受影响的式子和可能的偏差方向。','We treated [quantity] as constant over [range] because [evidence].'],
  notation:['符号','沿一个核心变量追到第一次定义，检查单位、下标以及下一问是否沿用。','Let [symbol] denote [quantity] measured in [unit] over [period].'],
  data:['数据与参数','把外部给定值、用数据拟合的量和人为设定值分开记录。','We estimated [parameter] from [source] by minimizing [loss].'],
  model:['模型建立','先找到被解释或被优化的量，再逆向追溯约束、变量和可观测输入。','We express [target] as a function of [inputs] to account for [mechanism].'],
  validation:['验证与评价','先确定作者用什么作为参照，再核查比较双方是否共用样本、指标和预算。','On [evaluation set], [model] achieved [metric] versus [baseline value] for [baseline].'],
  sensitivity:['敏感性','找出基准参数、变化区间和保持不变的条件，最后看决策有没有改变。','As [parameter] varied from [a] to [b], [outcome] changed by [magnitude].'],
  limits:['优缺点与边界','把每项局限写回产生偏差的假设，说明哪些场景最受影响。','Because [assumption] excludes [factor], the estimate may be biased when [condition].'],
  conclusion:['结论建议','把推荐行动和它依赖的实测证据放在一起，列出改变决定的边界。','Given [evidence], we recommend [action] provided that [condition] holds.'],
  memo:['备忘录','追踪写给决策者的建议怎样引用正文结果，保留关键单位和适用条件。','For [stakeholder], we recommend [action] to meet [goal] within [constraint].'],
  ref:['参考文献','抽查公式、参数或数据的引用是否追溯到对应文献。'],
  appendix:['附录','区分正文不可缺的推理和供复核使用的推导、明细或代码。'],
  ai:['AI 报告','对照本年度官方要求，核查工具、用途与人工验证记录。']
 };
 const clues={
  aim:['研究目标','intro','任务 目的 目标 问题重述 objective'],
  premise:['假设陈述','assume','假设 前提 assume'],
  basis:['假设理由','assume','理由 依据 合理性 论证 justification'],
  definition:['定义变量','notation','符号 定义 notation'],
  dataSource:['数据出处','data','数据来源 数据出处 取数 数据源 source'],
  clean:['数据处理','data','清洗 预处理 缺失 插值 异常'],
  calibrate:['参数标定','data','参数来源 参数设定 参数选择 参数估计 标定 calibration'],
  build:['建模步骤','model','建模 模型建立 约束 模型构建'],
  bridge:['前后衔接','model','衔接 连接 上一问 多模型 模型组合 串联 承上启下 输出 输入'],
  number:['百分比或金额','summary','量化 数字 数值 百分比 金额'],
  plot:['引用图表','model','图表 插图 图示 读图 图注 图文'],
  baseline:['比较对象','validation','基线 基准 对照 对比 比较 baseline'],
  holdout:['样本划分','validation','回测 样本外 验证集 测试集 交叉验证 训练集 holdout'],
  error:['误差指标','validation','精度 误差 MAE RMSE MAPE'],
  interval:['区间估计','validation','区间 不确定性 置信 预测区间'],
  perturb:['扰动设置','sensitivity','扰动 稳定性 参数变化'],
  converge:['迭代与收敛','model','迭代 收敛 convergence'],
  limit:['局限表述','limits','局限 不足 弱点 limitations'],
  advice:['提出建议','conclusion','建议 推荐 recommendation']
 };
 const transfer={
  bridge:['写出上一问输出的变量名、单位和下一问如何使用它。若两处单位不同，先补上转换式。','We used [output] from [stage A] as [input] in [stage B] after converting [units].'],
  converge:['核对停止条件、计算预算和重复次数。目标值变平不能单独证明找到全局最优。','We terminated the search when [criterion] held for [number] consecutive iterations.'],
  holdout:['核对数据划分发生在特征构造之前还是之后，只有独立测试才可声称样本外表现。','We reserved [subset] for evaluation and fitted [parameters] using only [training data].'],
  dataSource:['交代数据发布者、时间窗口、口径和用于哪个参数。','We obtained [variable] from [source] for [period] and used it to estimate [parameter].'],
  clean:['记录触发处理的条件、受影响的记录数和处理前后的变化。','We excluded [records] under [rule], leaving [sample size] observations for analysis.'],
  interval:['辨认区间覆盖的是参数、均值还是新观测，并交代置信水平和构造方法。','The [level] interval for [target] ranged from [lower] to [upper] using [method].'],
  plot:['先指出图里应当比较哪两项，再写差异和它支持的判断。','Figure [n] compares [A] with [B] under [conditions], highlighting [difference].']
 };
 const names={...Object.fromEntries(Object.entries(roles).map(([k,v])=>[k,v[0]])),...Object.fromEntries(Object.entries(clues).map(([k,v])=>[k,v[0]]))};
 const groups={summary:1,contents:1,intro:1,assume:2,notation:2,data:2,model:3,validation:4,sensitivity:4,limits:5,conclusion:5,memo:5,ref:6,appendix:6,ai:6};
 const section=k=>roles[k]?k:clues[k]?.[1]||'model';
 const tips=k=>transfer[k]||roles[section(k)].slice(1);
 const method=k=>D.methods.find(m=>m.id===k)?.title;
 let index,loading,current=[],pick=[],limit=24;
 const init=()=>({q:'',facet:'',scope:'all',method:'',year:'',problem:'',award:'',kind:''});
 let state=init(),active;
 async function load(){
  if(index)return index;
  if(!loading)loading=fetch('/files/library/anatomy-index.json').then(async res=>{
   if(!res.ok)throw Error('论文结构索引暂不可用');
   const data=await res.json();
   if(data.schema!==1||!data.papers)throw Error('请更新论文结构索引');
   index=data;return data;
  }).finally(()=>{loading=null});
  return loading;
 }
 async function byMethod(id){
  const {papers}=await load();
  return Object.entries(papers).filter(([,o])=>o.methods[id]).map(([idPaper,o])=>({id:idPaper,pages:[...o.methods[id]]}));
 }
 const obj=id=>index.papers[id];
 const photos=id=>obj(id)?.figures||index.external?.[id]||[];
 const sorted=a=>[...new Set(a)].sort((a,b)=>a-b);
 const numbers=o=>o?Array.from({length:o.pages},(_,i)=>i+1):[];
 function hits(o,k){
  if(!o||!k)return [];
  if(k.startsWith("sec-"))return Object.keys(o.heads).filter(n=>o.heads[n].includes(k.slice(4))).map(Number);
  return (Object.hasOwn(o.methods,k)&&o.methods[k])||(Object.hasOwn(o.clues,k)&&o.clues[k])||Object.keys(o.heads).filter(n=>o.heads[n].includes(k)).map(Number);
 }
 const info=(p)=>p.id+' · '+(p.topic_zh||p.problem_title);
 const allRoles=o=>[...new Set(Object.values(o?.heads||{}).flat())];
 const pageType=(o,n)=>o.heads[n]||[];
 const flags=(o,n)=>Object.keys(o.clues).filter(k=>o.clues[k].includes(n));
 const methodsAt=(o,n)=>Object.keys(o.methods).filter(k=>o.methods[k].includes(n));
 const kindsAt=(p,n)=>photos(p.id).filter(f=>f[0]===n);
 const local=()=>['127.0.0.1','localhost','[::1]'].includes(location.hostname);
 function source(p,n){
  const path=p.local_path||(local()&&D.installs?.['library/output/figure-study/papers']&&p.access==='filename_index'?'library/output/figure-study/papers/'+p.id+'.pdf':'');
  return path?`<a class="btn mini" target="_blank" rel="noopener" href="${url(path)}#page=${n}">第 ${n} 页原稿 ↗</a>`:link(p.pdf_url||p.archive_url,'原稿出处 · 查第 '+n+' 页','btn mini');
 }
 const where=p=>p.pdf_url||p.archive_url||p.source_url;
 function timeline(p,marked=[],detail=false){
  const o=obj(p.id);
  if(!o)return '<span class="an-subtle">无结构数据</span>';
  return `<div class="an-line ${detail?'an-full':''}">${numbers(o).map(n=>{
   const r=pageType(o,n),key=r.find(k=>k!=='model')||r[0];
   const tip='第 '+n+' 页 · '+(r.map(k=>names[k]).join(' / ')||'未识别章节标题');
   return `<a href="#anatomy/${p.id}~p${n}" aria-label="${tip}" title="${tip}" class="an-g${groups[key]||0} ${marked.includes(n)?'an-mark':''}">${detail?n:''}</a>`;
  }).join('')}</div>`;
 }
 const legend=()=>'<div class="an-legend">'+['问题与摘要','准备','模型','检验','结论与讨论','附加材料','无标题定位'].map((t,i)=>`<span><i class="an-g${(i+1)%7}"></i>${t}</span>`).join('')+'</div>';
 const button=(name,op,value='',cls='btn mini')=>`<button type="button" class="${cls}" data-an="${op}" data-ref="${esc(value)}">${esc(name)}</button>`;
 function describe(p){
  const o=obj(p.id);
  if(!o)return photos(p.id).length?'仅图号定位':'仅奖项索引';
  return (o.ocr.length?'扫描稿 · 标题 OCR':p.id==='2025-C-2514137'?'作者中文稿':p.access==='author_local'?'作者稿':'汇编稿')+' · '+o.pages+' 页';
 }
 const form=(id,label,choices)=>`<select id="an-${id}" aria-label="${label}">${opt('',label)+Object.entries(choices).map(([k,v])=>opt(k,v,state[id]===k)).join('')}</select>`;
 const note=`<details class="an-note"><summary>如何读这些页码</summary>页码按 PDF 文件顺序，从 1 算起，可能与印刷页码不同。色块标出识别到的标题或摘要版面，同页可有多个标题。正文线索来自关键词，含摘要，尽量排除目录、文献和附录。方法被提及不代表已经采用，线索同时出现也不代表存在因果关系。扫描稿主要识别标题，未命中不能据此断定原文缺失。图型来自已有插图分类。汇编稿按文件名队号与赛果匹配，请回到原稿复核。写作提示和英文句式为工作台归纳，方括号需按自己的研究替换。</details>`;
 function browse(){
  const papers=Object.values(index.papers);
  const years=[...new Set(D.papers.map(p=>p.year))].sort((a,b)=>b-a);
  const methods=Object.fromEntries(D.methods.filter(m=>papers.some(o=>o.methods[m.id])).map(m=>[m.id,m.title]));
  return `${heading('论文结构拆解','从写作问题找到对应页，沿着证据读懂论文的组织方式。',go('papers','优秀论文库','btn'))}
   <div class="an-tabs">${[['all','可拆解',papers.length],['read','人工精读',D.reading.length],['scan','扫描稿',papers.filter(o=>o.ocr.length).length],['meta','仅有线索',D.papers.length-papers.length],['any','全部记录',D.papers.length]].map(([k,n,c])=>button(n+' '+c,'scope',k,'an-tab '+(state.scope===k?'chosen':''))).join('')}</div>
   <div class="an-tools"><input type="search" id="an-q" aria-label="检索论文线索" placeholder="搜题名、队号或写作线索，如 遗传算法 收敛" value="${esc(state.q)}">
   ${form('facet','章节与写法',names)}${form('method','算法线索',methods)}${form('kind','插图类型',index.kinds)}
   <select id="an-year" aria-label="年份">${opt('','年份')+years.map(y=>opt(y,y,+state.year===y)).join('')}</select>
   ${form('problem','题号',Object.fromEntries([...'ABCDEF'].map(k=>[k,k+' 题'])))}${form('award','奖项',Object.fromEntries([...new Set(D.papers.map(p=>p.award))].map(k=>[k,k])))}${button('重置','reset','','btn')}</div>
   <div class="an-hot">常用查询 ${[['多问如何衔接','bridge'],['假设如何论证','basis'],['参数从哪里来','calibrate'],['如何验证模型','validation'],['怎样写敏感性','sensitivity'],['如何描述局限','limit']].map(([n,k])=>button(n,'facet',k,'an-link')).join('')}</div>
   <div id="an-list"></div>${note}`;
 }
 function match(p){
  const o=obj(p.id),s=state;
  if(s.scope==='read'&&!readingOf(p.id)||s.scope==='all'&&!o||s.scope==='meta'&&o||s.scope==='scan'&&!o?.ocr.length)return null;
  if(s.year&&Number(s.year)!==p.year||s.problem&&s.problem!==p.problem||s.award&&s.award!==p.award)return null;
  const set=[s.method,roles[s.facet]?'sec-'+s.facet:s.facet].filter(Boolean).map(k=>hits(o,k));
  const figs=photos(p.id);
  if(s.kind)set.push(figs.filter(f=>f[1]===s.kind).map(f=>f[0]));
  if(set.some(a=>!a.length))return null;
  const normalized=s.q.trim().toLowerCase().replace(/使用|采用|获奖论文|优秀论文|论文中|论文里|怎么写|如何|怎样|写出|的是|里的|的|有哪些|展示|进行|[？?，。、]/g,' ').replace(/收敛性分析/g,'收敛').replace(/多模型组合/g,'衔接').replace(/写(?=收敛|敏感性|验证|优缺点)/g,'').replace(/模型验证/g,'验证').replace(/(?:解释|说明)参数来源/g,'参数来源');
  const tokens=normalized.split(/\s+/).filter(Boolean);
  for(const t of tokens){
   if([p.id,p.year+p.problem,p.title,p.topic_zh,p.problem_title,p.award,p.focus,readingOf(p.id)?.title].join(' ').toLowerCase().includes(t))continue;
   const found=o?[...allRoles(o),...Object.keys(o.clues),...Object.keys(o.methods)].filter(k=>
    [k,names[k],clues[k]?.[2],method(k)].join(' ').toLowerCase().includes(t)).flatMap(k=>roles[k]?hits(o,'sec-'+k).concat(o.methods[k]||[]):hits(o,k)):[];
   found.push(...figs.filter(f=>index.kinds[f[1]]?.includes(t)).map(f=>f[0]));
   if(!found.length)return null;
   set.push(found);
  }
  const exact=sorted((set[0]||[]).filter(n=>set.every(a=>a.includes(n))));
  return {p,o,exact,pages:sorted(set.flat()),many:set.length>1};
 }
 function print(){
  current=D.papers.map(match).filter(Boolean).sort((a,b)=>Number(!!b.exact.length)-Number(!!a.exact.length)||Number(!!readingOf(b.p.id))-Number(!!readingOf(a.p.id))||Number(!!b.o)-Number(!!a.o)||b.p.year-a.p.year);
  const lengths=current.filter(e=>e.o).map(e=>e.o.pages).sort((a,b)=>a-b);
  const med=lengths.length?(lengths[Math.floor((lengths.length-1)/2)]+lengths[Math.floor(lengths.length/2)])/2:null;
  const multiple=current.filter(e=>e.many);
  $('#an-list').innerHTML=`<div class="an-strip"><b>${current.length} 篇匹配</b>${med?'<span>PDF 总页数中位数 '+med+'</span>':''}${multiple.length?'<span>'+multiple.filter(e=>e.exact.length).length+' 篇有同页命中</span>':''}
    ${pick.length?button('对照所选 '+pick.length+' 篇','compare','','btn')+button('清空','clear','','an-link'):'<span>勾选 2–3 篇进行对照</span>'}</div>
   ${legend()}<div class="an-rows">${current.slice(0,limit).map(({p,o,pages,exact,many})=>{
    const target=exact[0]||pages[0],href='anatomy/'+p.id+(target?'~p'+target:'');
    return `<div class="an-row">
    <div class="an-id">${o?`<input type="checkbox" aria-label="选择 ${p.id}" data-an="pick" data-ref="${p.id}" ${pick.includes(p.id)?'checked':''}>`:''}
      <div><a href="#${href}">${esc(info(p))}</a><small>${esc(p.award)}${readingOf(p.id)?' · 人工精读':''}</small></div></div>
    <div>${timeline(p,exact.length?exact:pages)}<small>${target?`${many?(exact.length?'同页命中':'分布于不同页'):'命中'} · p.${(exact.length?exact:pages).slice(0,6).join(', ')}`:o?allRoles(o).filter(k=>!['contents','ref','summary','model'].includes(k)).slice(0,5).map(k=>names[k]).join(' · '):'请查阅奖项和来源'}</small></div>
    <div class="an-end">${go(href,describe(p)+' →')}<small>${o?Object.keys(o.methods).length+' 种方法线索 · '+photos(p.id).length+' 条图示':'未做正文分析'}</small></div></div>`;
   }).join('')||blank('未找到匹配记录。请尝试减少筛选条件，或把算法和写作线索用空格分开。')}</div>
   ${limit<current.length?button('继续显示','more','','btn'):''}`;
 }

 function gotoPage(p,n){return go('anatomy/'+p.id+'~p'+n,'p.'+n,'an-page')}
 function queryPages(p,k){
  const arr=hits(obj(p.id),k);
  return arr.map(n=>gotoPage(p,n)).join('');
 }
 function spans(o){
  // Count only intervals delimited by detected section starts. A heading is not necessarily a new chapter.
  const starts=Object.keys(o.heads).map(Number);
  return starts.map((from,i)=>({from,to:starts[i+1]?starts[i+1]-1:o.pages,keys:o.heads[from]}));
 }
 function bridgeNotes(p){
  const o=obj(p.id),notes=[];
  const cases=[
   ['premise','basis','假设如何得到支持','逐条检查两处是否讨论同一个假设，再追踪它在哪个公式里被用到。'],
   ['dataSource','calibrate','从原始数据到参数','对照变量单位、估计过程和取值区间，辨别哪些量由数据决定。'],
   ['build','bridge','从上一问交到下一问','沿相同变量名回溯，确认承接的是数值、边界条件还是方法。'],
   ['holdout','error','从样本划分到误差','检查误差是在留出集还是训练集计算，并核对两处样本数。'],
   ['perturb','sec-sensitivity','从扰动到稳健性','核对扰动区间是否有依据，并看最终决策是否改变。'],
   ['plot','advice','从图表到建议','核查建议中用到的方向、数量级和不确定性是否能从图中读出。']
  ];
  for(const [a,b,title,check] of cases){
   const pages=hits(o,a).filter(n=>n>1),others=hits(o,b).filter(n=>n>1);
   let pair=null;
   for(const first of pages)for(const last of others){
    if(last>=first&&(!pair||last-first<pair[1]-pair[0]))pair=[first,last];
   }
   if(pair)notes.push({title,check,pair,a,b});
  }
  return notes;
 }
 function detail(p,arg=""){
  const o=obj(p.id),ref=readingOf(p.id),figs=photos(p.id);
  const withPDF=hasPDF(p.id);
  const h=`<div class="an-strip">${go('anatomy','← 返回筛选结果')}<span>${esc(p.award)}</span><span>${esc(describe(p))}</span></div>
   ${heading(info(p),p.title||p.problem_title,`<div class="buttons">${button(o?'只加结构笔记':'加入来源笔记','note',p.id,'primary')}${withPDF?button('笔记与 PDF','attach',p.id,'btn'):''}${button('下载笔记','save',p.id,'btn')}</div>`)}
   <div class="an-hot">${link(p.source_url,'核验赛果')+link(p.pdf_url||p.archive_url,'原文出处')+link(p.author_url,'作者仓库')+go('anatomy/'+p.year+p.problem,'同题论文')+go('archive/'+p.year+p.problem,'查真题')}${p.features?go('expressions/'+p.id,'中英表达')+go('review/'+p.id,'论文比对'):''}</div>`;
  function picture(f){
   const [n,k,s,b]=f,file=p.id+'-'+s;
   const show=local()&&D.installs?.['library/output/figure-study/index.json'];
   const label=esc(index.kinds[k])+' · p.'+n+(b===2?' · 仅定位':b?' · 待核对':'');
   return `<div>${show?`<a href="#figures/winners~${esc(file)}">${b===2?'':`<img loading="lazy" alt="${label}" src="${url('library/output/figure-study/thumb/'+file+'.jpg')}">`}${label} ↗</a>`:link(where(p),label)}</div>`;
  }
  if(!o)return h+`<div class="an-panel"><h3>仅有来源线索</h3><p>这条记录没有可供逐页分析的原稿，无法推断章节位置或写作风格。${esc(p.identity_note||'')}</p>${figs.length?'<div class="an-pics">'+figs.map(picture).join('')+'</div>':''}${link(p.portal_url,'官方资源入口')}</div>`;
  const filtered=current.find(e=>e.p.id===p.id);
  const n=/^p\d+$/.test(arg)?Math.min(o.pages,Math.max(+arg.slice(1),1)):hits(o,arg)[0]||ref?.pages[0]||1;
  const ids=[...flags(o,n),...pageType(o,n)];
  const tag=arg.replace(/^sec-/,'');
  const key=(arg&&hits(o,arg).includes(n)&&Object.hasOwn(names,tag)?tag:'')||ids.find(k=>k===state.facet)||ids.find(k=>transfer[k])||ids[0]||'';
  const highlight=sorted([n,...(filtered?.pages||[]),...hits(o,arg)]);
  active={id:p.id,n,key};
  const sourceLabel=o.ocr.includes(n)?'OCR 标题线索':o.ocr.length?'版面线索':'自动提取';
  const at=methodsAt(o,n);
  const links=Object.keys(o.methods),pairs=bridgeNotes(p);
  const pictures=kindsAt(p,n);
  function evidence(heading,ks){
   return `<details class="an-evidence" open><summary>${heading} · ${ks.length}</summary>
    ${ks.map(label=>{const k=roles[label]?'sec-'+label:label;return `<div class="an-hit ${hits(o,k).includes(n)?'an-on':''}"><a href="#anatomy/${p.id}~${k}">${esc(names[label])}</a><div>${queryPages(p,k)}</div></div>`}).join('')||'<p>未获得可靠文字线索。</p>'}</details>`;
  }
  return h+`<div class="an-panel">
   <div class="an-strip"><b>逐页结构</b><span>每格 1 页，点页码查看线索</span><span>${o.read} 页有可检索文字 · ${o.ocr.length} 页有 OCR 标题</span></div>
   ${timeline(p,highlight,true)}${legend()}
   ${filtered?.pages.length?`<div class="an-hot">本次检索 ${filtered.pages.map(x=>gotoPage(p,x)).join('')}</div>`:''}
   <details class="an-evidence"><summary>篇幅安排 · 按标题所在页估算</summary><p>从每个标题页算到下一个标题页之前，同页多个标题合并计数。遗漏标题会拉长区间，不能当作精确章节长度。</p>${spans(o).map(({from,to,keys})=>`<div>${gotoPage(p,from)}${from===to?'':' – '+gotoPage(p,to)}　${keys.map(k=>names[k]).join(' / ')}　<b>${to-from+1} 页</b></div>`).join('')}</details>
   ${note}</div>
   <div class="an-detail">
    <aside>${evidence('章节标题',allRoles(o))}${evidence('论证线索',Object.keys(o.clues))}
    <details class="an-evidence" open><summary>方法定位 · ${links.length}</summary>${links.map(k=> `<div><a href="#anatomy/${p.id}~${k}">${esc(method(k))}</a><div>${queryPages(p,k)}</div></div>`).join('')}</details>
    </aside>
    <div class="an-body">
    <section class="an-panel an-focus" id="an-focus"><div class="an-strip"><b>PDF 第 ${n} 页</b>
     ${n>1?go('anatomy/'+p.id+'~p'+(n-1),'上一页'):''}${n<o.pages?go('anatomy/'+p.id+'~p'+(n+1),'下一页'):''}
     ${window.paperPeek?.button(p.id,n,'')||''}${source(p,n)}</div>
    <p class="an-subtle">${sourceLabel}　${ids.length?ids.map(k=>names[k]).join(' · '):'本页未识别到章节或写作动作，请核对原稿。'}${o.tables.includes(n)?' · 表题线索':''}</p>
    ${at.length?`<div class="an-hot">本页方法词 ${at.map(k=>go('knowledge/'+k,method(k)+' ↗')).join('')}</div>`:''}
    ${key?`<div class="an-study"><b>读法与迁移 · ${names[key]}</b><p>${tips(key)[0]}</p>${tips(key)[1]?`<small>可迁移句式 · 非原文</small><p lang="en">${esc(tips(key)[1])}</p>`:''}</div>`:''}
    ${pictures.length?`<h3>本页插图</h3><div class="an-pics">${pictures.map(picture).join('')}</div>`:''}
    <div class="an-strip">${button('复制本篇结构笔记','copy',p.id)}${go('kit','查看任务 →')}</div>
    </section>
    ${ref?`<section class="an-panel"><div class="an-strip"><b>人工精读</b>${ref.pages.map(x=>gotoPage(p,x)).join('')}</div>
     <h2>${esc(ref.title)}</h2><p>${esc(ref.takeaway)}</p><div class="an-study">${esc(ref.evidence)}</div>
     <h3>适用边界</h3><p>${esc(ref.limit)}</p><h3>迁移写法</h3><p lang="en">${esc(ref.english)}</p></section>`:''}
    ${pairs.length?`<section class="an-panel"><h3>同篇证据配对</h3><p class="an-subtle">下列线索按页码就近配对。需回到两处原文核实它们是否真的关联。</p>
    ${pairs.map(({title,check,pair,a,b})=>`<div class="an-chain"><b>${title}</b><div>${names[a]} ${gotoPage(p,pair[0])} → ${names[b.replace(/^sec-/,'')]} ${gotoPage(p,pair[1])}</div><p>${check}</p></div>`).join('')}</section>`:''}
    <section class="an-panel"><h3>沿论证过程读</h3><p>${esc(p.focus||'对照同题任务，逐页核实哪些结果支持了最后的建议。')}</p>
    ${['aim','basis','calibrate','bridge','plot','baseline','holdout','error','perturb','limit','advice'].filter(k=>hits(o,k).length).map(k=>`<div class="an-chain"><b>${names[k]}</b> ${gotoPage(p,hits(o,k)[0])}<p>${tips(k)[0]}</p></div>`).join('')}
    ${!Object.keys(o.clues).length?'本稿未取得足够的正文文字，建议沿标题与图示位置人工核对。':''}</section>
    ${figs.length?`<section class="an-panel"><h3>全篇插图 · ${figs.length}</h3>
     <div class="an-hot">${Object.entries(index.kinds).map(([k,label])=>{const a=figs.filter(f=>f[1]===k);return a.length?`<div><b>${esc(label)} × ${a.length}</b> ${sorted(a.map(f=>f[0])).map(x=>gotoPage(p,x)).join('')}</div>`:''}).join('')}</div></section>`:''}
    </div>
   </div>`;
 }
 function memo(p){
  const o=obj(p.id),ref=readingOf(p.id),target=active?.id===p.id?active:null;
  if(!o)return `# ${info(p)}\n仅有出处线索，正文需自行查证。${where(p)}`;
  return [`# ${info(p)} · 结构笔记`,`出处 ${where(p)}\nPDF 序号，共 ${o.pages} 页。${describe(p)}。${p.access==='filename_index'?'归档稿按队号匹配。':''}标题及关键词为自动线索，不证明作者采用了某方法。`,
    target?`优先核对 PDF p.${target.n}。${target.key?tips(target.key).join('\n'):''}`:'',
    '## 估算篇幅 · 相邻标题起始页之间，可能有漏检',
    ...spans(o).map(({from,to,keys})=>`- p.${from}–${to} · ${keys.map(k=>names[k]).join(' / ')}`),
    ...bridgeNotes(p).map(({title,check,pair})=>`- 待核对 · ${title} · p.${pair.join(' → p.')}。${check}`),
    '## 章节与写法',
    ...[...allRoles(o).map(k=>'sec-'+k),...Object.keys(o.clues),...Object.keys(o.methods)].map(k=>`- ${k.startsWith('sec-')?names[k.slice(4)]:method(k)||names[k]} · p.${hits(o,k).join(', ')}`),
    ...photos(p.id).map(([n,k,,b])=>`- 图型线索 · ${index.kinds[k]} · p.${n}${b?'（需核对）':''}`),
    ref?`## 人工精读\n${ref.evidence}\n${ref.limit}`:'',
    '请先核对原文，逐项列出可验证的写法、来源页、可迁移条件及局限。不要移用原文的数值或结论，无法取得原稿时标明待核。'].filter(Boolean).join('\n\n');
 }
 function hasPDF(id){return !!taskKit.items().find(x=>x.id==='paper:'+id)?.path}
 function attach(ids,include=false){
  const a=ids.map(byPaper);
  taskKit.attach({title:ids.length>1?'结构对照 · '+ids.join(' / '):info(a[0])+' · 结构笔记',text:(a.length>1?'## 结构对照与建议\n'+advice(ids).join('\n\n')+'\n\n':'')+a.map(memo).join('\n\n---\n\n'),
   ids:include?a.flatMap(p=>['paper:'+p.id,...(readingOf(p.id)?['reading:'+p.id]:[])]):[],
   href:'anatomy/'+ids[0]+(active?.id===ids[0]?'~p'+active.n:''),category:'论文结构'});
 }
 function advice(ids){
  const docs=ids.map(obj);
  const out=[];
  for(const k of ['bridge','holdout','perturb','calibrate','basis','error','limit','dataSource','converge','plot','baseline','interval']){
   const has=docs.map((o,i)=>({id:ids[i],p:hits(o,k),len:o.pages}));
   const yes=has.filter(x=>x.p.length),no=has.filter(x=>!x.p.length);
   if(!yes.length)continue;
   const first=yes.sort((a,b)=>a.p[0]/a.len-b.p[0]/b.len)[0],last=yes.at(-1);
   if(!no.length&&last.p[0]/last.len-first.p[0]/first.len<.12)continue;
   const contrast=no.length?no.map(x=>x.id).join('、')+' 未检出同类表述，需核实正文':last.id+' 在 p.'+last.p[0]+' 首次命中，按全文比例出现较晚';
   out.push(names[k]+'　'+first.id+' 在 p.'+first.p[0]+' 有线索，'+contrast+'。'+tips(k)[0]);
   if(out.length===4)break;
  }
  if(!out.length)for(const k of ['validation','sensitivity','limits','assume','data','model']){
   const firsts=docs.map((o,i)=>({id:ids[i],p:hits(o,'sec-'+k)[0]})).filter(x=>x.p);
   if(!firsts.length)continue;
   out.push(names[k]+'　'+firsts.map(x=>x.id+' 首见于 p.'+x.p).join('，')+'。'+tips(k)[0]);
   if(out.length===3)break;
  }
  if(docs.some(o=>o.ocr.length))out.push('含扫描稿。扫描稿的正文文字有限，请优先对比标题、页码和插图，不能据缺少关键词推断相关分析缺失。');
  return out;
 }
 function compare(){
  if(pick.length<2){toast('请至少选择两篇论文');return}
  const docs=pick.map(obj);
  const metrics=[
   ['PDF 页数',...docs.map(o=>o.pages)],['图示线索',...pick.map(id=>photos(id).length)],['可检索文字页',...docs.map(o=>o.read)],
   ...Object.keys(names).filter(k=>docs.some(o=>hits(o,roles[k]?'sec-'+k:k).length)).map(k=>[names[k],...docs.map(o=>hits(o,roles[k]?'sec-'+k:k).join(', ')||'—')])
  ];
  const delta=docs.map(o=>o.pages),union=Object.keys(clues).filter(k=>docs.every(o=>hits(o,k).length));
  modal('结构对照',`<div class="anatomy"><p>最长与最短的 PDF 相差 ${Math.max(...delta)-Math.min(...delta)} 页。${union.length?'共同检出的写法有 '+union.map(k=>names[k]).join('、')+'。':'未检出共同的正文写法。'}</p>
  <h3>可借鉴的差异</h3>${advice(pick).map(t=>`<p>${esc(t)}</p>`).join('')}
  <p>表中章节和写法均列出 PDF 命中页。“—” 表示未检出，尤其注意扫描稿缺少可读全文。</p>
  <div class="an-compare"><table><thead><tr><th>结构</th>${pick.map(id=>`<th>${id}</th>`).join('')}</tr></thead><tbody>
  ${metrics.map(([k,...vs])=>`<tr><th>${k}</th>${vs.map(v=>`<td>${v}</td>`).join('')}</tr>`).join('')}</tbody></table></div>
  ${button('加入对照笔记 · 不含 PDF','bundle','','primary')}</div>`);
  $('#modBody [data-an="bundle"]').onclick=()=>{closeModal();attach(pick)};
 }
 async function page(arg=''){
  try{await load()}catch(e){return blank('论文结构索引加载失败，请确认前端与资料库已经同步，再刷新重试。')}
  const [id,topic]=arg.split('~'),p=byPaper(id);
  active=null;
  if(/^\d{4}[A-F]$/.test(id))state={...init(),year:id.slice(0,4),problem:id.slice(-1),scope:'any'};
  return `<div class="anatomy" id="an-root">${p?detail(p,topic):browse()}</div>`;
 }
 function bind(arg=''){
  const root=$('#an-root');
  if(!root)return;
  if(arg.includes('~')&&$('#an-focus'))requestAnimationFrame(()=>root.querySelector('#an-focus')?.scrollIntoView({block:'start'}));
  if($('#an-list')){
   print();
   root.oninput=({target})=>{
    if(!target.id.startsWith('an-'))return;
    state[target.id.slice(3)]=target.value;limit=24;print();
   };
  }
  root.onclick=e=>{
   const el=e.target.closest('[data-an]');
   if(!el)return;
   const {an,ref}=el.dataset;
   if(an==='attach'||an==='note')return attach([ref],an==='attach');
   if(an==='save'){
    const a=document.createElement('a');
    a.href=URL.createObjectURL(new Blob([memo(byPaper(ref))],{type:'text/markdown;charset=utf-8'}));a.download=ref+'-结构笔记.md';a.click();
    setTimeout(()=>URL.revokeObjectURL(a.href),3000);return;
   }
   if(an==='copy')return copy(memo(byPaper(ref)));
   if(an==='more'){limit+=24;return print()}
   if(an==='compare')return compare();
   if(an==='clear'){pick=[];return print()}
   if(an==='pick'){
    if(!el.checked)pick=pick.filter(k=>k!==ref);
    else if(pick.length<3)pick.push(ref);
    else{el.checked=false;toast('一次最多可对照 3 篇');return}
    return print();
   }
   if(an==='facet'){state.facet=ref;if(state.scope==='meta')state.scope='all'}
   if(an==='scope')state.scope=ref;
   if(an==='reset')state=init();
   limit=24;
   if(/^#anatomy\/\d{4}[A-F]$/.test(location.hash))history.replaceState(null,'','#anatomy');
   root.innerHTML=browse();bind();
  };
 }
 return {page,bind,byMethod};
})();
const anatomyPage=anatomy.page, mountAnatomy=anatomy.bind;
