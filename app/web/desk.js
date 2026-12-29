'use strict';
const desk=(()=>{
 const icons={
  collapse:'M4 4h16v16H4z M9 4v16 M15 9l-3 3 3 3',next:'M9 6l6 6-6 6',
  open:'M5 19L19 5M6 5h13v13',star:'M12 2l3 6.4 7 1-5 5 .99 7-6-3.3-6.2 3.3 1.1-7-5-5 7.1-1z',
  tune:'M3 7h5m4 0h9M3 17h10m4 0h4M8 5h4v4H8zM13 15h4v4h-4z',
  plus:'M5 12h14M12 5v14',file:'M6 3h8l5 5v13H5V3zM14 3v6h5M9 13h6M9 17h4',
  box:'M3 7l9-4 9 4v10l-9 4-9-4zM3 7l9 4 9-4M12 11v10M8 5l9 4',
  rail:'M3 5h18M3 12h18M3 19h18'
 };
 const icon=k=>icons[k]?`<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="${icons[k]}"/></svg>`:ico(k);
 const read=(key,d)=>{try{return JSON.parse(localStorage.getItem('desk.'+key))??d}catch{return d}};
 const save=(k,v)=>{try{localStorage.setItem('desk.'+k,JSON.stringify(v))}catch{toast('无法保存浏览器偏好')}};
 const favorites=new Set(read('stars',[]));
 let tab='cases',year='',tools=read('tools',['methods','skills','figures','papers']);
 const categories={cases:'历年真题',methods:'算法',papers:'论文',star:'收藏'};
 const hues=['#3b60bb','#bc602c','#15836e','#7955af'];
 const art=[];
 // Parametric line drawings, rendered at the width of each shortcut.
 function cover(index){
  if(art[index])return art[index];
  let shapes='';
  const {sin,cos,PI,exp,hypot}=Math,tau=PI*2;
  function line(points,width=1,opacity=1,fill='none'){
   const d=points.map(([x,y])=>x.toFixed(1)+' '+y.toFixed(1)).join('L');
   shapes+=`<path d="M${d}" stroke-width="${width}" opacity="${opacity}" fill="${fill}"/>`;
  }
  function curve(n,fn,...args){line(Array.from({length:n+1},(_,i)=>fn(i/n)),...args)}
  if(index===0){
   const point=(u,v)=>[150+112*u+44*v,81+18*u+42*v-66*exp(-3.1*((u-.16)**2+(v+.1)**2))+21*sin(u*4+v*2)];
   for(let i=0;i<38;i++)curve(80,t=>point(t*2-1,i/18.5-1),.88,.95);
   for(let i=0;i<46;i++)curve(60,t=>point(i/22.5-1,t*2-1),.65,.65);
  }else if(index===1){
   for(let i=0;i<10;i++){
    const t=i/9,a=t*.96-.48,points=[[1,1],[-1,1],[-1,-1],[1,-1],[1,1]].map(([x,y])=>[150+77*(x*cos(a)-y*sin(a)),101-t*72+28*(x*sin(a)+y*cos(a))]);
    line(points,1.1,1,'#fff4e428');
    for(let j=1;j<12;j++)curve(1,u=>[0,1].map(k=>(points[0][k]*(1-u)+points[1][k]*u)*(1-j/12)+(points[3][k]*(1-u)+points[2][k]*u)*j/12),.65,.38);
   }
  }else if(index===2){
   for(let i=0;i<36;i++)curve(160,t=>{
    const a=t*tau,r=8+i*4.7+sin(a*3+i*.11)*i*.77+cos(a*4-.6)*i*.45;
    return [147+cos(a)*r*1.1,63+sin(a)*r*.61-cos(a)*r*.23];
   },i%5===0?1.55:.8,.9);
  }else{
   for(let i=0;i<46;i++)curve(170,t=>{
    const a=t*tau,b=i/46*tau,r=77+30*cos(a*3+b);
    return [150+1.15*r*cos(a),62+.47*r*sin(a)+23*sin(3*a+b)-20*cos(a)];
   },.85,.82);
  }
  return art[index]=`<svg viewBox="0 0 300 130" preserveAspectRatio="xMidYMid slice" aria-hidden="true" style="stroke:${hues[index]}" stroke-linejoin="round" fill="none">${shapes}</svg>`;
 }
 function home(){
  const kit=taskKit.summary();
  const links=['expressions','review','layout','edit'];
  const actions=tools.map((k,i)=>`<a class="shortcut" href="#${k}"><div class="print p${i}">${cover(i)}</div><span>${ico(k)}${areas[k]}${icon('open')}</span></a>`).join('');
  const chosen=kit.names.slice(0,4).map(t=>`<div class="chosenItem">${icon('file')}<span>${esc(t)}</span></div>`).join('');
  return `<div class="workhead"><h1>工作台</h1><button class="quiet" data-act="deskEdit">${icon('tune')}自定义快捷入口</button></div>
   <div class="shortcuts">${actions}</div>
   <div class="workbody"><section class="shelf"><div class="shelfBar"><div class="shelfTabs">${Object.entries(categories).map(([k,t])=>`<button data-act="deskTab" data-value="${k}" aria-pressed="${k===tab}">${k==='star'?icon('star'):''}${t}</button>`).join('')}</div><span id="shelfSelect"></span></div><div id="shelfList"></div></section>
   <aside class="utilities"><div class="parcel"><div class="parcelTitle">${icon('box')}<strong>任务包</strong><span>${kit.count} 项</span></div>
   ${chosen||'<p>从 Skill、算法或样图中选取材料，写下需求，打包交给 Agent。</p>'}
   <a class="parcelOpen" href="#kit">${kit.count?'继续组装':'组装任务包'}${icon('arrow')}</a></div>
   <h3>研究工具</h3>${['knowledge','anatomy','acceptance'].map(k=>`<a class="utilityLink" href="#${k}">${ico(k)}${areas[k]}${icon('next')}</a>`).join('')}
   <a class="utilityLink" href="#kit/archive">${ico('archive')}研究档案${icon('next')}</a>
   <h3>论文工具</h3>${links.map(k=>`<a class="utilityLink" href="#${k}">${ico(k)}${areas[k]}${icon('next')}</a>`).join('')}
   ${historyList.length?`<h3>最近记录</h3>${historyLines(historyList.slice(0,3))}`:''}
   </aside></div>`;
 }
 function shelf(){
  const years=[...new Set(D.cases.map(c=>String(c.year)))].sort().reverse();
  if(!year)year=years[0];
  $('#shelfSelect').innerHTML=tab==='cases'?`<select aria-label="选择真题年份" id="deskYear">${years.map(y=>opt(y,y+' 年',year===y)).join('')}</select>`:'';
  if($('#deskYear'))$('#deskYear').onchange=e=>{year=e.target.value;shelf()};
  const cases=D.cases.map(c=>({id:'read/'+c.id,label:c.id,t:c.name||c.title,key:'archive',year:String(c.year),desc:c.contest}));
  const methods=D.methods.map(m=>({id:'methods/'+m.id,t:m.title,desc:m.template?'Python 模板':'原理讲义',key:'methods'}));
  const papers=D.papers.map(p=>({id:'papers/'+p.id,label:p.year+p.problem,t:p.title||p.topic_zh,desc:p.team,key:'papers'}));
  const skills=taskKit.items().filter(x=>x.s).map(x=>({id:x.href||'skills/'+x.id,t:x.title,desc:'Skill',key:'skills'}));
 const list=tab==='cases'?cases.filter(c=>c.year===year).reverse():tab==='methods'?methods.slice(0,7):tab==='papers'?papers.filter((p,i)=>D.papers[i].features).slice(0,7):[...cases,...methods,...papers,...skills].filter(x=>favorites.has(x.id));
  $('#shelfList').innerHTML=list.map(x=>`<div class="shelfItem">
   <a href="#${x.id}">${x.label?`<span class="caseCode">${esc(x.label)}</span>`:ico(x.key)}<strong>${esc(x.t)}</strong><span class="shelfMeta">${esc(x.desc)}</span></a>
   <button aria-label="收藏 ${esc(x.t)}" data-act="deskStar" data-value="${x.id}" aria-pressed="${favorites.has(x.id)}">${icon('star')}</button></div>`).join('')+
   (list.length?'':'<p class="emptyShelf">点击条目旁的星标，收藏真题、算法、论文或 Skill。</p>')+
   (tab==='star'?'':`<a class="seeAll" href="#${tab==='cases'?'archive/'+(list[0]?.label||''):tab}">查看全部${tab==='cases'?'真题':categories[tab]}${icon('arrow')}</a>`);
 }
 act.deskStar=(id,b)=>{
  if(favorites.has(id))favorites.delete(id);else favorites.add(id);
  save('stars',[...favorites]);b.setAttribute('aria-pressed',favorites.has(id));
  if($('#shelfList'))shelf();
  else $$('[data-act=deskStar]').filter(el=>el.dataset.value===id).forEach(el=>el.setAttribute('aria-pressed',favorites.has(id)));
 };
 act.deskTab=id=>{tab=id;$$('.shelfTabs button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.value===id));shelf()};
 act.deskEdit=()=>{
  const choices=Object.keys(areas).filter(k=>k!=='home');
  modal('自定义快捷入口',`<div class="stack">${tools.map((k,i)=>`<label>位置 ${i+1}<select class="deskChoice">${choices.map(key=>opt(key,areas[key],key===k)).join('')}</select></label>`).join('')}${btn('保存','deskApply','','primary')}</div>`);
 };
 act.deskApply=()=>{
  const next=$$('.deskChoice').map(el=>el.value);if(new Set(next).size!==4)return toast('请选择四个不同的工具');
  tools=next;save('tools',tools);closeModal();route();
 };
 function init(){
  $('#menu').innerHTML=icon('rail');
  $('#top').insertAdjacentHTML('afterbegin',`<button id="fold" aria-label="切换侧栏" data-act="deskFold">${icon('collapse')}</button>`);
  $('#search').insertAdjacentHTML('beforeend','<footer class="searchHelp">↑ ↓ 选择　 Enter 打开　 Esc 关闭</footer>');
  if(read('fold',false))$('#shell').classList.add('folded');
  $('#parcelLink').insertAdjacentHTML('afterbegin',icon('box'));
 }
 act.deskFold=()=>save('fold',$('#shell').classList.toggle('folded'));
 function star(id,title){return `<button class="deskStar" title="收藏" aria-label="收藏 ${esc(title)}" data-act="deskStar" data-value="${esc(id)}" aria-pressed="${favorites.has(id)}">${icon('star')}</button>`}
 return {init,home,shelf,icon,star};
})();
