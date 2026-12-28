"use strict";
(() => {
  const {charts, styles, prompts} = window.MCM_ATLAS;
  const $ = id => document.getElementById(id);
  const topics = ["全部", ...new Set(charts.map(c => c.topic))];
  let topic = "全部";
  let style = null;
  let chart = null;
  let current = null;
  const byStyle = id => styles.find(s => s.id === id);
  const preview = (id, c) => id + "/" + c.id + ".png";
  function el(type, cls, text) {
    const elem = document.createElement(type);
    if (cls) elem.className = cls;
    if (text != null) elem.textContent = text;
    return elem;
  }
  function option(id, label) {
    const opt = el("option", "", label);
    opt.value = id;
    return opt;
  }
  function choose(container, thing, value) {
    for (const node of $(container).children) {
      node.setAttribute("aria-pressed", node.dataset.id === value ? "true" : "false");
    }
    if (container === "styles") {
      style = thing;
      $("styleNote").textContent = thing.description;
    }
    if (container === "topics") topic = value;
    renderGrid();
  }
  function button(topicOrStyle, container) {
    const s = container === "styles";
    const b = el("button", s ? "swatch" : "", s ? "" : topicOrStyle);
    b.type = "button";
    b.dataset.id = s ? topicOrStyle.id : topicOrStyle;
    b.onclick = () => choose(container, topicOrStyle, b.dataset.id);
    if (s) {
      b.title = topicOrStyle.description;
      b.append(el("span", "labels", topicOrStyle.name));
      const colors = el("span", "colors");
      for (const color of topicOrStyle.palette) {
        const item = el("i");
        item.style.background = color;
        colors.append(item);
      }
      b.append(colors);
    }
    $(container).append(b);
  }
  function renderGrid() {
    const keyword = $("search").value.toLowerCase().trim();
    const filtered = charts.filter(c => (topic === "全部" || topic === c.topic) &&
      [c.id,c.name,c.title,c.description,c.prompt,c.source,c.topic].join(" ").toLowerCase().includes(keyword));
    $("noresults").hidden = filtered.length !== 0;
    $("cards").replaceChildren();
    for (const c of filtered) {
      const s = style || byStyle(c.example);
      const card = el("button", "card");
      card.type = "button";
      card.setAttribute("aria-label", "查看" + c.name + "样例与提示词");
      card.onclick = () => detail(c, s);
      const plate = el("span", "preview");
      plate.style.backgroundColor = s.bg;
      const img = el("img");
      img.loading = "lazy";
      img.alt = c.alt;
      img.src = preview(s.id, c);
      plate.append(img);
      const box = el("span", "cardText");
      const info = el("span", "chartInfo");
      const chip = el("span", "chip", c.source);
      chip.dataset.sim = String(c.source === "模拟实验" || c.source === "示意流程");
      info.append(el("b", "", c.name), chip, el("em", "", "↗"));
      box.append(info, el("span","cardDesc", c.description));
      card.append(plate, box);
      $("cards").append(card);
    }
  }
  function updatePrompt() {
    const mode = prompts.find(m => m.id === $("mode").value);
    $("use").textContent = mode.use;
    const isConcept = mode.id === "illustration";
    const isWorkflow = mode.id === "flow";
    const isChart = !isConcept && !isWorkflow;
    const q = $("question").value.trim() || "【填入赛题问题、材料位置、统计口径与用途】";
    const head = isChart ? "目标图型为" + chart.name + "（" + chart.id + "）。" : "";
    const fields = chart.fields.map(f => f.key + "＝" + f.label).join("，");
    const body = isChart ? chart.prompt + "\n所需字段含 " + fields
      + "。映射到我提供的材料，不套用样例的数字或结论。" : "";
    const tail = isChart ? current.prompt : "用所选配色区分层次，统一描边与留白，保证缩小后阅读清晰。";
    const styleText = "风格选用" + current.name + "（" + current.id + "）。背景 " + current.bg +
      "，主文字 " + current.ink + "，前三种强调色 " + current.palette.slice(0,3).join("、") + "。" + tail;
    const txt = [
      "请协助完成美赛" + mode.name + "。" + head + "\n研究问题与材料：" + q,
      mode.text, body, styleText,
      "请将实际完成的工作与待核事项分开，保留所用数据、工具、提示词与人工核验记录。"
    ].filter(Boolean).join("\n\n");
    $("prompt").value = txt;
    $("status").textContent = "";
  }
  function updatePreview() {
    const src = preview(current.id, chart);
    $("image").src = src;
    $("image").alt = chart.alt;
    $("imageLink").href = src;
    $("image").parentElement.parentElement.style.backgroundColor = current.bg;
    $("caption").textContent = chart.alt;
    $("downloads").replaceChildren();
    const ex = preview(chart.example, chart).slice(0,-4);
    const suffix = current.id === chart.example ? "" : " · " + byStyle(chart.example).name;
    const files = [["样例 CSV","../samples/" + chart.id + ".csv"],["当前 PNG",src],
      ["当前参数",src.slice(0,-4)+".json"], ["SVG"+suffix,ex+".svg"], ["PDF"+suffix,ex+".pdf"]];
    for(const [name,url] of files) {
      const link = el("a","",name);
      link.href = url;
      link.target = "_blank";
      link.rel = "noopener";
      if(url.endsWith(".csv")) link.download = chart.id + ".csv";
      $("downloads").append(link);
    }
    $("cmd").textContent = ".\\.venv\\Scripts\\python.exe -X utf8 -m figures --demo --chart " +
      chart.id + " --style "+current.id + " --out output/figures";
    updatePrompt();
  }
  function detail(c, s) {
    chart = c;
    current = s;
    $("chartName").textContent = c.name;
    $("dataType").textContent = c.source;
    $("columns").replaceChildren();
    for (const f of c.fields) {
      const row = el("div");
      row.append(el("code","",f.key), el("span","",f.label), el("code","",c.mapping[f.key]));
      $("columns").append(row);
    }
    $("stylePick").value = s.id;
    $("mode").value = c.id === "flow" ? "flow" : "plot";
    updatePreview();
    $("details").showModal();
    $("details").scrollTop = 0;
  }
  async function copy(txt, button) {
    let copied = false;
    try {
      await navigator.clipboard.writeText(txt);
      copied = true;
    } catch (_) {
      const temp = el("textarea");
      temp.style.position = "fixed";
      temp.style.left = "-10000px";
      temp.value = txt;
      $("details").append(temp);
      temp.select();
      try { copied = document.execCommand("copy"); } catch (_) { copied = false; }
      temp.remove();
    }
    if (!copied) {
      if(button === $("copyPrompt")) $("prompt").select();
      else {
        const range = document.createRange();
        range.selectNodeContents($("cmd"));
        window.getSelection().removeAllRanges();
        window.getSelection().addRange(range);
      }
      $("status").textContent = "浏览器限制了自动复制，请按 Ctrl+C 复制选中的内容。";
    } else {
      const original = button.textContent;
      button.textContent = "已复制";
      button.disabled = true;
      setTimeout(() => { button.textContent = original; button.disabled = false; },1300);
    }
  }
  for (const [n, suffix] of [[charts.length,"图型"],[styles.length,"风格"],
      [charts.length*styles.length,"样图"]]) $("stat").append(el("b","",n),suffix);
  for(const s of styles) {
    button(s, "styles");
    $("stylePick").append(option(s.id,s.name));
  }
  for (const t of topics) button(t, "topics");
  for (const m of prompts) $("mode").append(option(m.id,m.name));
  $("mode").onchange = updatePrompt;
  $("question").oninput = updatePrompt;
  $("rebuild").onclick = updatePrompt;
  $("stylePick").onchange = () => { current=byStyle($("stylePick").value); updatePreview(); };
  $("copyCmd").onclick = () => copy($("cmd").textContent, $("copyCmd"));
  $("copyPrompt").onclick = () => copy($("prompt").value, $("copyPrompt"));
  $("search").oninput = renderGrid;
  $("close").onclick = () => $("details").close();
  $("reset").onclick = () => { $("search").value=""; choose("topics","全部","全部"); };
  $("styles").firstElementChild.click();
  $("topics").firstElementChild.click();
  const hash = location.hash.slice(1).split("/");
  const start = charts.find(c => c.id === hash[0]);
  if(start) detail(start, byStyle(hash[1]) || byStyle(start.example));
})();
