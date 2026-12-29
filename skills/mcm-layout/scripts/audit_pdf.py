"""Read-only geometry and submission checks. Run with Python 3.10+ and PyMuPDF >=1.24."""
from pathlib import Path
from collections import Counter
import argparse
import json
import math
import re

try:
    import pymupdf as pdf
except ImportError:
    raise SystemExit("PDF 解析需要 PyMuPDF >=1.24。请使用已有依赖的 Python 环境或改用手工逐页复核。")


def audit(path, team='', problem='', ai_start=None, render=None, page_limit=25, min_pt=12):
    path = Path(path)
    if page_limit < 1:
        raise ValueError('--page-limit 需要正整数。')
    if not math.isfinite(min_pt) or min_pt <= 0:
        raise ValueError('--min-pt 需要有限的正数字号。')
    findings, rows, candidates = [], [], []
    def flag(page, code, note, box=None):
        record = dict(page=page, code=code, note=note)
        if box is not None:
            record['bbox_pt'] = [round(k, 1) for k in box]
        findings.append(record)

    with pdf.open(path) as doc:
        if not doc.is_pdf or doc.needs_pass or not doc.page_count:
            raise ValueError('需要未加密的 PDF 成稿。')
        if ai_start is not None and not 2 <= ai_start <= len(doc):
            raise ValueError(f'--ai-start 应为首页之后仅含 AI 报告的首个物理页码。'
                             f'文件共 {len(doc)} 页，无独立报告页时请省略该参数。')
        if render:
            Path(render).mkdir(exist_ok=False, parents=True)
        if not re.fullmatch(r'\d+\.pdf', path.name, re.I) or (team and team != path.stem):
            flag(0, 'filename', '核对控制号与 PDF 文件名，演示稿可忽略命名。')
        if path.stat().st_size >= 25_000_000:
            flag(0, 'bytes', '大小达到 25 MB 的十进制阈值，核对实际限制。')
        for key in ('author', 'subject', 'keywords', 'title'):
            if (doc.metadata.get(key) or '').strip().lower() not in ('', 'anonymous', 'untitled', 'unspecified'):
                flag(0, 'identity', '核对 PDF 元数据字段 '+key+'，未转存字段内容。')
        first_team = team
        for n, page in enumerate(doc, 1):
            w, h = page.rect.width, page.rect.height
            transform = page.rotation_matrix
            spans = []
            for block in page.get_text('dict', flags=pdf.TEXTFLAGS_DICT & ~pdf.TEXT_PRESERVE_IMAGES, clip=pdf.INFINITE_RECT())['blocks']:
                for line in block.get('lines', []):
                    for s in line['spans']:
                        if s['text'].strip():
                            spans.append((pdf.Rect(s['bbox'])*transform, s['text'].strip(), s['size']))
            spans.sort(key=lambda x:(round(x[0].y0/3), x[0].x0))
            text = ' '.join(t for _, t, _ in spans)
            head = ' '.join(t for b,t,_ in spans if b.y0 < h*.105)
            p = re.search(r'\bPage\s*(\d+)(?:\s*(?:of|/)\s*(\d+))?', head, re.I)
            k = re.search(r'\bTeam\s*(?:control\s*(?:number|no\.?)?)?\s*#?\s*[:]?\s*(\d{4,})', head, re.I)
            if not spans:
                flag(n, 'no-text', '缺少可读文字层。页眉、身份、字号与引用均须在渲染图核对。')
            else:
                if not k:
                    flag(n, 'control', '顶部未识别带 Team 标签的控制号，请目查。')
                elif first_team and k[1] != first_team:
                    flag(n, 'control', '控制号与指定值或前页不一致。')
                else:
                    first_team = k[1]
                if not p or int(p[1]) != n:
                    flag(n, 'page', '顶部页码缺失或与物理页次不一致，核对首页样式和编号。')
                if p and p[2] and int(p[2]) not in (len(doc), (ai_start or len(doc)+1)-1):
                    flag(n, 'total', f'页眉写 {p[2]} 页，文件共 {len(doc)} 页。核对计数口径。')
                if n == 1:
                    if not re.search(r'Summary\s+Sheet', text, re.I):
                        flag(n, 'summary', '未识别 Summary Sheet，核实官方首页。')
                    if problem and not re.search(r'\bProblem\s*(?:Chosen)?\s*[:#]?\s*'+re.escape(problem)+r'\b', text, re.I):
                        flag(n, 'problem', '核对题号和首页可见字段。')
                if re.search(r'[\w.+-]+@[\w.-]+\.\w+|(?:University of|student name|advis[eo]r name)\b', text, re.I):
                    flag(n, 'identity', '出现身份相关词。分辨参考文献与作者信息，勿误删来源。')
                if re.search(r'\?{2,}|Error!\s*(?:Reference|Bookmark)|\b(?:TODO|TBD)\b', text, re.I):
                    flag(n, 'unresolved', '疑似未解析的交叉引用或占位符。')
                for b, t, size in spans:
                    if re.fullmatch(r'Report\s+on\s+Use\s+of\s+AI[.:]?', t, re.I):
                        candidates.append(n)
                        mixed = any(a.y0>.09*h and a.y1<b.y0 and len(s)>15 for a,s,_ in spans)
                        flag(n, 'mixed-ai' if mixed else 'ai-heading', '核实该标题是否为报告开头，人工确认计页边界。', b)
            small = [(b,s) for b,t,s in spans if len(t)>2 and s+.05<min_pt]
            for b,s in sorted(small,key=lambda v:v[1])[:3]:
                flag(n, 'type', f'检测到 {s:.2f} pt 字形，区分正文、图注与上下标。', b)
            borders=[b for b,t,s in spans if min(b.x0,b.y0,w-b.x1,h-b.y1)<8]
            if borders:
                flag(n, 'crop', '文字距边缘不足 8 pt 或越界，目查裁切。', borders[0])
            images=page.get_image_info()
            for im in images:
                b=pdf.Rect(im['bbox'])*transform
                if min(b.width,b.height)>25 and min(im['width']/b.width,im['height']/b.height)*72<140:
                    flag(n, 'image', '位图有效分辨率线索偏低，缩印核对坐标轴和图例。', b)
            if any(True for _ in (page.annots() or [])):
                flag(n, 'comments', '核实批注、修订痕迹与批注者身份。')
            rows.append(dict(page=n,size_pt=[round(w,1),round(h,1)],rotation=page.rotation,
                             spans=len(spans),small_spans=len(small),images=len(images)))
            if render:
                scale=min(2,2100/max(w,h))
                page.get_pixmap(matrix=pdf.Matrix(scale,scale),alpha=False).save(str(Path(render)/f'p{n:03}.png'))
        main=Counter(tuple(r['size_pt']) for r in rows).most_common(1)[0][0]
        for r in rows:
            if max(abs(a-b) for a,b in zip(main,r['size_pt']))>3:
                flag(r['page'],'sheet','尺寸或方向与多数页不同，检查合并缩放。')
        counted=ai_start-1 if ai_start else len(doc)
        if counted>page_limit:
            flag(0,'count','按当前口径超过页数阈值，先核对 AI 附报起页。')
        if ai_start and ai_start not in candidates:
            flag(ai_start,'boundary','指定边界没有识别到完整标题，请复核报告页。')
        return dict(profile='MCM/ICM 2027 预检，须按当届说明复核',file=path.name,bytes=path.stat().st_size,
                    pages=len(doc),counted=counted,ai_start=ai_start,heading_candidates=candidates,
                    limit=page_limit,min_pt=min_pt,pages_info=rows,findings=findings)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('path')
    ap.add_argument('--team',default='')
    ap.add_argument('--problem',default='')
    ap.add_argument('--ai-start',type=int,help='人工确认的仅含 AI 报告首个物理页，首页为 1')
    ap.add_argument('--render',help='新的渲染目录，需尚不存在')
    ap.add_argument('--page-limit',type=int,default=25)
    ap.add_argument('--min-pt',type=float,default=12)
    ap.add_argument('--out',help='新建 JSON 文件，默认打印到标准输出')
    opts=vars(ap.parse_args())
    dest=opts.pop('out')
    try:
        if dest and Path(dest).exists():
            ap.error('--out 指定的文件已存在，请使用新路径。')
        data=json.dumps(audit(**opts),ensure_ascii=False,indent=2)
        if dest:
            with open(dest,'x',encoding='utf8') as f:
                f.write(data+'\n')
        else:
            print(data)
    except FileExistsError as exc:
        ap.error(f'输出路径已存在，请换用新路径。{exc.filename}')
    except (OSError, RuntimeError, ValueError) as exc:
        ap.error(f'请检查 PDF、参数或输出路径。{exc}')
