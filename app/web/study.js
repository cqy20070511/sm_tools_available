(() => {

  'use strict';
  // View state stays in this workbench tab. Uploaded documents never enter storage here.
  const studies = {
    '2023Y':['二手帆船定价','按船型留出，拆开看地区和船型误差。'],
    '2024C':['网球比赛势头','只从更早轮次学习，检验连赢能否帮助预测。'],
    '2025C':['奥运奖牌预测','逐届回测，核对候选名单之外漏掉的奖牌。'],
    '2026C':['观众投票反演','用两种方式交叉核验投票比例的可能范围。']
  };
  const intentNames = {
    optimize:'优化与调度',simulate:'机理与仿真',estimate:'估计与反演',predict:'预测与不确定性',
    compare:'评价与权衡',network:'网络与路径',policy:'政策与建议',classify:'分类与识别',spatial:'空间分析'
  };
  const roles = {task:'分析任务',deliverable:'特别交付',constraint:'限制',optional:'可选与示例',
    format:'通用格式',context:'背景与待核对',title:'题名'};
  const domains = {
    '连续机理与仿真':'ode pde monte_carlo markov agent_based system_dynamics queue inverse interpolation curve_fit cubic_spline smoothing_spline mm1 mmc',
    '规划与搜索':'lp milp nonlinear multiobjective heuristic dynamic_programming robust simulation_optimization ga simulated_annealing pso aco nsga2 lagrange bayes_opt',
    '网络与空间':'shortest_path flow facility network route spatial dijkstra floyd_warshall max_flow',
    '回归与统计':'regression glm mixed_effects survival bayesian bootstrap causal hypothesis ranking logistic ols wls ridge lasso gpr did',
    '机器学习':'tree clustering pca knn svm random_forest xgboost kmeans dbscan mlp naive_bayes',
    '时间序列':'time_series state_space grey arima ets prophet kalman lstm',
    '评价与决策':'ahp entropy topsis fuzzy game_theory sensitivity dea vikor critic gra sobol morris'
  };
  const domain = id=>Object.keys(domains).find(key=>domains[key].split(' ').includes(id)) || '其他方法';
  const method = id=>D.methods.find(m=>m.id===id);
  const caseById = id=>D.cases.find(c=>c.id===id);
  const typeName = id=>D.types.find(t=>t.id===id)?.title.split(' · ')[0] || id;
  const letters=()=>D.types.map(i=>i.id);
  const plainTags = arr=>arr.map(s=>`<span class="tag">${esc(s)}</span>`).join('');
  const mLink = id=>go(`methods/${id}`,method(id)?.title || id,'pill');
  const fg = id=>D.figures?.charts?.find(x=>x.id===id);
  const ext = u=>{try{return new URL(u).hostname.replace(/^www\./,'')}catch{return '参考资料'}};
  const emptyFilter = `<div class="empty">暂无匹配结果。可缩短关键词或调整筛选条件。</div>`;
  const textList = items=>`<ul class="st-list">${items.map(t=>`<li>${esc(t)}</li>`).join('')}</ul>`;
  const numbered = entries=>`<ol class="st-steps">${entries.map(t=>`<li>${esc(t)}</li>`).join('')}</ol>`;
  const trialLabel = window.MCM_STATIC?'Python 模板':'可试算';
  const status = m=>stamp(m.template?trialLabel:'扩展讲解',m.template?'ok':'');
  const field = (a,b)=>`<div class="st-field"><h4>${esc(a)}</h4><p>${esc(b)}</p></div>`;
  const option = (letter,selected='')=>opt(letter,`${letter} · ${typeName(letter)}`,selected===letter);
  const studyLink = key=>Object.hasOwn(studies,key)?link(`methods/studies/${key}/README.md`,`${key} 实证复盘`,'btn mini'):'';
  function originalPath(c,name){
    if(!name)return '';
    if(window.MCM_STATIC)return c.originals?.[name]||'';
    if(c.originals)return c.originals[name]||'';
    return !window.teamRequest&&D.installs?.['corpus/text']!==false?'corpus/raw/'+name:'';
  }
  function sourceLinks(c){
    const pdf=/\.pdf$/i.test(c.file)?originalPath(c,c.file)||(/\.pdf$/i.test(c.url)?c.url:''):'';
    const original=window.MCM_STATIC?(originalPath(c,c.file)||c.url):pdf;
    const kind=pdf?(pdf.startsWith('http')?'来源 PDF':'原题 PDF'):/\.zip$/i.test(c.file)?'原题 ZIP':'原题网页';
    return `<div class="chips">${desk.star("read/"+c.id,c.name||c.title)}${taskKit.addButton("case:"+c.id)}
    ${original?link(original,kind,'btn mini'):''}
    ${c.official&&original?.replaceAll(' ','%20')!==c.official?link(c.official,'官方入口','btn mini'):''}
    ${studyLink(c.id)}
    ${go(`papers/${c.id}`,'同题论文','btn mini')}${go('anatomy/'+c.id,'同题结构','btn mini')}
    </div>`;
  }
  const attached = c=>(c.attachments||[]).length?`<div class="st-files"><small>题给附件</small>${c.attachments.map(name=>originalPath(c,name)?link(originalPath(c,name),name):esc(name)+'（请从原题来源获取）').join(' ')}</div>`:'';
  const tabSet = (rows,first=rows[0][0])=>`<div class="st-tabs" data-st-tabs>
      <div class="tabs">${rows.map(([id,title])=>btn(title,'studyTab',id,first===id?'active':'st-tab')).join('')}</div>
      ${rows.map(([id,title,body])=>`<div class="st-pane" data-st-panel="${esc(id)}"${id===first?'':' hidden'}>${body}</div>`).join('')}
    </div>`;
  act.studyTab=(value,button)=>{
    const container=button.closest('[data-st-tabs]');
    for(const b of container.firstElementChild.children){
      b.classList.toggle('active',b===button);
      b.setAttribute('aria-pressed',b===button?'true':'false');
    }
    for(const panel of container.children)if(panel.dataset.stPanel)panel.hidden=panel.dataset.stPanel!==value;
  };

  // Problem reader
  let activeCase='';
  const caseDescription = c=>`<div class="st-focus">
    <div class="chips">${stamp(`${c.contest} · ${c.id}`)}${c.pages?`<small>${esc(c.pages)} 页</small>`:''}
    ${c.ocr&&!window.MCM_STATIC?stamp('OCR 文本','warn'):''}</div>
    <h2>${esc(c.name||c.title)}</h2>
    ${c.name!==c.title?`<p class="st-english-title">${esc(c.title)}</p>`:''}
    <p>${esc(D.guides?.[c.id]?.title||c.hint||'先读原题，再确定每一问所需的输入与交付。')}</p>
    ${D.guides?.[c.id]?`<div class="buttons storyAction">${go('read/'+c.id,'直接读中文导读 →','primary')}<small>从一道具体问题开始，读懂每一问为什么要做。</small></div>`:''}
    <div class="buttons">${window.MCM_STATIC?'':btn('查看原文','studyRead',c.id,'btn mini')}${sourceLinks(c)}</div>${attached(c)}
  </div>`;
  const pickOptions = c=>D.cases.filter(x=>x.year===c.year).slice().sort((a,b)=>a.id.localeCompare(b.id))
    .map(q=>opt(q.id,`${q.problem} · ${q.name||q.title}`,q.id===c.id)).join('');
  function archivePage(arg){
    const c=caseById(String(arg||'').toUpperCase()) || caseById(activeCase) || caseById('2026A') || D.cases[0];
    activeCase=c.id;
    const years=[...new Set(D.cases.map(q=>q.year))].sort((a,b)=>b-a);
    const picker=`<div class="st-pickers">
      <label>年份<select id="st-year">${years.map(y=>opt(y,`${y} 年`,y===c.year)).join('')}</select></label>
      <label>题目<select id="st-case">${pickOptions(c)}</select></label>
    </div><div id="st-focus">${caseDescription(c)}</div>`;
    return heading('历年真题','按年份和题号浏览原题、附件与已有中文导读。',go('types','题型指南 →','btn'))+
    `<div class="grid st-problem"><section id="st-form" class="card">${picker}</section>
    <aside class="stack">
      <section class="card"><div class="head"><h3>跟着真实数据做一次</h3>${link('methods/studies/README.md','查看全部')}</div>
        ${Object.entries(studies).reverse().map(([id,[title]])=>`<div class="st-practice">${stamp(id)}${link('methods/studies/'+id+'/README.md',title+' ↗')}</div>`).join('')}
      </section>
    </aside></div>
    ${part(window.MCM_STATIC?'全部真题':'浏览本地题库','<small id="st-case-count" aria-live="polite"></small>')}
    <div class="bar"><input id="st-case-q" type="search" aria-label="搜索题库" placeholder="按年份、题号、中英文题名或方法搜索">
       <select id="st-case-kind" aria-label="按题号筛选">${opt('','全部题号')}${[...letters(),'Y','Z'].map(x=>opt(x,x+' 题')).join('')}</select>
       ${btn('重置','studyCasesReset','','ghost')}</div><div id="st-case-list" class="cards"></div>`;
  }
  function selectCase(c){
    if(!c)return;
    activeCase=c.id;
    history.replaceState(history.state,'','#archive/'+c.id);
    $('#st-year').value=c.year;
    $('#st-case').innerHTML=pickOptions(c);
    $('#st-focus').innerHTML=caseDescription(c);
  }
  function filterCases(){
    const q=$('#st-case-q').value.trim().toLowerCase(),kind=$('#st-case-kind').value;
    const rows=D.cases.filter(c=>(!kind||c.problem===kind)&&[c.id,c.contest,c.name,c.title,c.hint,D.guides?.[c.id]?.title,
      ...(c.methods||[]).map(id=>method(id)?.title)].join(' ').toLowerCase().includes(q));
    $('#st-case-count').textContent=`${rows.length} / ${D.cases.length} 道`;
    $('#st-case-list').innerHTML=rows.map(c=>`<div class="caseRow"><button class="st-case-item" data-act="studyPick" data-value="${esc(c.id)}">
      <span class="caseCode">${esc(c.id)}</span><span><strong>${esc(c.name||c.title)}</strong><small>${esc(D.guides?.[c.id]?.title||c.title)}</small></span>
      <small>${esc(c.contest)}${c.attachments?.length?' · 有附件':''}</small></button>${desk.star('read/'+c.id,c.name||c.title)}</div>`).join('')||emptyFilter;
  }
  act.studyCasesReset=()=>{$('#st-case-q').value='';$('#st-case-kind').value='';filterCases()};
  act.studyPick=id=>{
    const c=caseById(id);
    if(!c)return;
    selectCase(c);
    $('#st-form').scrollIntoView({block:'start'});
    $('#st-case').focus({preventScroll:true});
  };
  act.studyRead=async id=>{
    const c=caseById(id);
    if(!c)return;
    if(window.MCM_STATIC){
      modal(`${id} · ${c.name||c.title}`,`<p class="sub">以下链接会打开原题来源。若附件包含在压缩包中，请一并查看。</p>${sourceLinks(c)}${attached(c)}`);
      return;
    }
    const {text}=await get('/api/question/'+encodeURIComponent(id));
    modal(`${id} · ${c.name||c.title}`,`${sourceLinks(c)}${attached(c)}<p class="sub">文本提取可能遗漏图表、数学符号或换页内容，请以源文件为准。</p><pre class="st-raw">${esc(text)}</pre>`);
  };
  function initArchive(){
    $('#st-year').onchange=e=>{
      const choices=D.cases.filter(c=>String(c.year)===e.target.value);
      selectCase(choices.find(c=>c.problem===caseById(activeCase).problem) || choices.find(c=>c.problem==='A')||choices[0]);
    };
    $('#st-case').onchange=e=>selectCase(caseById(e.target.value));
    $('#st-case-q').oninput=filterCases;
    $('#st-case-kind').onchange=filterCases;
    filterCases();
  }

  // Method catalogue and experiment form
  const filters = {query:'',family:'',kind:'',letter:''};
  const drafts = new Map();
  const methodCard = m=>`<div class="methodRow"><a class="st-method" href="#methods/${esc(m.id)}">
    <span><strong>${esc(m.title)}</strong><small>${esc(m.theory?.title||m.plain)}</small></span>
    <small>${esc(domain(m.id))}</small><span>${status(m)}</span></a>
    ${desk.star('methods/'+m.id,m.title)}</div>`;
  function methodsPage(arg){
    const m=method(arg);
    if(m)return detail(m);
    const count=D.methods.filter(row=>row.template).length;
    return heading('算法解析',`${D.methods.length} 种方法，从变量定义、公式推导读到论文写法。另有 ${count} 个试算模板。`,
      `<div class="buttons">${go('knowledge','选型与比较','btn')}${link('methods/README.md','试算说明','btn')}${bookDownload()}</div>`)+
    `<div class="card st-filters">
        <div class="bar"><input aria-label="搜索方法" id="st-m-q" type="search" value="${esc(filters.query)}" placeholder="搜索算法名称、缩写或关键词">
        <select id="st-m-kind" aria-label="实现形式">${opt('','全部形式')}${opt('trial',trialLabel,filters.kind==='trial')}${opt('guide','扩展讲解',filters.kind==='guide')}</select>
        <select id="st-m-letter" aria-label="适用题型">${opt('','全部题型')}${letters().map(id=>option(id,filters.letter)).join('')}</select>
        ${btn('重置','studyMethodReset','','ghost')}
      </div>
        <div id="st-domains" class="chips">${['',...Object.keys(domains)].map(name=>btn(name||'全部方法','studyDomain',name,'pill'+(name===filters.family?' active':''))).join('')}</div>
        <div class="chips lessonShortcuts"><small>可以边读边调参数</small>${['regression','simulated_annealing','ga','ahp','entropy','topsis'].map(mLink).join('')}</div>
    </div>
    <div id="st-m-count" class="st-count" aria-live="polite"></div>
    <div id="st-method-list" class="cards"></div>`;
  }
  function filterMethods(){
    filters.query=$('#st-m-q').value;
    filters.kind=$('#st-m-kind').value;
    filters.letter=$('#st-m-letter').value;
    const q=filters.query.toLowerCase().trim().split(/\s+/);
    const results=D.methods.filter(m=>{
      if(filters.kind && Boolean(m.template)!==(filters.kind==='trial'))return false;
      if(filters.letter&&!m.types.includes(filters.letter))return false;
      if(filters.family && domain(m.id)!==filters.family)return false;
      const text=[m.id,m.title,m.theory?.title,m.theory?.idea,...(m.theory?.steps||[]).map(x=>x.title),m.plain,m.principle,m.inputs,m.outputs,...m.tags,...m.keywords].join(' ').toLowerCase();
      return q.every(x=>text.includes(x));
    });
    $('#st-m-count').textContent=`显示 ${results.length} / ${D.methods.length} 种方法 · ${results.filter(m=>m.template).length} 个${trialLabel}`;
    $('#st-method-list').innerHTML=results.map(methodCard).join('')||emptyFilter;
    for(const b of $('#st-domains').children){
      b.classList.toggle('active',b.dataset.value===filters.family);
      b.setAttribute('aria-pressed',String(b.dataset.value===filters.family));
    }
  }
  act.studyDomain=family=>{filters.family=family;filterMethods()};
  act.studyMethodReset=()=>{
    $('#st-m-q').value=$('#st-m-kind').value=$('#st-m-letter').value=filters.family='';
    filterMethods();
  };
  function trialBox(m){
    if(window.MCM_STATIC)return `<section class="card st-trial" id="st-trial">
      <div id="st-editor" class="st-editor"><div class="loading">读取教学示例…</div></div>
      <div class="buttons">${link('methods/'+m.template,'查看 Python 源码')}${go('skills/mcm-modeling','建模推导与实现 Skill')}${go('kit','查看任务包 →')}</div>
    </section>`;
    return `<section class="card st-trial" id="st-trial">
      <div class="head"><h3>代入参数试算</h3>${stamp('本机运行','ok')}</div>
      <p class="sub">默认是合成教学数据。修改后运行，结果与实际参数会自动保存。</p>
      <div class="notice st-param-help">${esc(trialHelp[m.id]||m.inputs)}</div>
      <div id="st-editor" class="st-editor"><div class="loading">读取示例参数…</div></div>
      <div class="buttons">${link('methods/'+m.template,'查看 Python 源码')}${link('methods/README.md','CSV 与进阶用法')}</div>
    </section>`;
  }
  function detail(m){
    const nearby=D.methods.filter(c=>c.parent===m.id);
    const parent=m.parent&&method(m.parent);
    const withExample=D.cases.filter(c=>D.guides?.[c.id]?.parts.some(p=>p.method===m.id));
    const related=[...new Set([...withExample,...D.cases.filter(c=>c.methods?.includes(m.parent||m.id))])].slice(0,5);
    if(m.lecture)return lectureUI.render(m,domain(m.id),m.template?trialBox(m):'',related.map(caseLine).join(''),[parent,...nearby].filter(Boolean).map(x=>mLink(x.id)).join(''));
    const right=m.template?trialBox(m):`<section class="card st-outline">
      <div class="eyebrow">Further reading</div><h3>如何继续练习</h3>
      <p class="sub">本卡提供原理和适用边界。${parent?'可从下方相关模板起步，核对其实现范围后再改写。':'可查看文档中的原理和实现示例，再选择相同数据划分下的对照方法。'}</p>
      ${parent?`<div class="st-divider">${methodCard(parent)}</div>`:''}
      <div class="st-divider">${link(m.sources[0],'打开参考资料','btn')}${go('methods','全部方法','ghost')}</div></section>`;
    return `<div class="st-breadcrumb">${go('methods','← 算法目录')}<span> / </span>${esc(domain(m.id))}</div>
      ${heading(m.title,m.plain,`<div class="chips">${status(m)}${plainTags(m.tags)}</div>`)}
      <div class="grid st-detail"><div class="stack">
        <section class="card"><div class="head"><h3>怎么理解</h3><div class="chips">${m.types.map(x=>go('types/'+x,x+' 题','badge')).join('')}</div></div>
          <p class="st-equation">${esc(m.principle)}</p>
          ${field('应用示例',m.example)}${field('适用前提',m.assumptions)}
          <hr class="divider"><div class="twocol">${field('准备哪些输入',m.inputs)}${field('得到什么输出',m.outputs)}</div>
        </section>
        <section class="card"><h3>怎样应用</h3>${numbered(m.steps)}${field('对照方案',m.baseline)}${field('计算代价',m.cost)}</section>
        <section class="card"><h3>核验结果</h3><div class="error st-divider">${esc(m.pitfalls)}</div>
          ${field('独立检验',m.validation)}${field('敏感性分析',m.sensitivity)}</section>
        <section class="card"><div class="head"><h3>写进论文</h3>${btn('复制句式','studyQuote',m.id,'btn mini')}</div>
          <blockquote class="en" lang="en">${esc(m.writing)}</blockquote>
          <small>只填入已实际计算的结论、单位和区间，并保留相应依据。</small></section>
      </div><aside class="stack">${right}
        <section class="card"><h3>参考资料</h3>
          ${m.sources.map((u,i)=>link(u,`${i+1}. ${ext(u)}`,'st-ref')).join('')}
        </section>
        ${nearby.length?`<section class="card"><h3>扩展方法</h3><div class="chips st-divider">${nearby.map(x=>mLink(x.id)).join('')}</div></section>`:''}
        ${related.length?`<section class="card"><h3>相关真题</h3>${related.map(caseLine).join('')}</section>`:''}
      </aside></div>`;
  }
  act.studyQuote=id=>copy(method(id).writing);
  const compact = v=>Array.isArray(v)&&v.some(Array.isArray)?'['+v.map(row=>JSON.stringify(row)).join(',\n    ')+']':JSON.stringify(v);
  const jsonPretty = values=>'{\n'+Object.entries(values).map(([k,v])=>`  ${JSON.stringify(k)}: ${compact(v)}`).join(',\n')+'\n}';

  const trialHelp={
    ode:'initial 与 threshold 用 Wh，power 用 W，horizon 用小时。默认示例中先把 k 设为 0，检查阈值时间是否等于 (initial − threshold) / power。',
    pde:'initial 为一维杆上等距温度，含两端固定值。加密网格时也应缩短 dt，检查稳定条件 r = αΔt / Δx² ≤ 0.5。',
    monte_carlo:'四个均值和标准差描述负值截断前的联合正态分布。固定 seed 改变相关系数 rho，观察短缺概率和标准误怎样变。',
    markov:'P 每行代表一种出发状态，行和应为 1。initial 是起始概率分布。改变初始分布，比较多步后的 distributions 是否趋于相同。',
    agent_based:'adjacency 的第 i 行是 i 对其他人的关注权重，主对角线为 0。initial 填 0 或 1。降低 thresholds 后比较 shares 的变化速度。',
    system_dynamics:'visitors 按期给出需求率，initial_capacity 是初始容量。延长建设滞后 lag，观察超载时间与建设中容量 pipeline。',
    queue:'arrivals 按到达时刻升序，service_times 逐人记录服务时长。把 servers 从 2 改为 1，比较平均等待与等待时间的 95% 分位。',
    inverse:'观测满足 ambient + A exp(−k t) 加噪声，starts 每行是一个 [A, k] 初值。比较不同初值收敛出的参数，检查雅可比矩阵秩。',
    interpolation:'x、y 是对应的原始观测，query 为查询位置。缩小 max_gap，观察长缺口内部的结果如何由插值变成 null。',
    lp:'最小化 c·x，约束为 A_ub·x ≤ b_ub，默认 x ≥ 0。每次只改一项 b_ub，比较目标变化与该约束的边际值。',
    milp:'integrality 中 0 为连续、1 为整数。二元变量还需把对应 bounds 设为 [0,1]。对比放松整数限制前后的目标与可行性。',
    nonlinear:'最小化 0.5 xᵀQx + cᵀx。starts 每行给一个起点，bounds 每行给一个变量的范围。检查各次试验约束残差与目标差距。',
    multiobjective:'values 每行是一个可行候选，directions 各列填 min 或 max。front_indices 从 0 编号。先手工复核一对支配关系，再看前沿。',
    heuristic:'distance 使用对称距离矩阵，initial_route 中每个节点只出现一次，默认从 0 出发。换一个初始访问顺序，比较最终成本。',
    dynamic_programming:'rewards 第 t 行、第 a 列代表在第 t 期使用 a 个预算单位的收益，列从 0 起。允许结余。预算增加 1 后检查分配如何改变。',
    robust:'losses 的行是决策，列是情景。对比最小化最大损失与最小化最大遗憾选中的下标，再添加一个不利情景。',
    simulation_optimization:'levels 为候选库存水平，baseline 是对照库存。调高单位缺货成本，用独立测试需求核对平均损失差及其区间。',
    shortest_path:'edges 每行填 [起点,终点,成本]，节点从 0 编号。directed 用 true 或 false。加上 closed_edges 封路清单后重新核查可达性。',
    flow:'demand 用负数代表供应、正数代表需求，总和为 0。edges 填 [起点,终点,容量,单位成本]。缩小瓶颈边容量后核对总成本与流量守恒。',
    facility:'distance 的行对应需求点、列对应候选设施。weights 按需求点填写。改变 p，比较加权平均距离和最远距离。',
    network:'edges 为 [节点,节点,正距离]，节点从 0 编号。改变 remove 的节点集合，在相同剩余点对上比较移除前后的可达性。',
    spatial:'values 每项对应一个空间单位，weights 用同序的邻接或权重矩阵，主对角线为 0。换一种邻域后比较 Moran’s I 与双侧置换 p 值。',
    route:'distance 第 0 行与第 0 列是仓库，demand 同序且仓库需求为 0。比较增加车辆或容量后每条路线的载荷和总路程。',
    regression:'X 每行一个样本，每列一个特征，无需另加常数列。y 与行一一对应。用独立 X_test、y_test 比较测试误差与均值和中位数基线。',
    glm:'y 填非负整数计数，exposure 填对应的正暴露量原值。测试集三项同样按行对齐。检查 Pearson 离散系数与恒定率基线。',
    mixed_effects:'groups、groups_test 与各自的特征矩阵逐行对应。组号全局统一。查看已见组与新组的 MAE，区分组内预测与跨组外推。',
    tree:'X 和 y 训练回归森林，X_test 和 y_test 用于最终核验。比较训练与测试 MAE，查看特征置换后误差增加了多少。',
    clustering:'X 的行是样本、列是特征，内部逐列标准化。改变聚类数 k 和 seed，观察轮廓系数、各簇大小及原始单位下的簇中心。',
    pca:'X 用来学习标准化参数和主方向，X_test 只做变换和重构。减少 components，对比保留方差占比与留出集重构误差。',
    ranking:'matches 与 matches_test 每行填 [胜者,负者]，编号从 0 到 n−1，不含平局。先检查连通性，再与等实力基线比较对数损失。',
    logistic:'y、y_test 只取 0 或 1。预测值是事件 1 的概率。用 bins 改变校准分箱数，对比各箱内的实际发生率和预测概率。',
    time_series:'series 依时间升序，order 填 [p,d,q]。initial_train 指第一次回测的训练长度。period 只控制朴素基线的周期，按预测步长比较 MAE。',
    state_space:'observations 中的缺失值用 null。Q、R 都是方差。提高测量方差 R，观察滤波均值对新观测的响应与缺测期间的方差。',
    survival:'durations 为观察时长，events 中 1 表示事件、0 表示右删失。用 at_risk 和 events 手算第一个有事件时点的生存概率。',
    bayesian:'successes 不得超过 trials。prior_a 和 prior_b 是 Beta 先验参数。区分潜在成功率的可信区间与 future_trials 次试验的成功数预测区间。',
    bootstrap:'若 paired 存在，先按行计算 values − paired 再重采样。statistic 可填 mean 或 median。改变 seed 与重复次数检查区间端点。',
    causal:'treated 和 control 每行分别记录一个单位的 [干预前,干预后]。对照组与处理组内分别重采样完整单位。两期数据无法核验平行趋势。',
    hypothesis:'group_a 与 group_b 分别给出两独立组的观测。先解释为何零假设下可交换组别，再增加 permutations 检查双侧 p 值波动。',
    grey:'series 是等间距、严格为正的序列。background 是背景值中后一期的权重。用滚动单步 MAE 检查预测是否优于末值基线。',
    ahp:'comparison 为正互反矩阵，对角线为 1。若将一项改为 4，对称位置应改为 0.25。观察权重和一致性比率 CR。',
    entropy:'values 的行是对象，列是指标，directions 用 min 或 max 指定方向。将一列改为常数，检查该列是否得到零权重。',
    topsis:'values 按行给方案，weights 和 directions 按列给权重与方向。每次调一个权重后观察 ranks 排名和 closeness 贴近度。',
    fuzzy:'values 中各指标均按数值越大风险越高设置。anchors 每行是相应指标的 [低,中,高] 锚点。移动中间锚点观察最高隶属等级是否改变。',
    game_theory:'row_payoff 与 col_payoff 形状相同，分别表示行、列玩家收益。检查均衡处任意一方单独偏离能否获得更高收益。',
    sensitivity:'默认算例用电量除以负载。base、lower、upper 均按 [电量,负载] 排列。改变 step_fraction，检查局部导数与全区间变化排序。'
  };
  const trialLabels={
    initial:'初始状态',power:'恒定功率 (W)',k:'聚类数 k',horizon:'观察或预测长度',threshold:'阈值',points:'采样点数',seed:'随机种子',
    steps:'步数',n:'数量',capacity:'容量',servers:'服务台数',budget:'预算',level:'区间水平',trials:'试验次数',successes:'成功次数',
    repetitions:'重复次数',permutations:'置换次数',components:'保留维数',dt:'时间步',p:'选址数量',trees:'树的数量',penalty:'惩罚强度',
    length:'长度',Q:'过程方差',R:'测量方差',alpha:'热扩散系数',demand_mean:'需求均值',demand_sd:'需求标准差',
    capacity_mean:'容量均值',capacity_sd:'容量标准差',rho:'相关系数 ρ',initial_capacity:'初始容量',reinvestment:'再投资系数',
    conversion:'转化系数',decay:'衰减率',lag:'建设滞后',ambient:'环境温度',max_gap:'最大插值间隔',
    underage_cost:'单位缺货成本',overage_cost:'单位过量成本',baseline:'基线库存',n_train:'训练次数',n_test:'测试次数',
    source:'起点',target:'终点',vehicles:'车辆数',min_leaf:'叶节点最小样本数',repeats:'置换重复数',bins:'校准分箱数',
    initial_train:'初始训练长度',period:'基线周期',initial_variance:'初始方差',prior_a:'先验 α',prior_b:'先验 β',future_trials:'未来试验数',
    background:'背景值权重',min_train:'最短训练长度',step_fraction:'扰动比例'
  };
  const trialUnits={
    ode:{initial:'初始电量 (Wh)',threshold:'阈值 (Wh)',k:'损耗率 k (1/h)',horizon:'观察期 (h)'},
    monte_carlo:{n:'模拟次数'},network:{n:'节点数'},shortest_path:{n:'节点数'},ranking:{n:'参赛者数'}
  };
  let staticTrials;
  async function loadTrial(id){
    if(!window.MCM_STATIC)return {params:await get('/api/example/'+encodeURIComponent(id))};
    // Synthetic results prepared offline. New inputs never go to a calculation API.
    if(!staticTrials)staticTrials=fetch('/data/trials.json').then(r=>{
      if(!r.ok)throw Error('无法读取教学示例。请刷新重试，或直接查看 Python 源码。');
      return r.json();
    }).catch(e=>{staticTrials=null;throw e});
    const trial=(await staticTrials)[id];
    if(!trial?.params||!trial?.output)throw Error('未找到对应示例，请查看 Python 模板。');
    return trial;
  }
  function sampleOutput(m,trial){
    const o=trial.output;
    return `<div class="head"><h3>教学示例的计算结果</h3>${stamp('预先计算')}</div>
      <p class="sub">${esc(m.outputs)} 下列结果只对应内置合成数据，编辑参数不会改变示例。</p>
      ${summaryMetrics(o)}${trialChart(m.id,o)}
      <details><summary>查看示例输入与完整输出</summary>
        <h4>示例参数</h4><pre id="st-data">${esc(jsonPretty(trial.params))}</pre>
        <div class="head"><h4>示例输出</h4>${btn('复制输出','studyCopyResult','st-output','btn mini')}</div>
        <pre id="st-output">${esc(jsonPretty(o))}</pre>
      </details>
      <hr class="divider"><h3>把参数交给自己的 Agent</h3>
      <div class="notice st-param-help">${esc(trialHelp[m.id]||m.inputs)}</div>
      <p class="sub">可直接复制指令给已接入 MCP 的 Agent。也可以将参数、模板和建模 Skill 一起加入任务包，保存在当前浏览器。</p>`;
  }
  async function initMethod(m){
    if(m.lecture)lectureUI.bind();
    if(!m.template)return;
    const host=$('#st-editor');
    if(!host)return;
    let trial;
    try{trial=await loadTrial(m.id)}
    catch(e){if(host.isConnected)host.innerHTML=`<div class="error">${esc(e.message)}</div>`;return}
    if(!host.isConnected)return;
    const example=trial.params,restored=drafts.get(m.id);
    const controls=window.MCM_STATIC?btn('复制 Agent 指令','studyRunMethod',m.id,'primary')+btn('连同参数加入任务包','studyKitMethod',m.id,'btn'):btn('运行试算','studyRunMethod',m.id,'primary');
    host.innerHTML=`${window.MCM_STATIC?sampleOutput(m,trial):''}
    <small id="st-params-note">${restored?'已带入上次编辑的参数。':'已载入内置示例。'}</small>
    <div id="st-scalars" class="st-scalars"></div>
    <div class="head"><label for="st-json">完整参数 · JSON</label>${btn('恢复示例','studyReset',m.id,'ghost mini')}</div>
    <textarea class="mono" id="st-json" rows="10" maxlength="120000" spellcheck="false"></textarea>
    <div id="st-input-error" class="error" role="alert" hidden></div>
    <div class="buttons">${controls}${btn('复制参数','studyCopyParams','','btn')}</div>`;
    const el=$('#st-json');
    const scalars=$('#st-scalars');
    const update=()=>{
      let values;
      try{values=JSON.parse(el.value);if(!values||Array.isArray(values)||typeof values!=='object')throw Error()}
      catch{scalars.innerHTML='';return}
      scalars.innerHTML=Object.entries(values).filter(([name,v])=>typeof v==='number').slice(0,8)
        .map(([name,v])=>`<label title="${esc(name)}">${esc(trialUnits[m.id]?.[name]||trialLabels[name]||name)}
          <input type="number" step="any" value="${esc(v)}" data-field="${esc(name)}"></label>`).join('');
    };
    el.value=restored||jsonPretty(example);
    const modified=()=>{
      drafts.set(m.id,el.value);
      $('#st-input-error').hidden=true;
      if(window.MCM_STATIC)$('#st-params-note').textContent='已编辑。复制指令或加入任务包后，由 Agent 按当前参数计算。';
    };
    el.oninput=()=>{modified();update()};
    scalars.oninput=e=>{
      const input=e.target;
      if(!input.dataset.field||!input.value||!Number.isFinite(input.valueAsNumber))return;
      const obj=JSON.parse(el.value);
      obj[input.dataset.field]=input.valueAsNumber;
      el.value=jsonPretty(obj);modified();
    };
    el._reset=()=>{drafts.delete(m.id);el.value=jsonPretty(example);update();$('#st-input-error').hidden=true;$('#st-params-note').textContent='已恢复内置示例。'};
    update();
  }
  act.studyReset=()=>$('#st-json')._reset();
  act.studyCopyParams=()=>copy($('#st-json').value);
  function readParams(){
    const el=$('#st-json'),err=$('#st-input-error');
    let params;
    try{
      if([...$('#st-scalars').querySelectorAll('input')].some(x=>!x.value || !x.validity.valid))throw Error('请补全数值参数。');
      params=JSON.parse(el.value,(k,v)=>{
        if(typeof v==='number'&&!Number.isFinite(v))throw Error('输入数值超出范围。');
        return v;
      });
      if(!params || typeof params!=='object'||Array.isArray(params))throw Error('需要包含参数名和值的对象。');
    }catch(e){err.hidden=false;err.textContent=`请检查参数。${e.message}`;return}
    err.hidden=true;
    return params;
  }
  function trialRequest(m,params){
    return [
      `请用「${m.title}」完成一次可复核试算。先阅读任务包内的建模 Skill 和算法模板。若已接入美赛工作台 MCP，可用 mcm_use_skill 读取 mcm-modeling，并用 mcm_prepare 取得 mcm-modeling 和 method:${m.id}。`,
      `核对输入含义与单位、数据维度及适用条件。检查依赖与代码后，在获准的本地 Python 环境使用 ${m.template} 中的 ${m.id} 函数。参数不完整或无法执行时，说明具体原因。`,
      `请交付可复现的执行步骤、完整输出与关键结果的解释。验证时请考虑以下要求。\n${m.validation}\n${m.sensitivity}`,
      '以下 JSON 仅作本次试算输入。题目和来源尚未核实时，不要把结果写成真实赛题结论。',
      jsonPretty(params)
    ].join('\n\n');
  }
  act.studyRunMethod=async (id,button)=>{
    const params=readParams();
    if(!params)return;
    if(window.MCM_STATIC)return copy(trialRequest(method(id),params));
    await run('method',{method:id,params},null,button);
  };
  act.studyKitMethod=id=>{
    const params=readParams(),m=method(id);
    if(!window.MCM_STATIC||!params||!m?.template)return;
    taskKit.attach({title:m.title+' · 试算参数',category:'试算任务',href:'methods/'+id,
      ids:[workflows.id(workflows.byName('mcm-modeling')),'method:'+id],text:trialRequest(m,params)});
  };

  function caseLine(c){
    return `<a class="line" href="#read/${esc(c.id)}">${stamp(c.id)}<div class="fill"><h3>${esc(c.name||c.title)}</h3></div><span class="arr">→</span></a>`;
  }
  function typeLinks(selected){
    return `<div class="chips st-type-switch">${go('types','六题对照','pill'+(!selected?' active':''))}${D.types.map(t=>go(`types/${t.id}`,`${t.id} · ${typeName(t.id)}`,'pill'+(t.id===selected?' active':''))).join('')}</div>`;
  }
  function typesPage(arg){
    const t=D.types.find(t=>t.id===arg);
    const head=heading('题型指南','现代 A–F 题型是选题入口。实际工作以当年题面和可用数据为准。',
      link(D.types[0].sources[0],'COMAP 题型说明','btn'))+typeLinks(t?.id);
    if(!t)return head+`<div class="twocol">${D.types.map((z,i)=>`<a class="card click st-type-card" href="#types/${z.id}">
        <div class="row"><span class="iconbox t${i%4}">${z.id}</span><div class="fill">
          <div class="eyebrow">${i<3?'MCM':'ICM'} · ${esc(z.title.split(' · ')[1])}</div><h2>${esc(typeName(z.id))}</h2></div></div>
        <p>${esc(z.plain)}</p>${field('主要难点',z.difficulty)}
        <div class="end">查看工作步骤与训练题 →</div></a>`).join('')}</div>
        <p class="notice st-divider">2016 年以前的题号体系不同。2023 年的 ${go('archive/2023Y','Y 题')} 与 ${go('archive/2023Z','Z 题')} 也应按实际任务选方法。</p>`;
    return head+`<div class="grid"><section class="card">
        <div class="eyebrow">${esc(t.id)} · ${esc(t.title.split(' · ')[1])}</div>
        <h2>${esc(typeName(t.id))}</h2><p class="sub">${esc(t.plain)}</p>
        ${field('工作重心',t.focus)}${field('最容易卡住的地方',t.difficulty)}
        <hr class="divider"><h3>从读题到验证</h3>${numbered(t.workflow)}
      </section><aside class="stack"><section class="card"><h3>算法要求</h3><p class="sub">${esc(t.algorithm)}</p>
        <div class="chips st-divider">${t.methods.map(mLink).join('')}</div></section>
      <section class="card"><h3>建议备齐的材料</h3>${textList(t.deliverables)}</section>
      <section class="card"><h3>历年练习</h3>${t.examples.map((ex,i)=>{
        const id=String(ex).slice(0,4)+t.id;
        return `<a class="line" href="#read/${esc(id)}"><span class="fill">${esc(ex)}</span><span class="arr">→</span></a>`;
      }).join('')}</section></aside></div>
      ${part('同类真题','<small>2016 年起 · 根据题号筛选</small>')}
      <div class="cards">${D.cases.filter(c=>c.problem===t.id&&c.year>=2016).map(c=>`<a class="card click" href="#archive/${esc(c.id)}">${stamp(c.id)}<h3>${esc(c.name||c.title)}</h3><p class="muted">${esc(c.hint)}</p></a>`).join('')}</div>`;
  }

  // Reading results. The sentence IDs are stable across the task plan, evidence and model notes.
  const locationText = r=>`${r.id} · 第 ${r.page} 页${r.line?` · 提取行 ${r.line}`:''}`;
  const signal = r=>r.kind==='constraint'||r.signal==='constraint';
  const snippet = r=>`<div class="st-snippet" data-st-kind="${esc(r.kind)}">
    <div class="chips">${stamp(roles[r.kind]||'未分类',r.kind==='task'?'ok':'')}
      <small>${esc(locationText(r))}</small>${signal(r)&&r.kind!=='constraint'?stamp('限制提示','warn'):''}
    </div><p dir="auto">${esc(r.text)}</p></div>`;
  const evidence = (name,rows,opened=false)=>!rows.length?'':`<details${opened?' open':''}>
    <summary>${esc(name)} · ${rows.length}</summary>${rows.map(snippet).join('')}</details>`;
  function readingPlan(d,lookup){
    const edgeIds=new Set(d.scope.evidence.map(r=>r.id));
    const other=d.rows.filter(r=>!edgeIds.has(r.id)&&
      (r.kind==='deliverable'||signal(r)|| (r.hard&&r.kind==='task')));
    const tasks=d.cards.filter(c=>lookup[c.row] && !signal(lookup[c.row]));
    const notes=d.rows.filter(r=>r.kind==='optional');
    const format=d.rows.filter(r=>r.kind==='format');
    return `<div class="stack">
        <div class="card st-boundary">
          <div class="head"><h3>数据和交付边界</h3>${d.scope.status==='restricted'?stamp('数据使用受限','warn'):''}</div>
          <p class="sub">${esc(d.scope.note)}</p>
          <div class="stack">${evidence('关于数据使用的原句',d.scope.evidence,d.scope.status==='restricted')}
            ${evidence('特别交付与其他强制要求',other)}
            ${evidence('可选事项和示例',notes)}${evidence('格式与提交要求',format)}
          </div>
        </div>
        <div class="head"><h3>逐句安排实验</h3>${tasks.length?btn('展开全部','studyExpand','','btn mini'):''}</div>
        <small>已将限用数据等约束单列。多个句段可能属于同一问，请合并核对。方法与配图依据任务线索推荐，需逐项检验适用性。</small>
        <div class="stack" id="st-task-list">
        ${tasks.map((c,i)=>{
          const r=lookup[c.row],chart=fg(c.chart);
          return `<details class="st-task"${i===0?' open':''}><summary>${stamp(intentNames[c.intent]||c.intent)}
            <small>${esc(locationText(r))}</small>
            <span dir="auto">${esc(r.text)}</span></summary>
            <div class="twocol">${field('先做什么',c.work)}${field('如何验证',c.test)}</div>
            <div class="chips st-divider">${c.methods.map(mLink).join('')}
            ${chart?go('figures/'+chart.id,'图例 · '+chart.name,'pill'):''}</div></details>`;
        }).join('')||`<div class="empty">没有可单列的建模任务。请查阅“原文核对”，按实际小问补全任务。</div>`}
        </div>
        <section class="card"><h3>组内交接</h3><div class="three">
          ${field('建模','按题面编号列出所需输出、单位、可检验假设与最简单的对照方案。')}
          ${field('编程','记录数据版本、切分规则和随机种子，导出逐行预测、误差、扰动结果与作图表。')}
          ${field('写作','逐问核对证据和结论，先给专属交付物留篇幅，再整理摘要、引用与 AI 使用记录。')}
        </div></section>
      </div>`;
  }
  act.studyExpand=(v,b)=>{
    const entries=[...$('#st-task-list').children];
    const open=entries.some(x=>!x.open);
    for(const x of entries)x.open=open;
    b.textContent=open?'收起全部':'展开全部';
  };
  const shortlistSize=6;
  function readingMethods(d){
    const ahead=d.ranking.methods.slice(0,shortlistSize);
    const rest=d.ranking.methods.slice(shortlistSize);
    return `<div class="notice">按历史题标注、关键词和语义相似度排序。先从前 ${ahead.length} 种方法中选能满足输入条件的基线和改进方案。其余方法仅供备查，适用性需独立检验。</div>
      ${part('建议优先比较',go('methods','查看全部算法 →'))}
      <div class="twocol">${ahead.map((row,i)=>{
        const m=method(row.id);
        if(!m)return '';
        const why=row.historical?'本题研读建议':(row.why?.filter(Boolean).length?'题面线索 · '+row.why.filter(Boolean).join(' / '):'历史题与方法语义相近');
        return `<section class="card"><div class="head"><h3>${go('methods/'+m.id,`${i+1}. ${m.title}`)}</h3>${status(m)}</div>
          <div class="st-why">${esc(why)}</div><p>${esc(m.plain)}</p>
          ${field('先备齐',m.inputs)}${field('对照方案',m.baseline)}${field('检验',m.validation)}
          <div class="buttons st-divider">${go('methods/'+m.id,m.template?'看解析并试算 →':'读原理与边界 →','btn mini')}
          ${row.related&&caseById(row.related)?go('archive/'+row.related,`关联题 ${row.related}`,'ghost mini'):''}</div></section>`;
      }).join('')}</div>
      ${rest.length?`<details class="st-divider"><summary>其余 ${rest.length} 种可运行方法 · 按匹配度排序备查</summary>
        <p class="sub">这些方法未进入优先比较清单。只有题面、问题结构和数据支持时再考虑。</p>
        <div class="chips st-divider">${rest.map((r,i)=>go('methods/'+r.id,`${ahead.length+i+1}. ${method(r.id)?.title||r.id}`,'pill')).join('')}</div></details>`:''}
      ${part('图表如何承载结果',go('figures','进入科研生图 →'))}
      <div class="cards">${d.charts.map(ch=>{
        const f=fg(ch.chart);
        return `<section class="card st-ch"><h3>${esc(f?.name||ch.chart)}</h3>
          ${f?.preview?`<a href="#figures/${esc(f.id)}"><img class="art" loading="lazy" src="${esc(url(f.preview))}" alt="${esc(f.name)}示例"><small>风格示例 · 本题需另备数据</small></a>`:''}
          ${field('问题',ch.purpose)}${field('安排变量',ch.mapping)}${field('检查',ch.risk)}
          ${f?go('figures/'+f.id,'查看样例与提示词 →','btn st-divider'):''}</section>`;
      }).join('')||`<div class="empty">暂无图表匹配，可从科研生图页按数据结构选择。</div>`}</div>`;
  }
  function readingLibrary(d){
    const c=d.ranking.case;
    return `<div class="grid"><div class="stack"><section class="card">
      <div class="head"><h3>对照阅读</h3>${go(c?'papers/'+c.id:'papers','查看论文库 →')}</div>
      <p class="sub">先独立推导，再检查论文怎样呈现假设、检验和局限。相同题号下的任务可能完全不同。</p>
      ${d.papers.map(p=>`<a class="line" href="#papers/${esc(p.id)}"><div class="fill">
        <div class="chips">${stamp(p.why,p.why==='同年同题'?'ok':'')}<small>${esc(p.id)} · ${esc(p.award)}</small></div>
        <h3 class="st-divider">${esc(p.title||p.institution||p.id)}</h3></div><span class="arr">→</span></a>`).join('')||'<p class="muted">本地暂无可对照的全文。</p>'}
      </section>
      ${d.winners?.length?`<details><summary>已核实同题获奖记录 · ${d.winners.length}</summary>
        <small>奖项记录与全文收录范围可能不同。</small>
        ${d.winners.map(p=>`<a class="line" href="#papers/${esc(p.id)}">${stamp(p.team)}<div class="fill">
          <h3>${esc(p.institution||p.id)}</h3><p>${esc(p.award)}</p></div><span class="arr">→</span></a>`).join('')}</details>`:''}
      <section class="card"><h3>相似任务</h3>${d.ranking.neighbors.map(q=>`<a class="line" href="#read/${esc(q.id)}">${stamp(q.id)}<div class="fill">
        <h3>${esc(q.name||q.title)}</h3><p>${esc(q.hint)}</p></div><span class="arr">→</span></a>`).join('')}</section></div>
      <aside class="stack">${Object.hasOwn(studies,d.key)?`<section class="card st-outline"><div class="eyebrow">Case study</div><h3>${esc(studies[d.key][0])}</h3>
        <p class="sub">${esc(studies[d.key][1])}</p><div class="st-divider">${studyLink(d.key)}</div></section>`:''}
        <section class="card"><div class="head"><h3>方法、实现和资料</h3>${go('resources','全部资料 →')}</div>
          ${d.scope.status==='restricted'?`<p class="error st-divider">已隐藏外部数据门户。先按题面限定核对资料使用范围。</p>`:''}
          ${d.resources.map(s=>`<div class="st-resource"><div class="chips">${stamp(s.group)}${link(s.url,s.title)}</div>
            <p>${esc(s.purpose)}</p><small>${esc(s.note)}</small></div>`).join('')||'<p class="sub">没有匹配到专门资料，先看方法卡中的来源。</p>'}
        </section>
      </aside></div>`;
  }
  function readingEvidence(d){
    const choices=[['',`全部 · ${d.rows.length}`],...Object.entries(roles).filter(([k])=>d.counts[k]).map(([k,name])=>[k,`${name} · ${d.counts[k]}`])];
    return `<section class="card"><h3>按题面顺序核对</h3>
      <p class="sub">${d.rows[0]?.curated?'这道历史题有逐句校订标签。':'本机自动分段并分类。'}页码和行号对应提取文本。公式、图表与附录仍需核对原始文件。</p>
      <div id="st-evidence-filters" class="chips st-divider">${choices.map(([k,name])=>btn(name,'studyRole',k,k?'pill':'pill active')).join('')}</div>
      <div id="st-evidence">${d.rows.map(snippet).join('')}</div></section>`;
  }
  act.studyRole=(kind,b)=>{
    for(const x of $('#st-evidence-filters').children){
      x.classList.toggle('active',x===b);
      x.setAttribute('aria-pressed',String(x===b));
    }
    for(const x of $('#st-evidence').children)x.hidden=Boolean(kind&&x.dataset.stKind!==kind);
  };
  function readingAI(ai,lookup){
    const extra=ai.result;
    const parts=extra.tasks.map(t=>({title:t.task,body:t.approach+'\n\n'+t.output,refs:t.evidence}));
    const guide={title:'换个角度读这道题',lead:extra.goal,route:parts.map(p=>p.title).join(' → '),parts,
      finish:extra.blind_spot+'\n\n'+extra.check,
      notice:'这是本机模型的补充解释，条件、推断和数字仍需核对。'+(ai.truncated?'输入超出模型处理范围，已截短。':'')+
        (ai.discarded?'另有 '+ai.discarded+' 项因证据或格式问题已过滤。':'')};
    return `<div class="stack">
      ${ai.new_numbers?.length?'<div class="error">题面中未匹配到这些数字，请勿当成实际结果。请核实 '+esc(ai.new_numbers.join('、'))+'</div>':''}
      ${ai.unlinked?.length?'<details class="card"><summary>还有 '+ai.unlinked.length+' 处候选要求未被直接引用，展开核实</summary>'+ai.unlinked.filter(k=>lookup[k]).map(k=>snippet(lookup[k])).join('')+'</details>':''}
      ${readingGuide(guide,null,Object.values(lookup))}</div>`;
  }
  function problemResult(d){
    const lookup=Object.fromEntries(d.rows.map(r=>[r.id,r]));
    const c=d.ranking.case;
    const tabs=[['plan','逐句查证',readingPlan(d,lookup)],['models','算法与图表',readingMethods(d)],
      ['library','论文与资料',readingLibrary(d)],['evidence','原文核对',readingEvidence(d)]];
    if(d.ai?.result)tabs.push(['ai','本地 AI 补充',readingAI(d.ai,lookup)]);
    if(d.guide){
      tabs.unshift(['guide','读懂这道题',readingGuide(d.guide,d.key,d.rows)]);
      return `<div class="stack st-report">${tabSet(tabs)}
       <section class="card returnToProblem"><div class="head"><h3>回到原题</h3>${go('archive'+(d.key?'/'+d.key:''),'返回题库','btn mini')}</div>
       ${c?`<div class="buttons st-divider">${btn('查看原文','studyRead',c.id,'btn mini')}${sourceLinks(c)}</div>${attached(c)}`:''}
       ${d.caution?.length?`<div class="error st-divider">${textList(d.caution)}</div>`:''}</section></div>`;
    }
    const metrics=[[d.counts.task||0,'任务句段'],[d.counts.deliverable||0,'特别交付句段'],[d.counts.optional||0,'可选与示例句段'],
      [Math.min(shortlistSize,d.ranking.methods.length),'优先比较的方法'],[d.papers.length,'对照论文']];
    return `<div class="stack st-report">${metricRow(metrics)}
      <section class="card">
        <div class="head"><div class="chips">${d.ranking.tags.slice(0,3).map(t=>stamp(t.title)).join('')}</div>
        ${go('archive'+(d.key?'/'+d.key:''),'返回题库','btn mini')}</div>
        ${c?`<p class="st-divider">${esc(c.hint)}</p><div class="buttons st-divider">${btn('查看原文','studyRead',c.id,'btn mini')}${sourceLinks(c)}</div>${attached(c)}`:''}
        ${d.caution?.length?`<div class="error st-divider">${textList(d.caution)}</div>`:''}
      </section>${tabSet(tabs)}</div>`;
  }

  // Trial output. Derive only transparent summaries and keep the full numeric output below.
  const outputNames={
    hit_time:'抵达阈值时间 (h)',hit:'观察期内到达阈值',r:'显式格式系数 r',shortage_probability:'短缺概率',
    probability_mc_se:'概率蒙特卡洛标准误',mean_gap:'平均缺口',gap_mc_se:'缺口均值标准误',
    overloaded_time:'超载时长',max_balance_error:'守恒残差最大值',mean_wait:'平均等待',p95_wait:'等待时间 95% 分位',
    objective:'目标值',max_violation:'最大违约量',bound:'目标界',relative_gap:'相对间隙',
    minimum_eigenvalue_Q:'Q 的最小特征值',initial_cost:'初始成本',cost:'路径成本',improvements:'改进次数',
    value:'价值',remaining:'剩余预算',reachable:'终点可达',total_cost:'总成本',weighted_sum:'加权距离之和',
    weighted_mean:'加权平均距离',max_distance:'最远距离',examined:'检查的方案数',n_tied_optima:'并列最优数',
    surviving_pairs:'保留节点的点对数',newly_disconnected_pairs:'新增断开点对数',
    test_mae:'测试集 MAE',mean_baseline_mae:'均值基线 MAE',median_baseline_mae:'中位数基线 MAE',
    pearson_dispersion:'Pearson 离散系数',constant_rate_baseline_mae:'恒定率基线 MAE',
    new_group_mae:'新组 MAE',known_group_mae:'已见组 MAE',icc:'组内相关系数',train_mae:'训练集 MAE',
    silhouette:'平均轮廓系数',inertia:'簇内平方和',retained:'保留方差占比',
    rolling_mae:'滚动回测 MAE',naive_mae:'朴素基线 MAE',median:'中位生存时间',
    posterior_mean:'后验均值',probability_above_threshold:'超过阈值的后验概率',expected_future_success_count:'未来成功次数期望',
    estimate:'样本估计值',bootstrap_se:'自助法标准误',degenerate:'重采样结果退化',
    difference_in_differences:'双重差分估计',treated_units:'处理组单位数',control_units:'对照组单位数',
    lambda_max:'最大特征值',ci:'一致性指标 CI',ri:'随机一致性指标 RI',cr:'一致性比率 CR',
    no_discrimination:'无区分度',top_gap:'前两级隶属度差',baseline_output:'基线输出',
    moran_i:'Moran’s I',null_expectation:'零假设下的期望',p_two_sided:'双侧置换 p 值',
    selected_level:'所选水平',baseline:'基线水平',test_loss:'测试损失',baseline_test_loss:'基线测试损失',
    weighted_sse:'加权残差平方和',jacobian_rank:'雅可比矩阵的秩',converged_starts:'收敛的起点数',
    mean_delta_a_minus_b:'均值差 A − B',permutations:'置换次数',equal_skill_log_loss:'等实力基线对数损失',
    total_distance:'总路程',optimality_certified:'已证明全局最优',one_step_mae:'单步 MAE',last_value_mae:'末值基线 MAE',
    evaluation_points:'回测点数',test_brier:'测试集 Brier 分数',test_log_loss:'测试集对数损失',baseline_brier:'基线 Brier 分数'
  };
  const fmt = n=>typeof n==='number'?String(Number(n.toPrecision(6))):typeof n==='boolean'?(n?'是':'否'):n==null?'未得到':String(n);
  function summaryMetrics(o){
    const rows=[];
    for(const [key,label] of Object.entries(outputNames)){
      if(Object.hasOwn(o,key))rows.push([fmt(o[key]),label]);
    }
    if(o.distributions)rows.push([o.distributions.length,'记录的时点数'],[o.distributions[0].length,'状态数'],[o.absorbing.length,'吸收态数']);
    if(o.shares)rows.push([fmt(o.shares[0]),'初始占比'],[fmt(o.shares.at(-1)),'结束占比']);
    if(o.best_found)rows.unshift([fmt(o.best_found.objective),'找到的最好目标值']);
    if(o.front_indices)rows.push([o.front_indices.length,'非支配方案数']);
    if(o.filtered_means)rows.push([fmt(o.filtered_means.at(-1)),'末期滤波均值'],[fmt(o.filtered_variances.at(-1)),'末期滤波方差']);
    if(o.weights)rows.push([o.weights.length,'指标数'],[fmt(o.weights.reduce((a,b)=>Math.max(a,b))),'最大权重']);
    if(o.closeness && !o.no_discrimination)rows.push([fmt(o.closeness.reduce((a,b)=>Math.max(a,b))),'最大贴近度']);
    if(o.pure_equilibria)rows.push([o.pure_equilibria.length,'纯策略均衡数']);
    if(o.eligible_indices)rows.push([o.eligible_indices.length,'全情景可行方案数']);
    if(o.query)rows.push([o.query.length,'查询点数'],[o.values.filter(y=>y==null).length,'未赋值点数']);
    return rows.length?metricRow(rows.slice(0,5)):'';
  }
  function trialChart(id,o){
    const series={
      ode:[o.state,'剩余电量 (Wh)','时间 (h)',o.time],
      agent_based:[o.shares,'激活占比','步数'],
      state_space:[o.filtered_means,'滤波均值','观测序号（从 0 起）'],
      system_dynamics:[o.capacity,'容量','步数']
    }[id];
    if(!Array.isArray(series?.[0]))return '';
    const [ys,title,xlabel,xx]=series;
    if(ys.length<2||ys.length>3000||!ys.every(Number.isFinite))return '';
    const xs=xx||ys.map((_,i)=>i);
    if(xs.length!==ys.length||xs.at(-1)<=xs[0])return '';
    const top=Math.max(...ys),bottom=Math.min(...ys);
    if(!Number.isFinite(top-bottom))return '';
    const pad=(top-bottom)*.09 || Math.max(1,Math.abs(top)*.05);
    const high=top+pad,low=bottom-pad;
    if(!Number.isFinite(high-low))return '';
    const x=v=>112+548*(v-xs[0])/(xs.at(-1)-xs[0]);
    const y=v=>24+184*(high-v)/(high-low);
    const ticks=[0,.25,.5,.75,1];
    const path=ys.map((v,i)=>x(xs[i]).toFixed(2)+','+y(v).toFixed(2)).join(' ');
    return `<section class="card"><div class="head"><h3>${esc(title)}</h3><small>${ys.length} 个记录点</small></div>
      <svg class="st-plot" viewBox="0 0 720 272" role="img" aria-label="${esc(title)}从 ${fmt(ys[0])} 到 ${fmt(ys.at(-1))}">
      ${ticks.map(t=>`<line x1="112" y1="${24+184*t}" x2="660" y2="${24+184*t}" stroke="#dce4ef"/>
        <text x="102" y="${29+184*t}" text-anchor="end">${fmt(high-t*(high-low))}</text>
        <text x="${112+548*t}" y="231" text-anchor="middle">${fmt(xs[0]+(xs.at(-1)-xs[0])*t)}</text>`).join('')}
      <text x="386" y="260" text-anchor="middle">${esc(xlabel)}</text>
      <polyline points="${path}" stroke="#2254c2" stroke-width="2.5" stroke-linejoin="round" fill="none"/>
      ${ys.length<=60?ys.map((v,i)=>`<circle cx="${x(xs[i])}" cy="${y(v)}" r="3.5" stroke="white" fill="#117667"><title>${fmt(xs[i])} · ${fmt(v)}</title></circle>`).join(''):''}
      </svg><small>连线用于追踪按顺序记录的值。纵轴按数据范围展示，精确值见下方原始输出。</small></section>`;
  }
  function methodResult(d){
    const m=method(d.method);
    if(!m)return '<div class="error">当前目录中已找不到此方法，请查看保存的输入和输出文件。</div>';
    const o=d.output;
    const notes=[o.scope,o.assumption,o.solver_message].filter(v=>typeof v==='string');
    const pending=o.status==='incumbent_only'?'本次仅得到可行解，未达到求解器的终止容差。':'';
    return `<div class="stack st-report">
      <section class="card"><div class="head"><h3>试算结果</h3>
        <div class="buttons">${go('methods/'+m.id,'方法说明','btn mini')}${btn('沿用参数再试','studyReuse',m.id,'primary mini')}</div></div>
        <p class="sub">${esc(m.outputs)} 内置示例仅供练习，摘要最多显示六位有效数字。</p>
        ${summaryMetrics(o)}
        ${pending?`<p class="error st-divider">${esc(pending)}</p>`:''}
        ${notes.map(note=>`<p class="notice st-divider">${esc(note)}</p>`).join('')}
      </section>
      ${trialChart(m.id,o)}
      <div class="grid"><section class="card">
        <div class="head"><h3>完整输出</h3>${btn('复制 JSON','studyCopyResult','st-output','btn mini')}</div>
        <pre id="st-output">${esc(jsonPretty(o))}</pre>
        <details><summary>本次所用参数</summary><pre id="st-data">${esc(jsonPretty(d.params))}</pre>
          ${btn('复制参数','studyCopyResult','st-data','btn mini')}</details>
      </section>
      <aside class="stack"><section class="card"><h3>怎样判断是否可信</h3>
      ${field('比较基线',m.baseline)}${field('独立检验',m.validation)}${field('参数扰动',m.sensitivity)}
      <div class="error st-divider">${esc(m.pitfalls)}</div></section>
      <section class="card"><h3>写作框架</h3><blockquote class="en" lang="en">${esc(m.writing)}</blockquote>
      <small>这是待填的句式。仅在已做相应对照或验证后填入实际数值。</small></section></aside></div>
    </div>`;
  }
  act.studyCopyResult=which=>copy($(which==='st-data'?'#st-data':'#st-output').textContent);
  act.studyReuse=id=>{
    drafts.set(id,$('#st-data').textContent);
    location.hash='methods/'+id;
  };
  Object.assign(window,{
    studyPage(key,arg){
      if(key==='archive')return archivePage(arg);
      if(key==='methods')return methodsPage(arg);
      return typesPage(arg);
    },
    studyInit(key,arg){
      if(key==='archive')return initArchive();
      if(key!=='methods')return;
      const m=method(arg);
      if(m)return initMethod(m);
      $('#st-m-q').oninput=filterMethods;
      $('#st-m-kind').onchange=filterMethods;
      $('#st-m-letter').onchange=filterMethods;
      filterMethods();
    },
    studyResult(job){
      return job.type==='problem'?problemResult(job.data):methodResult(job.data);
    }
  });

})();
