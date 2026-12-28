'use strict';

/* Files and draft settings live only in the current browser tab. */
const studioUI = (()=> {
  const labSample = 'lab/example/lake_ontario.csv';
  const lakeRoles = {group:'season',target:'actual',actual:'actual',predicted:'predicted',baseline:'baseline',time_col:'date',unit:'m'};
  const chartKeys = ['title','xlabel','ylabel','note'];
  const aliases = {
    group:['group','组别','分组','类别','category','scenario','season','continent','region'],
    time_col:['time','date','datetime','year','timestamp','time_value','日期','时间','年份'],
    actual:['actual','observed','truth','y_true','真实值','实测值','观测值','实际值'],
    predicted:['predicted','pred','prediction','y_pred','forecast','预测值','预测'],
    baseline:['baseline','benchmark','naive','基线','基准值','基线预测'],
    target:['target','value','y','目标值','目标','数值','actual','observed'],
    x:['x','year','date','time_value','time','时间','年份','日期'],
    y:['y','value','actual','observed','目标值','数值','实测值'],
    label:['label','name','category','名称','标签'],low:['low','lower','下界'],high:['high','upper','上界']
  };
  aliases.pred = aliases.predicted;
  const labFields = [
    ['target','目标数值','统计全部数值列'],['group','分组列','不分组'],
    ['time_col','时间列','不检查时间顺序'],['actual','实测值','如已选目标，可沿用目标'],
    ['predicted','预测值','不评估预测'],['baseline','基线预测','不与基线比较']
  ];
  const number = v => v == null || v === '' ? '—' : Number.isInteger(v) ? v.toLocaleString('zh-CN') :
    typeof v === 'number' ? v.toLocaleString('zh-CN',{maximumSignificantDigits:5}) : String(v);
  const optionList = (names,selected,empty) => (empty==null ? '' : opt('',empty,!selected)) +
    names.map(v=>typeof v==='string'?opt(v,v,v===selected):opt(v.id,v.name,v.id===selected)).join('');
  const pick = (items,id) => items.find(c=>c.id===id) || items[0];
  const warnings = items => items?.length ? `<div class="st-alerts">${items.map(s=>`<div class="error">${esc(s)}</div>`).join('')}</div>` : '';
  const fileLink = (path,label) => `<a href="${esc(url(path))}?download=1" download>${esc(label)}</a>`;
  const table = (head,rows) => `<div class="tablebox"><table><thead><tr>${head.map(v=>`<th scope="col">${esc(v)}</th>`).join('')}</tr></thead><tbody>${rows.map(row=>`<tr>${row.map(v=>`<td>${esc(number(v))}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
  const section = (n,title,extra='') => `<div class="head"><h3 class="st-step"><span>${n}</span>${esc(title)}</h3>${extra}</div>`;
  const source = (sample='',file=null,category='demo') => ({sample,file,category,sheet:'',info:null,err:'',pending:false,serial:0});
  const lab = {src:source(labSample),roles:{...lakeRoles},model:''};
  const plot = {id:'line',style:'journal',topic:'',search:'',src:null,values:{},mapping:{},paper:false};
  const art = {id:'flow',style:'ocean',text:'',model:'',dirty:false};
  let mode='lab', prompts=[], promptLoad=null, currentJob=null;
  const fig = () => pick(D.figures.charts,plot.id);
  const artKind = () => pick(D.artwork.kinds,art.id);
  const isArt = () => mode==='art';
  const spec = () => isArt()?artKind():fig();
  const current = () => isArt()?art:mode==='lab'?lab:plot;
  const styles = () => isArt()?D.artwork.styles:D.figures.styles;
  const style = () => pick(styles(),current().style);
  const root = () => $('#st-workbench');
  const preview = (id,theme) => isArt()?`artwork/previews/${theme}/${id}.png`:`figures/gallery/${theme}/${id}.png`;
  const localModel = (label,tip) => `<label>${label}${models()}<small>${tip}</small></label>`;

  function suggestion(cols,keys,used=new Set()){
    const candidates = cols.map(v=>v.trim().toLowerCase());
    for(const k of keys.filter(Boolean)){
      const i=candidates.indexOf(k.toLowerCase());
      if(i>=0 && !used.has(cols[i]))return cols[i];
    }
    return '';
  }
  function guessChart(){
    const c=fig(), cols=plot.src.info?.columns||[], used=new Set();
    plot.mapping={};
    for(const f of c.fields){
      const v=suggestion(cols,[f.key,c.mapping[f.key],...(aliases[f.key]||[])],used);
      if(v){plot.mapping[f.key]=v;used.add(v);}
    }
  }
  function guessLab(){
    const cols=lab.src.info?.columns||[];
    for(const [key] of labFields)lab.roles[key]=suggestion(cols,aliases[key]);
    if(!lab.roles.predicted)lab.roles.baseline='';
  }
  function setDemo(){
    const c=fig();
    plot.src=source(c.sample);
    plot.mapping={...c.mapping};
    plot.values=Object.fromEntries(chartKeys.map(k=>[k,c[k]||'']));
  }
  function chooseChart(id){
    const c=pick(D.figures.charts,id);
    if(plot.id===c.id && plot.src)return;
    plot.id=c.id;
    if(!plot.src||plot.src.category==='demo')setDemo();
    else {
      plot.values={};
      guessChart();
    }
  }
  function chooseArt(id){
    art.id=pick(D.artwork.kinds,id).id;
    if(!art.dirty)art.text=artKind().example;
  }
  function sourceInfo(src){
    if(src.err)return `<div class="error" role="alert">${esc(src.err)}</div>`;
    if(!src.info)return '<div class="loading" role="status">正在读取表头…</div>';
    const d=src.info;
    return `<div class="st-info"><span><strong>${esc(number(d.rows))}</strong> 行</span><span><strong>${d.columns.length}</strong> 列</span><span>表头在第 ${d.header_row} 行</span>${d.encoding?`<span>${esc(d.encoding)}</span>`:''}</div>
      ${warnings(d.warnings?.slice(0,3))}${d.warnings?.length>3?`<small>另有 ${d.warnings.length-3} 条提示，详见报告。</small>`:''}`;
  }
  function sourceBox(){
    const l=mode==='lab', src=current().src, demo=src.category==='demo', d=src.info;
    const filename = src.file?.name || src.sample.split('/').pop();
    const help = l?'CSV、TSV、XLSX · 50 MiB 以内':'CSV · 40 MiB 以内';
    const sheets=d?.sheets||src.sheets||[];
    const choices = sheets.length ? `<label>工作表<select name="sheet">${optionList(sheets,d?.sheet||src.sheet)}</select></label>` : '';
    return `<div class="st-source">
      <label class="drop st-drop"><input id="st-file" type="file" aria-label="选择数据文件" accept="${l?'.csv,.tsv,.xlsx':'.csv'}">
        <span class="st-upload"><svg viewBox="0 0 24 24" class="ico" aria-hidden="true"><path d="M12 16V3M7 8l5-5 5 5M4 15v5h16v-5"/></svg></span>
        <span><b>选择数据文件</b>，或拖到这里<small>${help}</small></span>
      </label>
      <div class="st-source-line">
        <span class="badge ${src.err?'warn':demo?'':'ok'}">${src.err?'未读取':demo?'示例':src.category==='carry'?'实验输出':'已选择'}</span>
        <strong title="${esc(filename)}">${esc(filename)}</strong>
        ${!demo?btn('换回示例','stDemo','','ghost mini'):fileLink(src.sample,'下载示例')}
      </div>${choices}${sourceInfo(src)}
      ${src.err&&src.category!=='invalid'?btn('重试读取','stRetry','','btn mini'):''}</div>`;
  }
  function columnSelect(key,label,blank,required=false){
    const l=mode==='lab', cols=current().src.info?.columns||[];
    const chosen=(l?lab.roles:plot.mapping)[key];
    return `<label><span>${esc(label)}${required?' <i class="st-required" aria-label="必选">*</i>':''}</span>
      <select name="${esc(key)}" data-column="${esc(key)}" ${!cols.length?'disabled':''}>${optionList(cols,chosen,blank)}</select></label>`;
  }
  function sourcePanel(){
    const names=lab.src.info?.columns||[];
    return `<div class="card stack">${section('1','读取实验表')}${sourceBox()}
      ${names.length?`<div class="st-column-list"><div class="head"><strong>原表字段</strong><small>共 ${names.length} 列</small></div>
      <div class="chips">${names.map(name=>`<span class="tag">${esc(name)}</span>`).join('')}</div></div>`:''}
      ${lab.src.category==='demo'?`<div class="notice">示例采用安大略湖月水位回测，单位为米。可直接运行，比较模型和基线在不同季节的误差。${link('lab/example/results/report.md','查看参考报告 ↗')}</div>`:''}
      </div>`;
  }
  function labOptions(){
    const selectIndex=i=>columnSelect(...labFields[i]);
    return `<div class="card stack">${section('2','设置分析字段',`<div class="buttons">${btn('按列名匹配','stGuess','','ghost mini')}${btn('清空选择','stClear','','ghost mini')}</div>`)}
      <p class="muted">只检查数据质量时可全部留空。分组统计和预测评估按下方选择追加。</p>
      <div class="twocol">${[0,1,2].map(selectIndex).join('')}<label>目标与预测的单位<input name="unit" maxlength="64" placeholder="如 m 或 kg" value="${esc(lab.roles.unit)}"></label></div>
      <div class="st-rule"></div><h4>评估已有预测 <small>可选</small></h4>
      <div class="twocol">${[3,4,5].map(selectIndex).join('')}<small class="st-check">实测、预测和基线需为不同列，且每行对应同一个对象、时间和单位。</small></div>
      ${localModel('整理英文结果','基础分析已含中英文报告。选用本机模型可另生成一版结果段落和复核建议。')}
      <div class="st-submit">${btn(lab.src.category==='demo'?'运行示例分析':'分析实验数据','stRun','','primary')}</div></div>`;
  }
  function labPage(){
    return `${heading('实验数据','检查缺失和异常，比较分组与预测误差，整理中英文结果。',link('lab/README.md','数据说明 ↗','btn'))}
      <div id="st-workbench" class="st-workbench">${labInner()}</div>`;
  }
  function labInner(){
    return `<div class="st-grid st-lab"><div class="stack">${sourcePanel()}
      <details><summary>能导出哪些结果？</summary>
      <p>每次运行保存原始行号、字段统计、异常标记及整理表。预测评估另含可绘图的逐行残差和分组指标。</p>
      <p>异常和重复记录保留待核查。训练与测试标记请放在 split 列，报告中的总体指标会同时包含两者。</p></details>
      </div>${labOptions()}</div>`;
  }
  function chartOptions(){
    const c=fig(),src=plot.src;
    const titleNames=['图内标题','横轴标题','纵轴标题','图下注释'];
    const hints=['可留空，改用论文图注','变量名和单位','变量名和单位','时间窗、区间定义或数据来源'];
    return `<div class="card stack st-controls">
      ${section('1','绘图数据',go('lab','Excel 转 CSV →'))}
      ${sourceBox()}
      <div class="st-rule"></div>
      ${section('2','对应数据列',btn('按列名匹配','stGuess','','ghost mini'))}
      <div class="twocol st-map">${c.fields.map(f=>columnSelect(f.key,f.label,f.required?'请选择列':'不使用',f.required)).join('')}</div>
      <details><summary>图题、坐标和注释</summary><div class="stack">
        ${chartKeys.map((key,i)=>`<label>${titleNames[i]}<input name="${key}" placeholder="${hints[i]}" maxlength="${[145,95,95,350][i]}" value="${esc(plot.values[key])}"></label>`).join('')}
      </div></details>
      <label><input type="checkbox" name="paper" ${plot.paper?'checked':''}>大字号排版 <small>按插入论文后的实际宽度复核字号与标签间距。</small></label>
      <div class="st-submit">${btn(src.category==='demo'?'用示例数据绘制':'生成数据图表','stRun','','primary')}
       <small>导出 300 DPI PNG、SVG、PDF 和复现参数</small></div>
    </div>`;
  }

  function artOptions(){
    return `<div class="card stack st-controls">
      ${section('1','描述示意图',`<div class="buttons">${btn('载入本图示例','stDemo','','ghost mini')}${btn('清空','stClear','','ghost mini')}</div>`)}
      <textarea rows="8" id="st-text" aria-label="图形描述或 JSON 源文件" name="text" placeholder="请输入一条研究流程，或粘贴图的 JSON 源文件">${esc(art.text)}</textarea>
      <div class="row"><small id="st-count">${art.text.length} 字符</small>${btn('复制输入','stCopy','input','ghost mini push')}<label class="st-import">导入 TXT / JSON<input type="file" id="st-import" accept=".txt,.json"></label></div>
      <div class="st-grammar"><p><code>标题：风险分析</code> 定义图题</p><p><code>观测 | 统一单位 → 建模 → 验证</code> 说明和顺序</p><p><code>缺失 -[是]-&gt; 处理</code> 在箭头上添加条件</p></div>
      <small>每条路径写一行。同名节点自动合并，最多 18 个节点。修改图源 JSON 时会保留原有连接。</small>
      ${localModel('提取原文中的步骤','无需模型即可绘制。可选本地模型整理短语，JSON 源文件直接渲染。')}
      <div class="st-submit">${btn('生成文字示意图','stRun','','primary')}
        <small>导出 PNG、SVG、PDF 和可编辑 JSON</small></div>
    </div>`;
  }
  function previewBox(){
    const c=spec(),theme=style(),path=preview(c.id,theme.id);
    return `<div class="card stack st-preview">
      <div class="st-quick"><label>图型<select name="kind">${optionList(isArt()?D.artwork.kinds:D.figures.charts,c.id)}</select></label>
       ${btn('浏览全部图型 ↓','stBrowse','','ghost')}</div>
      <div class="st-canvas">
        <div class="head">${stamp(isArt()?'示意图样例':'样例 · '+c.source)}${link(path,'查看原图 ↗')}</div>
        <a href="${esc(url(path))}" target="_blank" rel="noopener"><img src="${esc(url(path))}" alt="${esc(c.alt||c.name+'示意图')}"></a>
        <small>${esc(c.description)}</small>
      </div>
      <div class="head"><h3>配色与风格</h3>${btn('同图对比','stCompare','','ghost mini')}</div>
      <div class="st-styles">${styles().map(s=>`<button type="button" data-act="stStyle" data-value="${esc(s.id)}" aria-pressed="${s.id===theme.id}" title="${esc(s.description)}">
        <span class="swatches">${(s.colors||s.palette).map(col=>`<span style="background:${esc(col)}"></span>`).join('')}</span>
        ${esc(s.name)}</button>`).join('')}</div>
      <small>${esc(theme.description)}</small>
    </div>`;
  }
  function promptText(intent){
    const c=spec(),s=style(),t=prompts.find(v=>v.id===intent);
    const brief = isArt() ?
      `基于原文规划一张${c.name}。${c.description}\n列出标题、节点、连线方向与条件。示意图中不添加未提供的实验数据。`:
      `用所给数据绘制${c.name}。${c.prompt}\n${Object.entries(plot.mapping).filter(([,v])=>v).map(([k,v])=>`${k} = ${v}`).join('，')}\n图题与坐标单位从实际数据核对。`;
    return [t?.text,brief,`使用${s.name}风格。${s.prompt||s.description} 配色 ${(s.colors||s.palette).join(' / ')}。`,isArt()?`原文\n${art.text}`:''].filter(Boolean).join('\n\n');
  }
  function promptPanel(){
    const all=prompts.filter(p=>isArt()?['flow','illustration','audit','caption'].includes(p.id):!['illustration','flow'].includes(p.id));
    if(isArt())all.unshift({id:'local',name:'规划本地示意图'});
    const first=isArt()?'local':'plot';
    return `<details id="st-prompts"><summary>复制绘图或审图提示词</summary>
      <div class="stack"><select name="intent" aria-label="提示词用途">${optionList(all,first)}</select>
      <textarea id="st-prompt" rows="7" aria-label="可复制的绘图提示词" readonly>${esc(promptText(first))}</textarea>
      <div class="buttons">${btn('复制提示词','stCopy','prompt')}${link('figures/prompts.json','全部提示词 ↗')}</div></div></details>`;
  }
  function refreshPrompt(){
    const t=$('#st-prompt');
    if(t)t.value=promptText($('#st-prompts select')?.value);
  }
  function galleryItems(){
    const items=isArt()?D.artwork.kinds:D.figures.charts.filter(c=>(!plot.topic||c.topic===plot.topic)&&
      [c.id,c.name,c.topic,c.description,c.alt,c.source].join(' ').toLowerCase().includes(plot.search.trim().toLowerCase()));
    return items.map(c=>`<button type="button" class="thumb ${c.id===spec().id?'active':''}" data-act="stChoose" data-value="${esc(c.id)}" title="${esc(c.description)}">
      <img src="${esc(url(preview(c.id,style().id)))}" loading="lazy" alt="${esc(c.alt||c.name)}">
      <b>${esc(c.name)}</b><small>${esc(c.topic?c.topic+' · '+c.source:style().name)}</small></button>`).join('')||blank('没有符合条件的图型，试试清除筛选条件。');
  }
  function showGallery(){
    const holder=$('#st-gallery');
    if(holder)holder.innerHTML=galleryItems();
  }
  function galleryPanel(){
    const group=['',...new Set(D.figures.charts.map(c=>c.topic))];
    return `<div id="st-gallery-top">
      ${part(isArt()?'示意图样例':'图表样例',`<span class="muted">${esc(style().name)} · 点击样图切换</span>`)}
      ${isArt()?'':`<div class="bar"><div class="chips">${group.map(t=>btn(t||'全部','stTopic',t,'pill '+(plot.topic===t?'active':''))).join('')}</div><input type="search" name="filter" placeholder="查找图型、用途或数据来源" aria-label="筛选图表" value="${esc(plot.search)}">${btn('重置','stReset','','ghost mini')}</div>`}
      <div id="st-gallery" class="tiles">${galleryItems()}</div></div>`;
  }
  function figureInner(){
    return `<div class="st-grid"><div class="stack" id="st-preview-wrap">${previewBox()}${promptPanel()}</div>
      ${isArt()?artOptions():chartOptions()}</div>
      ${galleryPanel()}
      <div class="buttons st-more">${isArt()?link('artwork/README.md','语法与图标 ↗'):link('figures/cases.md','读图与误用案例 ↗')+link('figures/sources/attribution.md','样例来源 ↗')+link('figures/research.md','设计参考 ↗')}</div>`;
  }
  function page(key,arg){
    mode=key==='lab'?'lab':arg==='art'?'art':'chart';
    if(mode==='lab')return labPage();
    if(isArt())chooseArt(art.id);
    else chooseChart(arg || plot.id);
    return `${heading('科研生图','从数据绘制图表，或用文字制作研究示意图。样例预览随风格切换。',link(isArt()?'artwork/README.md':'figures/guide.md','绘图手册 ↗','btn'))}
      <div class="st-switch">${go('figures/'+plot.id,'数据图表 · '+D.figures.charts.length,isArt()?'':'active')}${go('figures/art','文字示意图 · '+D.artwork.kinds.length,isArt()?'active':'')}</div>
      <div id="st-workbench" class="st-workbench">${figureInner()}</div>`;
  }
  function setOptions(){
    const model=$('#st-workbench [name="model"]');
    if(model&&[...model.options].some(v=>v.value===current().model))model.value=current().model;
    const submit=$('#st-workbench [data-act="stRun"]');
    if(submit)submit.disabled=!isArt()&&!current().src.info;
  }
  function redraw(){
    const container=root();
    if(!container)return;
    const open=[...container.querySelectorAll('details')].map(d=>d.open);
    container.innerHTML=mode==='lab'?labInner():figureInner();
    [...container.querySelectorAll('details')].forEach((d,i)=>d.open=!!open[i]);
    setOptions();
  }
  async function inspect(auto=false){
    const owner=current(),s=owner.src;
    if(!s||s.pending||s.info||s.category==='invalid')return;
    const serial=++s.serial;
    s.pending=true;
    s.err='';
    try{
      const d=await post('columns',{sample:s.sample,sheet:s.sheet},s.file);
      if(serial!==s.serial||owner.src!==s)return;
      s.info=d;
      s.sheet=d.sheet||'';
      if(auto && owner===plot)guessChart();
    }catch(e){
      s.err=e.message;
    }finally{
      s.pending=false;
      if(root()&&current()===owner&&owner.src===s)redraw();
    }
  }
  function newSource(file){
    if(!file)return;
    const l=mode==='lab';
    if(!(l?/\.(csv|xlsx|tsv)$/i:/\.csv$/i).test(file.name)||file.size>(l?50:40)*1024*1024){
      current().src=source('',file,'invalid');
      current().src.err=l?'请选择 50 MiB 以内的 CSV、TSV 或 XLSX 文件。':'请选择 40 MiB 以内的 CSV 文件。Excel 可先在实验数据中导出。';
      if(l)lab.roles={};else{plot.mapping={};plot.values={};}
      redraw();
      return;
    }
    current().src=source('',file,'upload');
    if(l)lab.roles={};
    else {plot.mapping={};plot.values={};}
    redraw();inspect(true);
  }
  function setStyle(id){
    current().style=pick(styles(),id).id;
    const input=$('#st-prompts select')?.value;
    $('#st-preview-wrap .st-preview').outerHTML=previewBox();
    $('#st-gallery-top').outerHTML=galleryPanel();
    if(input)refreshPrompt();
  }
  function choose(id){
    if(isArt())chooseArt(id);
    else{
      chooseChart(id);
      history.replaceState(null,'','#figures/'+encodeURIComponent(plot.id));
    }
    redraw();
    if(!isArt())inspect();
  }
  function bind(){
    const container=root();
    if(!container)return;
    setOptions();
    if(!isArt())inspect();
    if(mode!=='lab'&&!prompts.length){
      if(!promptLoad)promptLoad=get(url('figures/prompts.json')).then(v=>prompts=v).catch(()=>{promptLoad=null});
      promptLoad.then(()=>{const el=$('#st-prompts');if(el&&prompts.length){const open=el.open;el.outerHTML=promptPanel();$('#st-prompts').open=open;}});
    }
    container.oninput=ev=>{
      const v=ev.target;
      if(v.name==='text'){
        art.text=v.value;art.dirty=true;
        $('#st-count').textContent=v.value.length+' 字符';refreshPrompt();
      }else if(v.name==='filter'){plot.search=v.value;showGallery();}
      else if(v.name==='unit')lab.roles.unit=v.value;
      else if(chartKeys.includes(v.name))plot.values[v.name]=v.value;
    };
    container.onchange=async ev=>{
      const v=ev.target;
      if(v.id==='st-file')newSource(v.files[0]);
      else if(v.id==='st-import'){
        const f=v.files[0];if(!f)return;
        if(f.size>256*1024)return toast('图源文件过大，请缩短文本。');
        try{
          const text=await f.text();
          if(!container.isConnected)return;
          if(f.name.toLowerCase().endsWith('.json')){
            const obj=JSON.parse(text);
            if(!Array.isArray(obj.nodes)||!Array.isArray(obj.edges))throw Error('请选择示意图的 JSON 编辑源。');
            art.id=pick(D.artwork.kinds,obj.kind).id;
            art.style=pick(D.artwork.styles,obj.style).id;
          }
          art.text=text;art.dirty=true;redraw();
        }catch(e){toast('图源导入失败。'+e.message);}
      }else if(v.name==='kind')choose(v.value);
      else if(v.name==='sheet'){
        lab.src={...lab.src,sheet:v.value,sheets:lab.src.info?.sheets||lab.src.sheets,info:null,pending:false,err:''};
        lab.roles={};redraw();inspect();
      }else if(v.dataset.column){
        const obj=mode==='lab'?lab.roles:plot.mapping;
        if(v.value)obj[v.dataset.column]=v.value;else delete obj[v.dataset.column];
        refreshPrompt();
      }else if(v.name==='paper')plot.paper=v.checked;
      else if(v.name==='model')current().model=v.value;
      else if(v.name==='intent')refreshPrompt();
    };
    container.ondragover=ev=>{const t=ev.target.closest('.st-drop');if(t){ev.preventDefault();t.classList.add('st-over');}};
    container.ondragleave=ev=>ev.target.closest('.st-drop')?.classList.remove('st-over');
    container.ondrop=ev=>{
      const t=ev.target.closest('.st-drop');if(!t)return;
      ev.preventDefault(); t.classList.remove('st-over');newSource(ev.dataTransfer.files[0]);
    };
  }

  async function submit(_,button){
    const model=$('#st-workbench [name=model]')?.value||'';
    if(isArt()){
      const text=art.text.trim();
      if(!text)return toast('请填写图形描述或载入示例。');
      return run('illustrate',{text,kind:art.id,style:art.style,model},null,button);
    }
    const s=current().src;
    if(!s?.info)return toast('请先读取有效的表头。');
    if(mode==='lab'){
      const r=lab.roles;
      if(r.predicted&&!(r.actual||r.target))return toast('评价预测值需要实测列或目标列。');
      if(r.baseline&&!r.predicted)return toast('请先指定预测列，或清空基线列。');
      const vals=[r.actual||r.target,r.predicted,r.baseline].filter(Boolean);
      if(new Set(vals).size!==vals.length)return toast('实测、预测与基线需分别选择不同列。');
      if(r.group&&r.group===r.time_col)return toast('分组和时间应使用不同列。');
      return run('lab',{...r,sample:s.sample,sheet:s.sheet,model},s.file,button);
    }
    const map={...plot.mapping};
    for(const f of fig().fields){
      if(f.required&&!map[f.key]){
        $(`#st-workbench [data-column="${f.key}"]`)?.focus();
        return toast('请指定'+f.label+'。');
      }
    }
    const fields=Object.values(map).filter(Boolean);
    if(new Set(fields).size!==fields.length)return toast('请选择不同的数据列，避免重复映射。');
    return run('chart',{chart:plot.id,style:plot.style,sample:s.sample,mapping:map,...plot.values,paper:plot.paper},s.file,button);
  }
  function reportOutput(job){
    const d=job.data,e=d.evaluation||{},q=d.quality||{},unit=d.roles?.unit||'';
    const top=metricRow([[number(d.rows),'有效表格行'],[d.columns.length,'字段'],[number(q.missing_cells),'缺失单元格'],[number(q.duplicate_rows),'重复记录'],[number(q.flagged_outliers),'异常标记']]);
    const hasFile = n => job.files?.some(f=>f.name===n);
    const scoreRows = [['模型',e.model],['基线',e.baseline]].filter(([,v])=>v).map(([k,v])=>[k,v.n,v.mae,v.rmse,v.bias_actual_minus_predicted,v.r2,v.mape_pct]);
    const scores = !e.model?'':`<div class="card stack"><div class="head"><h3>配对预测误差</h3><small>总体 · 未参与 ${esc(e.excluded)} 行${unit?' · '+esc(unit):''}</small></div>
      ${table(['预测','配对数','MAE','RMSE','平均偏差','R²','MAPE (%)'],scoreRows)}
      <small>偏差按实测减预测计算。MAPE 跳过实测为零的行。总体可能含训练样本，请单独核对测试集。</small>
      ${d.metrics?.length>1?`<details><summary>按分组、时间和数据划分复核</summary>${table(['范围','子集','配对数','模型 MAE','模型 RMSE','基线 MAE','基线减模型 MAE'],d.metrics.slice(1,201).map(a=>[a.scope,a.slice,a.model_n,a.model_mae,a.model_rmse,a.baseline_mae,a.improvement_delta_mae]))}${d.metrics.length>201?'<small>列出前 200 项，完整指标见 metrics.csv。</small>':''}</details>`:''}</div>`;
    const ai=d.ai?.result;
    return `<div class="stack st-result">
      ${top}
      ${warnings(d.warnings?.slice(0,5))}
      ${scores}
      <div class="card stack"><div class="head"><h3>选择对应的绘图 Skill</h3><small>下载数据后交给自己的 Agent</small></div>
        <div class="buttons">${hasFile('residuals.csv')?btn('观测与预测','stCarry','parity','primary')+btn('残差诊断','stCarry','residual'):''}
        ${hasFile('tidy.csv')?btn('折线图样例','stCarry','line'):''}${hasFile('groups.csv')?btn('比较分组均值','stCarry','bar'):''}</div>
        <small>请先核对绘图字段。缺失值仍保留在输出表中，绘图前需按研究方案处理。</small></div>
      <div class="card stack"><div class="head"><h3>英文结果初稿</h3>${btn('复制英文','stCopy','english','btn mini')}</div>
        <div class="en st-body">${esc(d.english)}</div>
        <details><summary>可复制的结果整理提示词</summary><pre>${esc(d.prompt)}</pre>${btn('复制提示词','stCopy','labPrompt','btn mini')}</details></div>
      ${ai?`<div class="card stack"><div class="head"><h3>本地模型建议</h3>${btn('复制建议','stCopy','aiEnglish','btn mini')}</div>
         ${d.ai.direction_alert?'<div class="error">模型可能颠倒了比较方向。下方已换回程序按实测值生成的文字，模型原始回答保存在使用记录中。</div>':''}
         ${d.ai.new_numbers?.length?`<div class="error">以下数字未与输入事实匹配，使用前请逐一核实。${esc(d.ai.new_numbers.join('、'))}</div>`:''}
         <div class="en st-body">${esc(ai.english)}</div>${(ai.notes||[]).map(s=>`<p>${esc(s)}</p>`).join('')}<div class="notice">${esc(ai.test)}</div></div>`:''}
      <details open><summary>完整统计报告与字段诊断</summary>
        <div class="buttons">${btn('复制 Markdown','stCopy','markdown','btn mini')}${go('lab','调整分析设置')}</div>
        <div class="prose">${d.html||`<pre>${esc(d.markdown)}</pre>`}</div></details>
    </div>`;
  }
  function figureOutput(job){
    const d=job.data,diagram=job.type==='illustrate',o=d.meta||{},s=d.spec||{};
    const c=diagram?pick(D.artwork.kinds,d.kind):pick(D.figures.charts,d.chart);
    const theme=pick(diagram?D.artwork.styles:D.figures.styles,d.style);
    const badges=[c.name,theme.name,...(diagram?[s.nodes.length+' 个节点',s.edges.length+' 条连接']:[o.rows+' 行',o.dpi+' DPI',o.source_type==='provided CSV'?'输入数据':'示例 · '+o.source_type])];
    const info=diagram?
      `<details><summary>可编辑 JSON 源文件</summary><pre>${esc(JSON.stringify(s,null,2))}</pre>${btn('复制 JSON','stCopy','spec','btn mini')}</details>`:
      `<div class="card stack"><div class="head"><h3>字段与复现信息</h3>${o.source_notes?link(o.source_notes,'样例来源 ↗'):''}</div>
      ${table(['图表字段','原表列名','数值范围'],Object.entries(o.mapping||d.mapping||{}).map(([k,v])=>[c.fields.find(f=>f.key===k)?.label||k,v,Array.isArray(o.ranges?.[k])?o.ranges[k].map(number).join(' 至 '):'—']))}
      <small>源文件 SHA-256　${esc(o.sha256)}</small>
      <div class="buttons">${btn('复制图注提示词','stCopy','caption','btn mini')}${btn('复制复现参数','stCopy','meta','btn mini')}</div></div>`;
    return `<div class="stack st-result"><div class="card stack">
      <div class="head"><div class="chips">${badges.map(t=>stamp(t)).join('')}</div>${link(d.image,'查看原图 ↗')}</div>
      <a href="${esc(url(d.image))}" target="_blank" rel="noopener"><img class="art" src="${esc(url(d.image))}" alt="${esc(job.title)}"></a>
      ${warnings(diagram?d.warnings:o.warnings)}
      <div class="buttons">${diagram?go('figures/art-'+d.kind,'查看示意图 Skill','primary')+btn('复制编辑源','stCopy','spec'):go('figures/'+d.chart,'查看绘图 Skill','btn')}${fileLink(d.image,'下载 PNG')}</div>
      </div>${info}</div>`;
  }
  function result(job){
    currentJob=job;
    return job.type==='lab'?reportOutput(job):figureOutput(job);
  }

  act.stChoose=id=>{choose(id);root()?.scrollIntoView({block:'start'});};
  act.stStyle=id=>setStyle(id);
  act.stBrowse=()=>$('#st-gallery-top')?.scrollIntoView({behavior:'smooth',block:'start'});
  act.stCompare=()=>modal('比较风格 · '+spec().name,`<div class="twocol">${styles().map(s=>`<button type="button" class="thumb ${s.id===style().id?'active':''}" data-act="stComparePick" data-value="${esc(s.id)}"><img src="${esc(url(preview(spec().id,s.id)))}" alt="${esc(s.name)}"><b>${esc(s.name)}</b><small>${esc(s.description)}</small></button>`).join('')}</div>`);
  act.stComparePick=id=>{closeModal();if(root())setStyle(id);};
  act.stTopic=t=>{
    plot.topic=t;
    for(const b of $$('#st-gallery-top [data-act=stTopic]'))b.classList.toggle('active',b.dataset.value===t);
    showGallery();
  };
  act.stReset=()=>{plot.search='';$('#st-gallery-top [name=filter]').value='';act.stTopic('');};
  act.stRun=submit;
  act.stDemo=()=>{
    if(isArt()){art.text=artKind().example;art.dirty=false;}
    else if(mode==='lab'){lab.src=source(labSample);lab.roles={...lakeRoles};}
    else setDemo();
    redraw();if(!isArt())inspect();
  };
  act.stRetry=()=>{current().src.err='';redraw();inspect(true);};
  act.stClear=()=>{
    if(isArt()){art.text='';art.dirty=true;}else lab.roles={};
    redraw();if(isArt())$('#st-text')?.focus();
  };
  act.stGuess=()=>{
    if(!current().src.info)return toast('请先读取表头。');
    if(mode==='lab')guessLab();else guessChart();
    redraw();toast('已按相近列名预选，请复核字段和单位。');
  };
  act.stCopy=k=>{
    const d=currentJob?.data||{};
    const options={input:art.text,prompt:$('#st-prompt')?.value,labPrompt:d.prompt,english:d.english,
      aiEnglish:d.ai?.result?.english,markdown:d.markdown,spec:JSON.stringify(d.spec,null,2),meta:JSON.stringify(d.meta,null,2),
      caption:`根据随附原始数据、图和以下参数拟写英文图注。说明对象、时段、单位、样本、颜色或区间的含义和来源。只有能够核实的结论才可写入图注，另列缺失证据。\n${JSON.stringify(d.meta,null,2)}`};
    if(options[k])return copy(options[k]);
    toast('暂无可复制内容。');
  };
  act.stCarry=id=>{
    const name=id==='line'?'tidy.csv':id==='bar'?'groups.csv':'residuals.csv';
    const f=currentJob?.files?.find(v=>v.name===name);
    if(!f)return toast('当前任务缺少对应的 CSV 文件。');
    location.hash='figures/'+id;
  };
  return {page,bind,result};
})();
function studioPage(key,arg){return studioUI.page(key,arg);}
function studioInit(key,arg){studioUI.bind(key,arg);}
function studioResult(job){return studioUI.result(job);}

