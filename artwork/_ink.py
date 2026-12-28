"""Vector primitives shared by all diagrams. Coordinates use the top-left origin."""
from __future__ import annotations

from functools import lru_cache
from io import BytesIO
import math
import os
from pathlib import Path
import re

from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

WHITE = "#FFFFFF"


@lru_cache(maxsize=1)
def _fonts():
    root = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    for regular, bold in [(root / "msyh.ttc", root / "msyhbd.ttc"), (root / "Deng.ttf", root / "Dengb.ttf"),
                          (Path("/System/Library/Fonts/Supplemental/Arial Unicode.ttf"), None),
                          (Path("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"), None),
                          (Path("/usr/share/fonts/truetype/arphic/uming.ttc"), None)]:
        if regular.is_file():
            try:
                fm.registerFont(TTFont("MCM-Art-Regular", str(regular)))
                if bold and bold.is_file():
                    fm.registerFont(TTFont("MCM-Art-Bold", str(bold)))
                    return "MCM-Art-Regular", "MCM-Art-Bold"
                return "MCM-Art-Regular", "MCM-Art-Regular"
            except Exception:
                continue
    fm.registerFont(UnicodeCIDFont("STSong-Light"))
    return "STSong-Light", "STSong-Light"


def width(text, size, bold=False):
    return fm.stringWidth(text, _fonts()[int(bold)], size)


def safe_glyphs(spec, warnings):
    """Report unsupported characters before PDF generation, retaining original JSON text."""
    normal, bold = _fonts()
    chars = "".join([spec["title"], spec["subtitle"]] + [n["label"] + n["detail"] for n in spec["nodes"]]
                    + [e["label"] for e in spec["edges"]])
    if normal == "STSong-Light":
        warnings.append("未找到本机中文 TrueType 字体。采用 PDF 内置中文字体，请核对换行与字形。")
        return
    missing = [c for c in sorted(set(chars)) if any(ord(c) not in fm.getFont(f).face.charWidths for f in (normal, bold))]
    if missing:
        warnings.append("当前字体可能缺少字形 " + " ".join(missing[:10]) + "。请替换这些字符后重新绘制。")


def wrap(text, size, limit, bold=False):
    """Pack whole English terms, CJK characters, then hard-wrap a single overlong term."""
    if not text:
        return []
    items = re.findall(r"[a-zA-Z0-9]+(?:[-.'/][a-zA-Z0-9]+)*| +|.", text)
    parts, line = [], ""
    for token in items:
        units = [token] if width(token, size, bold) <= limit else list(token)
        for unit in units:
            if line and width(line + unit, size, bold) > limit:
                carry = ""
                if (unit[:1] in "，。！？、：；,.;:%)]）】" or line.endswith(("（", "(", "【"))) and len(line) > 1:
                    line, carry = line[:-1], line[-1]
                if line.strip():
                    parts.append(line.strip())
                line = carry
            line = (line + unit).lstrip()
    if line.strip():
        parts.append(line.strip())
    # Avoid a single CJK character or last English word dangling below a long label.
    if len(parts)>=2:
        first, last = parts[-2:]
        if width(last,size,bold)<.54*width(first,size,bold):
            candidates = [(first,last)]
            for i in range(1,len(first)):
                if not (first[i]==" " or ("\u4e00" <= first[i] <= "\u9fff" and "\u4e00" <= first[i-1] <= "\u9fff")):
                    continue
                gap = "" if "\u4e00" <= first[-1] <= "\u9fff" or "\u4e00" <= last[0] <= "\u9fff" else " "
                a,b=first[:i].strip(),first[i:].strip()+gap+last
                if a and width(b,size,bold)<=limit:
                    candidates.append((a,b))
            parts[-2:] = min(candidates,key=lambda ab:abs(width(ab[0],size,bold)-width(ab[1],size,bold)))
    return parts


def shade(c, strength):
    return "#" + "".join(f"{round(255+(int(c[i:i+2],16)-255)*strength):02x}" for i in (1, 3, 5))


class Ink:
    def __init__(self, w, h, title):
        self.w, self.h, self.buffer = w, h, BytesIO()
        # Keep a readable physical size suitable for a full-width figure in a manuscript.
        scale = min(.70, 520 / w)
        self.c = Canvas(self.buffer, pagesize=(w * scale, h * scale), pageCompression=1, invariant=1)
        self.c.setTitle(title or "Model diagram")
        self.c.setAuthor("")
        self.c.scale(scale, scale)
        self.c.setLineJoin(1)
        self.c.setLineCap(1)
        self.box(0, 0, w, h, WHITE)

    def finish(self):
        self.c.showPage()
        self.c.save()
        return self.buffer.getvalue()

    def _paint(self, fill, stroke, lw):
        self.c.setLineWidth(lw)
        if fill:
            self.c.setFillColor(HexColor(fill))
        if stroke:
            self.c.setStrokeColor(HexColor(stroke))
        return dict(stroke=int(bool(stroke)), fill=int(bool(fill)))

    def box(self, x, y, w, h, fill=None, stroke=None, lw=1.5, r=0):
        self.c.roundRect(x, self.h-y-h, w, h, r, **self._paint(fill, stroke, lw))

    def circle(self, x, y, r, fill=None, stroke=None, lw=1.5):
        self.c.circle(x, self.h-y, r, **self._paint(fill, stroke, lw))

    def ellipse(self, x, y, rx, ry, fill=None, stroke=None, lw=1.5):
        self.c.ellipse(x-rx, self.h-y-ry, x+rx, self.h-y+ry, **self._paint(fill, stroke, lw))

    def path(self, points, stroke=None, lw=2, fill=None, dash=False, closed=False):
        p = self.c.beginPath()
        p.moveTo(points[0][0], self.h-points[0][1])
        for pt in points[1:]:
            if len(pt)==2:
                p.lineTo(pt[0], self.h-pt[1])
            else:
                p.curveTo(pt[0], self.h-pt[1], pt[2], self.h-pt[3], pt[4], self.h-pt[5])
        if closed:
            p.close()
        if dash:
            self.c.setDash([6, 6])
        self.c.drawPath(p, **self._paint(fill, stroke, lw))
        if dash:
            self.c.setDash()

    def head(self, x, y, angle, color, size=11):
        c, s = math.cos(angle)*size, math.sin(angle)*size
        self.path([(x, y), (x-c-.47*s, y-s+.47*c), (x-.84*c, y-.84*s),
                   (x-c+.47*s, y-s-.47*c)], fill=color, closed=True)

    def text(self, x, cy, text, size, color, bold=False, left=False):
        self.c.setFillColor(HexColor(color))
        self.c.setFont(_fonts()[int(bold)], size)
        draw = self.c.drawString if left else self.c.drawCentredString
        draw(x, self.h-cy-size*.34, text)

    def lines(self, x, y, lines, size, ink, bold=False, left=False, spacing=1.36):
        for line in lines:
            self.text(x, y+size*spacing/2, line, size, ink, bold, left)
            y += size*spacing
        return y


def icon(d, name, x, y, r, c, second):
    """Draw a small original illustration at any scale, without bitmap assets or chart data."""
    q = r/24
    line = max(1.65, q*1.55)
    light, medium, pale = shade(c, .12), shade(c, .29), shade(second, .23)

    def path(points, fill=None, stroke=c, lw=line, closed=False):
        coords = [tuple((x if i % 2 == 0 else y)+a*q for i,a in enumerate(p)) for p in points]
        d.path(coords, stroke, lw, fill, closed=closed)

    def circle(a, b, radius, fill=WHITE, stroke=c):
        d.circle(x+a*q, y+b*q, radius*q, fill, stroke, line)

    def box(a,b,w,h,fill=WHITE):
        d.box(x+a*q,y+b*q,w*q,h*q,fill,c,line,1.6*q)

    if name == "data":
        for dy in [8, -2, -12]:
            path([(-17,dy),(-17,dy+9),(-17,dy+16,17,dy+16,17,dy+9),(17,dy)], WHITE)
            d.ellipse(x, y+dy*q, 17*q, 5*q, light if dy!=-12 else medium, c, line)
            circle(10,dy+8,1.2,second,None)
    elif name == "filter":
        path([(-19,-15),(19,-15),(5,1),(5,14),(-5,19),(-5,1)], light, closed=True)
        path([(-12,-8),(12,-8)])
        for a in [-11,0,11]:
            circle(a,-20,1.45,second,None)
        path([(9,9),(13,13),(21,4)],stroke=second,lw=line*1.45)
    elif name == "model":
        for a,b in [(-14,0),(0,14)]:
            for v in ([-10,10] if a else [-16,0,16]):
                for u in ([-16,0,16] if a else [-10,10]):
                    path([(a,v),(b,u)],stroke=shade(c,.68),lw=line*.75)
        for a in [-14,14]:
            for b in [-10,10]:
                circle(a,b,4.1,WHITE if a<0 else pale)
        for b in [-16,0,16]:
            circle(0,b,3.8,medium)
    elif name == "verify":
        path([(-16,-13),(0,-19),(16,-13),(15,2),(13,11,8,15,0,19),(-8,15,-13,11,-15,2)], light, closed=True)
        path([(-8,0),(-2,6),(9,-6)],stroke=second,lw=line*1.8)
    elif name == "document":
        path([(-14,-19),(6,-19),(15,-10),(15,19),(-14,19)],WHITE,closed=True)
        path([(6,-19),(6,-10),(15,-10)],medium)
        for b,w in [(-8,1),(-2,8),(4,8),(10,2)]:
            path([(-8,b),(w,b)],stroke=second)
        circle(13,13,7,second,None)
        path([(10,13),(12,15),(16,11)],stroke=WHITE,lw=line*1.15)
    elif name == "water":
        path([(-13,0),(-23,0,-22,-13,-12,-13),(-8,-24,7,-23,10,-13),
               (23,-14,24,0,14,0)],light,closed=True)
        for a in [-10,0,10]:
            path([(a,5),(a-3,11)],stroke=second,lw=line*1.15)
        path([(-19,17),(-11,11,-6,23,1,17),(8,11,12,23,19,17)],stroke=c)
    elif name == "runoff":
        path([(-20,0),(-8,-17),(3,-3),(11,-11),(20,0)],light,closed=True)
        path([(-13,-10),(-9,-8),(-6,-11),(-2,-9)],stroke=second)
        path([(-4,1),(12,4,-23,7,-8,12),(-4,13,7,14,4,19),(18,19),
              (16,12,-7,10,2,8),(16,4,5,1,2,1)],pale,closed=True)
    elif name == "drain":
        path([(-18,-16),(10,-16),(15,-16,18,-13,18,-8),(18,1),(8,1),(8,-5),(-18,-5)],light,closed=True)
        box(-19,-18,5,15,medium)
        box(6,-1,14,4,medium)
        path([(13,7),(0,24,26,24,13,7)],pale,second,closed=True)
        path([(-10,11),(-6,7,-2,15,3,11)],stroke=second)
    elif name == "risk":
        path([(-19,15),(0,-18),(19,15)],light,closed=True)
        path([(0,-6),(0,4)],stroke=second,lw=line*1.9)
        circle(0,10,1.8,second,None)
    elif name == "forecast":
        path([(-18,0),(-18,-13),(18,-13),(18,0)],stroke=second)
        path([(-18,0),(-18,13),(18,13),(18,0)])
        path([(-9,-5),(-9,5),(9,5),(9,-5)],pale,closed=True)
        path([(0,-5),(0,5)])
    elif name == "sample":
        for a in [-12,0,12]:
            for b in [-12,0,12]:
                circle(a,b,4.1,pale if a==b else WHITE,second if a==b else c)
    elif name == "neutral":
        circle(0,0,15,WHITE)
        circle(0,0,7,pale,second)
    elif name == "leaf":
        path([(-12,11),(-22,-6,-6,-16,17,-17),(17,5,9,21,-12,11)],light,closed=True)
        path([(-18,18),(9,-9)],stroke=second)
        path([(-6,-5),(-6,6),(5,6)],stroke=second)
        path([(2,-10),(2,-2),(10,-2)],stroke=second)
    elif name == "city":
        box(-18,-7,11,24,light)
        box(-6,-17,14,34,WHITE)
        box(8,-2,10,19,pale)
        path([(-21,17),(21,17)])
        for b in [-11,-5,1,7]:
            path([(-2,b),(4,b)],stroke=second)
        path([(1,-17),(1,-21)])
    elif name == "map":
        path([(-19,-10),(-7,-15),(7,-10),(19,-15),(19,12),(7,17),(-7,12),(-19,17)],light,closed=True)
        path([(-7,-15),(-7,12)],stroke=shade(c,.56))
        path([(7,-10),(7,17)],stroke=shade(c,.56))
        path([(3,7),(-2,1,-7,-5,-7,-10),(-7,-23,13,-23,13,-10),(13,-5,8,1,3,7)],WHITE,second,closed=True)
        circle(3,-10,3.6,second,None)
    elif name == "balance":
        path([(0,-17),(0,16),(-8,16),(8,16)])
        path([(-15,-11),(15,-11)])
        for a in (-13,13):
            path([(a-7,4),(a,-11),(a+7,4)],stroke=second)
            path([(a-7,4),(a+7,4),(a+5,12,a-5,12,a-7,4)],pale,closed=True)
        circle(0,-11,2.6,WHITE)
    elif name == "cycle":
        path([(-17,-2),(-14,-21,10,-22,16,-6),(16,-13),(16,-6),(9,-6)])
        path([(17,2),(14,21,-10,22,-16,6),(-16,13),(-16,6),(-9,6)],stroke=second)
        circle(0,0,5,light)
    elif name == "branch":
        path([(-13,9),(-13,1),(13,1),(13,9)])
        path([(0,-2),(0,1)])
        path([(0,-19),(9,-11),(0,-2),(-9,-11)],light,closed=True)
        for a in [-13,13]:
            box(a-6,9,12,8,pale)
    elif name == "clock":
        circle(0,2,16,light)
        path([(0,-14),(0,-19),(-5,-19),(5,-19)])
        path([(0,-8),(0,2),(8,6)],stroke=second,lw=line*1.35)
    elif name == "flag":
        path([(-12,18),(-12,-18),(15,-18),(10,-9),(15,0),(-12,0)],pale)
        path([(-18,18),(-6,18)])
    elif name == "gear":
        circle(0,0,13,light)
        circle(0,0,5,WHITE,second)
        for i in range(8):
            a = math.pi*i/4
            path([(math.cos(a)*14, math.sin(a)*14),(math.cos(a)*18,math.sin(a)*18)],lw=line*2.6)
    else:
        for b,f in [(9,pale),(0,WHITE),(-9,light)]:
            path([(0,b-9),(19,b),(0,b+9),(-19,b)],f,closed=True)
        path([(-7,-9),(0,-6),(7,-9)],stroke=second)
