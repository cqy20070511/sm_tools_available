'use strict';
D=JSON.parse($('#contents').textContent);
let term='',focusGroup='',mode='methods';
const topical=['regression','simulated_annealing','ga','ahp','entropy','topsis'];
const normalized=s=>s.toLowerCase().replace(/[\s–_\-]/g,'');
function renderList(){
 const m=mode==='methods',q=normalized(term),list=m?D.methods:D.cases;
 const rows=list.filter(v=>{
  const group=m?v.group:String(v.year);
  if(focusGroup&&focusGroup!==group)return false;
  return !q||normalized(m?[v.id,v.title,v.group,v.keywords,v.theory.title,v.theory.idea,...v.theory.steps.map(x=>x.title)].join(' '):[v.id,v.title,v.name,v.guide.title,v.guide.lead,v.guide.route].join(' ')).includes(q);
 });
 $('#count').textContent=rows.length+' / '+list.length+' 篇';
 $('#shelf').innerHTML=rows.map(v=>go((m?'methods/':'read/')+v.id,'','shelflink card pick').replace('</a>',
   '<div class="eyebrow">'+esc(m?v.group+(topical.includes(v.id)?'　·　互动演算':''):v.id+'　·　'+v.contest)+'</div><h3>'+esc(m?v.title:v.name||v.title)+'</h3><p>'+esc((m?v.theory:v.guide).title)+'</p></a>')).join('')||blank();
}
function index(){
 const m=mode==='methods',groups=[...new Set((m?D.methods:D.cases).map(v=>m?v.group:String(v.year)))];
 $('#main').innerHTML=heading(m?'从一个名字读懂算法':'把一道题从头讲清楚',m?'从变量与假设出发，逐步推到求解结果。每讲附中英文方法段落，算例可按需展开。':'先看谁遇到什么困难，再读每一步得到什么，最后看如何交付。题面要求请核对出处。')+
 '<div class="bar"><input id="lookup" type="search" aria-label="搜索目录" placeholder="'+(m?'搜索算法名或英文缩写':'输入年份、题号、关键词')+'" value="'+esc(term)+'"><select id="filter" aria-label="分类">'+opt('',m?'全部分类':'全部年份')+groups.map(g=>opt(g,g,g===focusGroup)).join('')+'</select>'+btn('重置','reset')+'<small id="count" role="status"></small></div>'+
 '<div class="chips" id="shortcuts">'+(m?topical.map(id=>go('methods/'+id,D.methods.find(v=>v.id===id).title,'pill')):['2026A','2026C','2025C','2024C','2024D'].map(id=>go('read/'+id,id+' · '+D.cases.find(o=>o.id===id).name,'pill'))).join('')+'</div><div class="cards" id="shelf"></div>';
 $('#lookup').oninput=e=>{term=e.target.value;renderList()};
 $('#filter').onchange=e=>{focusGroup=e.target.value;renderList()};
 renderList();
}
act.reset=()=>{term=focusGroup='';index()};
function navigate(){
 const [section,id]=(location.hash.slice(1)||'methods').split('/'),next=section==='read'?'read':'methods';
 if(next!==mode){term='';focusGroup='';mode=next}
 window.scrollTo(0,0);
 $$('#bookhead a').forEach(a=>a.classList.toggle('active',a.hash==='#'+mode));
 const target=(mode==='methods'?D.methods:D.cases).find(x=>x.id===id);
 if(!target){index();return}
 if(mode==='methods'){
  const examples=D.cases.filter(c=>c.guide.parts.some(p=>p.method===id));
  const related=examples.map(c=>go('read/'+c.id,c.id+' · '+c.guide.title,'line')).join('');
  const nearby=D.methods.filter(m=>m.id!==id&&m.group===target.group).map(m=>go('methods/'+m.id,m.title,'pill')).join('');
  $('#main').innerHTML=lectureUI.render(target,target.group,'',related,nearby);
  lectureUI.bind();
 }else{
  $('#main').innerHTML='<div class="storyPage"><div class="head title">'+go('read','← 历年赛题')+stamp(target.id+'　'+target.contest)+'<div class="buttons">'+link(target.official||target.url,'核对原题（联网）')+btn('打印 / PDF','lessonPrint')+'</div></div>'+readingGuide(target.guide,target.id,null,true)+'</div>';
 }
}
document.addEventListener('click',e=>{
 const b=e.target.closest('[data-act]'),anchor=e.target.closest('a');
 if(anchor?.hash===location.hash&&!anchor.target){e.preventDefault();navigate()}
 if(b&&act[b.dataset.act])act[b.dataset.act](b.dataset.value??'',b);
});
window.addEventListener('hashchange',navigate);
navigate();
