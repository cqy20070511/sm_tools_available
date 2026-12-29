'use strict';
const groups={archive:'建模与实验',papers:'论文与交付',resources:'资料中心'};
function historyLines(arr){
 if(window.MCM_STATIC)return staticDesk.lines(arr);
 return arr.map(j=>`<a class="line" href="#job/${esc(j.id)}"><span class="iconbox">${ico(parentArea(j.type))}</span><div class="fill"><h3>${esc(j.label)}</h3><p>${esc(j.title)}</p></div><small>${esc(j.time.slice(5,16))}</small></a>`).join('');
}
function skillResources(){
 return [...D.docs.filter(r=>!r.path?.endsWith('/SKILL.md')),...workSkills.map(s=>({group:'项目技能 Skill',title:s.title,path:s.folder+'/SKILL.md',note:s.desc,skill:s})),...D.resources];
}
function resourcePage(){
 const groups=[...new Set(skillResources().map(r=>r.group))];
 return heading('资料与技能','工作台文档、可复用技能、官方资料与开源项目。外部链接在新标签页打开。',link('docs/resources.tsv','下载来源表','btn'))+
 `<div class="bar"><input type="search" id="rQuery" placeholder="输入模板、配色、数据源、GitHub 或 skill"><select id="rGroup" aria-label="分类">${opt('','全部分类')+groups.map(t=>opt(t)).join('')}</select><select id="rPlace" aria-label="范围">${opt('','全部来源')+opt('local',window.MCM_STATIC?'站内资料':'仅本机')+opt('external','外部资源')}</select></div><div id="resourceList"></div>`;
}
function listResources(){
 const q=$('#rQuery').value.trim().toLowerCase().split(/\s+/),category=$('#rGroup').value,place=$('#rPlace').value;
 const rows=skillResources().filter(r=>(!category||r.group===category)&&(!place||(r.path?'local':'external')===place)&&q.every(w=>JSON.stringify(r).toLowerCase().includes(w)));
 $('#resourceList').innerHTML=(!rows.length?blank():'')+[...new Set(rows.map(r=>r.group))].map(g=>part(g)+'<div class="cards">'+rows.filter(r=>r.group===g).map(r=>`<div class="card stack"><div class="chips">${stamp(r.path?(window.MCM_STATIC?'站内':'本机'):new URL(r.url).hostname,r.path?'ok':'tag')}${r.status&&r.status>=400?stamp('自动访问受限','warn'):''}</div>
 <h3>${esc(r.title)}</h3><p class="muted fill">${esc([r.purpose,r.note].filter(Boolean).join(' · '))}</p>
 <div class="buttons">${taskKit.addButton(r.path?'doc:'+r.path:'url:'+r.id)}${r.skill?go(workflows.route(r.skill),'查看 Skill','btn mini')+btn('下载完整包','skZip',workflows.id(r.skill),'btn mini'):link(r.path||r.url,r.path?(/\.(docx|csv|tsv|zip|xlsx)$/i.test(r.path)?'下载':'打开 ↗'):'访问来源','btn mini')}${!r.skill&&r.path&&/\.(md|tex|py|json)$/i.test(r.path)?'<a class="ghost mini" download href="'+url(r.path)+'?download=1">下载原件</a>':''}${r.checked?'<small>'+esc(r.checked)+' 核查</small>':''}</div></div>`).join('')+'</div>').join('');
}
function disclosePage(){
 const logged=historyList.filter(j=>j.files.some(f=>f.name==='ai-record.json'));
 return heading('AI 使用报告','整理真实使用记录，生成附在正文后的英文报告初稿。',link('writing/official/Contest_AI_Policy.pdf','官方政策 PDF','btn'))+
 `<div class="grid"><div class="card stack"><h3>选择本机推理记录</h3>
 ${logged.map(j=>`<label class="line"><input type="checkbox" class="aiItem" value="${esc(j.id)}"><span class="fill">${esc(j.label+' · '+j.title)}<br><small>${esc(j.time)}</small></span>${link(j.files.find(f=>f.name==='ai-record.json').path,'核对原文')}</label>`).join('')||blank('最近记录中还没有本机生成模型的调用。可以手工补录。')}
 <details ${logged.length?'':'open'}><summary>补录其他工具或会话</summary><div class="stack" id="manualAI">${[['model','工具与版本'],['time','实际使用时间'],['purpose','使用目的'],['query','输入内容'],['output','输出内容'],['verification','采用了什么、怎样验证']].map(([k,t],i)=>'<label>'+t+(i<3?'<input name="'+k+'">':'<textarea name="'+k+'"></textarea>')+'</label>').join('')}</div></details>
 <div class="buttons">${btn('生成报告草稿','disclose','','primary')}</div></div>
 <div class="card summary"><h3>提交前逐项核对</h3><p>只合并本次论文实际用到的记录。补齐模型版本、用途和团队核验过程，删去模板说明，并检查是否泄露身份。</p>
 <p>列表仅自动收录工作台内已保存的生成模型调用。外部工具和其他实际使用的 AI 辅助需要自行如实补录。报告不能替代文内引注和参考文献。</p><p>${link('writing/format.md','查看提交清单')}</p></div></div>`;
}
act.disclose=(_,b)=>{
 const jobs=$$('.aiItem:checked').map(x=>x.value),manual=Object.fromEntries($$('#manualAI [name]').filter(x=>x.value.trim()).map(x=>[x.name,x.value.trim()]));
 if(Object.keys(manual).length&&!manual.model)return toast('请补充实际工具和版本。');
 return run('disclosure',{jobs,manual:manual.model?manual:null},null,b);
};
// Move chosen outputs into the local checker without persisting another copy.
let pendingReview=null;
act.prepareReview=()=>{
 const job=activeJob;
 if(!job)return;
 const files=job.files.filter(f=>/^(report\.md|results_en\.md|metrics\.csv|residuals\.csv|inputs\.json|outputs\.json|tidy\.csv|flags\.csv|groups\.csv|profile\.csv)$/.test(f.name));
 const algorithm=D.methods.find(m=>m.id===job.data.method);
 modal('送去成果验收',`<div class="stack"><label>选择本次采用的算法<select id="reviewMethod">${algorithm?'':opt('','选择对应的算法') }${D.methods.map(m=>opt(m.id,m.title,m===algorithm)).join('')}</select></label>
  <small>选取已生成的文件。复算预测指标时优先选择 residuals.csv，留意原始划分是否保留。试算输入与输出 JSON 需要按算法含义人工核验。</small>
  ${files.map((f,i)=>`<label class="row"><input style="width:auto" type="checkbox" class="handoff-file" value="${i}" ${/^(report.md|residuals.csv|inputs.json|outputs.json)$/.test(f.name)?'checked':''}>${esc(f.name)} · ${Math.ceil(f.bytes/1024)} KB</label>`).join('')}
  ${btn('添加到验收材料','sendReview',job.id,'primary')}</div>`);
 const modalBody=$('#modBody');
 act.sendReview=async(id,b)=>{
  const method=$('#reviewMethod').value;
  const selected=$$('.handoff-file:checked').map(el=>files[+el.value]);
  if(!method||!selected.length)return toast('请选择算法和至少一个文件。');
  if(selected.some(f=>f.bytes>10*1048576)||selected.reduce((t,f)=>t+f.bytes,0)>48*1048576)return toast('请分批选择或拆分文件。单文件限 10 MB，合计 48 MB。');
  b.disabled=true;
  try{
   const batch=await Promise.all(selected.map(async f=>{
    const r=await fetch(url(f.path));
    if(!r.ok)throw Error('无法读取 '+f.name);
    return new File([await r.blob()],id+'-'+f.name);
   }));
   if(!modalBody.contains(b)||!$('#modal').open)return;
   pendingReview={method,batch};
   location.hash='acceptance/'+method;
  }finally{b.disabled=false}
 };
};
function resultsPage(job){
 const d=job.data,k=job.type,back=parentArea(k);
 const html=k==='review'?reviewResult(job):k==='layout'?layoutResult(job):k==='edit'?editResult(job):k==='disclosure'?'<div class="stack"><div class="notice">请补充核验过程并检查隐私，草稿不能直接提交。</div><div>'+btn('复制报告','copyEdit','text')+'</div><pre>'+esc(d.text)+'</pre></div>':
 ['problem','method'].includes(k)?studyResult(job):studioResult(job);
 const downloads=job.files.filter(f=>f.name!=='work.json').sort((a,b)=>Number(b.name==='analysis.md')-Number(a.name==='analysis.md'));
 if(k==='problem'&&d.guide){
  const report=downloads.find(f=>f.name==='analysis.md'),evidence=downloads.find(f=>f.name==='evidence.md');
  return `<div class="readingBar head"><div class="row">${go('archive'+(d.key?'/'+d.key:''),'← 历年真题')}
   <h1>${esc(d.key?d.key+' · '+d.title:'自带题目')}</h1></div>
   <div class="buttons">${report?link(report.path,'单独阅读 ↗')+'<a class="btn mini" href="'+url(report.path)+'?download=1">下载导读</a>':''}
   ${evidence?link(evidence.path,'查证附册 ↗'):''}${btn('打印 / PDF','lessonPrint','','ghost mini')}</div></div>
   ${html}
   <details class="fileStrip"><summary>全部文件 · ${esc(job.time)}　<small>output / ${esc(job.id)}</small></summary>
   <div class="chips">${job.files.map(f=>'<a class="btn mini" href="'+url(f.path)+'?download=1" download>↓ '+esc(f.name)+'</a>').join('')}</div></details>`;
 }
 return heading(job.label+'结果',job.title+'　·　'+job.time,go(back+(k==='illustrate'?'/art':''),['illustrate','chart'].includes(k)?'查看样例与 Skill':k==='problem'?'浏览历年真题':'再次'+(k==='review'?'比对':k==='layout'?'检查':'运行'),'btn'))+
 `<details class="fileStrip" ${['illustrate','chart'].includes(k)?'open':''}><summary>本次输出 · ${job.files.length} 个文件　<small>保存在 output / ${esc(job.id)}</small></summary>
 <div class="chips">${[...downloads,...job.files.filter(f=>f.name==='work.json')].map(f=>'<a class="btn mini" href="'+url(f.path)+'?download=1" download>↓ '+esc(f.name)+'</a>').join('')}</div></details>
 ${job.files.some(f=>f.name==='analysis.md')?'<div class="buttons reportTools">'+link(job.files.find(f=>f.name==='analysis.md').path,k==='problem'?'单独阅读导读 ↗':'阅读完整报告 ↗')+'<a href="'+url(job.files.find(f=>f.name==='analysis.md').path)+'?download=1">'+(k==='problem'?'下载导读':'下载报告')+'</a>'+(k==='problem'&&job.files.find(f=>f.name==='evidence.md')?link(job.files.find(f=>f.name==='evidence.md').path,'查证附册 ↗'):'')+(k==='review'?go('layout','继续检查排版 →'):k==='layout'?go('review','继续比对内容 →'):'')+'</div>':''}${html}`;
}
function buildSearch(){
 const entries=[];
 function add(kind,t,route,desc='',path=''){entries.push({kind,t,route,path,desc,text:[t,kind,desc,path].join(' ').toLowerCase()})}
 Object.entries(areas).forEach(([k,t])=>add('功能',t,k));
 D.methods.forEach(m=>{
  add('知识网络',m.title+' · 关联与比较','knowledge/'+m.id,[m.id,...m.keywords,'对比 选型'].join(' '));
  add('成果验收',m.title+' · 验收','acceptance/'+m.id,[m.id,'Agent 审查 核验'].join(' '));
 });
 D.papers.forEach(p=>add('结构拆解',p.id+' · 结构与证据','anatomy/'+p.id,[p.team,p.title,p.topic_zh,p.year+p.problem,'获奖论文'].join(' ')));
 add('功能','研究档案','kit/archive','任务快照 团队交接 恢复任务 归档');
 workSkills.forEach(s=>add('工作台 Skill',s.title+' · Skill',workflows.route(s),[s.group,s.desc,s.id,s.deliver,...s.focus].join(' ')));
 gitSkills.forEach(s=>add('Skill',s.title,'skills/git:'+s.id,[s.group,s.desc,s.id,s.repo].join(' ')));
 D.methods.forEach(m=>add('算法',m.title,'methods/'+m.id,[m.tags,m.keywords,m.plain,m.id,m.theory?.title].join(' ')));
 D.cases.forEach(c=>add('赛题',c.id+' · '+(c.name||c.title),'read/'+c.id,[c.title,c.tags,c.hint,D.guides?.[c.id]?.title].join(' ')));
 atlas.items().forEach(c=>add('图表',c.name,'figures/'+c.id,c.use));
 add('图表','GitHub 绘图资源','figures/resources','科研绘图技能与开源工具');
 [...D.docs,...D.resources].filter(r=>!r.path?.endsWith('/SKILL.md')).forEach(r=>add(r.group,r.title,'',[r.note,r.tags,r.purpose].join(' '),r.path||r.url));
 [...D.papers].sort((a,b)=>Number(!!b.features)-Number(!!a.features)).forEach(p=>add(p.features?'原稿':'奖项',p.id+' · '+paperName(p),'papers/'+p.id,[p.year+p.problem,p.team,p.award,p.topic_zh,p.features?.methods].join(' ')));
 return entries;
}
let indexItems=[];
let searchCursor=0;
function selectHit(i){
 const rows=$$('#hits .line');
 if(!rows.length)return;
 searchCursor=(i+rows.length)%rows.length;
 rows.forEach((row,n)=>row.classList.toggle('picked',n===searchCursor));
 rows[searchCursor].scrollIntoView({block:'nearest'});
}
function searchNow(){
 const raw=$('#q').value.trim().toLowerCase(),words=raw.split(/\s+/);
 const arr=indexItems.filter(x=>words.every(w=>x.text.includes(w))).sort((a,b)=>Number(b.t.toLowerCase().includes(raw))-Number(a.t.toLowerCase().includes(raw)));
 $('#hits').innerHTML=(arr.length?'<small>'+(raw?'共 '+arr.length+' 条，最多显示前 60 条':'前往功能')+'</small>':blank())+arr.slice(0,raw?60:Object.keys(areas).length).map(x=>'<div class="line">'+stamp(x.kind,'tag')+'<div class="fill">'+(x.path?link(x.path,x.t):go(x.route,x.t))+'</div></div>').join('');
 searchCursor=0;$('#hits .line')?.classList.add('picked');$('#hits').scrollTop=0;
}
function openSearch(){closeModal();$('#q').value='';searchNow();$('#search').showModal();$('#q').focus()}
function navHighlight(key){
 $('#crumb').textContent=areas[key]||'工作台';
 $$('#nav a').forEach(a=>a.classList.toggle('active',a.hash==='#'+key));
 document.title=(areas[key]||'首页')+' · 美赛工作台';
}
async function route(){
 const token=++pageToken;closeModal();act.closeSearch();$('#rail').classList.remove('open');
 const [key,arg='']=(location.hash.slice(1)||'home').split('/');let html='';
 if(key==='problem'){location.replace(arg?'#archive/'+encodeURIComponent(arg):'#home');return}
 const main=$('#main');window.scrollTo(0,0);navHighlight(key);
 try{
  if(window.MCM_STATIC&&staticTasks.handles(key)){
   await staticTasks.show(key,arg,main,token);
   if(token===pageToken)staticDesk.record(key,arg);
   return;
  }
  if(key==='job'){
   if(activeJob?.id!==arg){
    main.innerHTML='<div class="loading">正在打开记录…</div>';
    const item=await get('/api/history/'+encodeURIComponent(arg));if(token!==pageToken)return;activeJob=item;
   }
   navHighlight(parentArea(activeJob.type));html=resultsPage(activeJob);
  }else if(key==='home')html=desk.home();
  else if(key==='skills'||key==='kit'){
   main.innerHTML='<div class="loading">正在读取工具和材料…</div>';
   html=await taskKit.page(key,arg);if(token!==pageToken)return;
  }
  else if(key==='knowledge')html=knowledge.page(arg);
  else if(key==='acceptance')html=acceptance.page(arg);
  else if(key==='anatomy'){
   main.innerHTML='<div class="loading">正在读取论文结构索引…</div>';
   html=await anatomyPage(arg);if(token!==pageToken)return;
  }
  else if(key==='read'){navHighlight('archive');html=directStory(arg)}
  else if(['methods','archive','types'].includes(key))html=studyPage(key,arg);
  else if(key==='figures'&&arg.startsWith('winners')){
   if(window.MCM_STATIC){location.replace('#figures');return}
   main.innerHTML='<div class="loading">正在读取论文插图索引…</div>';
   html=await paperFigures.page(arg);if(token!==pageToken)return;
  }else if(key==='figures')html=atlas.page(arg);
  else if(key==='lab')html=studioPage(key,arg);
  else if(key==='papers')html=paperPage(arg);
  else if(key==='expressions'){
   main.innerHTML='<div class="loading">正在读取中英文句对和论文出处…</div>';
   html=await phraseUI.page(arg);if(token!==pageToken)return;
  }
  else if(['layout','review'].includes(key))html=intake(key,arg);
  else if(key==='edit')html=editPage();
  else if(key==='resources')html=resourcePage();
  else if(['disclosure','history'].includes(key)){
   const jobs=await get('/api/history');if(token!==pageToken)return;historyList=jobs;
   html=key==='disclosure'?disclosePage():heading('工作记录','最近 80 次处理，点击记录可重新打开报告与下载文件。',go('disclosure','整理 AI 使用报告','btn'))+
    (jobs.length?'<div class="card compact">'+historyLines(jobs)+'</div>':blank('还没有记录。检查论文或处理数据后会在这里看到完整输出。'));
  }else{location.hash='home';return}
  if(arg&&['types','job'].includes(key))html='<div class="buttons deskAction">'+(key==='job'&&['method','lab'].includes(activeJob.type)?btn('送去成果验收','prepareReview','','btn mini'):'')+taskKit.addButton(({methods:'method:',types:'type:',job:'job:'})[key]+arg)+go('kit','查看任务包 →')+'</div>'+html;
  main.dataset.page=key;main.innerHTML=html;
  workflows.mount(key,arg);
  if(key==='home')desk.shelf();
  if(key==='knowledge')await knowledge.bind(arg);
  if(key==='anatomy')await mountAnatomy(arg);
  if(key==='acceptance'){
   acceptance.bind(arg);
   if(pendingReview?.method===arg)acceptance.addFiles(pendingReview.batch);
  }
  pendingReview=null;
  if(key==='methods'&&arg&&D.methods.some(x=>x.id===arg)){
   const bar=main.querySelector('.title .buttons')||main.querySelector('.buttons');
   const actions=desk.star('methods/'+arg,main.querySelector('h1')?.textContent||arg)+taskKit.addButton('method:'+arg)+go('knowledge/'+arg,'关联与比较','btn mini')+go('acceptance/'+arg,'验收成果','btn mini');
   if(bar)bar.insertAdjacentHTML('afterbegin',actions);else main.insertAdjacentHTML('afterbegin','<div class="buttons deskAction">'+actions+'</div>');
  }
  if(key==='skills'||key==='kit')taskKit.bind();
  if(['methods','archive','types'].includes(key))await studyInit(key,arg);
  if(key==='figures')arg.startsWith('winners')?paperFigures.bind():atlas.bind();
  if(key==='lab')await studioInit(key,arg);
  if(['papers','review','layout','edit'].includes(key))paperInit(key,arg);
  if(key==='expressions')phraseUI.bind();
  if(key==='resources'){$$('#rQuery,#rPlace,#rGroup').forEach(f=>f.oninput=listResources);listResources()}
  if(window.MCM_STATIC&&token===pageToken)staticDesk.record(key,arg);
 }catch(e){console.error(e);if(token===pageToken)main.innerHTML='<div class="error">'+esc(e.message)+'</div>'+go('home','返回首页','btn')}
}
document.addEventListener('click',async e=>{
 const b=e.target.closest('[data-act]'),a=e.target.closest('a');
 if(!e.target.closest('#rail,#menu'))$('#rail').classList.remove('open');
 if(e.target.tagName==='DIALOG'&&e.target===e.currentTarget?.activeElement){const r=e.target.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)e.target.close()}
 if(a){if(a.closest('#search'))act.closeSearch();if(a.getAttribute('href')?.startsWith('#')){closeModal();$('#rail').classList.remove('open');if(a.hash===location.hash){e.preventDefault();await route()}}}
 if(!b||!act[b.dataset.act])return;
 e.preventDefault();try{await act[b.dataset.act](b.dataset.value??'',b)}catch(err){console.error(err);toast(err.message)}
});
async function boot(){
 $('#nav').innerHTML=Object.entries(areas).filter(([k])=>k!=='history').map(([k,v])=>(groups[k]?'<div class="sec">'+groups[k]+'</div>':'')+'<a href="#'+k+'">'+ico(k)+v+'</a>').join('');
 desk.init();
 $('#menu').onclick=()=>$('#rail').classList.toggle('open');
 $('#searchOpen').insertAdjacentHTML('afterbegin',ico('search'));$('#historyLink').innerHTML=ico('history')+'<span>工作记录</span>';
 $('#searchOpen').setAttribute('aria-label','搜索');$('#historyLink').setAttribute('aria-label','工作记录');
 try{
  if(window.MCM_STATIC){
   D=await staticDesk.catalog();
   historyList=staticDesk.list();
  }else{
   [D,historyList]=await Promise.all([get('/api/catalog'),get('/api/history')]);
   get('/api/models').then(list=>{modelNames=list;$$('select[name=model]').forEach(el=>{if(!el.value){const wrap=document.createElement('div');wrap.innerHTML=models();el.innerHTML=wrap.firstChild.innerHTML}})}).catch(()=>{});
  }
  taskKit.init();indexItems=buildSearch();$('#q').oninput=searchNow;$('#searchOpen').onclick=openSearch;
  document.addEventListener('keydown',e=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();openSearch()}if(e.key==='Escape')$('#rail').classList.remove('open');if(e.target.id==='q'&&!e.isComposing){
   if(e.key==='Enter')$('#hits .picked a')?.click();
   if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();selectHit(searchCursor+(e.key==='ArrowDown'?1:-1))}
  }});
  window.addEventListener('hashchange',route);await route();
 }catch(e){$('#main').innerHTML='<div class="error">资料库打开失败。'+esc(e.message)+'</div>';console.error(e)}
}
boot();
