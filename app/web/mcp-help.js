'use strict';
(()=>{
 const repo='https://github.com/cqy20070511/sm_tools_available';
 const example='我有过去三年的每日客流量，要预测未来七天的客流。请用美赛工作台找两个适合时间序列预测和回测的 Skill，读完说明后把它们整理到本机目录，告诉我目录的绝对路径。再设计一套避免使用未来数据的回测方案，先不要运行脚本。';
 const install='python -m pip install -r requirements-mcp.txt';
 const intro='接入后，Agent 能在对话中查找和整理 Skill。它会通过 stdio 自动启动本机服务，无需打开工作台网页。';
 const privacy='服务可查工作台资料并核对你提供的稿件，不主动上传资料。第三方 Skill 仅作参考材料，不会自动执行。使用云端模型时，客户端可能会发送工具返回的内容。';
 const links=`<div class="buttons mcpLinks">${link('docs/mcp.md','接入文档 ↗')}${link(repo,'GitHub 项目')}</div>`;
 const copyButton=label=>`<span class="mcpCopy"><span role="status"></span>${btn(label,'mcpCopy','','btn mini')}</span>`;
 const taskExample=()=>`<section class="mcpExample">
    <div class="head"><strong>试着问 Agent</strong>${copyButton('复制任务示例')}</div>
    <p data-mcp-text>${example}</p>
   </section>`;

 function setup({command,args,root,installed}){
  // JSON strings and string arrays also escape Windows paths for TOML basic strings.
  const json=JSON.stringify({mcpServers:{mcm_workbench:{command,args}}},null,2);
  const toml=`[mcp_servers.mcm_workbench]\ncommand = ${JSON.stringify(command)}\nargs = ${JSON.stringify(args)}`;
  return `${installed?'<div class="mcpReady">本机已安装 MCP 依赖</div>':
   `<section class="mcpInstall">
    <div class="head"><strong>请先安装 MCP 依赖</strong>${copyButton('复制命令')}</div>
    <p>请在工作台目录 <code>${esc(root)}</code> 下运行这条命令，使用与下方配置相同的 Python 环境。</p>
    <pre data-mcp-text>${install}</pre>
   </section>`}
   <div class="mcpFormats" role="group" aria-label="客户端配置">
    <button data-act="mcpFormat" data-value="toml" aria-pressed="true">Codex · TOML</button>
    <button data-act="mcpFormat" data-value="json" aria-pressed="false">Claude Code · JSON</button>
   </div>
   <section data-mcp-format="toml">
    <div class="head"><span>合并到受信任项目的 <code>.codex/config.toml</code></span>${copyButton('复制 TOML')}</div>
    <pre data-mcp-text>${esc(toml)}</pre>
   </section>
   <section data-mcp-format="json" hidden>
    <div class="head"><span>合并到项目的 <code>.mcp.json</code> 或兼容客户端的 MCP 配置</span>${copyButton('复制 JSON')}</div>
    <pre data-mcp-text>${esc(json)}</pre>
   </section>
   <p class="muted">请保留其他服务的配置，保存后重新打开客户端。本机路径请勿提交到共享仓库。</p>
   ${taskExample()}
   <details><summary>Agent 会调用哪些工具？</summary>
    <p>先用 <code>mcm_search</code> 搜索 Skill，用 <code>mcm_inspect</code> 查看文件清单，再用 <code>mcm_use_skill</code> 读指令，再用 <code>mcm_read</code> 取参考资料。</p>
    <p>把选中的 Skill ID 以 <code>ids</code> 列表传给 <code>mcm_prepare</code>，它会生成可直接阅读的本机目录并返回绝对路径。</p>
    <p class="muted">还可直接运行论文比对、英文修改核对、PDF 排版预检、数据复算及表达检索。如需手动检查启动，可在工作台目录运行 <code>python mcp_server.py</code>。服务会等待客户端通过标准输入发送请求。</p>
   </details>`;
 }

 function hostedSetup(os='win'){
  const win=os==='win', py=win?'.venv\\Scripts\\python.exe':'.venv/bin/python';
  const setup=[win?'py -3.12 -m venv .venv':'python3 -m venv .venv',py+' -m pip install -r requirements-mcp.txt'].join('\n');
  return `<div class="mcpOS" role="group" aria-label="操作系统">
    <button data-act="mcpOS" data-value="win" class="btn mini" aria-pressed="${win}">Windows</button>
    <button data-act="mcpOS" data-value="unix" class="btn mini" aria-pressed="${!win}">macOS / Linux</button>
   </div><div class="mcpSteps">
    <section><div class="head"><strong>1　获取工作台</strong>${copyButton('复制命令')}</div>
    <p>已下载仓库时直接进入项目目录。首次使用请安装 Git 和 Python 3.11 或 3.12。</p>
    <pre data-mcp-text>git clone ${repo}.git
cd sm_tools_available</pre></section>
    <section><div class="head"><strong>2　安装本机 MCP</strong>${copyButton('复制命令')}</div>
    <pre data-mcp-text>${esc(setup)}</pre></section>
    <section><div class="head"><strong>3　生成客户端配置</strong>${copyButton('复制命令')}</div>
    <p>把输出的 TOML 合并到 Codex 项目配置，或将 JSON 合并到 Claude Code 等客户端的 MCP 配置。只需选择一种。</p>
    <pre data-mcp-text>${esc(py)} -X utf8 mcp_server.py --config toml
${esc(py)} -X utf8 mcp_server.py --config json</pre></section>
    <p>重开 Agent 会话后，在任务组装器点「复制 MCP 任务」。网页不会连接你的电脑，附件仍需在 Agent 中指定。</p></div>`;
 }
 act.mcpOS=key=>{$('#mcpHosted').innerHTML=hostedSetup(key)};
 act.mcpHelp=async()=>{
  if(window.MCM_STATIC){
   modal('接入本地 MCP',`<div class="mcpHelp"><p>${intro}</p><div id="mcpHosted">${hostedSetup()}</div>
    ${taskExample()}<div class="mcpFooter"><p>${privacy}</p>${links}</div></div>`);
   return;
  }
  const team=window.teamRequest||!['127.0.0.1','localhost','[::1]'].includes(location.hostname);
  modal('接入 MCP',`<div class="mcpHelp">
   ${team?'<p>请从 GitHub 下载美赛工作台，在自己的电脑上打开「Skill 中心 → 接入 MCP」获取配置。团队版不提供远程 MCP 地址。</p>':''}
   <p>${intro}</p>
   ${team?'':'<div id="mcpSetup"><div class="loading" role="status">正在读取本机配置…</div></div>'}
   <div class="mcpFooter"><p>${privacy}</p>${links}</div>
  </div>`);
  if(team)return;
  const target=$('#mcpSetup');
  const info=await get('/api/mcp/info',{signal:window.AbortSignal?.timeout?.(5000)}).catch(()=>null);
  if(!target.isConnected||!$('#modal').open)return;
  if(info?.local===true&&typeof info.command==='string'&&info.command&&Array.isArray(info.args)&&info.args.length&&
     info.args.every(v=>typeof v==='string')&&typeof info.root==='string'&&typeof info.installed==='boolean'){
   target.innerHTML=setup(info);
  }else{
   target.innerHTML=`<div class="mcpFallback"><strong>暂时无法生成本机配置</strong>
    <p>如果已配置，可直接在 Agent 里使用。旧版网页需要重启才能显示本机路径。也可以在工作台目录用已安装 MCP 依赖的 Python 输出配置。</p>
    <section><div class="head"><strong>在终端获取配置</strong>${copyButton('复制命令')}</div>
    <pre data-mcp-text>python mcp_server.py --config toml
python mcp_server.py --config json</pre></section>
    ${btn('重试','mcpHelp','','btn mini')}</div>${taskExample()}`;
  }
 };
 act.mcpFormat=format=>{
  $$('.mcpFormats button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.value===format));
  $$('[data-mcp-format]').forEach(panel=>panel.hidden=panel.dataset.mcpFormat!==format);
 };
 act.mcpCopy=async(_,button)=>{
  const source=button.closest('section').querySelector('[data-mcp-text]');
  const status=button.previousElementSibling;
  try{
   await navigator.clipboard.writeText(source.textContent);
   status.textContent='已复制';
  }catch{
   if(!source.isConnected||!$('#modal').open)return;
   window.getSelection().selectAllChildren(source);
   status.textContent='已选中，请手动复制';
  }
  clearTimeout(status.timer);
  status.timer=setTimeout(()=>status.textContent='',3000);
 };
})();
