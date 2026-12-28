const fs=require('fs'), path=require('path'), tex=require('../app/web/katex.min.js');
const root=path.resolve(__dirname,'..');
function json(p){return JSON.parse(fs.readFileSync(path.join(root,p),'utf8').replace(/^\ufeff/,''))}
let formulas=0,issues=0,words=0,keys=new Set(),lengths=[];
for(const f of fs.readdirSync(path.join(root,'methods/lectures')).filter(x=>x.endsWith('.json'))){
 const book=json('methods/lectures/'+f);
 for(const [id,x] of Object.entries(book)){
  function problem(msg){issues++;console.log(id,msg)}
  if(keys.has(id))problem('duplicate');
  keys.add(id);
  if(x.steps.length<4||!x.ask.length||!x.en||!x.cn||!x.check||!x.example||!x.avoid||!x.setup||!x.story)problem('incomplete');
  const count=(JSON.stringify(x).match(/[\u4e00-\u9fff]/g)||[]).length;
  lengths.push(count);words+=count;if(count<1150)problem('short '+count);
  function check(s,displayMode){
    formulas++;
    try{tex.renderToString(s,{trust:false,strict:'ignore',throwOnError:true,displayMode,maxSize:20,maxExpand:600})}
    catch(e){problem(e.message.slice(0,100))}
  }
  for(const s of [x.title,x.story,x.setup,x.example,x.check,...x.ask,x.cn,x.en,x.avoid,...x.steps.flatMap(o=>[o.title,o.why,o.read])]){
    if(typeof s!=='string'||!s.trim())problem('blank');
    if((s.match(/\$/g)||[]).length%2)problem('dollar pair '+s.slice(0,25))
    for(const m of s.matchAll(/\$([^$\n]+)\$/g))check(m[1],false);
  }
  for(const o of x.steps)check(o.math,true);
 }
}
const ids=['catalog','extended'].flatMap(f=>json('methods/'+f+'.json').map(m=>m.id));
const missing=ids.filter(id=>!keys.has(id));
const theory=new Set();
let groups=0,inlineMath=0,method=null,stepCount=0,mathCount=0;
function verify(s,display,origin){
 if(display){groups++;mathCount++}else inlineMath++;
 try{tex.renderToString(s,{trust:false,strict:'ignore',throwOnError:true,displayMode:display,maxSize:20,maxExpand:600})}
 catch(e){issues++;console.log(method,origin,e.message.slice(0,130))}
}
function finish(){
 if(method&&(stepCount<4||mathCount<4)){issues++;console.log(method,'missing steps or equations',stepCount,mathCount)}
}
for(const file of fs.readdirSync(path.join(root,'methods/principles')).filter(x=>x.endsWith('.txt'))){
 const rows=fs.readFileSync(path.join(root,'methods/principles',file),'utf8').split(/\r?\n/);
 rows.forEach((line,i)=>{
  const s=line.trim(), origin=file+' L'+(i+1);
  if(s.startsWith('@')){
   finish();method=s.slice(1).trim();stepCount=mathCount=0;
   if(theory.has(method)||!keys.has(method)){issues++;console.log(origin,method,'unknown or duplicate')}
   theory.add(method);return;
  }
  if(s.startsWith('#'))stepCount++;
  if(s.startsWith('=')){verify(s.slice(1).trim(),true,origin);return}
  const outside=s.replace(/\$([^$\n]+)\$/g,(_,x)=>{verify(x,false,origin);return ''});
  if(/[$\\]/.test(outside)){issues++;console.log(origin,'unpaired math',outside.slice(0,60))}
 });
}
finish();
const absent=ids.filter(x=>!theory.has(x));
console.log({principles:theory.size,displayEquations:groups,inlineMath,absent:absent.length});
console.log({count:keys.size,issues,formulas,words,min:Math.min(...lengths),max:Math.max(...lengths),missing:missing.length});
if(issues || (missing.length||absent.length) && !process.argv.includes('--partial'))process.exitCode=1
