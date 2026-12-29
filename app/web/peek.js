'use strict';
// Read text on demand from installed files. Do not put text layers in the shared index.
window.paperPeek=(()=>{
 const local=['127.0.0.1','localhost','[::1]'].includes(location.hostname);
 const pathFor=p=>p?.local_path||(local&&p?.access==='filename_index'&&D.installs?.['library/output/figure-study/papers']?'library/output/figure-study/papers/'+p.id+'.pdf':'');
 let cache;
 function button(id,page=1,query=''){
  if(!pathFor(byPaper(id)))return '';
  return btn('原文快读','peekPaper',JSON.stringify([id,page,query]),'btn mini');
 }
 async function open(id,page,query){
  const paper=byPaper(id),path=pathFor(paper);
  if(!path)return toast('未安装对应论文');
  const jump=n=>pdfJump(path,n,'原版 PDF · p.'+n);
  modal(id+' · 原文快读','<div id="peek" class="stack"><p>正在提取本地 PDF 文字层…</p>'+jump(page)+'</div>');
  const pane=$('#peek');
  let pages;
  try{
   if(cache?.id===id)pages=cache.pages;
   else{
    const res=await fetch(url(path));
    if(!res.ok||!res.headers.get('content-type')?.includes('application/pdf'))throw Error('本地未找到原稿。');
    const file=await res.blob();
    pages=await readPdfPages(file,100);
    cache={id,pages};
   }
  }catch{
   pane.innerHTML='<p>没有可用的文字预览，请查看 PDF 原页。</p>'+jump(page);
   return;
  }
  if(!pane.isConnected||!$('#modal').open)return;
  let current=Math.min(pages.length,Math.max(1,Number(page)||1));
  pane.innerHTML=`<div><h3>${esc(paperName(paper))}</h3><small>共 ${pages.totalPages} 页 · 按 PDF 文件顺序定位。文字层可能漏掉公式、图表或扫描内容，请回原版核实。</small></div>
   <div class="peekBar"><input id="peekQuery" type="search" placeholder="在全文中找英文原词或短语" aria-label="检索原文" maxlength="120">
   <select aria-label="定位页码" id="peekSelect">${pages.map((_,i)=>opt(i+1,'第 '+(i+1)+' 页',current===i+1)).join('')}</select></div>
   <div id="peekHits" class="buttons"></div><div id="peekBody" tabindex="0" lang="en"></div>
   <div class="buttons"><button class="btn mini" id="peekPrev">上一页</button><button class="btn mini" id="peekNext">下一页</button>
   <span id="peekPDF"></span><button class="btn mini" id="peekAttach">加入页码与笔记</button></div>
   <textarea id="peekNote" rows="2" maxlength="3000" aria-label="当前页阅读笔记" placeholder="记下本页值得借鉴的写法，仅将笔记和页码加入任务包。"></textarea>`;
  const find=$('#peekQuery'),body=$('#peekBody'),select=$('#peekSelect'),hits=$('#peekHits');
  const notes=new Map();
  const text=pages.map(s=>s.replace(/(\w)-\n([a-z])/g,'$1$2').replace(/(\S)\n(?=[a-z])/g,'$1 '));
  find.value=String(query||'').slice(0,120);
  function show(n){
   current=n;select.value=n;
   $('#peekPrev').disabled=n===1;$('#peekNext').disabled=n>=pages.length;
   $('#peekPDF').innerHTML=jump(n);
   $('#peekNote').value=notes.get(n)||'';
   const raw=text[n-1],term=find.value.trim().toLowerCase();
   const lower=raw.toLowerCase();
   body.replaceChildren();
   let prev=0,at=0,count=0;
   while(term&&count++<500&&(at=lower.indexOf(term,prev))>=0){
    const mark=document.createElement('mark');
    mark.textContent=raw.slice(at,at+term.length);
    body.append(raw.slice(prev,at),mark);prev=at+term.length;
   }
   body.append(raw.slice(prev));
   if(!raw)body.textContent='这一页没有可提取的文字。请用下方原版 PDF 链接查看扫描页或图表。';
   body.scrollTop=0;
   const first=body.querySelector('mark');
   if(first)body.scrollTop=first.getBoundingClientRect().top-body.getBoundingClientRect().top-65;
   hits.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',Number(b.dataset.pg)===n));
  }
  function search(move){
   const term=find.value.trim().toLowerCase();
   const list=term?text.flatMap((s,i)=>s.toLowerCase().includes(term)?[i+1]:[]):[];
   hits.innerHTML=!term?'':'<small>命中 '+list.length+' 页</small>'+list.map(n=>`<button class="pill" data-pg="${n}">p.${n}</button>`).join('');
   hits.hidden=!term;
   show(move&&list.length&&!list.includes(current)?list[0]:current);
  }
  find.oninput=()=>search(true);
  hits.onclick=e=>{if(e.target.dataset.pg)show(+e.target.dataset.pg)};
  $('#peekPrev').onclick=()=>show(current-1);
  $('#peekNext').onclick=()=>show(current+1);
  select.onchange=()=>show(+select.value);
  $('#peekNote').oninput=e=>notes.set(current,e.target.value);
  $('#peekAttach').onclick=()=>{
   const name=id+' · PDF 第 '+current+' 页';
   taskKit.attach({title:name,href:'anatomy/'+id,category:'原文定位',
    text:[name,paperName(paper),paper.award,paper.pdf_url||paper.source_url,notes.get(current)||'回原稿核查本页的论证结构。'].join('\n\n')});
   closeModal();
  };
  search(false);
 }
 act.peekPaper=s=>open(...JSON.parse(s));
 return {button};
})();
