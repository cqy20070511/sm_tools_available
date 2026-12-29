'use strict';
// Text only. PDF.js 6.5.438 from pdfjs-dist, Apache-2.0 (pdfjs-LICENSE.txt).
window.readPdfPages = async function readPdfPages(file,limit=60) {
 if (!file.size || file.size > 64 * 1024 * 1024) throw Error('PDF 为空或大于 64 MiB，请拆分文档。');
 const pdf = await import('/web/pdf.min.js');
 pdf.GlobalWorkerOptions.workerSrc = '/web/pdf.worker.min.js';
 const task = pdf.getDocument({
  data:new Uint8Array(await file.arrayBuffer()), isEvalSupported:false,
  useWasm:false, disableFontFace:true, useSystemFonts:false, stopAtErrors:true
 });
 const pages = [];
 let timer;
 async function read() {
  const doc = await task.promise;
  pages.totalPages = doc.numPages;
  pages.truncated = doc.numPages > limit;
  let size = 0;
  for (let i=1;i<=Math.min(doc.numPages,limit);i++) {
   const page = await doc.getPage(i);
   const content = await page.getTextContent();
   const lines = [];
   let y, line='';
   for (const item of content.items) {
    if (typeof item.str !== 'string') continue;
    const pos = item.transform[5];
    if (line && Math.abs(y-pos)>Math.max(3,item.height*0.55)) { lines.push(line); line=''; }
    line+=item.str;
    y=pos;
    if (item.hasEOL) { lines.push(line); line=''; }
   }
   if (line) lines.push(line);
   const text=lines.join('\n').trim();
   size+=text.length;
   if (size>3000000) throw Error('文本量过大，请拆分 PDF 后核验。');
   pages.push(text);
   page.cleanup();
  }
  return pages;
 }
 try {
  return await Promise.race([read(),new Promise((_,reject)=>{
   timer=setTimeout(()=>reject(Error('PDF 解析超时，请拆分文档或改用纯文本。')),45000);
  })]);
 } finally {
  clearTimeout(timer);
  await task.destroy();
 }
};
