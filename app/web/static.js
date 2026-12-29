'use strict';
// Only included by tools/build_static.py. All requests stay on this static origin.
window.MCM_STATIC=true;
const staticDesk=(()=>{
 const key='mcm-web-visits-v1';
 const max=60;
 let visits=[];
 try{
  const data=JSON.parse(localStorage.getItem(key)||'[]');
  if(Array.isArray(data))visits=data.filter(v=>v&&typeof v.title==='string'&&typeof v.time==='string'&&/^[a-z]+(?:\/[\w.~:-]+)?$/.test(v.route)).slice(0,max);
 }catch{}
 function save(){
  historyList=visits.slice();
  try{localStorage.setItem(key,JSON.stringify(visits))}catch{}
 }
 function record(section,arg){
  if(['home','job','history'].includes(section))return;
  const type=section==='read'?'archive':section;
  if(!Object.hasOwn(areas,type))return;
  const route=section+(arg?'/'+arg:'');
  if(!/^[a-z]+(?:\/[\w.~:-]+)?$/.test(route)||route.length>180)return;
  const now=new Date();
  const time=new Date(now.getTime()-now.getTimezoneOffset()*60000).toISOString().slice(0,16).replace('T',' ');
  const label=areas[type];
  const notes={
   read:()=>D.cases.find(c=>c.id===arg)?.name,
   papers:()=>paperName(byPaper(arg)||{}),
   methods:()=>D.methods.find(m=>m.id===arg)?.title,
   knowledge:()=>D.methods.find(m=>m.id===arg)?.title,
   skills:()=>[...workSkills,...gitSkills].find(s=>s.id===arg.replace(/^git:/,''))?.title,
   kit:()=>arg==='archive'?'研究档案':''
  };
  // Store only navigation labels, never the text, results or attachments of an exercise.
  const title=notes[section]?.()||$('#main h1')?.textContent.trim().slice(0,92)||label;
  visits=[{route,type,time,label,title},...visits.filter(v=>v.route!==route)].slice(0,max);
  save();
 }
 function list(){return visits.slice()}
 function clear(){visits=[];save()}
 function lines(rows){
  return rows.map(v=>`<a class="line" href="#${esc(v.route)}"><span class="iconbox">${ico(v.type)}</span><div class="fill"><h3>${esc(v.title)}</h3><small>${esc(v.time)}</small></div></a>`).join('');
 }
 async function catalog(){
  const response=await fetch('/data/catalog.json');
  if(!response.ok)throw Error('找不到静态目录，请检查发布目录是否为 deploy/site。');
  return response.json();
 }
 return {list,clear,record,lines,catalog};
})();
