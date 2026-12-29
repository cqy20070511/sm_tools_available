'use strict';
// Used only in the static edition. No network requests, model, or user text in the index.
window.staticExpressions=(()=>{
 const mark=/\[([^\[\]\n]+)\]/g;
 const compact=s=>s.normalize('NFKC').toLowerCase().replace(/[^a-z0-9\u3400-\u9fff]+/g,'');
 const trim=s=>s.trim().replace(/^[,，。!！?？;；]+|[,，。!！?？;；.]+$/g,'').trim();
 const spoken=s=>trim(s).replace(/^(?:我(?:们)?(?:想要|想|要|是想)(?:写|表达|说|说明|表示|描述)(?:一下|的是|的意思是)?|帮我(?:写|翻译)一下|就是说|大概意思是|意思是|用英语怎么说)[，,：:\s]*/,'')
   .replace(/[,，\s]*(?:用英语|用英文|英语|英文|论文里)?怎么(?:写|表达|说|翻译|讲)(?:才地道|比较好|好点|啊|呢)?$/,'');
 const numbers='零一二三四五六七八九';
 function percent(_,v){
  if(/^\d/.test(v))return v+'%';
  const [int,dec]=v.split('点'),n=int.match(/^([一二三四五六七八九]?)十([一二三四五六七八九]?)$/);
  const count=n?(n[1]?numbers.indexOf(n[1]):1)*10+numbers.indexOf(n[2]):int==='一百'?100:int.length===1?numbers.indexOf(int):-1;
  return count<0?_:count+(dec?'.'+[...dec].map(d=>numbers.indexOf(d)).join(''):'')+'%';
 }
 function normalize(raw){
  return trim(raw.normalize('NFKC')).replace(/百分之(\d+(?:\.\d+)?|[零一二三四五六七八九十百]+(?:点[零一二三四五六七八九]+)?)/g,percent)
   .replace(/(\d)\s+%/g,'$1%').replace(/\s*[,、]\s*/g,',')
   .replace(/^(?:本研究|本文|本团队|本小组|我们团队|本队|我们)(?!的)(?:可以|首先|先|进一步|还|拟|选择|决定)?/,'')
   .replace(/运用|借助|选用|采用|使用|利用|应用|通过|用了/g,'用').replace(/用了/g,'用')
   .replace(/(?:对比于|相较于|相对于)/g,'相比').replace(/^相比于?(.+?)(?:相比)?,/,'与$1相比,')
   .replace(/^和(.+?)相比/,'与$1相比').replace(/构建/g,'建立')
   .replace(/(?:下降|降低|减少|下跌|减小|跌|降|少)(到|到了|至|了|为)?(?=\s*(?:[-+]?\d|\[))/g,(_,x)=>x&&x!=='了'?'降低到':'降低了')
   .replace(/(?:上升|上涨|提高|提升|增加|增长|升|涨|多)(到|到了|至|了|为)?(?=\s*(?:[-+]?\d|\[))/g,(_,x)=>x&&x!=='了'?'提高到':'提高了')
   .replace(/^(?:对模型进行|进行|用)([一二三四五六七八九十0-9]+)折交叉验证(?:评估模型|评价模型|来评估模型|验证模型|对模型进行验证)?(?:性能)?$/,'用$1折交叉验证评估模型性能')
   .replace(/来(?=预测|估计|验证|求解)/g,'').replace(/进行预测/g,'预测').replace(/假定/g,'假设');
 }
 function translate(raw,terms){
  const s=raw.replace(/^[“"]|[”"]$/g,''),key=s.replace(/\s+/g,'').toLowerCase();
  if(Object.hasOwn(terms,key))return terms[key];
  if(/^[a-z0-9α-ω _.,≤≥/+%±°^()=-]+$/i.test(s)&&/[a-z0-9α-ω]/i.test(s))return s;
  const m=s.match(/^([-+]?\d+(?:\.\d+)?)(个百分点|小时|天|分钟|千米|公里|米|千克|吨|美元|元|倍)$/);
  if(!m)return '';
  const unit={'个百分点':'percentage points','小时':'hours','天':'days','分钟':'minutes','千米':'km','公里':'km','米':'m','千克':'kg','吨':'tonnes','美元':'USD','元':'CNY','倍':'times'}[m[2]];
  if(unit==='USD'||unit==='CNY')return unit+' '+m[1];
  return m[1]+' '+(Math.abs(+m[1])===1?unit.replace(/s$/,''):unit);
 }
 // Split on literal anchors rather than creating unbounded backtracking expressions.
 function extract(p,pattern,s,terms){
  if(pattern.length<3||!s.startsWith(pattern[0]))return null;
  let cursor=pattern[0].length;
  const fields={};
  for(let i=1;i<pattern.length;i+=2){
   const key=pattern[i],next=pattern[i+1],end=next?s.indexOf(next,cursor):s.length;
   if(end<=cursor||end-cursor>64)return null;
   const zh=s.slice(cursor,end).trim();
   if(!zh||/[,;!?。]/.test(zh)||fields[key]&&fields[key].zh!==zh)return null;
   if(key==='指标'&&/相比|从|对比|我们|基于|没有|未能|并未|并不/.test(zh))return null;
   if(/^(折数|点数|天数|窗口长度)$/.test(key)&&!/^(\d+(\.\d+)?|[一二三四五六七八九十百]+|[kK])$/.test(zh))return null;
   if(/^(图号|表号|方程号)$/.test(key)&&!/^([A-Za-z]?\.?\d+(\.\d+)*[A-Za-z]?|[IVX]+)$/.test(zh))return null;
   if(key==='基期'&&!/\d|时期|基期|当期|前期|年度/.test(zh))return null;
   if(key==='基准'&&/^\d{4}年?$/.test(zh))return null;
   let en=translate(zh,terms);
   if(key==='基期'&&/^\d{4}年$/.test(zh))en=zh.slice(0,-1);
   if(/^(终值|初值|幅度|数值|点数)$/.test(key)&&!/\d/.test(zh)&&!en)return null;
   if(p.en.startsWith('['+key+']')&&en.length>1&&!/符号|记号/.test(key))en=en[0].toUpperCase()+en.slice(1);
   fields[key]={zh,en};
   cursor=end+next.length;
  }
  return cursor===s.length?fields:null;
 }
 const cues=[
  [/没填|空白|缺测|漏记|缺了|没记|缺失|空的/,'缺失值 填补 插补'],
  [/权重|调参|调了调|改参数|来回调/,'敏感性 改变参数 调整'],
  [/预报|以后|将来|往后推/,'预测'],
  [/没见过|留出|验证|测试/,'验证 测试集'],
  [/留一部分|分两批|分开|切分|拆开|划分/,'划分 训练集 测试集'],
  [/怎么分|分成几块|分几类|分组/,'分类 聚类'],
  [/上一步|前面算|前一步|一问/,'上一问 输入 输出'],
  [/图上|这张图|图里|图中/,'图示 展示'],
  [/第一|最好的|冠军|优胜|首选/,'排名第一 方案'],
  [/做不到|不够|缺陷|不足|局限/,'限制 局限'],
  [/关系|挂钩|一起涨|一起变|有关|联系/,'相关性 关联'],
  [/老办法|基线|原来那个/,'基准 比较'],
  [/掉到|少了|下跌|减小/,'下降 降低'],
  [/上升|涨到|增加/,'提高 增加']
 ];
 function intent(text){
  const preferred=[],avoid=[];
  const match=pattern=>pattern.test(text);
  const ranking=match(/第一|冠军|首选|头名|最好|顺序|名次|排序|排位|排名|排出来|位次/);
  if(ranking){
   const first=match(/第一|冠军|首选|头名|最好/),stable=match(/没.{0,3}[改变动换]|不变|还是|照旧|一样|同一个|相同|一直|依旧|不动|始终/)&&!match(/不一样|并非|不总是|不一定/);
   const change=!stable&&match(/换了|翻转|反转|变了|有变|不同|不一样|改了名次|发生了变化/);
   if((stable||change)&&!match(/几乎|大致|基本|差不多|不一定|不总是/)){
    preferred.push(first?(stable?'排名第一的都是同一个方案':'排名第一的方案发生了变化'):(stable?'调整参数没有改变排序':'方案的排序发生了变化'));
    avoid.push(stable?/排序发生|排序.*反转|排名第一的方案发生/:/排序保持不变|没有改变排序|排名第一的都是同一个方案/);
   }
  }else if(match(/参数|系数|权重/)&&match(/很小|差不多|没怎么变|相差不大|几乎没|不太受影响|没啥影响|基本没动/))preferred.push('参数变化对结果影响很小');
  if(match(/预测|算|模拟|估|跑/)&&match(/实测|实际|真实|观测/)&&match(/吻合|差不多|差不了|差得不|不大|很近|挺准|接近|贴|没差|不远|相近/))preferred.push('预测值与实测值较为接近');
  if(match(/样本|数据|观测|记录|资料/)&&match(/少|不够|有限|不足|没几个|太小/)&&match(/不敢|谨慎|别|不能|不好|说|下结论|小心|保守/))preferred.push('由于样本量较小');
  if(match(/上[一个面]*[一问题步]|前面|前一步|第一问|前一问/)&&match(/接着|接下来|往下|第二问|这一问|代入|输入|拿来用|接上/))preferred.push('上一问的结果作为这一问');
  if(match(/不显著|未达.{0,4}显著|没有.{0,10}显著差异/))preferred.push('我们没有发现[甲组]');
  if(match(/相关|一块|同步|一起|同向|同涨/)&&match(/不能|不代表|不意味着|不一定|未必|不等于|没法|不说明/)&&match(/因果|导致|造成|谁|引起|带动/))preferred.push(match(/一块|同步|一起|同向|同涨/)?'两者通常同向变化':'相关性并不意味着因果关系');
  if(match(/缺|空|漏|断/)&&match(/插值|连线|直线|两端|两头|前后/))preferred.push('线性插值');
  if(match(/缺|空|漏/)&&match(/零|0/))preferred.push('空白项');
  if(match(/训练|原来/)&&match(/测试|新数据|没见过|换一批/)&&match(/差|不行|不好|不灵/))preferred.push('在新数据上表现较差');
  if(match(/降低了|提高了|降低到|提高到/)&&!match(/先|从/)){
   const direction=text.match(/降低了|提高了|降低到|提高到/)[0];
   avoid.push(new RegExp('(?:'+['降低了','提高了','降低到','提高到'].filter(x=>x!==direction).join('|')+')'));
   if(match(/未能|并未|没有|没能|不一定/))avoid.push(new RegExp(direction));
  }
  if(match(/负相关|最小化/))avoid.push(/正相关|最大化/);
  if(match(/正相关|最大化/))avoid.push(/负相关|最小化/);
  return {preferred,avoid};
 }
 const filler=new Set(['我们','本文','这个','这句','他们','帮我','一下','我想','表示','表达','说的是','想写','怎么','英语','英文','论文','想要','想说','的','了','与','和','在','是']);
 function tokens(s){
  const out=new Set();
  for(const word of s.normalize('NFKC').toLowerCase().match(/[a-z][a-z0-9]*|[\u3400-\u9fff]+|\d+(\.\d+)?/g)||[]){
   if(word[0]<'\u3400'||word.length===1){if(!filler.has(word))out.add(word);continue}
   for(const n of [2,3])for(let i=0;i<=word.length-n;i++){
    const term=word.slice(i,i+n);
    if(!filler.has(term))out.add(term);
   }
  }
  return out;
 }
 // The data file intentionally has no model vectors. Build a positional lookup once, on first use.
 function create(pack,uses,originals){
  const pairs=pack.pairs.filter(p=>p.kind!=='original');
  const indices=new Map(originals.map((p,i)=>[p.id,i]));
  const inverted=new Map(),sizes=[],formats=[],labels=[];
  function index(text){
   const list=tokens(text),i=sizes.length;
   sizes.push(Math.pow(Math.max(8,list.size),.3));
   for(const t of list){
    if(!inverted.has(t))inverted.set(t,[]);
    inverted.get(t).push(i);
   }
  }
  for(const p of pairs){
   index([p.zh,p.en,p.title,p.tags,...p.queries||[],...(p.variants||[]).map(v=>v.en)].join(' '));
   labels.push([p.zh,p.tags,p.title,p.en].join(' '));
   formats.push(p.kind==='frame'?normalize(p.zh).split(mark):null);
  }
  for(const u of uses)index([u.en,u.zh||u.p.frame?.zh,u.p.group].join(' '));
  function rank(text){
   const raw=spoken(text)||text,s=normalize(raw),key=compact(raw),terms=tokens(raw+' '+s);
   const {preferred,avoid}=intent(s);
   const synonyms=tokens([...preferred,...cues.filter(([re])=>re.test(raw)).map(([,str])=>str)].join(' '));
   const scores=new Float64Array(sizes.length);
   for(const t of new Set([...terms,...synonyms])){
    const list=inverted.get(t);if(!list)continue;
    const weight=(terms.has(t)?1:.38)*(t.length===1?.3:1)*Math.log((sizes.length+1)/(list.length+.5));
    for(const i of list)scores[i]+=weight/sizes[i];
   }
   const hits=[];
   for(let i=0;i<pairs.length;i++){
    const p=pairs[i];
    if(formats[i]&&avoid.some(pattern=>pattern.test(normalize(p.zh))))continue;
    const fields=formats[i]&&extract(p,formats[i],s,pack.terms);
    const literal=key.length>=2&&[p.zh,p.en,p.title||''].some(a=>compact(a).includes(key));
    const oral=key&&p.queries?.some(q=>compact(q)===key);
    const cue=preferred.find(label=>labels[i].includes(label));
    const score=scores[i]+(fields?500:0)+(oral?400:0)+(cue?300:0)+(literal?35:0);
    if(!score)continue;
    const reason=fields?'句式吻合':oral?'口语匹配':cue?'意图匹配':literal?'字面匹配':'';
    hits.push({id:p.id,fields:fields||{},score,reason,level:reason||score>8?'match':score>2?'related':'weak'});
   }
   hits.sort((a,b)=>b.score-a.score);
   const all=new Float64Array(originals.length);
   const order=[],start=pairs.length;
   for(let i=0;i<uses.length;i++){
    const u=uses[i],j=start+i;
    if(!scores[j])continue;
    if(key.length>=2&&(compact(u.en).includes(key)||compact(u.zh||u.p.frame?.zh||'').includes(key)))scores[j]+=35;
    order.push(i);
    const k=indices.get(u.p.id);
    all[k]=Math.max(all[k],scores[j]);
   }
   order.sort((a,b)=>scores[start+b]-scores[start+a]);
   const sources=Array.from(all.keys()).filter(i=>all[i]>0).sort((a,b)=>all[b]-all[a]);
   const best=scores[start+order[0]]||0;
   return {text,mode:'浏览器本地',hits,usage:{order,best:best>=35?1:0,close:best>2},sources,strong:best>2};
  }
  return text=>{
   const lines=text.split(/[。；;！？!?\n]+|(?<=[a-zA-Z])\.\s+(?=[A-Z])/).map(trim).filter(Boolean);
   if(lines.length>20||text.length>3200||lines.some(s=>s.length>500))throw Error('每次最多 20 句、共 3200 字，单句最多 500 字。');
   return {version:pack.version,parts:lines.map(rank)};
  };
 }
 return {create};
})();
