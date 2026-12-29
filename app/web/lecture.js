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
const sketches={
  regression:['其余条件固定时，斜率代表什么？','移动第二个比较位置',25,95,72,'图中只沿同一条拟合线移动，第二个变量保持不变。横向差距扩大一倍，纵向的预测差也会扩大一倍。'],
  entropy:['把同一列的份额逐渐集中起来','从均分到集中',0,100,58,'各条的总份额始终为一。越集中，熵越低，这列区分对象的能力越强。最终权重还要与其他列的差异量一起计算。'],
  topsis:['向理想点靠近时，贴近度怎样变化？','沿第一项指标移动',0,100,37,'图中两项指标都已处理为越大越好。只改横坐标，观察两段距离怎样同时改变。得分越高，代表在这组参照点下越接近理想表现。'],
  pca:['转动投影轴，什么方向最能分开这些点？','投影轴角度',-90,90,0,'灰点保持不动，蓝点是它们落到轴上的位置。试着把轴转到点群伸展的方向，再转到与它垂直的方向。比较蓝点的分散程度。'],
  kmeans:['同一组点的中心应该放在哪里？','移动候选中心',0,100,76,'在一条轴上看一组固定的点。离均值越远，额外付出的平方距离越大。把候选中心移到均值，观察总和怎样变化。'],
  pso:['个人经验与群体经验指向两边时，往哪走？','增大群体经验的影响',0,100,40,'只看一个方向，令旧速度为零，固定个人吸引项与两个历史位置。改变群体吸引项的大小，观察合力何时反向。虚线对齐的是同一个起点。']
 };
 function drawIdea(id,x){
  const blue='#265ac7',gray='#8591a6',green='#087968',orange='#bb531f',dark='#273344';
  let shapes='',answer='';
  const line=(a,b,c,d,color=gray,w=1,dash='')=>{shapes+=`<line x1="${a}" y1="${b}" x2="${c}" y2="${d}" stroke="${color}" stroke-width="${w}" stroke-dasharray="${dash}"/>`};
  const dot=(a,b,color=blue,r=4)=>{shapes+=`<circle cx="${a}" cy="${b}" r="${r}" fill="${color}"/>`};
  const label=(a,b,str,color=dark,anchor='middle')=>{shapes+=`<text x="${a}" y="${b}" text-anchor="${anchor}" font-size="12" fill="${color}">${str}</text>`};
  const arrow=(a,b,c,color)=>{line(a,b,c,b,color,3);if(Math.abs(a-c)>5){for(const s of [-1,1])line(c,b,c-7*Math.sign(c-a),b+5*s,color,2)}};
  if(id==='regression'){
   const u=55+2.85*x,v=153-.38*(u-55);
   line(40,15,40,170);line(40,170,364,170);line(55,153,352,40.14,blue,2);
   line(98,136.66,u,136.66,gray,1.5,'4 3');line(u,136.66,u,v,orange,2);
   dot(98,136.66);dot(u,v);
   label(103,113,'起点');label((98+u)/2,155,'Δx₁');label(u+8,(136.66+v)/2,'Δŷ',orange,'start');
   label(210,24,'固定 x₂ 的拟合线',blue);label(365,187,'x₁');label(22,24,'ŷ');
   answer='预测差 Δŷ = β̂₁ × Δx₁，斜率不随比较位置改变。';
  }else if(id==='entropy'){
   const p=[.25+.0075*x,...Array(3).fill(.25-.0025*x)];
   p.forEach((v,i)=>{const y=32+i*39;label(32,y+4,'ABCD'[i]);line(55,y,315,y,'#e1e7ee',15);line(55,y,55+260*v,y,i?green:blue,15);label(370,y+4,Number((100*v).toFixed(2))+'%',dark,'end')});
   const e=Math.abs(p.reduce((a,v)=>v?a-v*Math.log(v):a,0)/Math.log(4));
   answer=`归一化熵 e = ${e.toFixed(3)}　差异量 1 − e = ${(1-e).toFixed(3)}`;
  }else if(id==='topsis'){
   const a=125+x*1.4;
   line(125,26,265,26,gray,1,'3 4');line(125,26,125,166);line(125,166,265,166);line(265,166,265,26,gray,1,'3 4');
   line(125,166,a,82,orange,2);line(a,82,265,26,green,2);
   dot(125,166,orange);dot(265,26,green);dot(a,82,blue,5);
   label(119,171,'最差点',orange,'end');label(274,30,'理想点',green,'start');label(a,70,'方案',blue);
   const neg=Math.hypot(x,60),pos=Math.hypot(100-x,40);
   answer=`到最差点 ${(neg/100).toFixed(2)}　到理想点 ${(pos/100).toFixed(2)}　贴近度 ${(neg/(neg+pos)).toFixed(3)}`;
  }else if(id==='pca'){
   const a=x*Math.PI/180,c=Math.cos(a),s=Math.sin(a);
   line(195-165*c,96+165*s,195+165*c,96-165*s,blue,1.4);
   let sum=0;
   for(const [u,v] of [[72,45],[66,22],[40,43],[30,10],[9,19]])for(const k of [-1,1]){
    const z=k*(u*c+v*s),px=195+z*c,py=96-z*s;
    line(195+k*u,96-k*v,px,py,gray,1,'3 3');dot(195+k*u,96-k*v,gray);dot(px,py,blue,3.5);sum+=z*z;
   }
   label(20,24,x+'°',blue,'start');answer=`这个方向保留了总方差的 ${(100*sum/(2*(72**2+45**2+66**2+22**2+40**2+43**2+30**2+10**2+9**2+19**2))).toFixed(1)}%`;
  }else if(id==='kmeans'){
   const pts=[10,25,35,55,75],center=45+3*x;
   line(45,144,345,144);line(165,63,165,161,green,1.5,'3 3');
   pts.forEach((v,i)=>{const u=45+3*v;line(u,144,u,70+i*13,gray,1,'2 4');line(u,70+i*13,center,70+i*13,blue,2);dot(u,144)});
   line(center,47,center,144,orange,2);label(center,33,'候选中心',orange);label(165,178,'组均值',green);
   answer=`平方距离和 = ${pts.reduce((s,v)=>s+(v-x)**2,0)}，其中偏离均值多出的部分 = ${5*(40-x)**2}`;
  }else{
   const dx=1.5*x;
   line(205,18,205,176,gray,1,'4 4');
   arrow(205,40,145,orange);arrow(205,94,205+dx,green);arrow(205,152,145+dx,blue);
   for(const y of [40,94,152])dot(205,y,dark,3);
   label(15,45,'个人吸引',orange,'start');label(15,99,'群体吸引',green,'start');label(15,157,'合成位移',blue,'start');
   answer=dx===60?'左右抵消，本轮位置不变。':dx>60?'合成位移向右，粒子向群体最好位置一侧移动。':'合成位移向左，粒子向个人最好位置一侧移动。';
  }
  return `<svg viewBox="0 0 390 192" aria-hidden="true">${shapes}</svg><output>${answer}</output>`;
 }
 function intuition(id){
  if(!sketches[id])return '';
  const [title,label,min,max,x,note]=sketches[id];
  return `<figure class="ideaFigure"><figcaption>${title}</figcaption><div class="ideaPlot">${drawIdea(id,x)}</div>
   <label>${label}<input id="ideaControl" type="range" min="${min}" max="${max}" value="${x}"></label><p>${note}</p><small>原理示意 · 可拖动滑块，图中数据仅供演示</small></figure>`;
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
   <div class="title"><h1>${esc(m.title)}</h1><div class="buttons">${btn('论文写法','lessonJump','write','primary')+btn('复制全部公式','lessonCopy','all')+btn('导出讲义','lessonSave')+btn('打印 / PDF','lessonPrint','','ghost')+(trial?btn(window.MCM_STATIC?'Python 模板':'运行模板','lessonJump','trial','btn'):'')}</div></div>
   <div class="lessonGrid">
    <article class="card lessonBody">
     <div id="ls-intro"><div class="eyebrow">算法原理　/　${q.steps.length} 节推导　/　${count} 组公式</div>
      <h2>${inline(q.title)}</h2><div class="lessonStart">${prose(q.idea)}</div>
      ${m.id==='tree'?'<p>本篇推导单棵决策树怎样选择分界和剪枝。算例与试算模板进一步把多棵回归树组成随机森林。森林的抽样和误差推导见「随机森林」专篇。</p>':''}
      ${intuition(m.id)}
      <details class="lessonSetup" id="ls-symbols"><summary>公式中的符号与适用条件</summary>${prose(q.symbols)}</details>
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
    <aside class="card lessonNav"><b>本讲目录</b>${nav('intro','核心原理')+nav('symbols','变量与记号')+links+nav('check','验证与适用边界')+nav('write','中英文论文写法')+nav('answer','选读算例')+nav('ref','参考来源')+(trial?nav('trial',window.MCM_STATIC?'模板与参数':'动手试算'):'')}</aside>
   </div>
   ${trial?'<details id="ls-trial" class="card"><summary>'+(window.MCM_STATIC?'Python 模板　·　查看示例结果或把参数交给 Agent':'动手试算　·　展开运行模板')+'</summary><p class="sub">模板附独立的输入参数，请先核对单位与约束。</p>'+trial+'</details>':''}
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
  const slider=$('#ideaControl');
  if(slider)slider.oninput=()=>{$('.ideaPlot').innerHTML=drawIdea(m.id,Number(slider.value))};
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
