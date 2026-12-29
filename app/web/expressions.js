'use strict';
const phraseUI=(()=>{
 const kinds={frame:'全库推荐',transfer:'提炼句式',original:'论文原句',method:'算法段落'};
 const browser=!!window.MCM_STATIC;
 let localSearch;
 let uses=[],engine='',job=0;
 const demo='我们采用多元线性回归预测用电量。我们使用五折交叉验证评估模型性能。与基准模型相比，均方根误差降低了12%。';
 const slots=/\[([^\[\]\n]+)\]/g,cacheKey='mcm.phrase.draft.v1';
 let pack,lookup,paper,mode='frame',group='',award='',pid='',question='',parts=[],part=0,op=0,shown=7,only=[],active=[],draft=[],undo=[],expanded=-1,storage=true,restore=false;
 const arr=(k)=>pack.pairs.filter(x=>x.kind===k);
 let originals=[],focus='',pool=[],quality='',phrases=new Map();
 const forms=p=>[{label:'常用写法',en:p.en},...p.variants||[]];
 const asPhrase=f=>({id:'',group:f.edited?'原文结构 · 校译':'原文结构 · 试写',zh:f.zh.replace(/[XYZMN]/g,x=>'['+x+']'),en:f.en.replace(/\b[XYZMN]\b/g,x=>'['+x+']')});
 function setForm(row,en){
  for(const [key,f] of Object.entries(row.fields||{})){
   const word=f.en||'',known=pack.terms[f.zh?.replace(/\s+/g,'').toLowerCase()];
   if(known&&word.toLowerCase()===known.toLowerCase())f.en=en.startsWith('['+key+']')?known[0].toUpperCase()+known.slice(1):known;
  }
  row.en=en;return row;
 }
 const numeric=(s,r)=>r?.['点数']?.en==='1'?s.replace('percentage points','percentage point'):s;
 const resetFilters=()=>{pid=award=group=quality=focus='';only=[];pool=[];shown=7};
 const paperLabel=p=>p.award[0]+' · '+p.id+'  '+p.topic;
 const actions=(label,id,key='',cls='btn mini')=>btn(label,'px'+id,key,cls);
 const cut=(s,n=20)=>s.length>n?s.slice(0,n-1)+'…':s;
 const mp=()=>parts[part];
 const rawFields=(x)=>[...new Set([...x.en.matchAll(slots)].map(m=>m[1]))];
 const substitute=(s,fields={},lang='en')=>s.replace(slots,(m,k)=>fields[k]?.[lang]?.trim()||m);
 const mark=(s,fields={},lang='en')=>s.split(slots).map((v,i)=>i%2?(fields[v]?.[lang]?'<span class="pxFilled">'+esc(fields[v][lang])+'</span>':'<span class="pxBlank">'+esc(v)+'</span>'):esc(v)).join('');
 function itemText(row){
  if(row.custom!=null)return row.custom;
  const s=substitute(row.en,row.fields);
  if(row.fields['点数']?.en==='1')return s.replace('1 percentage points','1 percentage point');
  return s;
 }
 const passage=()=>draft.map((r,i)=>(i?(r.break?'\n\n':' '):'')+itemText(r).trim()).join('').trim();
 function remember(){
  try{localStorage.setItem(cacheKey,JSON.stringify(draft));storage=true}catch{storage=false}
 }
 function stash(){undo.push(JSON.stringify(draft));if(undo.length>24)undo.shift()}
 function restoreDraft(){
  if(restore)return;restore=true;
  try{const v=JSON.parse(localStorage.getItem(cacheKey)||'[]');if(Array.isArray(v)&&v.every(x=>x&&typeof x.en==='string'&&typeof x.zh==='string'&&x.fields))draft=v}catch{storage=false}
 }
 async function page(arg){
  if(!pack){
   pack=await get(browser?'/data/expressions.json':'/api/expressions');
   if(pack.publicEdition)kinds.original='短语与出处';
   lookup=new Map(pack.pairs.map(x=>[x.id,x]));paper=new Map(pack.papers.filter(p=>p.count).map(p=>[p.id,p]));
   originals=arr('original');
   uses=originals.flatMap(p=>p.bits.map(([en,zh])=>({p,en,zh,key:en.toLowerCase()})));
   for(const p of originals)if(p.frame)uses.push({p,en:p.frame.en,structure:true,key:p.frame.en.toLowerCase()});
   uses.forEach((r,i)=>r.position=i);
   if(uses.length!==pack.usageCount)throw Error('请重启工作台以更新表达索引。');
   if(!browser&&!modelNames.length)modelNames=await get('/api/models').catch(()=>[]);
   if(!browser)engine=modelNames.find(m=>m.startsWith('qwen3:4b'))||modelNames.find(m=>!m.startsWith('远程 API'))||'';
   originals.forEach((p,i)=>{for(const [s] of p.bits){
    const key=s.toLowerCase();if(!phrases.has(key))phrases.set(key,[]);
    const list=phrases.get(key);if(list.at(-1)!==i)list.push(i);
   }});
  }
  restoreDraft();
  if(paper.has(arg)){
   resetFilters();mode='original';pid=arg;question='';parts=[];part=0;
  }else if(arg&&lookup.has('m'+arg)){
   resetFilters();mode='method';only=['m'+arg];part=0;parts=[];question='';
  }
  return `<div class="px">
   ${heading('中英表达库',browser?'用自己的话描述想法，挑选英文写法并组装成段。检索和编辑都在浏览器内完成。':pack.publicEdition?'仓库版保留短语、提炼句式和出处。完整原句请按队号和页码查阅论文。':`用平时说话的方式写下想法，选一句合适的英文，再组装成段。`,
   `<div class="buttons">${actions('论文风格分析','Style','','btn')}${browser?actions('下载公开句式','Export','','btn'):`<a class="btn" href="${url('writing/中英表达对照.csv')}?download=1" download>下载中英句对</a>`}</div>`)}
   <div class="pxLayout">
    <div class="pxLeft">
     <div class="card pxQuery">
      <div class="head"><label for="pxText">你想表达什么？</label><small>${pack.bitCount.toLocaleString()} 处搭配 · ${pack.frameCount.toLocaleString()} 条句式 · ${arr('frame').length} 组改写</small></div>
      <textarea id="pxText" rows="3" maxlength="3200" placeholder="比如「我把参数调了调，最后排出来还是一样的」。也可以粘贴一段中文，每句话分别选写法。">${esc(question)}</textarea>
      <div class="head"><div class="buttons">${actions('试一段中文','Demo','','ghost mini')+actions('清空检索','Reset','','ghost mini')}</div>${actions('匹配英文表达','Search','','primary')}</div>
      <div class="pxSamples">${['怎么调参数排名都没变','算出来跟实际差不多','数据太少不敢说死','接着上一问往下算'].map(l=>actions(l,'Example',l,'pill')).join('')}</div>
      <div id="pxInfo" role="status"></div>
      ${browser?'':`<label class="pxEngine">理解方式<select id="pxEngine">${opt('','仅全库语义检索',!engine)+modelNames.map(m=>opt(m,m.startsWith('远程 API')?'发送当前句和参考搭配至 '+m:'语义检索 + 本地改写 · '+m,m===engine)).join('')}</select></label>`}
     </div>
     <div id="pxParts"></div>
     <div id="pxFilters"></div>
     <div id="pxIntent" aria-live="polite"></div>
     <div id="pxList" class="pxList"></div>
    </div>
    <aside id="pxDraft" class="pxDraft card"></aside>
   </div>
  </div>`;
 }
 function bind(){
  if(!browser)$('#pxEngine').onchange=e=>{engine=e.target.value;job++;if(parts.length)search()};
  $('#pxText').onkeydown=e=>{if((e.ctrlKey||e.metaKey)&&e.key==='Enter'){e.preventDefault();search()}};
  $('#pxText').oninput=()=>{
   question=$('#pxText').value;op++;
   if(parts.length||only.length||focus){parts=[];only=[];focus='';pool=[];part=0;shown=7;draw()}
   note(question?'按 Ctrl + Enter 匹配当前输入。':'');
  };
  draw();editor();
 }
 function note(t){if($('#pxInfo'))$('#pxInfo').textContent=t}
 async function search(){
  const text=$('#pxText').value.trim();const id=++op;
  if(!text){act.pxReset();return}
  question=text;note('正在本机逐句检索…');
  try{
   if(browser&&!localSearch)localSearch=window.staticExpressions.create(pack,uses,originals);
   const ans=browser?localSearch(text):await get('/api/expressions/search',{method:'POST',headers:{'X-MCM':'local','Content-Type':'application/json'},body:JSON.stringify({text})});
   if(!$('#pxText')||id!==op||$('#pxText').value.trim()!==text)return;
   if(pack.version!==ans.version){note('句库已更新，请刷新后重新检索。');return}
   parts=ans.parts;part=0;only=[];focus='';pool=[];shown=7;mode='frame';resetFilters();draw();
   note(parts.length?parts[0].mode+'匹配 · '+parts.length+' 句。'+(parts.length>1?'逐句选择，加入后自动切换到下一句。':''):'请输入有实际内容的句子。');
  }catch(e){if(op===id)note(e.message)}
 }
 async function deepen(q){
  if(browser)return;
  const token=++job;
  q.waiting=token;
  try{
   const res=await get('/api/expressions/interpret',{method:'POST',headers:{'X-MCM':'local','Content-Type':'application/json'},body:JSON.stringify({text:q.text,model:engine,chosen:q.chosen})});
   if(res.version!==pack.version)throw Error('请刷新句库');
   q.extra=res;
  }catch{q.failed=true}
  finally{q.waiting=0;if($('#pxIntent')&&q===mp())draw()}
 }
 function insight(q){
  const el=$('#pxIntent');
  el.innerHTML='';
  if(!q||!engine||mode!=='frame'||only.length||group)return;
  if(!q.extra&&!q.failed&&!q.waiting)deepen(q);
  if(q.waiting){el.innerHTML='<p class="pxHelp">已完成全库检索。正在本机拟写英文'+(q.chosen!=null?'，参考 '+esc(uses[q.chosen].en):'')+'…</p>';return}
  if(q.failed){el.innerHTML='<p class="pxHelp">本地改写暂不可用，以下为全库检索结果。</p>';return}
  const z=q.extra;
  el.innerHTML=`<article class="card pxOption pxUnderstanding"><div class="head"><b>我理解你想说</b>${actions('改一下意思','Refine')}</div><p class="pxZh">${esc(z.meaning)}</p>
   ${z.english.map((s,i)=>`<div class="pxChoice"><p class="en pxEn">${esc(s)}</p>${actions('选这句','Generated',i,'btn mini pxAdd')}</div>`).join('')}
   <small>${q.chosen!=null?'所选参考 · '+esc(uses[q.chosen].en)+'<br>':''}${esc(z.model)} · ${z.english.length?'本地拟写，请核对事实、语气和数字。':'未得到可核对的英文，请补充具体对象和条件。'}</small></article>`;
 }
 act.pxRefine=()=>{const box=$('#pxText');box.value=parts.map((q,i)=>i===part?q.extra.meaning:q.text).join('。');box.dispatchEvent(new Event('input'));box.focus()};
 act.pxGenerated=i=>{const q=mp(),z=q.extra;push({id:'',zh:z.meaning,input:q.text,en:z.english[i],custom:z.english[i],fields:{},title:'本地改写'});if(part+1<parts.length)part++;draw()};
 act.pxChosen=i=>{
  const q=mp();if(!q||q.waiting)return toast('请等当前改写完成');
  q.chosen=active[i].position;q.failed=false;group='';deepen(q);insight(q);$('#pxIntent').scrollIntoView({block:'center'});
 };
 function planned(){
  return parts.map(q=>{
   const hit=q.hits.find(x=>lookup.get(x.id)?.kind==='frame'&&(!group||lookup.get(x.id).group===group));
   if(!hit||hit.reason!=='句式吻合'||Object.values(hit.fields).some(x=>!x.en))return null;
   return {p:lookup.get(hit.id),fields:hit.fields,input:q.text};
  });
 }
 function draw(){
  const activePart=mp();
  const bulk=parts.length>1&&mode==='frame'&&planned().every(Boolean)&&!parts.some(a=>draft.some(d=>d.input===a.text));
  $('#pxParts').innerHTML=parts.length<=1?'':`<div class="pxQueue">
   ${parts.map((a,i)=>actions((draft.some(d=>d.input===a.text)?'✓ ':String(i+1)+' ')+cut(a.text,15),'Part',i,part===i?'pill active':'pill')).join('')}
   <div class="pxFocus">${esc(activePart.text)}</div>
   ${bulk?actions('按原顺序组装 '+parts.length+' 句','Batch','','btn mini pxAdd'):''}</div>`;
  const base=activePart?activePart.hits.map(h=>({...h,p:lookup.get(h.id)})):pack.pairs.filter(p=>p.kind!=='original').map(p=>({p,id:p.id,fields:{}}));
  let filtered=base.filter(r=>r.p&&(!group||r.p.group===group));
  if(only.length)filtered=only.map(id=>({p:lookup.get(id),id,fields:{}})).filter(x=>x.p&&(!group||x.p.group===group));
  const raw=focus?pool.map(i=>originals[i]):activePart?activePart.sources.map(i=>originals[i]):originals;
  const actual=raw.filter(p=>(!group||p.group===group)&&(!pid||p.paper===pid)&&(!award||paper.get(p.paper)?.award[0]===award)&&
   (!quality||(quality==='bits'&&p.bits.length)||(quality==='frame'&&p.frame)||(quality==='edited'&&p.frame?.edited)||(quality==='checked'&&p.checked)||(quality==='review'&&p.caution)||(quality==='context'&&!p.bits.length&&!p.frame)));
  const transfer=actual.filter(p=>p.frame);
  if(!activePart&&!focus)transfer.sort((a,b)=>Number(!!b.frame.edited)-Number(!!a.frame.edited));
  const usage=activePart?.extra?.usage||activePart?.usage;
  const matching=only.length?[]:(usage?usage.order.map(i=>uses[i]):uses).filter(u=>!group||u.p.group===group);
  const counts=k=>k==='original'?actual.length.toLocaleString():k==='transfer'?transfer.length.toLocaleString():((k==='frame'?matching.length:0)+filtered.filter(r=>r.p.kind===k).length).toLocaleString();
  $('#pxFilters').innerHTML=`<div class="pxTabs" aria-label="表达类型">
   ${Object.entries(kinds).map(([k,label])=>actions(label+' '+counts(k),'Mode',k,k===mode?'pxTab on':'pxTab')).join('')}</div>
   <div class="pxFilters">
    ${mode!=='method'?`<select aria-label="按写作功能筛选" id="pxGroup">${opt('','全部写作功能')+pack.groups.map(g=>opt(g,g,g===group)).join('')}</select>`:''}
    ${['original','transfer'].includes(mode)?`<select aria-label="按奖项筛选" id="pxAward">${opt('','全部奖项')+['O','F','M'].map(k=>opt(k,k+' 奖',k===award)).join('')}</select>
    <select aria-label="按论文筛选" id="pxPaper">${opt('','全部论文')+[...paper.values()].filter(p=>!award||p.award[0]===award).map(p=>opt(p.id,paperLabel(p)+' · '+p.count+' 句',p.id===pid)).join('')}</select>
    <select aria-label="按提取内容筛选" id="pxKind">${Object.entries(mode==='transfer'?{'':'全部提炼句式',edited:'含校译句式'}:{'':'全部内容',bits:'含可借短语',frame:'含可替换句式',edited:'含校译句式',...(browser?{context:'仅有出处'}:{checked:'原句精读',review:'需复核初译',context:'仅供语境'})}).map(([k,v])=>opt(k,v,k===quality)).join('')}</select>`:''}
    ${group||pid||award||only.length||quality||focus?actions('取消筛选','Unfilter','','ghost mini'):''}
   </div>
   ${focus?`<div class="pxFocus">原文用法 · ${esc(focus)}</div>`:''}
   <div class="pxHelp">${browser&&mode==='transfer'?'将 X、Y 等替换为本队研究对象。按队号和页码查阅原稿，核实句法与语义。':browser&&mode==='original'?'公开库保留短语、可替换句式和出处。点击短语可查相同搭配。':mode==='transfer'?'把原句里的研究对象换成 X、Y 等可替换项。查看原词再试填，自动提取的句式需核对语义和语法。':mode==='original'?(activePart&&!focus?'按相关度排列全部原句。':'')+'点击短语可查相同用法。自动初译可能误解术语、符号或否定，请核对原文。':mode==='method'?'来自工作台算法讲义的自编中英文方法段，使用前请核对实际算法版本。':only.length?'根据原句推荐的相关写法，请核对具体含义是否适用。':'全库按出处计数，重复搭配靠后展示。原文搭配可借用局部措辞，未必支持整句结论。'}</div>`;
  for(const [id,set] of [['#pxGroup',v=>group=v],['#pxAward',v=>{award=v;pid=''}],['#pxPaper',v=>pid=v],['#pxKind',v=>quality=v]]){
   if($(id))$(id).onchange=e=>{set(e.target.value);shown=7;draw()};
  }
  active=['original','transfer'].includes(mode)?(mode==='transfer'?transfer:actual).map(p=>({p,id:p.id,fields:{}})):filtered.filter(r=>r.p.kind===mode);
  insight(activePart);
  if(mode==='frame'&&!only.length){
   const seen=new Set(),unique=[],repeat=[];
   for(const r of matching)(seen.has(r.key)?repeat:unique).push(r),seen.add(r.key);
   const list=[],first=active[0],exact=first?.reason==='句式吻合'||first?.reason==='口语匹配';
   let a=0,b=0;
   if(first&&(!usage||exact||first.level==='match'&&usage.best<.94))list.push(active[a++]);
   while(b<unique.length||a<active.length){
    if(b<unique.length)list.push(unique[b++]);
    if(b<unique.length)list.push(unique[b++]);
    if(a<active.length)list.push(active[a++]);
   }
   active=list.concat(repeat);
   if(usage&&!usage.close&&first?.level==='weak'&&active.length)active[0]={...active[0],level:'weak'};
  }
  if(['original','transfer'].includes(mode)&&activePart&&!activePart.strong&&active.length&&!focus)active[0].level='weak';
  const weak=activePart&&active[0]?.level==='weak';
  $('#pxList').innerHTML=(weak?'<div class="notice">没有找到很接近的表达。下面只供比较，可缩短句子或改用具体动作检索。</div>':'')+
    (active.slice(0,shown).map(card).join('')||blank('这个筛选条件下没有句对。试试取消筛选。'))+
    (active.length>shown?actions('再看 '+Math.min(10,active.length-shown)+' 条','More','','btn'):'');
 }
 function pageRef(source,page,label=''){
  return browser?go('papers/'+source.id,label||'出处 · 第 '+page+' 页'):pdfJump(source.path,page,label);
 }
 function names(frame){
  if(browser)return '填入本队的研究对象，核对单复数、时态和语义。';
  return '原句中'+frame.names.map((v,n)=>'XYZMN'[n]+' = '+esc(v)).join('　·　')+'。替换后请核对语法和语义。';
 }
 function card(r,i){
  const p=r.p,orig=p.kind==='original',met=p.kind==='method',source=paper.get(p.paper);
  const label=orig?source.award[0]+' 奖 · '+p.paper:met?p.title:p.group;
  const frame=p.frame?asPhrase(p.frame):null;
  if(r.key&&!r.structure)return `<article class="card pxOption">
   <div class="head"><div class="chips">${stamp('原文搭配','tag')}${stamp(p.group)}</div>${pageRef(source,p.page,p.paper+' · 第 '+p.page+' 页')}${go('anatomy/'+p.paper,'结构拆解')}${paperPeek.button(p.paper,p.page,r.en)}</div>
   <p class="en pxEn">${esc(r.en)}</p><div class="pxReason">${esc(r.zh)}</div>
   <details class="pxContext"><summary>${browser?'查看出处和相关搭配':'对照原句和释义'}</summary>${citation({...p,match:[r.en]})}</details>
   <div class="buttons pxFoot">${engine&&mp()?actions('参考它改写我的话','Chosen',i,'btn mini pxAdd'):''}${actions('试写','Piece',i)}${actions('查看同一搭配 · '+phrases.get(r.key).length+' 句','Refs',i,'ghost mini')}</div></article>`;
  if(mode==='transfer'||r.structure)return `<article class="card pxOption">
    <div class="head"><div class="chips">${stamp(p.group,'tag')}${stamp(p.frame.edited?'句式校译':'自动提取 · 试写')}</div>${pageRef(source,p.page,p.paper+' · 第 '+p.page+' 页')}${go('anatomy/'+p.paper,'结构拆解')}${paperPeek.button(p.paper,p.page)}</div>
    <p class="pxZh">${mark(frame.zh)}</p><p class="en pxEn" lang="en">${mark(frame.en)}</p>
    <div class="pxReason">${names(p.frame)}</div>
    <details class="pxContext"><summary>${browser?'查看出处和相关搭配':'对照原句和释义'}</summary>${citation(p)}</details>
    <div class="buttons pxFoot">${engine&&mp()&&r.structure?actions('参考它改写我的话','Chosen',i,'btn mini pxAdd'):''}${actions('试填这句','Try',i,'btn mini pxAdd')}${actions('找相近写法','Similar',i,'ghost mini')}</div></article>`;
  const badge=browser&&orig?stamp(p.frame?'提炼句式':p.bits.length?'短语释义':'出处定位'):orig?stamp(p.checked?'原句精读':p.caution?'机器初译 · 核对'+p.caution:'机器初译'):'';
  const lesson=orig?`<div class="pxBits">${p.bits.map(([s,z],j)=>{
   const count=phrases.get(s.toLowerCase()).length;
   return `<div>${actions(s+(count>1?'  ·  '+count+' 句':''),'Usage',i+'.'+j,'pxWord')}<span>${esc(z)}</span></div>`
  }).join('')}</div>${frame?`<div class="pxFrame"><div class="head"><strong>${p.frame.edited?'可替换句式 · 校译':'可替换句式 · 自动提取'}</strong>${actions('试填这句','Try',i)}</div>
    <p>${mark(frame.zh)}</p><p class="en" lang="en">${mark(frame.en)}</p>
    <small>${names(p.frame)}</small></div>`:''}`:'';
  const options=browser&&orig&&p.en==='See source'?'':p.kind==='frame'?`<div class="pxChoices">${forms(p).map((v,j)=>{
    const fields=setForm({fields:JSON.parse(JSON.stringify(r.fields||{}))},v.en).fields;
    return `<div class="pxChoice"><div><span>${esc(v.label)}</span><p class="en pxEn" lang="en">${mark(numeric(v.en,fields),fields)}</p></div>${actions('选这句','Add',i+'.'+j,'btn mini pxAdd')}</div>`
  }).join('')}</div>`:`<p class="en pxEn" lang="en">${esc(p.en)}</p>`;
  return `<article class="card pxOption">
   <div class="head"><div class="chips">${stamp(label,'tag')}${orig?stamp(p.group)+badge:''}
    ${r.reason?`<small>${esc(cut(r.reason,20))}</small>`:r.level==='weak'?'<small>仅供参照</small>':r.level==='related'?'<small>相近用法 · 请核对含义</small>':''}</div>
    ${orig?pageRef(source,p.page):met?go('methods/'+p.method,'算法原理 ↗'):p.examples?.length?actions('看依据','Evidence',i,'ghost mini'):stamp('自编句式')}</div>
   <p class="pxZh">${orig||met?esc(p.zh):mark(p.zh,r.fields,'zh')}</p>
   ${options}${lesson}
   ${!orig||p.checked||(!p.bits.length&&!frame)?`<div class="pxReason">${esc(p.note)}</div>`:''}
   <div class="head pxFoot">
    ${orig?go('papers/'+p.paper,'查论文信息')+go('anatomy/'+p.paper,'结构拆解'):`<small>${Object.keys(r.fields||{}).length?'已识别 '+Object.values(r.fields).filter(x=>x.en).length+' / '+rawFields(p).length+' 项':met?'讲义自编':rawFields(p).length+' 处可填'}</small>`}
    <div class="buttons">${orig?(!browser||p.frame||p.bits.length?actions('找相近写法','Similar',i,'btn mini'):''):met?actions('加入段落','Add',i,'btn mini pxAdd'):actions('看口语问法','Queries',i,'ghost mini')}</div>
   </div></article>`;
 }
 act.pxQueries=i=>{
  const p=active[i].p;
  modal('也可以这样问',`<div class="pxEvidence"><p>${esc(p.zh)}</p>${p.queries.map((s,n)=>`<p>${actions(s,'Ask',i+'.'+n,'pill')}</p>`).join('')}<small>点击可用这个说法重新检索。</small></div>`)
 };
 act.pxAsk=v=>{const [i,k]=v.split('.');closeModal();return act.pxExample(active[i].p.queries[k])};
 function concordance(ids,tag){
  resetFilters();mode='original';pool=ids;focus=tag;draw();$('#pxFilters').scrollIntoView({block:'start'});
 }
 act.pxUsage=v=>{const [i,j]=v.split('.'),word=active[i].p.bits[j][0];concordance(phrases.get(word.toLowerCase()),word)};
 act.pxAll=i=>{closeModal();const p=active[i].p;concordance(p.refs,p.signals.map(s=>s.text).join(' / '))};
 act.pxMode=k=>{if(mode==='method'||k==='method')group='';if(k!==mode)quality='';mode=k;focus='';pool=[];only=[];shown=7;draw()};
 act.pxPart=k=>{part=Number(k);shown=7;only=[];draw()};
 act.pxMore=()=>{shown+=10;draw()};
 act.pxUnfilter=()=>{resetFilters();draw()};
 act.pxSimilar=i=>{
  const p=active[i].p;resetFilters();mode='frame';question=p.zh;$('#pxText').value=question;parts=[];part=0;only=p.related||[];shown=7;
  note('当前参照 '+p.paper+' 第 '+p.page+' 页。可重新检索全部句式。');draw();$('#pxFilters').scrollIntoView({block:'start'});
 };
 act.pxReset=()=>{op++;question='';$('#pxText').value='';mode='frame';parts=[];part=0;note('');act.pxUnfilter()};
 act.pxSearch=search;
 act.pxExample=s=>{act.pxReset();$('#pxText').value=s;return search()};
 act.pxDemo=()=>act.pxExample(demo);


 const draftTitle=r=>r.title||r.group||'自写句子';
 function slotControls(row,idx){
  const keys=rawFields(row);
  if(row.custom!=null)return `<label class="pxManual">编辑英文<textarea rows="3" maxlength="4000" data-pxmanual="${idx}">${esc(row.custom)}</textarea></label>
   ${row.id&&!row.seed?actions('还原为填词模式','Restore',idx,'ghost mini'):''}`;
  const src=lookup.get(row.id);
  const change=src?.variants?`<label class="pxSwitch">换一种写法<select id="pxSwitch">${forms(src).map((f,i)=>opt(i,f.label,row.en===f.en)).join('')}</select></label>`:'';
  return `${change}<div class="pxSlots">${keys.map((k,i)=>`<label>${esc(k)}
    ${row.fields[k]?.zh?' · '+esc(row.fields[k].zh):''}
    <input type="text" data-pxslot="${i}" maxlength="450" placeholder="输入英文、数字或术语" value="${esc(row.fields[k]?.en||'')}"></label>`).join('')}</div>
   ${actions('直接编辑整句','Manual',idx,'ghost mini')}`;
 }
 function editor(){
  const host=$('#pxDraft');if(!host)return;
  host.innerHTML=`<div class="head"><h2>段落组装 <small>${draft.length} 句</small></h2>
    <div class="buttons">${undo.length?actions('撤销','Undo','','ghost mini'):''}${actions('＋ 自写','Free','','ghost mini')}</div></div>
    ${draft.length?`<div class="pxRows">${draft.map((r,i)=>`<div class="pxRow ${i===expanded?'chosen':''}">
     <div class="head"><button class="pxSelect" data-act="pxSelect" data-value="${i}" aria-expanded="${i===expanded}"><b>${i+1}</b> ${esc(cut(draftTitle(r),18))} ${i&&r.break?'· 新段落':''}</button>
     <div class="buttons">${i?actions('上移','Up',i,'ghost mini'):''}${i<draft.length-1?actions('下移','Down',i,'ghost mini'):''}${actions('移除','Delete',i,'ghost mini')}</div></div>
     <button class="pxSnippet" data-act="pxSelect" data-value="${i}">${esc(substitute(r.zh,r.fields,'zh')||'自写一句英文')}</button>
     ${i===expanded?`<div class="pxOpen">${slotControls(r,i)}
       ${i?`<label class="pxCheck"><input type="checkbox" id="pxBreak" ${r.break?'checked':''}> 从这句另起一段</label>`:''}</div>`:''}
     </div>`).join('')}</div>
    <div class="head pxCap"><strong>英文预览</strong>${actions('清空段落','Clear','','ghost mini')}</div>
    <div class="en pxPreview" lang="en" id="pxPreview"></div><div class="pxWarn" id="pxWarn" role="status"></div>
    <div class="buttons pxOut">${actions('复制英文','Copy','','primary')+actions('送到英文修改','Send','','btn')+actions('导出双语稿','Save','','btn')+actions('加入任务包','Kit','','btn')}</div>`:
    `<div class="pxPlaceholder"><span>EN</span><h3>从一句话开始</h3><p>选中喜欢的英文写法，在这里填词、换写法或调整语序，预览整段英文。</p></div>`}
    <small class="pxStore">${storage?'草稿自动保存在当前浏览器。':'浏览器未允许保存，请及时导出。'} 核对数字、主谓一致和证据强度后再使用。</small>`;
  const r=draft[expanded];if(r){
   if($('#pxSwitch'))$('#pxSwitch').onchange=e=>{
    stash();setForm(r,forms(lookup.get(r.id))[Number(e.target.value)].en);remember();editor()
   };
   const keys=rawFields(r);
   for(const node of $$('#pxDraft [data-pxslot]')){
    const k=keys[Number(node.dataset.pxslot)];
    node.oninput=()=>{
     const v=node.value.trim(),known=pack.terms[v.replace(/\s+/g,'').toLowerCase()];
     r.fields[k]={zh:r.fields[k]?.zh??k,en:node.value};
     if(known&&/[\u4e00-\u9fff]/.test(v))node.title='离开输入框时替换为 '+known;
     preview();remember();
    };
    node.onchange=()=>{
     const v=node.value.trim();let known=pack.terms[v.replace(/\s+/g,'').toLowerCase()];
     if(known&&/[\u4e00-\u9fff]/.test(v)){
      if(r.en.startsWith('['+k+']'))known=known[0].toUpperCase()+known.slice(1);
      r.fields[k]={zh:v,en:known};node.value=known;
      preview();remember();
     }
    };
   }
   const manual=$('[data-pxmanual]');
   if(manual)manual.oninput=()=>{r.custom=manual.value;preview();remember()};
   if($('#pxBreak'))$('#pxBreak').onchange=e=>{r.break=e.target.checked;remember();preview()};
  }
  preview();
 }
 function preview(){
  const out=$('#pxPreview');if(!out)return;
  out.innerHTML=draft.map((r,i)=>`${i?(r.break?'<br><br>':' '):''}<span role="button" tabindex="0" data-act="pxSelect" data-value="${i}" class="pxSentence ${i===expanded?'now':''}">${mark(itemText(r))}</span>`).join('');
  out.onkeydown=e=>{if(['Enter',' '].includes(e.key)&&e.target.matches('.pxSentence')){e.preventDefault();e.target.click()}};
  const text=passage(),warnings=[];
  const holes=[...text.matchAll(slots)];
  if(holes.length)warnings.push('还有 '+holes.length+' 处需要填入英文。点击对应句子可修改。');
  if(/[\u3400-\u9fff]/.test(text.replace(slots,'')))warnings.push('仍含中文，请补充英文术语。');
  if(draft.some(r=>!itemText(r).trim()))warnings.push('有空句尚未填写。');
  if(/\b(?:However|Therefore|Moreover|Consequently|Thus|Furthermore|In addition|As a result),\s+(?:however|therefore|moreover|consequently|thus|furthermore|in addition|as a result)\b/i.test(text))warnings.push('相邻连接词可能重复。');
  if(/\b(?:increased|decreased|fell|rose) by [+-]?\d+(?:\.\d+)?%/i.test(text))warnings.push('请核实变化量用百分比还是百分点。');
  for(const m of text.matchAll(/from\s+(\d+(?:\.\d+)?)%\s+to\s+(\d+(?:\.\d+)?)%,\s+an?\s+(increase|decrease) of\s+(\d+(?:\.\d+)?)\s+percentage points?/gi)){
   const diff=(Number(m[2])-Number(m[1]))*(m[3].toLowerCase()==='increase'?1:-1);
   if(Math.abs(diff-Number(m[4]))>1e-6)warnings.push('百分点差值与初值、终值不符，请检查增减方向和数字。');
  }
  if(/\b(?:prove|proves|caused by|causes|caused|leads to)\b/i.test(text))warnings.push('检查证据是否能支持因果或证明性表述。');
  if(draft.some(r=>r.seed&&r.seed===itemText(r)))warnings.push('原文搭配尚未改写，请结合自己的题目补全。');
  $('#pxWarn').textContent=warnings.join(' ');
 }
 function push(r){
  stash();draft.push(r);expanded=draft.length-1;remember();editor();
  const node=$('#pxDraft .chosen');
  const inside=$('.pxRows');if(inside)inside.scrollTop=inside.scrollHeight;
  if(window.matchMedia('(max-width:1020px)').matches)node?.scrollIntoView({block:'center',behavior:'smooth'});
 }
 function entry(hit){
  const p=hit.p;
  return {id:p.id,zh:p.zh,en:p.en,group:p.group,title:p.title||'',fields:JSON.parse(JSON.stringify(hit.fields||{})),input:hit.input||mp()?.text||'',break:false};
 }
 act.pxBatch=()=>{
  const hits=planned();
  if(!hits.length||!hits.every(Boolean))return;
  stash();draft.push(...hits.map(entry));expanded=-1;remember();draw();editor();
  $('#pxPreview').scrollIntoView({block:'nearest'});toast('已加入 '+hits.length+' 句，请复核填词和前后衔接。');
 };
 act.pxRefs=i=>{const r=active[i];concordance(phrases.get(r.key),r.en)};
 act.pxPiece=i=>{
  const r=active[i];
  push({id:'piece'+r.p.id,en:'[完整英文句子]',zh:r.zh,input:mp()?.text||'',fields:{},custom:r.en,title:'搭配试写 · '+r.p.paper,seed:r.en});
 };
 act.pxTry=i=>{
  const p=active[i].p;
  const row=entry({p:asPhrase(p.frame),input:mp()?.text||p.zh});
  row.id='trial'+p.id;row.title='试写 · '+p.paper+' 第 '+p.page+' 页';
  push(row)
 };
 act.pxAdd=id=>{
  const [i,j=0]=String(id).split('.');
  push(setForm(entry(active[i]),forms(active[i].p)[Number(j)].en));
  if(parts.length>part+1){part++;shown=7;draw();$('#pxParts').scrollIntoView({block:'nearest'})}
  else {draw();if(!window.matchMedia('(max-width:1020px)').matches)toast('已加入第 '+draft.length+' 句')}
 };
 act.pxFree=()=>{push({id:'',zh:'',en:'',fields:{},custom:''});$('[data-pxmanual]').focus()};
 act.pxSelect=i=>{expanded=expanded===Number(i)?-1:Number(i);editor();$('.pxRows .chosen')?.scrollIntoView({block:'nearest'})};
 act.pxManual=i=>{stash();draft[i].custom=itemText(draft[i]);remember();editor();$('[data-pxmanual]')?.focus()};
 act.pxRestore=i=>{stash();delete draft[i].custom;remember();editor()};
 function move(i,d){const j=Number(i)+d;if(!draft[j])return;stash();[draft[j],draft[i]]=[draft[i],draft[j]];expanded=j;remember();editor();$('.pxRows .chosen')?.scrollIntoView({block:'nearest'})}
 act.pxUp=i=>move(i,-1);act.pxDown=i=>move(i,1);
 act.pxDelete=i=>{stash();draft.splice(Number(i),1);expanded=-1;remember();editor();draw()};
 act.pxClear=()=>{stash();draft=[];expanded=-1;remember();editor();draw();toast('已清空，可点撤销恢复')};
 act.pxUndo=()=>{if(undo.length){draft=JSON.parse(undo.pop());expanded=-1;remember();editor();draw()}};
 function ready(){
  const i=draft.findIndex(r=>r.seed===itemText(r)||!itemText(r).trim()||/\[[^\]]+\]|[\u3400-\u9fff]/.test(itemText(r)));
  if(i>=0){expanded=i;editor();$('.pxRows .chosen')?.scrollIntoView({block:'center'});toast('请先补全第 '+(i+1)+' 句，或导出双语草稿。');return false}
  return true;
 }
 act.pxCopy=()=>{if(ready())return copy(passage())};
 act.pxSend=()=>{if(ready()){if(passage().length>7000)return toast('段落超过英文修改的 7000 字符限制，请分段。');editSeed=passage();location.hash='edit'}};
 act.pxKit=()=>{if(ready())act.pxSave('kit')};
 act.pxSave=(mode)=>{
  const text=['# 英文段落',passage(),'## 逐句对照',...draft.map((r,i)=>{
   const zh=substitute(r.zh,r.fields,'zh'),same=zh.replace(/[。！？]$/,'')===r.input;
   return '### '+(i+1)+'　'+draftTitle(r)+'\n\n'+(r.input&&!same?'中文输入　'+r.input+'\n\n':'')+zh+'\n\n'+itemText(r);
  })].join('\n\n');
  if(mode==='kit')return taskKit.clip(text);
  const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([text],{type:'text/markdown;charset=utf-8'}));a.download='中英论文段落.md';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),4000);
 };



 function citation(r){
  const p=paper.get(r.paper);if(!p)return '';
  const pair=lookup.get('p'+[r.paper,r.page,r.n].join('-'));
  if(browser){
   const bits=(pair?.bits||[]).slice(0,3).map(([en,zh])=>`<p><span class="en">${esc(en)}</span>　${esc(zh)}</p>`).join('');
   return `<div class="pxCite"><div class="head"><b>${esc(paperLabel(p))}</b>${pageRef(p,r.page)}</div>${bits||'<small>该条仅保留页码，请查阅对应原稿。</small>'}</div>`;
  }
  let quote=esc(r.en);
  for(const a of (r.match||[]).slice(0,1)){
   const loc=r.en.toLowerCase().indexOf(a.toLowerCase());
   if(loc>=0)quote=esc(r.en.slice(0,loc))+'<mark>'+esc(r.en.slice(loc,loc+a.length))+'</mark>'+esc(r.en.slice(loc+a.length));
  }
  return `<div class="pxCite"><div class="head"><b>${esc(paperLabel(p))}</b>${pdfJump(p.path,r.page,'PDF 第 '+r.page+' 页')}</div><div class="en" lang="en">${quote}</div>
   ${pair?`<p>${esc(pair.zh)} <small>${pair.checked?'精读':'机器初译'}</small></p>`:''}</div>`;
 }
 act.pxEvidence=i=>{
  const p=active[i].p;
  modal(browser?'写法依据与论文出处':'原文中的相近表达',`<div class="pxEvidence">
    <h3>${esc(p.zh)}</h3><p class="en">${esc(p.en)}</p>
    <p>上方为改写句式。以下按英文词组定位论文，数字为命中该词组的论文篇数，同一篇只计一次。</p>
    <div class="chips">${p.signals.map(x=>stamp(x.text+' · '+x.papers+' 篇')).join('')}</div>
    <p>${actions('查看全部 '+p.refs.length+' 条相关记录','All',i,'btn mini pxAdd')}</p>
    ${p.examples.map(citation).join('')}
    <small>原文只供学习措辞。请核对页内上下文和本题实际使用的方法。</small></div>`);
 };
 act.pxExport=()=>{
  const rows=[['写作功能','中文释义','英文表达','用法提示']];
  for(const p of pack.pairs){
   if(p.kind==='frame')for(const form of forms(p))rows.push([p.group,p.zh,form.en,p.note]);
   if(p.kind==='method')rows.push([p.title,p.zh,p.en,p.note]);
  }
  const field=s=>'"'+String(s||'').replace(/^([=+\-@\t\r])/,"'$1").replaceAll('"','""')+'"';
  const text=rows.map(row=>row.map(field).join(',')).join('\r\n');
  const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\ufeff',text],{type:'text/csv;charset=utf-8'}));a.download='公开中英句式与方法段.csv';
  a.click();setTimeout(()=>URL.revokeObjectURL(a.href),4000);
 };
 act.pxStyle=()=>{
  const dist=['O','F','M'].map(k=>k+' 奖 '+[...paper.values()].filter(p=>p.award[0]===k).length+' 篇').join(' · ');
  modal('获奖稿中的英文用法',`<div class="pxEvidence">
   ${browser?`<p>从 ${paper.size} 篇英文稿中的 ${pack.count.toLocaleString()} 个候选句中提取 ${pack.bitCount.toLocaleString()} 处短语用法与 ${pack.frameCount.toLocaleString()} 处可替换句式，重复用法按出处计数。请按队号和页码核对原稿。</p>`:`<p>目录有 ${pack.records} 条奖项记录，本地有 ${pack.papers.length} 份 PDF。${paper.size} 篇英文稿中共 ${pack.count.toLocaleString()} 个候选句，全部配有中文释义。其中 ${pack.unique.toLocaleString()} 句英文不重复，重复的句子按原位置保留。</p>
   <p>从 ${pack.extracted.toLocaleString()} 条原句中标出 ${pack.bitCount.toLocaleString()} 处短语用法及 ${pack.frameCount.toLocaleString()} 处替换示意，重复用法也计入。剩余 ${(pack.count-pack.extracted).toLocaleString()} 条保留为语境。${pack.checked} 条有精读注解，其余以本地机器初译为基础。自动归类、标注和初译都可能有误。</p>`}
   <div class="chips">${stamp(dist)}${stamp('归纳 '+arr('frame').length+' 组 · '+arr('frame').length*3+' 种写法')+stamp('算法讲义 '+arr('method').length+' 对')}</div>
   <p class="pxHelp">统计按候选句中的词组匹配，分母为全部英文原稿。频次反映这批公开样本的用词，无法据此推断获奖原因。PDF 分句和格式清理也可能漏计。</p>
   <div class="buttons">${link('writing/表达库指南.md','风格分析与使用说明','btn mini')}</div>
   ${pack.styles.map((s,i)=>`<details class="pxStyle">
    <summary>${esc(s.name)} <strong>${s.papers} / ${paper.size} 篇</strong><span class="pxMeter"><i style="width:${s.papers/paper.size*100}%"></i></span></summary>
    <p>${esc(s.note)}</p><small>检索 ${esc(s.triggers)}，命中 ${s.sentences} 句</small>
    ${s.examples.slice(0,2).map(citation).join('')}${actions('按这个意思找句式','FromStyle',i)}</details>`).join('')}
   <div class="head pxCap"><h3>按论文核对</h3><small>句长中位数以英文单词计</small></div>
   <div class="pxPapers">${[...paper.values()].map(p=>`<details><summary>${esc(paperLabel(p))} <small>${p.count} 句 · 中位 ${p.median} 词</small></summary>
    <p class="en">${esc(p.title)}</p>
    <div class="chips">${pack.styles.map(s=>s.hits[p.id]?stamp(s.name+' '+s.hits[p.id]+' 句'):'').join('')}</div>
    <div class="buttons">${actions('查看全部 '+p.count+' 句','Read',p.id)}${browser?go('papers/'+p.id,'查看论文与来源'):pdfJump(p.path,1,'阅读原稿')}</div></details>`).join('')}</div>
   ${pack.papers.filter(p=>p.reason).map(p=>`<p class="pxHelp">${esc(p.id+' · '+p.reason)}</p>`).join('')}
   </div>`);
 };
 act.pxFromStyle=i=>{closeModal();return act.pxExample(pack.styles[i].query)};
 act.pxRead=id=>{closeModal();act.pxReset();mode='original';pid=id;draw()};
 return {page,bind};
})();

