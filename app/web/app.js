'use strict';
let D, modelNames=[], historyList=[], activeJob, toastTimer, pageToken=0;
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const act=Object.create(null);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const url=path=>'/files/'+String(path).split('/').map(encodeURIComponent).join('/');
const link=(path,label,cls='')=>{
 if(!path)return '';
 const http=/^https?:\/\//i.test(path), read=/\.(?:md|py|json|txt|tex)$/i.test(path);
 const dest=http?path:(read?url(path).replace('/files/','/read/')+(window.MCM_STATIC?'.html':''):url(path));
 return `<a class="${esc(cls)}" href="${esc(dest)}" target="_blank" rel="noopener noreferrer">${esc(label||path)}${http?' ↗':''}</a>`;
};
const btn=(label,action,value='',cls='btn')=>`<button type="button" class="${esc(cls)}" data-act="${esc(action)}" data-value="${esc(value)}">${esc(label)}</button>`;
const go=(key,label,cls='')=>`<a class="${esc(cls)}" href="#${esc(key)}">${esc(label)}</a>`;
const opt=(value,name=value,selected=false)=>`<option value="${esc(value)}"${selected?' selected':''}>${esc(name)}</option>`;
const stamp=(s,c='')=>`<span class="badge ${c}">${esc(s)}</span>`;
const metricRow=items=>'<div class="metrics">'+items.map(([a,b])=>`<div class="metric"><strong>${esc(a)}</strong><span>${esc(b)}</span></div>`).join('')+'</div>';
const heading=(a,b,actions='')=>`<div class="title"><div><h1>${esc(a)}</h1><p class="sub">${esc(b)}</p></div>${actions}</div>`;
const part=(s,more='')=>`<div class="section"><h2>${esc(s)}</h2>${more}</div>`;
const blank=s=>`<div class="empty">${esc(s||'没有匹配项，请换个关键词或筛选条件。')}</div>`;
function models(){
 return '<select name="model" aria-label="选择本机模型">'+opt('',modelNames.length?'仅运行离线分析 · 不调用生成模型':'离线分析 · 未检测到本地模型')+modelNames.slice().sort((a,b)=>a.includes('1.5b')?-1:b.includes('1.5b')?1:0).map(m=>opt(m,m.startsWith('远程 API')?'发送分析内容至 '+m:m+' · Ollama')).join('')+'</select>';
}
function modal(title,body){
 $('#modTitle').textContent=title;$('#modBody').innerHTML=body;
 const m=$('#modal');if(!m.open)m.showModal();m.scrollTop=0;
}
function closeModal(){$('#modal').close()}
act.close=closeModal;act.closeSearch=()=>$('#search').close();
function toast(s){const v=$('#toast');v.textContent=s;v.style.display='block';clearTimeout(toastTimer);toastTimer=setTimeout(()=>v.style.display='none',3200)}
async function copy(s){try{await navigator.clipboard.writeText(s);toast('已复制到剪贴板')}catch{modal('请选中后复制','<textarea readonly rows="9">'+esc(s)+'</textarea>');$('#modBody textarea').select()}}
async function get(path,init){
 if(window.MCM_STATIC && (path.startsWith('/api/')||init?.method==='POST'))throw Error('请用本机 Agent 运行此任务。');
 const r=await (window.teamRequest||fetch)(path,init);
 let value;
 try{value=await r.json()}catch{throw Error('服务响应异常，请检查本机工作台是否已启动。')}
 if(!r.ok)throw Error(value.error||'操作失败，请核对输入。');return value;
}
async function post(op,data,file){
 const fd=new FormData();fd.append('options',JSON.stringify(data));if(file)fd.append('file',file);
 return get('/api/run/'+op,{method:'POST',body:fd,headers:{'X-MCM':'local'}});
}
async function run(op,data={},file,button){
 const token=pageToken;
 const host=button?.parentElement||$('#main');
 host.querySelectorAll('.jobMsg').forEach(el=>el.remove());
 const msg=document.createElement('div');msg.className='jobMsg loading';msg.setAttribute('role','status');
 msg.textContent=data.model?'正在本机推理，大模型可能需要数分钟。完成后可在工作记录查看。':'正在本机分析并保存结果…';
 host.append(msg);
 if(button)button.disabled=true;
 try{
  const job=await post(op,data,file);historyList=[job,...historyList.filter(j=>j.id!==job.id)].slice(0,80);
  msg.remove();if(token===pageToken){closeModal();activeJob=job;location.hash='job/'+job.id}else toast(job.label+'已完成，请查看工作记录');
  return job;
 }catch(err){msg.className='jobMsg error';msg.textContent=err.message;msg.scrollIntoView({block:'nearest'});if(!msg.isConnected)toast(err.message)}
 finally{if(button)button.disabled=false}
}
const pict={
 knowledge:'M14 5a2.5 2.5 0 1 1-5 0 2.5 2.5 0 1 1 5 0 M7 17a2.5 2.5 0 1 1-5 0 2.5 2.5 0 1 1 5 0 M22 17a2.5 2.5 0 1 1-5 0 2.5 2.5 0 1 1 5 0 M10 7l-4 8 M13 7l5 8 M7 17h10',
 anatomy:'M3 3h18v18H3z M3 9h18 M10 9v12 M13 13h5 M13 17h3',
 acceptance:'M9 4H5v17h14V4h-4 M9 2h6v5H9z M8 14l3 3 5-6',
 skills:'M4 4h6v6H4z M14 4h6v6h-6z M4 14h6v6H4z M17 14v6 M14 17h6',
 kit:'M3 7l9-4 9 4v10l-9 4-9-4z M3 7l9 4 9-4 M12 11v10',
 home:'M3 3h7v10H3z M14 3h7v6h-7z M14 13h7v8h-7z M3 17h7v4H3z',
 archive:'M13 3H4v18h12v-3 M13 3l5 5h-5z M7 11h4 M7 15h2 M21 21l-3-3 M19 14a4 4 0 1 1-8 0 4 4 0 1 1 8 0',
 methods:'M19 5c-1-3-6-3-7 1L9 18c-1 4-6 4-7 1 M5 10h11 M15 15l6 6 M21 15l-6 6',
 types:'M12 2l10 5-10 5L2 7z M2 12l10 5 10-5 M2 17l10 5 10-5',
 lab:'M8 3h8 M10 3v6L4 19q-1 2 2 2h12q3 0 2-2L14 9V3 M8 14h8',
 figures:'M3 3v18h18 M6 16l5-6 4 2 6-7 M17 5h4v4 M10 16v1 M15 15v2 M20 12v5',
 papers:'M3 3v18 M7 3v18 M12 3v18 M16 4l5 16',
 review:'M9 4H4v16h5 M15 4h5v16h-5 M12 2v20 M7 8h2 M7 12h2 M15 8h2 M15 16h2',
 layout:'M4 3h16v18H4z M8 7h8 M8 11h3v6H8z M14 11h2 M14 14h2 M14 17h2',
 expressions:'M3 4h12M9 2v2m3 0c0 6-4 10-9 12M5 8c1 3 4 6 7 7M12 22l5-13 5 13m-8-4h6',
 edit:'M13 5H4v16h16v-8 M9 15l1-4 9-9 3 3-9 9z M17 4l3 3',
 resources:'M3 6h7l2 2h9v12H3z M3 10h18',
 disclosure:'M9 3h6v4H9z M9 5H5v16h14V5h-4 M8 13l3 3 5-6',
 history:'M3 11a9 9 0 1 1 2 7 M3 5v6h6 M12 7v5l4 2',
 search:'M18 10a8 8 0 1 1-16 0 8 8 0 1 1 16 0 M16 16l6 6',
 arrow:'M4 12h16 M14 6l6 6-6 6'
};
const ico=id=>'<svg class="ico" aria-hidden="true" viewBox="0 0 24 24"><path d="'+pict[id]+'"/></svg>';
const areas={home:'工作台',skills:'Skill 中心',kit:'任务组装器',acceptance:'成果验收',archive:'历年真题',types:'题型指南',methods:'算法解析',knowledge:'算法知识网络',lab:'实验数据',figures:'科研生图',papers:'优秀论文库',anatomy:'论文结构拆解',expressions:'中英表达库',review:'论文比对',layout:'格式与排版',edit:'英文修改',resources:'资料与技能',disclosure:'AI 使用报告',history:'工作记录'};
const parentArea=t=>({problem:'archive',illustrate:'figures',chart:'figures',method:'methods'}[t]||t);
