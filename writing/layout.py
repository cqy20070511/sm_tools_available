"""Geometry review for the compiled PDF only. These checks are observations, not extra rules."""
from __future__ import annotations
from pathlib import Path
import re,statistics
from collections import Counter
import pymupdf as fitz
from writing.check import check,RULE,POLICY
from library.features import heading

def geometry(path,folder=None):
    result=[];issues=[]
    if folder:Path(folder).mkdir(exist_ok=True,parents=True)
    with fitz.open(path) as doc:
        if doc.needs_pass:raise ValueError('文稿加密，无法读取排版。请提供无密码的 PDF。')
        if not len(doc) or len(doc)>200:raise ValueError('PDF 页数异常，请提供单篇论文。')
        for n,p in enumerate(doc,1):
            width,height=p.rect.width,p.rect.height
            if width<1 or height<1:raise ValueError('发现异常页面尺寸，请重新导出 PDF。')
            # Raw text and image coordinates use unrotated page space. Compare visible
            # boxes against the rotated canvas used to generate the thumbnail.
            data=p.get_text('dict',flags=fitz.TEXTFLAGS_DICT&~fitz.TEXT_PRESERVE_IMAGES,clip=fitz.INFINITE_RECT())
            transform=p.rotation_matrix
            lines=[]
            for b in data['blocks']:
                for ln in b.get('lines',[]):
                    ss=[s for s in ln['spans'] if s['text'].strip()]
                    if not ss:continue
                    t=' '.join(s['text'].strip() for s in ss)
                    lines.append((fitz.Rect(ln['bbox'])*transform,t,max(s['size'] for s in ss)))
            notes=[]
            def note(msg):notes.append(msg)
            imgs=p.get_image_info()
            edge=[t for box,t,_ in lines if min(box.x0,box.y0,width-box.x1,height-box.y1)<8 and len(t)>1]
            if edge:note('文字距离裁切边小于 8 pt 或已越界，确认没有切字。')
            if not lines and not imgs and not p.get_drawings():note('本页疑似空白，检查多余分页符。')
            body=sorted([(b,t,s) for b,t,s in lines if b.y0>.09*height and b.y1<.96*height and len(t)>3],key=lambda v:v[0].y0)
            if body:
                b,t,s=body[-1]
                if b.y1>.78*height and (s>=13.8 or re.match(r'^\d{1,2}(?:\.\d+)*\s+[A-Z]',t)) and heading(t) and len(t)<75:
                    note('页底疑有孤立小节标题，建议与后面至少两行正文同页。')
                if n>1 and n<len(doc) and b.y1<.46*height and not imgs and len(p.get_drawings())<5:
                    note('本页下半部大幅留空。检查是否有不必要的强制换页，独立信件或目录可以保留。')
                if re.match(r'(?i)^(?:figure|fig\.?|table)\s+\d',body[0][1]) and body[0][0].y0<.19*height:
                    note('图表标题位于页首，请确认与对应图表在同一页。')
                if n<len(doc) and b.y1>.78*height and re.match(r'(?i)^(?:figure|fig\.?|table)\s+\d',t):
                    note('图表标题位于页底，请核对图表或续表是否误排到了下一页。')
                overlap=False
                for i,(b,t,size) in enumerate(body):
                    if len(t)<12 or size<8:continue
                    for c,u,ss in body[max(0,i-6):i]:
                        if len(u)<12 or size>1.5*ss:continue
                        a=b&c
                        if a.get_area()>max(60,.36*min(b.get_area(),c.get_area())):
                            overlap=True;break
                    if overlap:break
                if overlap:note('文本行边界显著重叠，放大检查叠字、表格或公式。')
            image_issues=0;bleed=False
            for im in imgs:
                b=fitz.Rect(im['bbox'])*transform
                if b.width<=8 or b.height<=8:continue
                if b.x0<-2 or b.y0<-2 or b.x1>width+2 or b.y1>height+2:bleed=True
                iw,ih=(im['height'],im['width']) if p.rotation%180 else (im['width'],im['height'])
                dpi=72*min(iw/b.width,ih/b.height)
                if dpi<125 and b.get_area()>.02*height*width:image_issues+=1
            if image_issues:note(f'有 {image_issues} 个较大位图低于约 125 ppi，检查标注。优先导出矢量图。')
            if bleed:note('有图像框超出页面，确认裁剪符合预期。')
            if p.first_annot:note('PDF 含批注，核查是否有作者名或修改意见残留。')
            if p.rotation or width>height:note('存在旋转或横向页面，检查阅读顺序与页眉。')
            img=''
            if folder and n<=40:
                img=f'page-{n:03d}.png'
                p.get_pixmap(matrix=fitz.Matrix(380/max(width,height),380/max(width,height)),alpha=False).save(Path(folder)/img)
            result.append(dict(page=n,size=[round(width,1),round(height,1)],images=len(imgs),lines=len(lines),notes=notes,preview=img))
    sizes=Counter(tuple(p['size']) for p in result)
    main=sizes.most_common(1)[0][0]
    for p in result:
        if max(abs(a-b) for a,b in zip(p['size'],main))>3:p['notes'].append('纸张尺寸和多数页面不同，检查合并 PDF 后的缩放。')
        for m in p['notes']:issues.append(dict(level='layout',rule='排版复核',message=m,pages=[p['page']]))
    return result,issues
def inspect(path=None,folder=None,**opts):
    r=check(path,**{**opts,'content':False})
    items=list(r['issues'])
    thumbs=[]
    if path and Path(path).suffix.lower()=='.pdf':
        thumbs,layout=geometry(path,folder);items+=layout
    counts=Counter(i['level'] for i in items)
    return {**{k:v for k,v in r.items() if k not in ('issues','counts','editing','comparison','reading','features')},
            'issues':items,'counts':dict(counts),'thumbnails':thumbs}
def report(r):
    result=['# 格式与排版核对','',f"{r['mode']}　{r['filename']}　题号 {r['problem'] or '未识别'}",'',
      f"[当届规则]({RULE}) · [AI 引用指南]({POLICY})。格式规则按 COMAP 2027 年说明核对。裁切距离、低分辨率与留白等是本工具的排版提示，不属于官方硬性指标。",'']
    if r['pages']:result+=[f"共 {r['pages']} 页。暂计入页数限制 {r['core_pages']} 页。AI 报告起始页为 {r['ai_start'] or '未识别'}。",'']
    for level,heading_ in [('error','优先修正'),('review','逐项核对'),('layout','版面定位'),('manual','提交前人工确认')]:
        items=[i for i in r['issues'] if i['level']==level]
        if not items:continue
        result+=['## '+heading_,'']
        for i in items:
            n=(' · p.'+', '.join(map(str,i['pages']))) if i['pages'] else ''
            result+=['- **'+i['rule']+n+'**　'+i['message']]
        result+=['']
    if r['small_fonts']:
        result+=['## 小字号定位','']
        for x in r['small_fonts']:result.append(f"- 第 {x['page']} 页，最小 {x['smallest']} pt，样例 {x['size']} pt　{x['example']}")
    return '\n'.join(result)+'\n'
