'use strict';
const groups={archive:'建模与实验',papers:'论文与交付',resources:'资料中心'};
function meshSurface(){
 let paths='',dots='';
 function xy(a,b){
  const x=4*a,y=4*b,z=113*Math.exp(-.36*((x-1)**2+(y-.6)**2))-50*Math.exp(-.4*((x+1.6)**2+(y-1.5)**2))+10*Math.cos(1.4*y+x);
  return [(277+145*(a-b)).toFixed(1),(156+57*(a+b)-z).toFixed(1)];
 }
 for(let h=0;h<2;h++){
  for(let i=0;i<=32;i++){
   const v=(i-16)/16,pts=[];
   for(let j=0;j<=64;j++){
    const u=(j-32)/32,[x,y]=h?xy(u,v):xy(v,u);pts.push(x+','+y);
    if(!h&&i%8===0&&j%16===0)dots+=`<circle cx="${x}" cy="${y}" r="2" fill="#bceaf1"/>`;
   }
   paths+=`<polyline points="${pts.join(' ')}" stroke-width="${i%4?'.72':'1.15'}" opacity="${i%4?'.62':'.92'}"/>`;
  }
 }
 return `<svg class="mesh" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 245" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><defs><linearGradient id="contour" x1="0%" x2="100%"><stop stop-color="#234776"/><stop offset=".48" stop-color="#76e5e1"/><stop offset="1" stop-color="#558bf7"/></linearGradient></defs><g stroke="url(#contour)" fill="none">${paths}</g>${dots}</svg>`;
}
function historyLines(arr){
 return arr.map(j=>`<a class="line" href="#job/${esc(j.id)}"><span class="iconbox">${ico(parentArea(j.type))}</span><div class="fill"><h3>${esc(j.label)}</h3><p>${esc(j.title)}</p></div><small>${esc(j.time.slice(5,16))}</small></a>`).join('');
}
function homePage(){
 const actions=[['methods','算法解析',D.methods.length+' 种算法的公式推导与双语论文写法'],['lab','实验数据','清洗检查、误差比较与结果整理'],['figures','科研生图',atlas.items().length+' 种图型、参考图与 Agent Skill'],['papers','优秀论文库',peerList().length+' 篇可比对原稿与 '+D.reading.length+' 份精读'],['review','论文比对','定位结构缺口与英文修改建议'],['layout','格式与排版','逐页核验字号、版心和提交要求']];
 return `<section class="hero">${meshSurface()}<div><div class="over">MCM / ICM　·　2027</div><h1>从读懂赛题到交出论文</h1><p>检索 ${D.cases.length} 道历年题，规划建模步骤，逐条复核英文稿。</p>
 <div class="buttons"><a href="#skills" class="primary">浏览 Skill 中心 ${ico('arrow')}</a><a href="#kit" class="btn">组装任务包</a></div></div></section>
 ${part('常用工具',go('resources','全部资料与技能 →'))}
 <div class="three">${actions.map(([key,title,hint],i)=>`<a class="card pick portal" href="#${key}"><div class="row"><span class="iconbox t${i%4}">${ico(key)}</span><h3>${title}</h3></div><p class="muted">${hint}</p></a>`).join('')}</div>
 <div class="twocol"><section>${part('用真题练习',go('types','A–F 题型指南 →'))}<div class="card compact">
 ${[['2025C','奥运奖牌榜预测','如何给未来奖牌数配上预测区间？'],['2024C','网球比赛的势头','随机波动能否解释连胜？'],['2026A','手机电池续航','如何用连续时间模型预测耗尽时刻？']].map(([key,t,h])=>`<a class="line" href="#read/${key}">${stamp(key)}<div class="fill"><h3>${t}</h3><p>${h}</p></div><span class="arr">${ico('arrow')}</span></a>`).join('')}</div></section>
 <section>${part(historyList.length?'最近记录':'先看一份诊断',go('history','工作记录 →'))}<div class="card compact">
 ${historyList.length?historyLines(historyList.slice(0,3)):`<button class="line" data-act="demoPaper" data-value="review"><span class="iconbox t1">${ico('review')}</span><div class="fill"><h3>自动比对 · 英文短稿</h3><p>对照 C 题原稿，检查证据、语气和逐问覆盖。</p></div>${ico('arrow')}</button><button class="line" data-act="demoPaper" data-value="layout"><span class="iconbox t2">${ico('layout')}</span><div class="fill"><h3>逐页检查 · 三页问题样稿</h3><p>查找页眉、字号和跨页排版问题。</p></div>${ico('arrow')}</button>
 <div class="line">${link('writing/format.md','2027 提交清单 ↗')+link('writing/official/MCM-ICM_Summary.docx','Word 摘要页')+link('writing/starter.tex','LaTeX 模板')}</div>`}</div></section></div>`;
}
function resourcePage(){
 const groups=[...new Set([...D.docs,...D.resources].map(r=>r.group))];
 return heading('资料与技能','本机文档、可复用技能、官方资料与开源项目。外部链接在新标签页打开。',link('docs/resources.tsv','下载来源表','btn'))+
 `<div class="bar"><input type="search" id="rQuery" placeholder="输入模板、配色、数据源、GitHub 或 skill"><select id="rGroup" aria-label="分类">${opt('','全部分类')+groups.map(t=>opt(t)).join('')}</select><select id="rPlace" aria-label="范围">${opt('','全部来源')+opt('local','仅本机')+opt('external','外部资源')}</select></div><div id="resourceList"></div>`;
}
function listResources(){
 const q=$('#rQuery').value.trim().toLowerCase().split(/\s+/),category=$('#rGroup').value,place=$('#rPlace').value;
 const rows=[...D.docs,...D.resources].filter(r=>(!category||r.group===category)&&(!place||(r.path?'local':'external')===place)&&q.every(w=>JSON.stringify(r).toLowerCase().includes(w)));
 $('#resourceList').innerHTML=(!rows.length?blank():'')+[...new Set(rows.map(r=>r.group))].map(g=>part(g)+'<div class="cards">'+rows.filter(r=>r.group===g).map(r=>`<div class="card stack"><div class="chips">${stamp(r.path?'本机':new URL(r.url).hostname,r.path?'ok':'tag')}${r.status&&r.status>=400?stamp('自动访问受限','warn'):''}</div>
 <h3>${esc(r.title)}</h3><p class="muted fill">${esc([r.purpose,r.note].filter(Boolean).join(' · '))}</p>
 <div class="buttons">${taskKit.addButton(r.path?'doc:'+r.path:'url:'+r.id)}${link(r.path||r.url,r.path?(/\.(docx|csv|tsv|zip|xlsx)$/i.test(r.path)?'下载':'打开 ↗'):'访问来源','btn mini')}${r.path&&/\.(md|tex|py|json)$/i.test(r.path)?'<a class="ghost mini" href="'+url(r.path)+'?download=1">下载原件</a>':''}${r.checked?'<small>'+esc(r.checked)+' 核查</small>':''}</div></div>`).join('')+'</div>').join('');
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
 gitSkills.forEach(s=>add('Skill',s.title,'skills/git:'+s.id,[s.group,s.desc,s.id,s.repo].join(' ')));
 D.methods.forEach(m=>add('算法',m.title,'methods/'+m.id,[m.tags,m.keywords,m.plain,m.id,m.theory?.title].join(' ')));
 D.cases.forEach(c=>add('赛题',c.id+' · '+(c.name||c.title),'read/'+c.id,[c.title,c.tags,c.hint,D.guides?.[c.id]?.title].join(' ')));
 atlas.items().forEach(c=>add('图表',c.name,'figures/'+c.id,c.use));
 add('图表','GitHub 绘图资源','figures/resources','科研绘图技能与开源工具');
 [...D.docs,...D.resources].forEach(r=>add(r.group,r.title,'',[r.note,r.tags,r.purpose].join(' '),r.path||r.url));
 [...D.papers].sort((a,b)=>Number(!!b.features)-Number(!!a.features)).forEach(p=>add(p.features?'原稿':'奖项',p.id+' · '+paperName(p),'papers/'+p.id,[p.year+p.problem,p.team,p.award,p.topic_zh,p.features?.methods].join(' ')));
 return entries;
}
let indexItems=[];
function searchNow(){
 const raw=$('#q').value.trim().toLowerCase(),words=raw.split(/\s+/);
 const arr=indexItems.filter(x=>words.every(w=>x.text.includes(w))).sort((a,b)=>Number(b.t.toLowerCase().includes(raw))-Number(a.t.toLowerCase().includes(raw)));
 $('#hits').innerHTML=(arr.length?'<small>'+(raw?'共 '+arr.length+' 条，最多显示前 60 条':'前往功能')+'</small>':blank())+arr.slice(0,raw?60:13).map(x=>'<div class="line">'+stamp(x.kind,'tag')+'<div class="fill">'+(x.path?link(x.path,x.t):go(x.route,x.t))+'</div></div>').join('');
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
  if(key==='job'){
   if(activeJob?.id!==arg){
    main.innerHTML='<div class="loading">正在打开记录…</div>';
    const item=await get('/api/history/'+encodeURIComponent(arg));if(token!==pageToken)return;activeJob=item;
   }
   navHighlight(parentArea(activeJob.type));html=resultsPage(activeJob);
  }else if(key==='home')html=homePage();
  else if(key==='skills'||key==='kit'){
   main.innerHTML='<div class="loading">正在读取工具和材料…</div>';
   html=await taskKit.page(key,arg);if(token!==pageToken)return;
  }
  else if(key==='read'){navHighlight('archive');html=directStory(arg)}
  else if(['methods','archive','types'].includes(key))html=studyPage(key,arg);
  else if(key==='figures'&&arg.startsWith('winners')){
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
  if(arg&&['methods','types','job'].includes(key))html='<div class="buttons">'+taskKit.addButton(({methods:'method:',types:'type:',job:'job:'})[key]+arg)+go('kit','查看任务包 →')+'</div>'+html;
  main.innerHTML=html;
  if(key==='skills'||key==='kit')taskKit.bind();
  if(['methods','archive','types'].includes(key))await studyInit(key,arg);
  if(key==='figures')arg.startsWith('winners')?paperFigures.bind():atlas.bind();
  if(key==='lab')await studioInit(key,arg);
  if(['papers','review','layout','edit'].includes(key))paperInit(key,arg);
  if(key==='expressions')phraseUI.bind();
  if(key==='resources'){$$('#rQuery,#rPlace,#rGroup').forEach(f=>f.oninput=listResources);listResources()}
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
 $('#menu').onclick=()=>$('#rail').classList.toggle('open');
 $('#searchOpen').insertAdjacentHTML('afterbegin',ico('search'));$('#historyLink').innerHTML=ico('history')+'<span>工作记录</span>';
 $('#searchOpen').setAttribute('aria-label','搜索');$('#historyLink').setAttribute('aria-label','工作记录');
 try{
  [D,historyList]=await Promise.all([get('/api/catalog'),get('/api/history')]);
  get('/api/models').then(list=>{modelNames=list;$$('select[name=model]').forEach(el=>{if(!el.value){const wrap=document.createElement('div');wrap.innerHTML=models();el.innerHTML=wrap.firstChild.innerHTML}})}).catch(()=>{});
  taskKit.init();indexItems=buildSearch();$('#q').oninput=searchNow;$('#searchOpen').onclick=openSearch;
  document.addEventListener('keydown',e=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();openSearch()}if(e.key==='Escape')$('#rail').classList.remove('open');if(e.target.id==='q'&&e.key==='Enter')$('#hits a')?.click()});
  window.addEventListener('hashchange',route);await route();
 }catch(e){$('#main').innerHTML='<div class="error">资料库打开失败。'+esc(e.message)+'</div>';console.error(e)}
}
boot();
