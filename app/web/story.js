'use strict';
const bookDownload=()=>'<a class="btn" href="'+url('guide/美赛读题与算法讲义.html')+'?download=1" download>下载离线读本 ↓</a>';
const storyRows=new Map();
function sourceDetail(refs,rows){
 const spans=Array.from(refs.matchAll(/R(\d+)(?:\s*[–—~-]\s*R?(\d+))?/g),m=>[Number(m[1]),Number(m[2]||m[1])]);
 const selected=rows.filter(r=>spans.some(([a,b])=>Number(r.id.slice(1))>=a&&Number(r.id.slice(1))<=b));
 return selected.map(r=>'<p><b>'+esc(r.id)+'</b> '+esc(r.text)+'</p>').join('')||'<p>这部分请对照原题及附件。</p>';
}
document.addEventListener('toggle',async e=>{
 const row=e.target;
 if(window.MCM_STATIC||!row.matches?.('details[data-row-key]')||!row.open||row.dataset.ready)return;
 const key=row.dataset.rowKey,body=row.querySelector('div');
 try{
  body.textContent='正在定位原题…';
  if(!storyRows.has(key))storyRows.set(key,get('/api/question/'+encodeURIComponent(key)+'?rows=1'));
  const {rows}=await storyRows.get(key);
  body.innerHTML=sourceDetail(row.dataset.refs,rows);row.dataset.ready='1';
 }catch{storyRows.delete(key);body.textContent='暂时无法展开，请打开原题核对。'}
},true);
function readingGuide(g,key,rows=null,offline=false){
 const blocks=s=>String(s).split(/\n+/).filter(Boolean).map(p=>`<p>${esc(p)}</p>`).join('');
 const ref=p=>!p.refs||offline?'':`<details class="storyRef" ${!rows&&key?'data-row-key="'+esc(key)+'"':''} data-refs="${esc(p.refs)}"><summary>对照原文　${esc(p.refs)}</summary><div>${rows?sourceDetail(p.refs,rows):''}</div></details>`;
 const point=p=>D.methods.find(m=>m.id===p.method);
 return `<article class="card storyRead">
  <h2>${esc(g.title)}</h2>
  ${g.notice?'<div class="notice">'+esc(g.notice)+'</div>':''}
  <div class="storyLead">${blocks(g.lead)}</div>
  <div class="storyRoute">${g.route.split('→').map(t=>'<span>'+esc(t.trim())+'</span>').join('<i>→</i>')}</div>
  ${g.parts.map((p,i)=>`<section><h3><span>${String(i+1).padStart(2,'0')}</span>${esc(p.title)}</h3>
     ${blocks(p.body)}${storyExperiment(key,i)}<div class="storyFoot">${ref(p)}
     ${point(p)?go('methods/'+p.method,'读算法 · '+point(p).title+' →','lessonLink'):''}</div></section>`).join('')}
  <section class="storyEnd"><h3>在论文里把答案讲完整</h3>${blocks(g.finish)}</section></article>`;
}
function directStory(id){
 const key=id.toUpperCase(),c=D.cases.find(q=>q.id===key),g=D.guides?.[key];
 if(!g||!c)return blank('没有找到这道题的导读。')+go('archive','返回题库');
 const menu=`<div class="buttons">${btn(window.MCM_STATIC?'原题与附件':'查看原题','studyRead',key)}${btn('打印 / PDF','lessonPrint','','ghost')}</div>`;
 const hint=window.MCM_STATIC?'中文导读　·　请对照原题与附件，演示数字以文中假设为准。':'中文导读　·　按段展开原文，数字演示以文中假设为准。';
 return `<div class="storyPage"><div class="st-breadcrumb">${go('archive/'+key,'← 历年真题')} / ${esc(c.contest)}　${esc(key)}</div>
 ${heading(c.name||c.title,hint,menu)}
 ${readingGuide(g,key,null,!!window.MCM_STATIC)}<div class="buttons storyAfter">${go('archive/'+key,'选择其他题','btn')}${go('papers/'+key,'查同题论文','btn')}${bookDownload()}</div></div>`;
}


// Keep a single example inside the relevant paragraph. Controls only change the teaching assumptions.
const illustrated={
 '2026A':{at:1,title:'试着让手机撑到第五个小时',opts:['按原例出门','旧电池','导航时调暗屏幕'],lo:0,hi:150,step:15,value:60,label:'导航时长（分钟）',
  calc(n,v){
   const cap=n===1?12:15, power=n===2?2.4:3, start=cap*.6, navigation=v/60, on=Math.min(navigation,start/power);
   const remaining=Math.max(0,start-power*navigation),end=on+remaining/1.5,minutes=Math.round((end-5)*60);
   const xx=t=>35+t*74,yy=energy=>160-135*energy/start;
   const pts=`35,25 ${xx(on)},${yy(remaining)} ${xx(end)},160`;
   return `<svg viewBox="0 0 508 194" role="img" aria-label="手机从百分之六十开始放电，预计可用 ${+end.toFixed(2)} 小时">
   <g font-size="12" fill="#536a89"><text x="2" y="29">60%</text><text x="9" y="162">0%</text>
   ${Array.from({length:7},(_,i)=>`<text x="${xx(i)}" y="182" text-anchor="middle">${i} h</text>`).join('')}
   <path d="M35 24V160H490" stroke="#b1c4d8" fill="none"/>
   <path d="M405 28V161" stroke="#b96a0e" stroke-dasharray="4 4"/><text x="405" y="20" text-anchor="middle" fill="#8a581e">计划到家</text>
   <polygon points="35,160 ${pts}" fill="#1b64c8" opacity=".08"/>
   <polyline points="${pts}" fill="none" stroke="#1b64c8" stroke-width="3" stroke-linejoin="round"/>
   <circle cx="${xx(on)}" cy="${yy(remaining)}" r="4" fill="#168579"/><circle cx="${xx(end)}" cy="160" r="4" fill="#1b64c8"/></g></svg>
   <strong>预计可用 ${+end.toFixed(2)} 小时，${minutes===0?'恰好够用':minutes>0?'还能多用 '+minutes+' 分钟':'还差 '+(-minutes)+' 分钟'}。</strong>
   <p>出门时剩 ${cap} × 60% = ${+start.toFixed(2)} 瓦时。${v?'导航按 '+power+' 瓦耗电，':''}${remaining>0?'绿点对应切换到轻度使用的时刻。此时剩 '+(+remaining.toFixed(3))+' 瓦时，除以 1.5 瓦，还能用 '+(+(remaining/1.5).toFixed(2))+' 小时。':'电量在导航过程中耗尽。'}${n===1?' 旧电池即使完全不开导航，7.2 瓦时也只够用 4.8 小时。':''}</p>`;
  }},
 '2026C':{at:0,title:'固定三位选手的评委分，只换观众票',opts:['第一组票','另一种可能','给乙更多票'],
  calc(n){
   const vote=[[20,15,65],[30,10,60],[25,40,35]][n],judges=[50,30,20],sum=judges.map((x,i)=>x+vote[i]);
   const out=sum.indexOf(Math.min(...sum));
   return `<div class="keys"><span>■ 评委占比</span><span>■ 观众占比</span></div>${['甲','乙','丙'].map((k,i)=>`<div class="voteRow"><b>${k}</b><div><span style="width:${judges[i]}%">${judges[i]}</span><span style="width:${vote[i]}%">${vote[i]}</span></div><b>${sum[i]}${i===out?'　出局':''}</b></div>`).join('')}
   <p>${['乙的总分只有 45，最低。先记住结果，再点“另一种可能”。','乙的观众份额从 15% 降到 10%，还是乙出局。只知道出局者，就无法在这两组票之间做出选择。','此时丙的总分最低，和记录中乙出局矛盾。这组票可以排除。'][n]}</p>`;
  }},
 '2025A':{at:2,title:'磨损总量一样，试着换一个使用年限',opts:['10 年','40 年','100 年'],lo:10,hi:100,step:5,value:10,label:'估计使用年限（年）',
  calc(n,v){return `<strong>相当于每天约 ${+(1000/v).toFixed(1)} 次踏过这一级。</strong><p>累计踩踏固定为 365,000 次。除以 ${v} 年，再除以每年 365 天，就是每日平均数。${v>=40&&v<=50?'这组解释也符合演示中史料给出的 40 至 50 年。':'只看磨损总量，这种历史仍有可能。若采信 40 至 50 年的史料，它才会被排除。'}</p>`},presets:[10,40,100]},
 '2024C':{at:1,title:'没有额外势头，也能连赢四个发球分吗？',opts:['势均力敌','按原例发球','强发球情景'],lo:50,hi:90,step:5,value:70,presets:[50,70,85],label:'单个发球分获胜概率（%）',
  calc(n,v){return `<strong>连续四分全胜的机会约为 ${((v/100)**4*100).toFixed(2)}%。</strong><p>在各分独立且概率固定的假设下，连赢四分就把 ${v/100} 连乘四次。单分胜率越高，连胜越常见。这里仅计算事先指定的四分，一整场中至少出现一次四连胜的机会还得另算。</p>`}}
};
function storyExperiment(key,i){
 const x=illustrated[key];
 if(!x||x.at!==i)return '';
 const initial=x.presets?x.presets.indexOf(x.value):0;
 return `<aside class="caseDemo" data-example="${key}"><small>动手推一遍　·　假设情景</small><h4>${x.title}</h4>
 <div class="chips">${x.opts.map((label,j)=>`<button type="button" class="pill" data-scenario="${j}" aria-pressed="${j===initial}">${label}</button>`).join('')}</div>
 ${x.label?`<label>${x.label}　<output>${x.value}</output><input type="range" min="${x.lo}" max="${x.hi}" step="${x.step}" value="${x.value}" aria-label="${x.label}"></label>`:''}
 <div class="demoResult" aria-live="polite">${x.calc(initial,x.value)}</div></aside>`;
}
function varyCase(el){
 const box=el.closest('.caseDemo'),x=illustrated[box.dataset.example],input=box.querySelector('input');
 let n=Number((el.dataset.scenario??box.querySelector('[aria-pressed=true]')?.dataset.scenario)??0);
 if(input&&x.presets){
  if(el===input)n=x.presets.indexOf(input.valueAsNumber);
  else input.value=x.presets[n];
 }
 box.querySelectorAll('[data-scenario]').forEach((btn,i)=>btn.setAttribute('aria-pressed',String(n===i)));
 if(input)box.querySelector('output').textContent=input.value;
 box.querySelector('.demoResult').innerHTML=x.calc(n,input?.valueAsNumber);
}
document.addEventListener('input',e=>{if(e.target.matches('.caseDemo input'))varyCase(e.target)});
document.addEventListener('click',e=>{const b=e.target.closest('[data-scenario]');if(b)varyCase(b)});

