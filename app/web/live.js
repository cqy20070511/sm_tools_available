(() => {

  'use strict';
  // Small, deterministic calculations using the numbers in methods/lectures.
  // Each widget owns its controls, so navigation or multiple copies do not share state.
  const sites=['甲站','乙站','丙站'];
  const sum=a=>a.reduce((x,y)=>x+y,0);
  const dot=(a,b)=>sum(a.map((x,i)=>x*b[i]));
  const fixed=(x,n=4)=>x.toFixed(n);
  const pct=(x,n=2)=>fixed(100*x,n)+'%';
  const sign=x=>x>0?'+'+x:String(x);
  const bars=(rows,max=1)=>`<div class="ll-bars">${rows.map(([label,value,display],i)=>
    `<div class="ll-bar"><span>${label}</span><span class="ll-track" aria-hidden="true"><span class="ll-fill ll-color${i%3}" style="width:${fixed(Math.max(0,Math.min(100,100*value/max)),4)}%"></span></span><b>${display}</b></div>`).join('')}</div>`;
  const figures=rows=>`<div class="ll-figures">${rows.map(([label,value])=>
    `<div><small>${label}</small><strong>${value}</strong></div>`).join('')}</div>`;
  const explanation=(title,body)=>`<div class="ll-explain"><b>${title}</b><div>${body}</div></div>`;
  const calc=(text)=>`<div class="ll-calc">${text}</div>`;
  const sortSites=values=>values.map((value,i)=>({i,value})).sort((a,b)=>b.value-a.value);
  const ranges={};
  ranges.ahp={
    question:'把覆盖看得更重，甲站能反超吗？',
    prompt:'只改覆盖与经济性的比较。覆盖相对扩建仍为 5，经济性相对扩建仍为 2。反过来的比较同步取倒数。',
    label:'覆盖相对经济性的重要程度', min:1,max:9,step:1,initial:3,format:v=>v+' 倍',
    presets:[[1,'同等重要'],[4,'改为 4 倍'],[5,'改为 5 倍']],
    evaluate(v){
      const A=[[1,v,5],[1/v,1,2],[1/5,1/2,1]];
      // For a positive reciprocal matrix of order three, normalized row
      // geometric means give the principal right eigenvector exactly.
      const g=A.map(row=>Math.cbrt(row[0]*row[1]*row[2]));
      const w=g.map(n=>n/sum(g));
      const root=sum(A.map((row,i)=>dot(row,w)/w[i]))/3;
      const cr=Math.max(0,(root-3)/(2*.58));
      const scores=[[.9,.4,.6],[.72,.95,.75]].map(row=>dot(row,w));
      const [first,second]=sortSites(scores);
      const difference=first.value-second.value;
      return bars(['覆盖权重','经济性权重','扩建权重'].map((nm,i)=>[nm,w[i],fixed(w[i],5)]))+
        figures([['甲站得分',fixed(scores[0],5)],['乙站得分',fixed(scores[1],5)],['一致性比率 CR',fixed(cr,5)]])+
        calc(`判断矩阵首行 [1, ${v}, 5]　·　最大特征值 ${fixed(root,5)}`)+
        explanation(`${sites[first.i]}领先 ${fixed(difference,5)} 分`,
          `甲靠覆盖多得 ${fixed(.18*w[0])} 分，经济性和扩建合计少得 ${fixed(.55*w[1]+.15*w[2])} 分。`+
          (cr>.1?'这组回答的 CR 已超过讲义采用的 0.10 复核线，请先检查成对判断。':
          `沿经济性推算，覆盖相对扩建为 ${v} × 2 = ${2*v} 倍，直接给出的答案是 5 倍。CR 只检查判断是否协调。`));
    }
  };
  ranges.entropy={
    question:'三站安全分相同，为什么权重为零？',
    prompt:'甲和乙的安全分始终是 1。把丙的分数稍微调低，看看它提供了多少新的区分信息。这里假设三站仍满足安全底线。',
    label:'丙站的安全得分',min:.5,max:1,step:.01,initial:1,format:v=>fixed(v,2),
    presets:[[.95,'略有差异'],[.75,'差异扩大'],[.5,'降至 0.50']],
    evaluate(v){
      const data=[[1/3,.5,1],[2/3,.5,1],[1,1,v]];
      const columns=[0,1,2].map(i=>data.map(row=>row[i]));
      const entropies=columns.map(col=>{
        if(col.every(x=>x===col[0]))return 1;
        const total=sum(col);
        return -sum(col.map(x=>x===0?0:x/total*Math.log(x/total)))/Math.log(col.length);
      });
      const variation=entropies.map(e=>1-e);
      const weights=variation.map(d=>d/sum(variation));
      const scores=data.map(row=>dot(row,weights));
      return bars(['覆盖权重','设备权重','安全权重'].map((nm,i)=>[nm,weights[i],pct(weights[i],2)]))+
        figures(scores.map((s,i)=>[sites[i]+'得分',fixed(s)]))+
        calc(`丙的安全份额 = ${fixed(v,2)} ÷ ${fixed(2+v,2)} = ${fixed(v/(2+v),5)}　·　安全列熵 ${fixed(entropies[2],6)}`)+
        explanation(v===1?'安全列没有区分三站的能力':`安全列贡献了 ${pct(weights[2],3)} 的差异权重`,
          v===1?'每站占三分之一，安全列熵等于 1，差异量等于 0。安全底线仍应在评分前单独检查。':
          `三站份额开始分开，安全列差异量变为 ${fixed(variation[2],6)}。它占全部差异量 ${fixed(sum(variation),6)} 的份额，就是这列的新权重。`);
    }
  };
  ranges.topsis={
    question:'多覆盖一些街区，值得付出多少建设费？',
    prompt:'保留三站的覆盖数和建设费。提高覆盖权重时，成本权重同步下降，两者始终相加为 100%。',
    label:'覆盖权重',min:0,max:100,step:1,initial:60,format:v=>v+'%',
    presets:[[25,'看重低成本'],[40,'覆盖 40%'],[80,'看重覆盖']],
    evaluate(v){
      const w=v/100;
      const raw=[[80,4],[100,8],[60,3]];
      const weighted=([x,y])=>[w*x/Math.sqrt(20000),(1-w)*y/Math.sqrt(89)];
      const best=weighted([100,3]),worst=weighted([60,8]);
      const distance=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
      const plus=raw.map(r=>distance(weighted(r),best)),minus=raw.map(r=>distance(weighted(r),worst));
      const scores=minus.map((d,i)=>d/(d+plus[i]));
      const [first,second]=sortSites(scores);
      return bars(scores.map((s,i)=>[sites[i]+'贴近度',s,fixed(s)]))+
        figures([['成本权重',100-v+'%'],['甲距理想点',fixed(plus[0],5)],['甲距负理想点',fixed(minus[0],5)]])+
        calc(`甲的贴近度 = ${fixed(minus[0],5)} ÷ (${fixed(minus[0],5)} + ${fixed(plus[0],5)}) ≈ ${fixed(scores[0])}`)+
        explanation(`${sites[first.i]}排第一，领先${sites[second.i]} ${fixed(first.value-second.value)} 分`,
          ['甲覆盖 80 个街区，费用 400 万元，处在两项极值之间。这组权重下，折中方案离理想组合更近、离相反组合较远。',
            '乙覆盖 100 个街区，费用 800 万元。此时对覆盖的偏好足以抵消费用偏高带来的距离。',
            '丙费用最低，只需 300 万元。即使只覆盖 60 个街区，当前的成本权重仍让它领先。'][first.i]);
    }
  };

  ranges.regression={
    question:'预约不变，预报温度每升一度要多备多少份？',
    prompt:'固定第十天的预约人数为 110。沿用前八天拟合的直线与同方差假设，只改变早上九点看到的午间预报。',
    label:'第十天气温预报',min:15,max:25,step:.5,initial:17.5,format:v=>fixed(v,1)+'℃',
    presets:[[15,'凉天 15℃'],[20,'居中 20℃'],[25,'热天 25℃']],
    evaluate(v){
      const prediction=-20+110+v;
      const u=.5,z=(v-20)/5,h=(1+u*u+z*z)/8;
      const half=t=>2.570581835636314*Math.sqrt(6.4*t);
      const lo=prediction-half(h+1),hi=prediction+half(h+1);
      const interval=(a,b,name,cls)=>`<div class="ll-range-row">
        <span>${name}</span>
        <span class="ll-range" aria-hidden="true">
          <i class="${cls}" style="left:${(a-95)*100/30}%;width:${(b-a)*100/30}%"></i>
          <em style="left:${(prediction-95)*100/30}%"></em>
        </span>
        <b>${fixed(a,2)}–${fixed(b,2)}</b></div>`;
      return figures([['预测平均销量',fixed(prediction,1)+' 份'],['相对原预报',sign(v-17.5)+' 份'],['杠杆值',fixed(h,4)]])+
        calc(`预测均值 = −20 + 110 + ${fixed(v,1)} = ${fixed(prediction,1)} 份`)+
        `<div class="ll-intervals">${interval(prediction-half(h),prediction+half(h),'均值 95% 区间','ll-color0')}${interval(lo,hi,'单日 95% 区间','ll-color1')}</div>`+
        explanation('同一条回归线，单日预测区间更宽',
          (v===17.5?'讲义中这天实际售出 106 份，预测高出 1.5 份。':'改动后的温度是假设情景，不能沿用原来的实际销量评价新情景。')+
          '两条色带都按 95 至 125 份绘制。单日还要计入当天随机波动，均值区间只描述这条线的位置有多不确定。');
    }
  };
  ranges.simulated_annealing={
    question:'如果一开始就降温，还会接受这一步吗？',
    prompt:'从北三南五试到北四南四，等待损失从 9 增到 12 人分钟。只改本次温度，固定随机数为 0.42，观察这次是否接受。',
    label:'当前温度相对讲义初温的倍数',min:.25,max:2,step:.05,initial:1,format:v=>fixed(v,2)+' 倍',
    presets:[[.5,'降到一半'],[.8,'降到八成'],[1.5,'升至 1.5 倍']],
    evaluate(v){
      const T=v*3/Math.log(2),p=Math.exp(-3/T),u=.42,accepted=u<p;
      return figures([['当前温度',fixed(T)],['接受概率',pct(p)],['当前损失',accepted?'12 人分钟':'9 人分钟']])+
        calc(`接受概率 = exp(−3 ÷ ${fixed(T)}) ≈ ${fixed(p,5)}`)+
        `<div class="ll-gauge"><div class="ll-track" aria-hidden="true"><span class="ll-fill ll-color0" style="width:${100*p}%"></span><i style="left:42%"></i></div>
           <div><small>0</small><b>随机数 0.42</b><small>1</small></div></div>`+
        explanation(accepted?'接受候选，当前改为北四南四':'拒绝候选，当前仍是北三南五',
          `随机数 0.42 ${accepted?'小于':'大于或等于'}接受概率 ${fixed(p)}。${accepted?'暂时接受较大的损失，下一次才有机会直接试到北五南三。':'温度较低时，算法更难跨过这一步损失上升。'}历史最佳仍是北三南五，损失 9 人分钟。`);
    }
  };
  ranges.ga={
    question:'同一对父代，变异几台才能找到更好的分法？',
    prompt:'固定两位父代的北站台数为 3 和 4。交叉取均值 3.5，按讲义取整得到 4。现在只改变交叉后的变异步长。',
    label:'北站变异台数',min:-2,max:2,step:1,initial:1,format:v=>sign(v)+' 台',
    presets:[[-1,'向南移一台'],[0,'不变异'],[2,'向北移两台']],
    evaluate(v){
      const raw=4+v,benefit=[26,31,28,34,39];
      const wires=3*raw+(8-raw),excess=Math.max(wires-18,0);
      const score=benefit[raw-2]-2*excess**2;
      const feasible=Math.min(raw,5);
      const value=benefit[feasible-2];
      const best=value>31?feasible:3;
      return `<div class="ll-flow">
         <div><small>交叉取整</small><strong>北 4 · 南 4</strong></div><span aria-hidden="true">→</span>
         <div><small>变异 ${sign(v)} 台</small><strong>北 ${raw} · 南 ${8-raw}</strong></div><span aria-hidden="true">→</span>
         <div><small>${excess?'预算修复后':'通过预算核对'}</small><strong>北 ${feasible} · 南 ${8-feasible}</strong></div></div>`+
        calc(`变异后用 ${wires} 个布线点，超出 ${excess} 点。排序分 = ${benefit[raw-2]} − 2 × ${excess}² = ${score}`)+
        bars([['原有精英',31,'31 人分钟'],['可行子代',value,value+' 人分钟']],40)+
        explanation(`比较这两个方案后，保留北${best}南${8-best}，每天节省 ${Math.max(value,31)} 人分钟`,
          excess?'北六南二的原始收益为 39，超出两点预算。罚后虽能与原有精英打平，仍需把北站台数修到 5 才能实施。':
          value>31?'这次变异使子代跳出父代的取值范围，且正好用完 18 个布线点，比原有精英多节省 3 人分钟。':
          '这次子代没有超过北三南五。保留一个精英名额，可以避免一次不理想的变异抹掉之前的好结果。');
    }
  };

  function liveLesson(id){
    if(!Object.hasOwn(ranges,id))return '';
    const demo=ranges[id],v=demo.initial;
    return `<div class="ll-box" data-live-lesson="${id}" role="group" aria-label="互动试算">
      <div class="ll-top"><span>互动试算</span><button type="button" data-live-preset="${v}">恢复讲义值</button></div>
      <h4>${demo.question}</h4><div class="ll-prompt">${demo.prompt}</div>
      <div class="ll-control"><label><span>${demo.label}</span><output>${demo.format(v)}</output>
       <input type="range" min="${demo.min}" max="${demo.max}" step="${demo.step}" value="${v}" data-live-range
         aria-label="${demo.label}" aria-valuetext="${demo.format(v)}"></label>
       <div class="ll-marks"><small>${demo.format(demo.min)}</small><small>${demo.format(demo.max)}</small></div>
       <div class="ll-presets">${demo.presets.map(([n,title])=>`<button type="button" data-live-preset="${n}" aria-pressed="${n===v}">${title}</button>`).join('')}</div>
      </div>
      <div class="ll-result" aria-live="polite" aria-atomic="true">${demo.evaluate(v)}</div>
    </div>`;
  }
  function refresh(input){
    const box=input.closest('[data-live-lesson]');
    if(!box||!Object.hasOwn(ranges,box.dataset.liveLesson))return;
    const demo=ranges[box.dataset.liveLesson],v=input.valueAsNumber;
    if(!Number.isFinite(v)||v<demo.min||v>demo.max)return;
    box.querySelector('output').textContent=demo.format(v);
    input.setAttribute('aria-valuetext',demo.format(v));
    for(const key of box.querySelectorAll('.ll-presets button'))key.setAttribute('aria-pressed',String(v===Number(key.dataset.livePreset)));
    box.querySelector('.ll-result').innerHTML=demo.evaluate(v);
  }
  document.addEventListener('input',event=>{
    if(event.target.matches?.('[data-live-range]'))refresh(event.target);
  });
  document.addEventListener('click',event=>{
    const button=event.target.closest?.('button[data-live-preset]');
    if(!button)return;
    const input=button.closest('[data-live-lesson]')?.querySelector('[data-live-range]');
    if(input){input.value=button.dataset.livePreset;refresh(input)}
  });
  window.liveLesson=liveLesson;

})();
