// Check the same embedded scripts and content shipped in the offline book, without opening a browser.
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('node:assert/strict');
const book=fs.readFileSync(path.join(__dirname,'../guide/美赛读题与算法讲义.html'),'utf8');
const methods=JSON.parse(book.match(/id="contents">(.+?)<\/script>/s)[1]).methods;
const [,base,live,lecture]=Array.from(book.matchAll(/<script>(.*?)<\/script>/gs),m=>m[1]);
const ctx=vm.createContext({URL,document:{addEventListener(){}},katex:require('../app/web/katex.min.js')});
ctx.window=ctx;
vm.runInContext(base+'\n'+live+'\n'+lecture+'\nthis.reader=lectureUI;this.actions=act;copy=s=>s;',ctx);
let total=0;
for(const m of methods){
 const q=m.theory, math=q.steps.flatMap(x=>x.blocks.filter(x=>x.math).map(b=>b.math));
 const html=ctx.reader.render(m,m.group,'TRIAL-DATA');
 const md=ctx.reader.lectureText(m);
 assert(!html.includes('<code>'),m.id+' fallback formula '+html.match(/<code>.*?<\/code>/g));
 assert(html.includes('id="ls-symbols"') && html.indexOf('id="ls-write"')<html.indexOf('id="ls-answer"'),m.id);
 assert(html.includes('<details id="ls-answer"')&&html.includes('<details id="ls-trial"'),m.id);
 assert.equal(html.match(/class="chalk"/g).length,math.length);
 assert.equal(html.match(/data-ask=/g).length,3);
 assert.equal(md.match(/^\$\$$/gm).length,2*math.length);
 assert(!md.includes(m.lecture.story)&&!md.includes(m.lecture.cn)&&!html.includes(m.lecture.story),m.id);
 assert(md.includes(q.idea)&&md.includes(q.check)&&md.includes(q.en)&&md.includes(q.cn),m.id);
 const copied=ctx.actions.lessonCopy('all');
 for(const [i,eq] of math.entries()){
  assert(md.includes(eq)&&copied.includes(eq),m.id);
  assert.equal(ctx.actions.lessonCopy(String(i)),eq);
 }
 for(const field of ['cn','en'])assert.equal(ctx.actions.lessonCopy(field),q[field]);
 total+=math.length;
}
console.log(methods.length+' lessons, '+total+' display equations. Default view, Markdown and copy actions passed.');
