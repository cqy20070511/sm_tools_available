'use strict';
// The index is tiny. Only decode the portable bundles on inspection or export.
const workflows=(()=>{
 const encode=new TextEncoder(),decode=new TextDecoder();
 const pendingFocus=new Map();
 const byName=name=>workSkills.find(s=>s.id===name);
 const id=s=>'doc:'+s.folder+'/SKILL.md';
 const route=s=>'skills/'+s.id;
 const content=(k,v)=>k.endsWith('.pdf')?Uint8Array.from(atob(v),x=>x.charCodeAt(0)):encode.encode(v);
 const kinds={references:'参考资料',assets:'模板与样例',scripts:'脚本与依赖',agents:'界面信息'};
 const display=(name)=>kinds[name.split('/')[0]]||'指令';
 const size=n=>n<1024?n+' B':(n/1024).toFixed(1)+' KB';
 let pending;
 async function data(s){
  pending??=(async()=>{
   const resp=await fetch('/web/workpayload.js');
   if(!resp.ok)throw Error('Skill 配套文件暂不可用，请检查工作台构建。');
   const buf=Uint8Array.from(atob(JSON.parse((await resp.text()).trim().replace(/;$/,''))),x=>x.charCodeAt(0));
   return new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).json();
  })();
  try{
   const d=(await pending)[s.id];
   if(!d||d.version!==s.version||s.files.some(([name,n])=>typeof d.files[name]!=='string'||content(name,d.files[name]).length!==n))throw Error('Skill 版本与目录不一致，请刷新后重试。');
   return d.files;
  }catch(err){pending=null;throw err}
 }
 async function files(s,custom=''){
  const d=await data(s);
  return s.files.map(([key])=>[s.id+'/'+key,content(key,key==='SKILL.md'&&custom?custom:d[key])]);
 }
 function register(item){
  for(const s of workSkills)item(id(s),'工作台 Skill',s.title,s.desc,{s,href:route(s),work:true,path:s.folder+'/SKILL.md'});
 }
 function summary(s){
  return ['references','scripts','assets'].map(dir=>kinds[dir]+' '+s.files.filter(([k])=>k.startsWith(dir+'/')).length).join('　·　');
 }
 function fileList(s){
  return '<div class="wfFiles">'+Object.entries(kinds).map(([dir,label])=>{
   const rows=s.files.filter(([k])=>k.startsWith(dir+'/'));
   return !rows.length?'':'<div><strong>'+label+'</strong>'+rows.map(([k,n])=>`<button data-act="wfFile" data-value="${s.id}|${esc(k)}" title="${k.endsWith('.pdf')?'下载':'预览'} ${esc(k)}" ><span>${esc(k.slice(dir.length+1))}</span><small>${size(n)} ${k.endsWith('.pdf')?'下载 ↓':'↗'}</small></button>`).join('')+'</div>';
  }).join('')+'</div>';
 }
 function example(s,text){
  return `<details class="wfExample"><summary>查看效果样例</summary><pre>${esc(text)}</pre></details>`;
 }
 function focus(s){
  const selected=pendingFocus.get(s.id)||taskKit.focus(id(s));
  return s.focus.length?`<fieldset class="wfFocus"><legend>关注重点 <small>可多选，加入时随包交给 Agent</small></legend>${s.focus.map(f=>`<label><input type="checkbox" value="${esc(f)}" ${selected.includes(f)?'checked':''}>${esc(f)}</label>`).join('')}</fieldset>`:'';
 }
 const picked=()=>$$('.wfFocus input:checked').map(t=>t.value);
 function add(s,b){
  const hasFocus=!!b.closest('[data-work]')&&s.focus.length;
  taskKit.attach({ids:[id(s)]});
  if(hasFocus){taskKit.focus(id(s),picked());pendingFocus.delete(s.id);toast('已将完整 Skill 和当前关注重点加入任务包')}
  sync();
 }
 function selected(s){
  return $('[data-work]')?.dataset.work===s.id?picked():taskKit.focus(id(s));
 }
 function sync(){
  for(const b of $$('[data-act=wfAdd]')){
   const s=byName(b.dataset.value);
   const chosen=taskKit.has(id(s));
   const changed=chosen&&b.closest('[data-work]')&&s.focus.length&&JSON.stringify(picked())!==JSON.stringify(taskKit.focus(id(s)));
   b.textContent=changed?'更新任务包重点':chosen?'已加入任务包 ✓':'＋ 整套加入任务包';
  }
 }
 act.wfAdd=(key,b)=>add(byName(key),b);
 act.wfFile=async val=>{
  const [key,k]=val.split('|'),s=byName(key),body=(await data(s))[k];
  if(k.endsWith('.pdf'))return act.wfDownload(val);
  if(typeof body!=='string')throw Error('未找到配套文件');
  const cut=body.length>70000;
  modal(k,`<div class="stack"><div class="buttons">${btn('下载此文件','wfDownload',val,'primary mini')+btn('复制全部','wfCopyFile',val,'btn mini')}</div><small>${esc(s.title)} · ${display(k)}　${cut?'仅预览开头，下载及复制可获取全文。':''}</small><pre class="wfPre">${esc(body.slice(0,70000))}</pre></div>`)
 };
 act.wfCopyFile=async val=>{const [key,k]=val.split('|');await copy((await data(byName(key)))[k])};
 act.wfDownload=async val=>{
  const [key,k]=val.split('|');
  atlas.download(new Blob([content(k,(await data(byName(key)))[k])],{type:'application/octet-stream'}),k.split('/').at(-1));
 };
 act.wfSample=async key=>{
  const s=byName(key),body=await data(s);
  modal(s.title+' · 效果样例','<pre class="wfPre">'+esc(body['references/example.md'])+'</pre>'+go(route(s),'阅读完整 Skill 与配套资料 →'));
 };

 act.wfOpen=key=>{const s=byName(key);modal(s.title+' · 随包文件',fileList(s))};
 function controls(s){
  return `<div class="buttons wfButtons">${btn('＋ 整套加入任务包','wfAdd',s.id,'primary')+btn('下载完整 ZIP','skZip',id(s))+go('kit','查看任务包 →')}</div>`;
 }
 function panel(s){
  return `<section class="wfMain" data-work="${s.id}"><div class="wfHead"><div><span class="wfTag">交给自己的 Agent</span><b>${s.count} 个文件</b></div>
   <div class="buttons">${desk.star(route(s),s.title)+go(route(s),'查看与编辑 Skill ↗','btn mini')}</div></div>
   <p>${esc(s.desc)}</p>
   <dl><dt>建议另附</dt><dd>${esc(s.need)}</dd><dt>交付成果</dt><dd>${esc(s.deliver)}</dd></dl>
   ${focus(s)}
   <div class="wfLinks">${btn(summary(s)+'　↗','wfOpen',s.id,'ghost mini')+btn('效果样例 ↗','wfSample',s.id,'ghost mini')}</div>
   ${controls(s)}<small>可先取走整套工具，再把具体需求和文件交给 Agent。无需在这里上传。</small></section>`;
 }
 function detail(s,items){
  const raw=decode.decode(items.find(([k])=>k===s.id+'/SKILL.md')[1]);
  const sample=decode.decode(items.find(([k])=>k.endsWith('/references/example.md'))[1]);
  return `<div class="at-nav">${go('skills','← Skill 中心')+go('kit','任务组装器 →','btn')}</div>
  <div class="wfDetail" data-work="${s.id}"><section><div class="wfHead"><h1>${esc(s.title)}</h1>${desk.star(route(s),s.title)}</div><small>${esc(s.group)}　/　${s.id}</small><p>${esc(s.desc)}</p>
  <dl><dt>建议另附</dt><dd>${esc(s.need)}</dd><dt>交付成果</dt><dd>${esc(s.deliver)}</dd><dt>验收依据</dt><dd>${esc(s.check)}</dd></dl>
  ${focus(s)}${controls(s)}${example(s,sample)}<div class="wfGroup">随包文件 · ${s.count} <small>点击文件名预览</small></div>${fileList(s)}
  </section><section class="wfEditor"><div class="wfHead"><b>SKILL.md</b><div class="buttons">${btn('复制正文','skCopy','','btn mini')+btn('恢复原版','wfReset',s.id,'ghost mini')}</div></div>
  <textarea id="skRaw" aria-label="编辑 Skill 正文" spellcheck="false">${esc(raw)}</textarea>
  <small id="wfStatus" role="status">${taskKit.override(id(s))?'已使用本机自定义版本':'编辑后自动保存到当前浏览器'}。下载和组装均包含当前版本，复制仅含正文。请保留相对路径。</small>
  <small>请在执行前检查脚本及依赖。样例文件只供练习。</small></section></div>`;
 }
 act.wfReset=async key=>{
  const s=byName(key),raw=$('#skRaw');
  if(raw&&(!taskKit.override(id(s))||confirm('用内置版本替换本机保存的 Skill 正文？'))){
   raw.value=(await data(s))['SKILL.md'];taskKit.override(id(s),'');
   $('#wfStatus').textContent='已恢复内置版本，下载和组装同步更新。';
  }
 };
 act.wfPeers=()=>{
  const ids=$$('.cohort:checked').map(el=>'paper:'+el.value);
  if(!ids.length)return toast('请先勾选要比较的参照论文。');
  const papers=taskKit.items().filter(x=>ids.includes(x.id));
  const local=papers.filter(x=>x.path).length;
  if(confirm('另附 '+local+' 份原稿和 '+(papers.length-local)+' 条来源索引？请先确认原稿的使用范围。'))taskKit.attach({ids});
 };
 function mount(key,arg){
  const root=$('#main');
  const s=key==='kit'?byName('mcm-handoff'):workSkills.find(t=>t.routes.includes(key));
  if(key==='kit')pendingFocus.clear();
  if(s){
   const top=root.querySelector(':scope > .title');
   if(s.focus.length){
    const tail=`<div class="wfLine"><span>可选工具</span>${({review:'草稿初查与版本比对',edit:'措辞检查与修改预览',layout:'PDF 页面预检',acceptance:'文件复算与验收记录'})[key]}</div>`;
    (top||root).insertAdjacentHTML(top?'afterend':'afterbegin',panel(s)+tail);

    if(key==='review'){
     const parent=$('#peerState')?.closest('details');
     if(parent)parent.insertAdjacentHTML('beforeend',btn('将勾选的参照论文另附到任务包','wfPeers','','btn mini'));
     const spot=$('.wfMain .wfLinks');
     if(spot)spot.insertAdjacentHTML('beforeend',go('papers','选参照论文 →','ghost mini'));
    }
   }else{
    const row=`<div class="wfStrip"><div>${ico('skills')}${go(route(s),esc(s.title)+' Skill ↗')}<small>${s.count} 个文件</small></div><div class="buttons">${taskKit.addButton(id(s))+btn('下载完整包','skZip',id(s),'ghost mini')}</div></div>`;
    if(key==='kit')$('#archivePane')?.insertAdjacentHTML('afterbegin',row);
    else if(top)top.insertAdjacentHTML('afterend',row);
    else root.insertAdjacentHTML('afterbegin',row);
   }
  }
  const editor=$('.wfDetail');
  for(const box of $$('.wfFocus input'))box.onchange=()=>{
   const key=box.closest('[data-work]').dataset.work;
   pendingFocus.set(key,picked());
   sync();
  };
  if(editor){
   const s=byName(editor.dataset.work),raw=$('#skRaw');
   raw.oninput=()=>{
    if(!raw.value.trim()||raw.value.length>120000){
     $('#wfStatus').textContent='请填写有效的 Skill 正文，最多 120,000 字。任务包和下载将保留上次有效的版本。';
     return;
    }
    const ok=taskKit.override(id(s),raw.value);
    $('#wfStatus').textContent=ok?'已保存本机版本。加入任务包和下载均使用当前正文。':'正文为空、过长或无法保存。请修正后再导出，已保存的上一版仍可用。';
   };
  }
  sync();
 }
 return {id,route,files,register,summary,detail,mount,byName,sync,selected};
})();
