const paperFigures=(()=>{
 const root='library/output/figure-study/',base='figures/winners',size=36;
 let db,q='',type='',mode='',pageNo=0;
 const path=(r,file)=>url(root+'figures/'+r.kind+'/'+r.file+'/'+file);
 const info=r=>[r.id,'PDF 第 '+r.page+' 页',r.num?'Fig. '+r.num:'',r.combo?'组合版式':'',r.linkOnly?'仅原文定位':r.review?'待复核':''].filter(Boolean).join(' · ');
 async function getFile(uri){
  const res=await fetch(uri);
  if(!res.ok)throw Error('未读取到本地插图库，请使用已生成图集的本机工作台。');
  return res;
 }
 function card(r){
  const title=db.kinds[r.kind].name;
  return `<a class="at-tile" href="#${base}~${r.file}"><div class="at-thumb">${r.linkOnly?'原文查看 ↗':`<img loading="lazy" alt="${title}" src="${url(root+'thumb/'+r.file+'.jpg')}">`}</div>
  <div class="at-meta"><small>${esc(info(r))}</small><span class="at-ink">${r.colors.map(c=>`<i style="background:${c}"></i>`).join('')}</span></div>
  <h3>${title}</h3><p>${esc(db.papers[r.id].topic_zh||db.papers[r.id].award)}</p></a>`;
 }
 function render(){
  const tokens=q.trim().toLowerCase().split(/\s+/);
  const list=db.items.filter(r=>(!type||r.kind===type)&&(!mode||({main:!r.review,check:r.review&&!r.linkOnly,link:r.linkOnly,combo:r.combo})[mode])&&tokens.every(t=>r.search.includes(t)));
  const pages=Math.ceil(list.length/size);
  pageNo=Math.max(0,Math.min(pageNo,pages-1));
  const nav=`<div class="at-count"><b>${list.length} 项 · 第 ${pages?pageNo+1:0} / ${pages} 页</b><div class="buttons">${pageNo?btn('上一页','pfPage','-1'):''}${pageNo+1<pages?btn('下一页','pfPage','1'):''}</div></div>`;
  $('#pf-results').innerHTML=nav+`<div class="at-grid">${list.slice(pageNo*size,pageNo*size+size).map(card).join('')}</div>`+(pages>1?nav:'');
 }
 act.pfPage=v=>{pageNo+=Number(v);render();$('#pf-results').scrollIntoView()};
 act.pfReset=()=>{q=type=mode='';for(const id of ['q','type','mode'])$('#pf-'+id).value='';pageNo=0;render()};
 act.pfCopy=()=>copy($('#at-text').value);
 act.pfZip=async f=>{
  const r=db.items.find(x=>x.file===f);
  const files=['SKILL.md','SOURCE.txt'];if(!r.linkOnly)files.push('reference.png');
  const entries=await Promise.all(files.map(async name=>[name,new Uint8Array(await (await getFile(path(r,name))).arrayBuffer())]));
  atlas.download(atlas.pack(entries),f+'.zip');
 };
 async function page(arg){
  if(!db){
   const data=await (await getFile(url(root+'index.json'))).json();
   for(const r of data.items){
    const p=data.papers[r.id],k=data.kinds[r.kind];
    r.search=[r.file,r.title,r.kind,k.name,k.fit,p.award,p.title,p.topic_zh].join(' ').toLowerCase();
   }
   db=data;
  }
  const {items,kinds,papers}=db;
  const r=items.find(x=>x.file===arg.split('~')[1]);
  if(!r){
   const counts={};for(const x of items)counts[x.kind]=(counts[x.kind]||0)+1;
   const scanned=Object.values(papers).filter(p=>p.pages).length;
   return heading('美赛获奖论文插图',`${scanned} 篇可读全文 · ${items.filter(x=>!x.linkOnly).length} 个图块（含组合版式） · ${items.filter(x=>x.linkOnly).length} 处原文定位`,go('figures','返回科研生图','btn'))+
   `<section class="at-tools"><input id="pf-q" type="search" aria-label="搜索插图" placeholder="搜索年份、队号、题目、图注或数据特征" value="${esc(q)}">
   <div class="buttons"><select id="pf-type" aria-label="按图型筛选">${opt('','全部图型')+Object.entries(kinds).map(([k,v])=>opt(k,v.name+' · '+counts[k],type===k)).join('')}</select>
   <select id="pf-mode" aria-label="收录状态">${[['','全部状态'],['main','隐藏待复核'],['check','待复核图块'],['combo','组合版式'],['link','仅原文定位']].map(([k,v])=>opt(k,v,k===mode)).join('')}</select>
   ${btn('清空筛选','pfReset')}<a class="btn" download href="${url(root+'audit.csv')}">逐篇清单 ↓</a><a class="btn" download href="${url(root+'decisions.csv')}">筛选记录 ↓</a></div></section>
   <div class="at-note">按自动识别的图型归类，低置信度图块排在后面。图号、裁切和分类可能有误。汇编稿按文件名匹配队号，未经逐篇认证。图片仅供本机学习，使用前请核对原文授权。</div><div id="pf-results"></div>`;
  }
  const p=papers[r.id],k=kinds[r.kind],md=await (await getFile(path(r,'SKILL.md'))).text();
  const src=path(r,'reference.png'),siblings=items.filter(x=>x.id===r.id&&x!==r).sort((a,b)=>a.page-b.page);
  return `<div class="at-nav">${go(base,'← 返回筛选结果','btn')}${go('anatomy/'+r.id,'看论文结构','btn')}${paperPeek.button(r.id,r.page)}${esc(info(r))}</div>
   <div class="at-detail"><div>${r.linkOnly?'':`<a class="at-full" target="_blank" rel="noopener" href="${src}"><img alt="${k.name}" src="${src}"></a>`}
   <div class="at-panel"><small>${esc(p.award)} · ${p.access==='filename_index'?'汇编稿，按队号匹配':'作者仓库'}</small><h4>${esc(p.title||p.topic_zh)}</h4><p>${esc(r.title||'')}</p>
   <a target="_blank" rel="noopener" href="${esc(p.link)}#page=${r.page}">查看原文 · PDF 第 ${r.page} 页 ↗</a>
   ${r.linkOnly?'<div class="at-note">作者限制复制，请在原文中查看插图。下载包仅含外观说明和出处。</div>':''}</div></div>
   <section class="at-panel"><small>${esc(info(r))}</small><h1>${k.name}</h1><h4>适合什么数据</h4><p>${k.fit}</p>
   <div class="at-count"><b>外观 Skill</b>${taskKit.addButton('winner:'+r.file)}${btn('复制 Skill','pfCopy','','primary')}</div><textarea id="at-text" aria-label="外观 Skill" readonly>${esc(md)}</textarea>
   <div class="buttons">${btn(r.linkOnly?'下载 Skill 与出处':'打包图片、Skill 与出处','pfZip',r.file,'primary')}<a class="btn" download href="${path(r,'SKILL.md')}">下载 SKILL.md</a></div></section></div>
   ${siblings.length?`<h3 class="at-section">同篇其他插图 · ${siblings.length}</h3><div class="at-grid">${siblings.map(card).join('')}</div>`:''}`;
 }
 function bind(){
  if(!$('#pf-q'))return;
  for(const id of ['q','type','mode'])$('#pf-'+id).oninput=()=>{
   q=$('#pf-q').value;type=$('#pf-type').value;mode=$('#pf-mode').value;pageNo=0;render();
  };
  render();
 }
 return {page,bind};
})();
