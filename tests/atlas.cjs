const fs=require('node:fs'),assert=require('node:assert/strict');
const load=f=>fs.readFileSync(f,'utf8');
const D={figures:JSON.parse(load('figures/catalog.json')),artwork:JSON.parse(load('artwork/catalog.json'))};
const act={},url=x=>x;
const {items,src,skill,pack,repos,guides,sourceNote,variants}=eval(load('app/web/atlas.js').replace('return {page,bind,items,pack,download,repos,src,skill,filename,sourceNote};','return {items,src,skill,pack,repos,guides,sourceNote,variants};')+'\natlas');
(async()=>{
 let count=0;const names=new Set(),rows=[];
 for(const c of items()){
  assert(repos[c.ref],c.id);assert(variants(c).length>=3);
  for(const s of c.styles){
   const file=src(c,s),text=skill(c,s);
   assert(fs.existsSync(file),file);assert(!text.includes('undefined'),file);assert(text.includes(s.look||guides[c.id].look));assert(text.includes(s.name));names.add(text);count++;
   for(const fixed of [c.use,c.fields,c.draw,c.check,guides[c.id].data])assert(!text.includes(fixed),file);
   assert(guides[c.id].data.length>10);
   if(process.argv[3])rows.push([c.cat,c.name,guides[c.id].data,s.name,file,text,sourceNote(s)]);
   if(count===1&&process.argv[2])fs.writeFileSync(process.argv[2],Buffer.from(await pack([['SKILL.md',Buffer.from(text)],['reference.png',fs.readFileSync(file)]]).arrayBuffer()));
  }
 }
 if(process.argv[3])fs.writeFileSync(process.argv[3],JSON.stringify({rows,repos}));
 assert.equal(names.size,count);assert.equal(items().length,56);assert.equal(count,414);console.log('Verified',count,'samples,',repos.length,'projects.');
})()
