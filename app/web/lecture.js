'use strict';
const lectureUI=(()=>{
 let current,observer;
 function formula(tex,display=false){
  tex=tex.trim().replace(/^\$\$?|\$\$?$/g,'');
  try{return katex.renderToString(tex,{displayMode:display,trust:false,strict:'ignore',throwOnError:true,maxExpand:600,maxSize:20})}
  catch{return '<code>'+esc(tex)+'</code>'}
 }
 const inline=text=>String(text??'').split(/\$([^$\n]+)\$/g).map((s,i)=>i%2?formula(s):esc(s)).join('');
 const prose=text=>String(text??'').trim().split(/\n+/).map(s=>'<p>'+inline(s)+'</p>').join('');
 const equations=q=>q.steps.flatMap(s=>s.blocks.filter(x=>x.math).map(x=>x.math));
 const display=math=>'$$\n'+math+'\n$$';
 const bundle=q=>equations(q).map(x=>'\\[\n'+x+'\n\\]').join('\n\n');
 function lectureText(m){
  const q=m.theory;
  return ['# '+m.title,'## '+q.title,q.idea,'### 变量与记号',q.symbols,...q.steps.flatMap((t,i)=>['## '+(i+1)+'. '+t.title,...t.blocks.map(x=>x.math?display(x.math):x.text)]),
   '## 验证与适用边界',q.check,'## 写作前向建模同学核实',...q.ask.map(x=>'- '+x),'## 中文方法段落',q.cn,'## Methods',q.en,'## 参考资料',...m.sources].join('\n\n')+'\n';
 }
 const nav=(id,title,n='')=>`<button type="button" data-act="lessonJump" data-value="${id}"><small>${esc(n)}</small>${inline(title)}</button>`;
 const share=(tag,title)=>btn(title,'lessonCopy',tag,'ghost mini');
 const pad=i=>String(i).padStart(2,'0');
 function worked(m){
  const a=m.lecture;
  return `<div class="workedNote">本节使用单独的演示条件和记号。</div><h3>${inline(a.title)}</h3>${prose(a.story)+prose(a.setup)}
   ${a.steps.map((s,i)=>`<h4>${i+1}. ${inline(s.title)}</h4><div class="equation">${formula(s.math,true)}</div>`).join('')}
   ${prose(a.example)}
   ${typeof liveLesson==='function'?liveLesson(m.id):''}`;
 }
 function render(m,category,trial='',related='',nearby=''){
  current=m;
  const q=m.theory;
  const links=q.steps.map((item,n)=>nav('math'+n,item.title,pad(n+1))).join('');
  const count=equations(q).length;
  let index=0;
  const steps=q.steps.map((s,i)=>`<section class="lessonStep" id="ls-math${i}"><h3><em>${pad(i+1)}</em>${inline(s.title)}</h3>
   ${s.blocks.map(x=>x.math?`<div class="chalk"><div class="equation">${formula(x.math,true)}</div><div class="eqTools"><span>式 (${index+1})</span>${share(index++,'复制 LaTeX')}</div></div>`:prose(x.text)).join('')}</section>`).join('');
  const source=m.sources.map((a,i)=>link(a,(i+1)+'　'+new URL(a).hostname,'lessonSource')).join('');
  return `<div class="lessonFrame">
   <div class="st-breadcrumb">${go('methods','← 算法目录')}<span> / </span>${esc(category)}</div>
   <div class="title"><h1>${esc(m.title)}</h1><div class="buttons">${btn('论文写法','lessonJump','write','primary')+btn('复制全部公式','lessonCopy','all')+btn('导出讲义','lessonSave')+btn('打印 / PDF','lessonPrint','','ghost')+(trial?btn('运行模板','lessonJump','trial','btn'):'')}</div></div>
   <div class="lessonGrid">
    <article class="card lessonBody">
     <div id="ls-intro"><div class="eyebrow">算法原理　/　${q.steps.length} 节推导　/　${count} 组公式</div>
      <h2>${inline(q.title)}</h2><div class="lessonStart">${prose(q.idea)}</div>
      <div class="lessonSetup" id="ls-symbols"><h4>变量与记号</h4>${prose(q.symbols)}</div>
      <details class="compactNav"><summary>本讲目录</summary>${links+nav('check','验证与适用边界')+nav('write','论文写法')+nav('answer','选读算例')}</details>
     </div>
     ${steps}
     <section id="ls-check" class="limits"><h3>验证与适用边界</h3>${prose(q.check)}</section>
     <section id="ls-write" class="lessonWrite">
      <h2>如何把这段推理写进论文</h2>
      <p class="lessonHint">请先向建模同学核实下面几项。写作时把符号对应到本题的变量和单位，只保留实际采用的步骤。</p>
      <div class="askList">${q.ask.map((t,i)=>`<label><input type="checkbox" data-ask="${i}"><span>${inline(t)}</span></label>`).join('')}</div>
      <div class="head"><h4>中文方法段落</h4>${share('cn','复制中文')}</div>${prose(q.cn)}
      <div class="head"><h4>Methods</h4>${share('en','复制英文')}</div><div class="en" lang="en">${prose(q.en)}</div>
     </section>
     <details id="ls-answer" class="worked"><summary>选读算例　·　${inline(m.lecture.title)}</summary><div id="ls-example"></div></details>
     <section id="ls-ref"><h3>继续查证</h3><div class="stack">${source}</div>
     ${nearby?'<div class="chips lessonShortcuts">'+nearby+'</div>':''}
     ${related?'<details class="lessonShortcuts"><summary>相关真题</summary>'+related+'</details>':''}</section>
    </article>
    <aside class="card lessonNav"><b>本讲目录</b>${nav('intro','核心原理')+nav('symbols','变量与记号')+links+nav('check','验证与适用边界')+nav('write','中英文论文写法')+nav('answer','选读算例')+nav('ref','参考来源')+(trial?nav('trial','动手试算'):'')}</aside>
   </div>
   ${trial?'<details id="ls-trial" class="card"><summary>动手试算　·　展开运行模板</summary><p class="sub">模板附独立的输入参数，请先核对单位与约束。</p>'+trial+'</details>':''}
  </div>`;
 }
 act.lessonJump=id=>{
  const el=$('#ls-'+id);if(!el)return;
  if(el.tagName==='DETAILS')el.open=true;
  el.scrollIntoView({behavior:'smooth',block:'start'});
 };
 act.lessonCopy=id=>copy(id==='all'?bundle(current.theory):['cn','en'].includes(id)?current.theory[id]:equations(current.theory)[Number(id)]);
 act.lessonSave=()=>{
  const blob=new Blob([lectureText(current)],{type:'text/markdown;charset=utf-8'});
  const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=current.title.replace(/[\\/:*?"<>|]/g,'-')+'-原理与推导.md';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000);
 };
 act.lessonPrint=()=>window.print();
 const token=t=>'principles-'+current.id+'-'+t.dataset.ask;
 document.addEventListener('change',e=>{
  try{if(e.target.matches('input[data-ask]'))localStorage.setItem(token(e.target),e.target.checked?'y':'n')}catch{}
 });
 function fit(){
  $$('.lessonBody .equation').forEach(box=>{
   const child=box.querySelector('.katex-display');
   if(!child||!box.clientWidth)return;
   box.style.fontSize='';
   if(child.scrollWidth>box.clientWidth-10)box.style.fontSize=Math.max(75,97*(box.clientWidth-10)/child.scrollWidth)+'%';
  });
 }
 function bind(){
  if(!current)return;
  try{$$('input[data-ask]').forEach(t=>t.checked=localStorage.getItem(token(t))==='y')}catch{}
  const m=current,slot=$('#ls-example'),extra=$('#ls-answer');
  extra.addEventListener('toggle',()=>{
   if(extra.open&&!slot.children.length){slot.innerHTML=worked(m);fit()}
  });
  fit();
  document.fonts?.ready.then(fit);
  observer?.disconnect();
  if('IntersectionObserver' in window){
   observer=new IntersectionObserver(entries=>{
    const active=entries.filter(x=>x.isIntersecting).sort((a,b)=>a.boundingClientRect.top-b.boundingClientRect.top)[0];
    if(!active)return;
    for(const el of $$('.lessonNav button'))el.classList.toggle('current',active.target.id==='ls-'+el.dataset.value);
   },{rootMargin:'-15% 0px -66% 0px'});
   $$('.lessonFrame [id^="ls-"]:not(#ls-example)').forEach(el=>observer.observe(el));
  }
 }
 return {render,bind,lectureText};
})();
