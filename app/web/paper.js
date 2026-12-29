'use strict';
const sectionNames={summary:'摘要',introduction:'问题与背景',assumptions:'假设',notation:'符号',model:'模型',validation:'模型验证',sensitivity:'敏感性分析',limitations:'局限与优缺点',conclusion:'结论',references:'参考文献',appendix:'附录',memo:'备忘录或信件',ai_report:'AI 使用报告'};
const byPaper=id=>D.papers.find(p=>p.id===id);
const peerList=()=>D.papers.filter(p=>p.features);
const paperName=p=>p.title||p.topic_zh||p.problem_title||p.id;
const readingOf=id=>D.reading.find(p=>p.id===id);
const paperActions=p=>[go('anatomy/'+p.id,'结构拆解','btn mini'),paperPeek.button(p.id),link(p.local_path,'本机 PDF','btn mini'),p.features?go('expressions/'+p.id,'读中英句对','btn mini')+go('review/'+p.id,'选作参照','btn mini'):'',link(p.source_url,'核验奖项'),link(p.pdf_url,'公开稿来源'),link(p.author_url,'作者仓库'),link(p.portal_url,'官方入口'),link(p.archive_url,'存档')].join('');
const pdfJump=(path,page,label)=>path?`<a target="_blank" rel="noopener" href="${esc(/^https?:/.test(path)?path:url(path))}#page=${Number(page)||1}">${esc(label||'第 '+page+' 页')} ↗</a>`:'';
function readNote(x){
 if(!x)return '';
 const p=byPaper(x.id);
 return `<div class="summary"><h3>${esc(x.title)}</h3><p>${esc(x.takeaway)}</p><div class="quote">${esc(x.evidence)}</div>
 <div class="chips">${x.pages.map(n=>pdfJump(p?.local_path||(window.MCM_STATIC?p?.pdf_url:''),n)).join('')}</div><h3>这一步的局限</h3><p>${esc(x.limit)}</p><h3>如何写得具体</h3>
 <div class="quote en">${esc(x.english)}</div><p>${esc(x.question)}</p><p>${esc(x.exercise)}</p></div>`;
}
act.paperInfo=id=>{
 const p=byPaper(id);if(!p)return;
 const f=p.features,r=readingOf(id);
 modal(p.id,`<div class="stack"><h2>${esc(paperName(p))}</h2><div class="chips">论文 ${taskKit.addButton("paper:"+p.id)}${readingOf(p.id)?"精读 "+taskKit.addButton("reading:"+p.id):""}${stamp(p.award,'ok')}${stamp(p.topic_zh)}${go('archive/'+p.year+p.problem,'查看原题 →')}</div>
 <p>${esc(p.focus)}</p><div class="buttons">${paperActions(p)}</div>
 <p class="muted">${esc(p.identity_note||'可核对奖项与题目。未取得公开全文的记录不参与正文比对。')}</p>
 ${f?'<div class="card soft stack">'+metricRow([[f.pages,'文档页数'],[f.summary_words??'—','首页摘要词数估计'],[f.figures??'—','图数估计'],[f.tables??'—','表数估计']])+'<div class="chips">'+Object.entries(f.section_pages).map(([k,v])=>pdfJump(p.local_path||(window.MCM_STATIC?p.pdf_url:''),v,(sectionNames[k]||k)+' p.'+v)).join(' ' )+'</div><small>方法词线索　'+esc(f.methods.join(' / ')||'未识别')+'</small></div>':''}
 ${readNote(r)}</div>`);
};
const letters=(selected='',label='自动识别题型')=>opt('',label)+[...'ABCDE F'.replace(' ','')].map(t=>opt(t,t+' 题',selected===t)).join('');
function paperPage(arg){
 const pid=byPaper(arg),key=pid?pid.year+pid.problem:arg;
 const years=[...new Set(D.papers.map(p=>p.year))].sort((a,b)=>b-a);
 return heading('优秀论文库','从官方赛果追溯队号，从公开原稿核对写法。点击论文标题查看章节定位。','<div class="buttons">'+go('anatomy','论文结构拆解','btn')+go('expressions','中英表达库','btn')+go('review',window.MCM_STATIC?'组装比对任务 →':'分析我的草稿 →','primary')+'</div>')+
 metricRow([[D.papers.length,'奖项记录'],[D.papers.filter(p=>window.MCM_STATIC?p.pdf_url:p.local_path).length,window.MCM_STATIC?'公开稿链接':'本机公开稿'],[peerList().length,'可比对英文稿'],[D.reading.length,'带页码精读'],[D.other.length,'早年阅读线索']])+
 part('按题目和写法检索',link('library/index.html','打开完整索引与来源说明 ↗'))+
 `<div class="bar"><input id="pq" type="search" placeholder="题号、主题、队号、方法或论文标题" value="${esc(key)}">
 <select id="ps" aria-label="访问范围">${opt('','全部记录')+opt('peer','可比对')+opt('read','有精读')+opt('code','有代码')+opt('extra','早期线索与点评')}</select>
 <select id="py" aria-label="年份">${opt('','全部年份')+years.map(y=>opt(y)).join('')}</select>
 <select id="pl" aria-label="题型">${letters('','全部题型')}</select>
 <select id="pa" aria-label="奖项">${opt('','全部奖项')+[...new Set(D.papers.map(p=>p.award))].map(a=>opt(a)).join('')}</select>${btn('重置','clearPapers','','ghost')}</div>
 <div id="paperHits" class="stack"></div>`;
}
let paperLimit=20;
function listPapers(){
 const scope=$('#ps').value,extra=scope==='extra',yr=$('#py').value,letter=$('#pl').value,award=$('#pa').value;
 const tokens=$('#pq').value.toLowerCase().trim().split(/\s+/);
 $('#pa').disabled=extra;
 const rows=(extra?D.other:D.papers).filter(p=>{
  if((yr&&String(p.year)!==yr)||(letter&&p.problem!==letter)||(!extra&&award&&award!==p.award))return false;
  if((scope==='peer'&&!p.features)||(scope==='read'&&!readingOf(p.id))||(scope==='code'&&!p.has_code))return false;
  const text=[String(p.year)+p.problem,p.id,p.topic_zh,p.title,p.problem_title,p.kind,p.team,p.institution,p.tags,p.focus,p.features?.methods].join(' ').toLowerCase();
  return tokens.every(t=>text.includes(t));
 }).sort((a,b)=>Number(!!b.features)-Number(!!a.features)||Number(!!readingOf(b.id))-Number(!!readingOf(a.id))||b.year-a.year);
 $('#paperHits').innerHTML='<small>共 '+rows.length+' 条　'+(extra?'来源线索未纳入自动比对':'可比对原稿和精读笔记优先')+'</small>'+(!rows.length?blank():'')+
 rows.slice(0,paperLimit).map(p=>extra?
 `<div class="card stack"><h3>${esc(p.year+p.problem+' · '+p.title)}</h3><p>${esc(p.kind+'　'+p.note)}</p><div class="chips">${link(p.source_url,'来源')+link(p.portal_url,'比赛归档')}</div></div>`:
 `<article class="card stack paperRecord"><div class="head"><div class="chips">${desk.star("papers/"+p.id,paperName(p))}${stamp(p.id)}${stamp(p.award,p.award.startsWith('Outstanding')?'ok':'')}${p.features?stamp('可比对','ok'):stamp(p.local_path?'有 PDF':'奖项索引','tag')}${readingOf(p.id)?stamp('精读','warn'):''}</div>${go('archive/'+p.year+p.problem,p.topic_zh||'查看题目')}</div>
 <h3>${btn(paperName(p),'paperInfo',p.id,'paperTitle')}</h3>${p.features?'<p class="muted">'+esc(p.focus)+'</p>':''}<div class="buttons">${btn(readingOf(p.id)?'查看精读':'查看详情','paperInfo',p.id,'btn mini')+paperActions(p)}</div></article>`).join('')+
 (rows.length>paperLimit?btn('继续显示 20 条','paperMore'):'');
}
act.paperMore=()=>{paperLimit+=20;listPapers()};
act.clearPapers=()=>{$$('#pq,#ps,#py,#pl,#pa').forEach(x=>x.value='');paperLimit=20;listPapers()};
const editDemo='It is important to note that we utilized a very accurate model. On the test set, the mean absolute error decreased from 4.8 to 3.1 kg [2]. This proves that the policy caused the improvement.';
let carryFile=null,carryText='',editSeed='';
function intake(key,arg){
 const comp=key==='review',p=byPaper(arg);
 return heading(comp?'论文比对':'格式与排版',comp?'对照优秀论文，检查论证是否完整、英文表述是否符合证据。':'逐页检查 PDF 的提交要求、页眉、字号、裁切、图像与留白。',go(comp?'layout':'review',comp?'检查格式与排版 →':'对照结构与英文 →','btn'))+
 `<div class="grid"><div class="card stack">
 <div class="tabs"><button class="active" data-act="paperMode" data-value="file">上传草稿</button><button data-act="paperMode" data-value="text">粘贴原文</button></div>
 <label class="drop" id="pf">选择文件<input id="docFile" type="file" accept=".pdf,.docx,.txt,.md,.tex"><small>PDF、DOCX、TeX、Markdown 或 TXT，最大 65 MiB。${comp?'请选择带文字层的英文稿。':'只有 PDF 能检查实际版面。'}</small></label>
 <label id="pt" hidden>英文草稿<textarea id="docText" rows="8" placeholder="可粘贴摘要、章节或一段英文。仅分析提供的内容。"></textarea></label>
 ${carryFile||carryText?btn('沿用本次打开的草稿 · '+(carryFile?.name||'粘贴内容'),'reusePaper','','btn'):''}
 ${comp?`<div class="twocol"><label>题型<select id="docType">${letters(p?.problem||'')}</select></label><label>关联真题<select id="docQ">${opt('','可选 · 启用逐问查漏')+D.cases.map(c=>opt(c.id,c.id+' · '+(c.name||c.title))).join('')}</select></label></div>
 <details ${p?'open':''}><summary>选择参照论文　<span id="peerState" class="badge">${p?'已选 1 篇':'自动匹配'}</span></summary><p class="muted">默认匹配 2016 年起同题型的英文稿。勾选后只用指定篇目，可跨题型学习写法。O、F、M 分别指 Outstanding、Finalist、Meritorious。</p>
 <div class="buttons" style="margin-top:10px">${btn('全库 O 奖','pickAward','O','btn mini')+btn('全库 O 和 F','pickAward','OF','btn mini')+btn('同题型','pickAward','same','btn mini')+btn('恢复自动','pickAward','','ghost mini')}</div>
 <div style="max-height:235px;overflow:auto;margin-top:12px">${peerList().map(r=>`<label class="line"><input class="cohort" type="checkbox" value="${r.id}" ${p===r?'checked':''}>${stamp(r.award[0],r.award[0]==='O'?'ok':'')}<span class="fill">${esc(r.id+' · '+paperName(r))}</span></label>`).join('')}</div></details>`:
 `<div class="three"><label>队号<input id="docTeam" placeholder="数字队号"></label><label>题号<select id="docType">${letters()}</select></label><label>首页年份<input id="docYear" type="number" value="2027"></label></div>
 <label>是否使用 AI<select id="docAI">${opt('unknown','待确认')+opt('yes','使用过')+opt('no','未使用')}</select></label>
 <label>身份信息排查<input id="docNames" placeholder="可选 · 姓名、学校、邮箱等，用逗号分隔"></label>`}
 <div class="buttons">${btn(comp?'开始自动比对':'开始格式检查','scanPaper',key,'primary')+btn(comp?'试跑英文短稿':'试跑问题 PDF','demoPaper',key)}</div></div>
 <aside class="stack">${comp?`<div class="card summary"><h2>会得到什么</h2><h3>01　修改清单</h3><p>按优先级标注原句、缺口、改写候选或待填数据，并附复核问题。</p><h3>02　对照证据</h3><p>统计章节和英文表达功能，在可定位时给出公开稿页码与检索短语。</p><h3>03　逐问查漏</h3><p>选中真题后，逐项寻找最相关的英文论证。弱匹配项需优先复核。</p></div>
 <div class="notice">${peerList().length} 篇可分析英文稿来自自愿公开样本。标题与关键词可能漏检，样本频率仅供参考。</div>
 <div class="card stack"><h3>练习复查改稿</h3><p>先试跑英文短稿，再试跑补入真实回测结果的修订片段。在“复查改稿”中选择 tennis-v1.txt，看哪些建议发生变化。</p><div class="buttons">${btn('试跑修订片段','demoRevision','','btn mini')}${link('methods/studies/2024C/README.md','查看数据依据')}</div></div>`:
 `<div class="card summary"><h2>检查依据</h2><h3>提交格式</h3><p>依据 2027 规则核对匿名、文件名、摘要页和页数，检查首页年份。改变年份不会切换规则版本。</p><h3>排版定位</h3><p>标出小字号、叠字、图像分辨率和页面边缘风险。自动阈值是排版建议。</p><h3>人工确认</h3><p>用每页缩略图复核公式、图注、表格和段落，最终以提交的 PDF 为准。</p></div>
 <div class="notice buttons">${link('writing/format.md','提交清单')+link('writing/official/MCM-ICM_Summary.docx','Word 摘要页')+link('writing/demo.pdf','问题样稿 PDF')}</div>`}
 <small>文件在本机临时解析。分析报告、摘录及页面预览会保存在项目 output 文件夹。</small></aside></div>`;
}
act.pickAward=v=>{
 const letter=$('#docType').value;
 if(v==='same'&&!letter)return toast('请先选择题型或关联真题。');
 for(const el of $$('.cohort')){
  const p=byPaper(el.value);
  el.checked=v==='same'?p.problem===letter:v.includes(p.award[0]);
 }
 $('.cohort')?.onchange();
};
act.paperMode=v=>{$('#pt').hidden=v!=='text';$('#pf').hidden=v!=='file';$$('[data-act=paperMode]').forEach(b=>b.classList.toggle('active',b.dataset.value===v))};
act.reusePaper=()=>{
 if(carryFile){const bag=new DataTransfer();bag.items.add(carryFile);$('#docFile').files=bag.files;act.paperMode('file')}
 else{$('#docText').value=carryText;act.paperMode('text')}
};
act.scanPaper=(op,b)=>{
 const file=$('#pf').hidden?null:$('#docFile').files[0],text=$('#pt').hidden?'':$('#docText').value;
 if(!file&&!text.trim())return toast('先选择文件或粘贴原文。');
 carryFile=file;carryText=text;
 const data={problem:$('#docType').value,text};
 if(op==='layout')Object.assign(data,{used_ai:$('#docAI').value,year:$('#docYear').value,team:$('#docTeam').value,names:$('#docNames').value});
 else Object.assign(data,{question:$('#docQ').value,ids:$$('.cohort:checked').map(t=>t.value)});
 return run(op,data,file,b);
};
act.demoPaper=(key,b)=>run(key,key==='review'?{sample:'writing/tennis-v1.txt',problem:'C',question:'2024C'}:{sample:'writing/demo.pdf',team:'2734567',problem:'D',used_ai:'yes'},null,b);
act.demoRevision=(v,b)=>run('review',{sample:'writing/tennis-v2.txt',problem:'C',question:'2024C'},null,b);
function paperInit(key,arg){
 if(key==='papers'){paperLimit=20;listPapers();$$('#pq,#ps,#py,#pl,#pa').forEach(f=>f.oninput=()=>{paperLimit=20;listPapers()});if(byPaper(arg))act.paperInfo(arg)}
 if(key==='review'){
  $('#docQ').onchange=e=>{if(e.target.value)$('#docType').value=e.target.value.slice(-1)};
  $('#docType').onchange=e=>{if(!$('#docQ').value.endsWith(e.target.value))$('#docQ').value=''};
  $$('.cohort').forEach(x=>x.onchange=()=>{const n=$$('.cohort:checked').length;$('#peerState').textContent=n?'已选 '+n+' 篇':'自动匹配'});
 }
 if(key==='edit'){if(editSeed){$('#editText').value=editSeed;editSeed=''}$('#phCat').onchange=showPhrases;showPhrases()}
}


const tableBox=(head,rows)=>'<div class="tablebox"><table><thead><tr>'+head.map(n=>'<th>'+esc(n)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
const refLink=r=>r?pdfJump(r.path,r.page,r.id+' · p.'+r.page)+' <small>'+esc(byPaper(r.id)?.award||'')+'　'+(r.locator?'检索 “'+esc(r.locator)+'”':'核对'+esc(r.section||'章节'))+'</small>':'—';
const doneKey=(id,n)=>'review.'+id+'.'+n;
function oneNote(x,i,job){
 const id=doneKey(job.id,i),checked=localStorage.getItem(id)==='y';
 return `<article class="card stack revNote ${checked?'reviewed':''}" data-group="${esc(x.group)}" data-prio="${x.priority}">
 <div class="head"><div class="chips">${stamp(x.priority,x.priority==='P1'?'hot':x.priority==='P2'?'warn':'')}${stamp(x.group,'tag')}<h3>${esc(x.title)}</h3></div><small>${esc(x.where)}</small></div>
 ${x.original?'<div class="quote en">'+esc(x.original)+'</div>':''}
 <div><b>发现的差异</b><p>${esc(x.difference)}</p></div>
 <div class="notice"><b>建议怎么改</b><p>${esc(x.action)}</p></div>
 ${x.example?`<div><small>${esc(x.kind||'写法示例')} · 以自己的实验结果为准</small><p class="en">${esc(x.example)}</p></div>`:''}
 ${x.reference?'<div class="chips"><small>参考定位</small>'+refLink(x.reference)+'</div>':''}
 <div class="head"><label class="fill"><input type="checkbox" class="resolved" data-id="${esc(id)}" ${checked?'checked':''}>${esc(x.test)}</label>
 ${x.original?btn('带入英文修改','editNote',i,'btn mini'):''}</div></article>`;
}
act.editNote=i=>{editSeed=activeJob.data.notes[i].original;location.hash='edit'};
act.reviewFilter=(v,b)=>{
 $$('[data-act=reviewFilter]').forEach(z=>z.classList.toggle('active',z===b));
 $$('.revNote').forEach(a=>a.hidden=!!v&&!(v==='open'?!a.classList.contains('reviewed'):a.dataset.group===v||a.dataset.prio===v));
 const count=$$('.revNote:not([hidden])').length;
 $('#revCount').textContent='显示 '+count+' 项 · 已复核 '+$$('.resolved:checked').length+' 项';
};
document.addEventListener('change',e=>{
 const c=e.target;if(!c.matches('.resolved'))return;
 c.closest('.revNote').classList.toggle('reviewed',c.checked);
 localStorage.setItem(c.dataset.id,c.checked?'y':'n');const b=$('[data-act=reviewFilter].active');if(b)act.reviewFilter(b.dataset.value,b);
});
act.tabPaper=(v,b)=>{
 $$('[data-act=tabPaper]').forEach(z=>z.classList.toggle('active',z===b));
 $$('[data-review]').forEach(z=>z.hidden=z.dataset.review!==v);
};
function reviewResult(job){
 const d=job.data,s=d.summary,c=d.comparison;
 const tabs=[['notes','修改清单 '+d.notes.length],['structure','结构差异'],['english','英文表达'],['task','原题证据'],['peers','参照原稿 '+s.n],['versions','复查改稿']];
 const categories=[...new Set(d.notes.map(x=>x.group))],num={figures:'编号图',tables:'编号表',pages:'PDF 总页数',summary_words:'首页摘要词数'};
 const secRows=Object.entries(c.sections).map(([k,x])=>[esc(sectionNames[k]||k),x.present?stamp('已识别','ok'):stamp('未识别','tag'),x.count+' / '+s.n,esc((x.rate*100).toFixed(0)+'%')]);
 const statsRows=Object.entries(c.metrics).map(([k,x])=>[esc(num[k]||k),x.value??'—',x.median,x.q1+' – '+x.q3]);
 return `<div class="stack">${metricRow([[s.urgent,'P1 优先复核'],[d.notes.length,'修改建议'],[s.n,'实际参照稿'],[s.units,'英文句段'],[d.question?s.weak:'—','题面弱匹配']])}
 <div class="${s.n?'notice':'error'}"><b>${esc(c.scope)}</b>　${esc(d.limitation)}${!s.n?'当前建议仅基于草稿规则，可更换参照范围后重试。':''}</div>
 <div class="tabs">${tabs.map(([k,t],i)=>btn(t,'tabPaper',k,i?'':'active')).join('')}</div>
 <section class="stack" data-review="notes">
 <div class="head"><div class="chips">${[['','全部'],['P1','优先修正'],...categories.map(k=>[k,k]),['open','待复核']].map(([k,t],i)=>btn(t,'reviewFilter',k,'pill'+(i?'':' active'))).join('')}</div>
 <small id="revCount">勾选记录复核进度 · 保存在此浏览器</small></div>
 ${d.notes.map((x,i)=>oneNote(x,i,job)).join('')||blank('没有识别到明显问题，仍需人工核对证据。')}</section>
 <section class="stack" data-review="structure" hidden>
 ${c.suggestions.length?'<div class="card summary"><h3>结构调整建议</h3>'+c.suggestions.map(x=>'<p>'+esc(x)+'</p>').join('')+'</div>':''}
 ${secRows.length?tableBox(['章节功能','草稿标题','参照稿命中','比例'],secRows):''}
 ${statsRows.length?tableBox(['描述项（估计）','本文','参照中位数','参照中间 50%'],statsRows):''}<small>${esc(c.note)}</small></section>
 <section class="stack" data-review="english" hidden>
 <p class="muted">草稿句长中位数为 ${s.median_words??'—'} 词，参照稿句长中位数的中位数为 ${s.reference_median??'—'} 词。借鉴论证功能时请保留自己的数据与结论。</p>
 ${d.signals.map(x=>`<article class="card stack"><div class="head"><h3>${esc(x.title)}</h3><div class="chips">${stamp('本文 '+x.count+' 个句段',x.count?'ok':'warn')}${stamp('参照 '+x.peer_count+' / '+x.n+' 篇')}</div></div>${x.sample?'<div><small>'+esc(x.where)+'</small><p class="en">'+esc(x.sample)+'</p></div>':'<p class="muted">未匹配到这类表达。若该功能适用，请在对应小节核对。</p>'}<div>${refLink(x.example)}</div></article>`).join('')}</section>
 <section class="stack" data-review="task" hidden>${d.coverage.length?`<p>按 ${go('archive/'+d.question,d.question)} 的任务原文定位至前 640 个候选句段。相似度只用于定位，逐条核对是否真的回答了问题。</p>`+d.coverage.map(q=>`<div class="card stack"><div class="chips">${stamp(q.id+' · 题面 p.'+q.page)}${stamp(q.flag?'优先核对':'找到候选段落',q.flag?'warn':'ok')}</div><p class="en">${esc(q.task)}</p>${q.match?'<div><small>草稿第 '+q.match.sentence+' 个句段</small><div class="quote en">'+esc(q.match.text)+'</div></div>':'未发现候选段落'}</div>`).join(''):blank('选择历史真题再比对，可逐问定位草稿证据。')+go('review','关联真题','btn')}</section>
 <section class="stack" data-review="versions" hidden>
 <div class="card stack"><h3>选择同一论文的另一份比对记录</h3><p class="muted">把当前稿当作修订版。自动找出两次分析中仍有提示、新出现和不再命中的问题。未再命中也可能是删掉内容或措辞改变，需要回看原文。</p>
 <label>此前的草稿<select id="oldJob">${opt('','选择工作记录')+historyList.filter(x=>x.type==='review'&&x.id!==job.id).map(x=>opt(x.id,x.time+' · '+x.title)).join('')}</select></label>
 <div>${btn('分析两版变化','compareVersions','','primary')}</div></div><div class="stack" id="versionReport"></div></section>
 <section class="stack" data-review="peers" hidden>
 ${d.reading.map(x=>'<details><summary>'+esc(x.id+'　'+x.title)+'</summary>'+readNote(x)+'</details>').join('')}
 <div class="card">${c.sample_ids.map(id=>btn(id+'　'+paperName(byPaper(id)||{id}),'paperInfo',id,'line')).join('')||blank('没有匹配到可用英文稿。')}</div></section></div>`;
}
act.compareVersions=async(_,b)=>{
 const k=$('#oldJob').value,host=$('#versionReport'),now=activeJob.data;
 if(!k)return toast('请先选择此前的比对记录。');
 b.disabled=true;
 try{
  const old=(await get('/api/history/'+encodeURIComponent(k))).data;
  const key=x=>x.group+' · '+x.title;
  const rows=[...new Set([...old.notes,...now.notes].map(key))].map(t=>{
   const a=old.notes.filter(n=>key(n)===t),c=now.notes.filter(n=>key(n)===t);
   return {t,a,c,state:!a.length?0:c.length?1:2};
  }).sort((a,b)=>a.state-b.state);
  const same=old.question===now.question&&old.comparison.sample_ids.slice().sort().join()===now.comparison.sample_ids.slice().sort().join();
  const count=n=>rows.filter(r=>r.state===n).length;
  const change=now.signals.map(x=>[x.title,old.signals.find(z=>z.id===x.id)?.count||0,x.count]).filter(x=>x[1]!==x[2]);
  host.innerHTML=metricRow([[count(0),'新增问题类型'],[count(1),'仍有提示的类型'],[count(2),'未再命中的类型'],[old.summary.urgent+' → '+now.summary.urgent,'P1 提示数量']])+
   (same?'':'<div class="error">两次题面或参照组不同，变化可能来自筛选条件。建议固定题号与参照论文后复查。</div>')+
   (change.length?tableBox(['英文论证功能','旧稿命中句段','本稿命中句段'],change):'')+
   rows.map(({t,a,c,state})=>`<details><summary>${stamp(['新增','仍有提示','未再命中'][state],['hot','warn','ok'][state])}　${esc(t)}　${a.length} → ${c.length}</summary><div class="stack">${[a,c].map((arr,i)=>'<div><b>'+['旧稿','本稿'][i]+'</b>'+arr.map(n=>'<div class="quote">'+esc(n.where)+'　'+esc(n.original||n.difference)+'</div>').join('')+'</div>').join('')}<p>${esc((c[0]||a[0]).test)}</p></div></details>`).join('');
 }finally{b.disabled=false}
};
function layoutResult(job){
 const d=job.data,thumb=d.thumbnails,levels=[['error','优先修正','hot'],['review','逐项核对','warn'],['layout','版面定位',''],['manual','人工确认','tag']];
 return metricRow([[d.pages||'—','文件页数'],[d.core_pages??'—','暂计入页数'],[d.ai_start||'—','AI 报告起始页'],[d.counts.error||0,'优先修正'],[d.counts.layout||0,'版面提示']])+
 part('格式核验',link(d.rule,'COMAP 规则')+link(d.policy,'AI 政策'))+
 `<div class="stack"><div class="notice">${esc(d.mode)} · ${esc(d.filename||'粘贴内容')}　${d.pages?'点击页码查看缩略图。图片 DPI、页边距及叠字风险是工具提示，最终请用原件复核。':'文本模式无法核验实际分页、字体与页眉，请导出 PDF 后再次检查。'}</div>
 ${levels.map(([k,t,col])=>{const list=d.issues.filter(x=>x.level===k);return list.length?`<article class="card"><div class="chips"><h3>${t}</h3>${stamp(list.length+' 项',col)}</div>
 ${list.map(x=>`<div class="line"><div class="fill"><b>${esc(x.rule)}</b><p>${esc(x.message)}</p></div><div class="chips" style="max-width:37%">${(x.pages||[]).map(n=>thumb[n-1]?.preview?btn('p.'+n,'showPage',n,'btn mini'):'p.'+n).join(' ')}</div></div>`).join('')}</article>`:''}).join('')}
 ${d.small_fonts.length?'<details><summary>查看小字号文字样本</summary>'+tableBox(['页','最小字号','样本字号','文字'],d.small_fonts.map(x=>[x.page,x.smallest,x.size,esc(x.example)]))+'</details>':''}</div>
 ${thumb.length?part('逐页浏览')+'<div class="tiles">'+thumb.filter(x=>x.preview).map(x=>`<button data-act="showPage" data-value="${x.page}" class="thumb sheetThumb"><img loading="lazy" src="${url(job.thumbnails+'/'+x.preview)}" alt="第 ${x.page} 页"><b>第 ${x.page} 页 · ${x.notes.length} 条版面提示</b></button>`).join('')+'</div>':''}`;
}
act.showPage=v=>{
 const n=Number(v),d=activeJob.data,t=d.thumbnails[n-1];if(!t?.preview)return;
 modal('第 '+n+' 页 · '+t.size.join(' × ')+' pt',`<div class="twocol"><img class="art" src="${url(activeJob.thumbnails+'/'+t.preview)}"><div class="stack">${d.issues.filter(x=>x.pages?.includes(n)).map(x=>'<p><b>'+esc(x.rule)+'</b><br>'+esc(x.message)+'</p>').join('')||'未检出页面问题，请放大原件核查细节。'}<div class="buttons">${n>1?btn('上一页','showPage',n-1):''}${d.thumbnails[n]?.preview?btn('下一页','showPage',n+1):''}</div></div></div>`);
};
function editPage(){
 return heading('英文修改','查找空泛语句、因果夸大与冗余措辞，核对数字、公式和引用。','<div class="buttons">'+go('expressions','从中文选句','btn')+link('writing/english.md','英文写作指南','btn')+'</div>')+
 `<div class="card stack"><div class="twocol"><label>段落功能<select id="editSection">${['Results','Summary','Methods','Introduction','Discussion','Limitations','Memo'].map(n=>opt(n)).join('')}</select></label><label>修改方式${models()}</label></div>
 <label>英文原稿<textarea placeholder="每次 10–7000 字符。默认标记问题，选择本机模型后额外生成英文改写。" rows="7" id="editText" maxlength="7000"></textarea></label>
 <div class="buttons">${btn('生成修改意见','editRun','','primary')+btn('填入例句','editDemo')}<small>模型稿需人工核对，调用记录会保存在本地。</small></div></div>`+
 part('英文表达练习 · '+D.phrases.length+' 组','<div><select id="phCat" aria-label="例句类别">'+opt('','全部场景')+[...new Set(D.phrases.map(p=>p.group))].map(v=>opt(v)).join('')+'</select></div>')+'<div id="phraseList" class="twocol"></div>';
}
function showPhrases(){
 const group=$('#phCat').value;
 $('#phraseList').innerHTML=D.phrases.filter(p=>!group||p.group===group).map(p=>`<article class="card stack"><div class="head">${stamp(p.group)}${link(p.source,'查看依据')}</div><p class="en muted">${esc(p.before)}</p><div class="quote en">${esc(p.after)}</div><p>${esc(p.reason)}</p></article>`).join('');
}
act.editDemo=()=>$('#editText').value=editDemo;
act.editRun=(_,b)=>run('edit',{text:$('#editText').value,section:$('#editSection').value,model:$('[name=model]').value},null,b);
act.copyEdit=v=>copy(activeJob.data[v]);
function editResult({data:d}){
 return `<div class="stack"><div class="card stack"><h3>原文 · ${esc(d.section)}</h3><p class="en">${esc(d.original)}</p><small>需保留的数字与引用　${esc(d.anchors.join(' · ')||'未识别')}</small></div>
 ${d.revised?`<div class="card stack"><div class="head"><h3>本机改写候选</h3>${btn('复制改写','copyEdit','revised','btn mini')}</div><p class="en">${esc(d.revised)}</p>
 <div class="${d.checks.missing.length+d.checks.added.length?'error':'notice'}">${d.checks.missing.length+d.checks.added.length?'<strong>数字或引用出现变化，请先修复再采用。</strong> ':''}未保留　${esc(d.checks.missing.join('、')||'无')}　新增　${esc(d.checks.added.join('、')||'无')}。还须核对单位、比较方向、否定与因果表述。</div>
 ${d.notes.map(x=>'<p>'+esc(x)+'</p>').join('')}${d.verify.map(x=>'<p>待核查　'+esc(x)+'</p>').join('')}</div>`:''}
 <div class="card"><h3>措辞诊断</h3>${d.findings.map(f=>`<div class="line"><div><b>${esc(f.phrase)}</b><p>${esc(f.advice)}</p><div class="quote en">${esc(f.context)}</div></div></div>`).join('')||'<p class="sub">未命中当前规则，仍需核对原始证据。</p>'}</div>
 <details><summary>保留证据的修改提示词</summary>${btn('复制','copyEdit','prompt')}<pre>${esc(d.prompt)}</pre></details></div>`;
}

