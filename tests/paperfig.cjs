const fs=require('node:fs'),assert=require('node:assert/strict');
const load=f=>fs.readFileSync('app/web/'+f+'.js','utf8');
const root='library/output/figure-study/',index=JSON.parse(fs.readFileSync(root+'index.json'));
const taskKit={addButton:()=>''},dom={},document={querySelector:s=>dom[s]??={value:'',scrollIntoView(){}}};
const fetch=async url=>({ok:true,json:()=>index,text:()=>fs.readFileSync(decodeURIComponent(url.slice(7)),'utf8'),arrayBuffer:()=>fs.readFileSync(decodeURIComponent(url.slice(7)))});
const {page,bind,actions,zip}=eval(load('app').split('\n').slice(0,18).join('\n')+'\n'+load('atlas')+'\n'+load('paperfig')+'\n({...paperFigures,actions:act,zip:atlas})');
(async()=>{
 assert((await page('winners')).includes('pf-type'));
 bind();
 const view=()=>dom['#pf-results'].innerHTML;
 assert(view().includes('at-thumb'));
 actions.pfPage('1');assert(view().includes('第 2 /'));
 for(const k of Object.keys(index.kinds)){
  dom['#pf-type'].value=k;dom['#pf-type'].oninput();assert(view().includes('at-thumb'),k);
 }
 actions.pfReset();
 dom['#pf-q'].value='2608869';dom['#pf-q'].oninput();assert(view().includes('2608869'));
 let n=0;zip.download=b=>{assert(b.size>300);n++};
 for(const r of [index.items[0],index.items.find(x=>x.linkOnly)]){
  const detail=await page('winners~'+r.file);
  assert(detail.includes('mcm-paper-'+r.file.toLowerCase()));
  await actions.pfZip(r.file);
 }
 assert.equal(n,2);
 const files=new Set();
 for(const x of index.items){
  assert(!files.has(x.file));files.add(x.file);
  const path=root+'figures/'+x.kind+'/'+x.file+'/';
  for(const name of ['SKILL.md','SOURCE.txt',...(x.linkOnly?[]:['reference.png'])])assert(fs.statSync(path+name).size>0,path);
  if(!x.linkOnly)assert(fs.statSync(root+'thumb/'+x.file+'.jpg').size>0);
 }
 console.log('Verified',files.size,'entries, filters, detail and both downloads');
})().catch(e=>{console.error(e);process.exitCode=1});
