"""Layouts for short horizontal processes, graphical abstracts, feedback rings and directed graphs."""
from __future__ import annotations

from collections import defaultdict
import math
import networkx as nx

from ._ink import Ink, WHITE, width, wrap, shade, icon, safe_glyphs
from ._parse import STYLES, icon_for


class Diagram:
    def __init__(self, spec, warnings):
        self.spec, self.warnings = spec, warnings
        self.kind = spec["kind"]
        self.mono = spec["style"] == "mono"
        self.colors = STYLES[spec["style"]]["colors"]
        self.ink, self.mute = self.colors[-1], shade(self.colors[-1], .80)
        self.nodes = {n["id"]: n for n in spec["nodes"]}
        self.edges = {(e["source"], e["target"]): e["label"] for e in spec["edges"]}
        self.g = nx.DiGraph()
        self.g.add_nodes_from(self.nodes)
        self.g.add_edges_from(self.edges)
        self.icons = {}
        for i, (key, n) in enumerate(self.nodes.items()):
            self.icons[key] = icon_for(n["label"], i, self.g.out_degree(key)>1 and self.kind=="branch") if n["icon"]=="auto" else n["icon"]
        safe_glyphs(spec, warnings)

    def page(self, w, h, ring=False):
        top = 38
        title = self.spec["title"] if not ring else ""
        subtitle = self.spec["subtitle"] if not ring else ""
        a, b = wrap(title, 30, w-106, True), wrap(subtitle, 19, w-106)
        hh = 40.8*len(a)+25.84*len(b)+(6 if a and b else 0)
        if hh:
            top = 30+hh+42
        d = Ink(w, top+h+38, self.spec["title"])
        if hh:
            d.box(36, 35, 5, max(16,hh-7), self.colors[1], r=0 if self.mono else 2)
            y = d.lines(57,30,a,30,self.ink,True,True)
            d.lines(57,y+(6 if a and b else 0),b,19,self.mute,False,True)
            d.path([(36,top-24),(w-36,top-24)],shade(self.ink,.18),1.3)
        return d, top

    def textblock(self,k,w,fs=21):
        node = self.nodes[k]
        a = wrap(node["label"], fs, w, True)
        b = wrap(node["detail"], 17, w)
        h = len(a)*fs*1.36+len(b)*17*1.36+(6 if b else 0)
        return a,b,h,fs

    def draw_block(self,d,x,y,block,left=False):
        a,b,_,fs = block
        bottom = d.lines(x,y,a,fs,self.ink,True,left)
        if b:
            d.lines(x,bottom+6,b,17,self.mute,False,left)

    def card(self,d,k,x,y,w,h,block,index,terminal=False):
        c = self.colors[index % 3]
        is_mech = self.kind=="mechanism"
        decision = self.g.out_degree(k)>1 and self.kind=="branch"
        bg = shade(c,.105 if decision or terminal else .042)
        if self.mono:
            bg = shade(c,.085) if terminal else WHITE
        r = 2 if self.mono else (22 if is_mech else 12)
        d.box(x-w/2,y-h/2,w,h,bg,c if decision or terminal else shade(c,.64),2 if decision else 1.6,r)
        ix = x-w/2+42
        if is_mech or terminal:
            d.circle(ix,y,26,WHITE)
        icon(d,self.icons[k],ix,y,23,c,self.colors[(index+1)%3])
        self.draw_block(d,x-w/2+80,y-block[2]/2,block,True)

    def tag(self,d,x,y,label,c,maxw=132):
        if not label:
            return
        lines = wrap(label,17,maxw,True)
        tw = max(width(s,17,True) for s in lines)+18
        th = 23.12*len(lines)+6
        d.box(x-tw/2,y-th/2,tw,th,WHITE,shade(c,.38),1.15,2 if self.mono else min(13,tw/2))
        d.lines(x,y-len(lines)*11.56,lines,17,c,True)

    def process(self, order):
        abstract = self.kind == "abstract"
        n = len(order)
        maxcols = 4 if abstract else 5
        rows = math.ceil(n/maxcols)
        cols = math.ceil(n/rows)
        cell = 278 if abstract else (244 if cols>=4 else 264)
        if n==1:
            cell=398
        w = cell*cols+2*(88 if rows>1 else 24)
        centers = [w/2+cell*(j-(cols-1)/2) for j in range(cols)]
        blocks = {k:self.textblock(k,cell-30,22) for k in order}
        groups = [order[i:i+cols] for i in range(0,n,cols)]
        icon_radius = 69 if abstract else 44
        head = icon_radius+16
        out = []
        height=0
        for i,group in enumerate(groups):
            biggest = max(blocks[k][2] for k in group)
            out.append(height+head)
            height += head+icon_radius+18+biggest+12+(46 if i<len(groups)-1 else 0)
        d,top = self.page(w,height)
        for i, group in enumerate(groups):
            cy = top+out[i]
            step = -1 if i%2 else 1
            xs = centers[::step][:len(group)]
            for j,(x,k) in enumerate(zip(xs,group)):
                ix = i*cols+j
                c,alt = self.colors[ix%3],self.colors[(ix+1)%3]
                if abstract:
                    d.circle(x,cy,icon_radius,shade(c,.065))
                    d.ellipse(x,cy+icon_radius*.75,icon_radius*.55,icon_radius*.065,shade(c,.18))
                    icon(d,self.icons[k],x,cy-5,53,c,alt)
                else:
                    d.circle(x,cy,icon_radius,shade(c,.08),shade(c,.52),1.6)
                    icon(d,self.icons[k],x,cy,29,c,alt)
                self.draw_block(d,x,cy+icon_radius+17,blocks[k])
                if ix==n-1:
                    continue
                label = self.edges[k,order[ix+1]]
                if j < len(group)-1:
                    x1, x2 = x+(icon_radius+10)*step, xs[j+1]-(icon_radius+10)*step
                    mid=(x1+x2)/2
                    if label:
                        self.tag(d,mid,cy-24,label,self.ink,abs(x2-x1)-6)
                    if abstract and not label:
                        d.path([(mid,cy-icon_radius),(mid,cy-24)],shade(self.ink,.22),1.5)
                        d.path([(mid,cy+24),(mid,cy+icon_radius+max(blocks[t][2] for t in group)+9)],shade(self.ink,.22),1.5)
                        x1,x2=mid-17*step,mid+17*step
                    d.path([(x1,cy),(x2-6*step,cy)],self.mute,2.5)
                    d.head(x2,cy,0 if step==1 else math.pi,self.mute,13)
                else:
                    ny = top+out[i+1]
                    lane = w-44 if step==1 else 44
                    sx = x+(icon_radius+10)*step
                    d.path([(sx,cy),(lane-20*step,cy),(lane,cy,lane,cy,lane,cy+20),
                            (lane,ny-20),(lane,ny,lane,ny,lane-20*step,ny),(sx+8*step,ny)],self.mute,2.5)
                    d.head(sx,ny,math.pi if step==1 else 0,self.mute,13)
                    self.tag(d,lane,(cy+ny)/2,label,self.ink,60)
        return d.finish()

    def ring(self, order):
        n=len(order)
        wcard=254
        blocks={k:self.textblock(k,wcard-96,21) for k in order}
        hcard=max(86,max(v[2] for v in blocks.values())+29)
        rx,ry = (320 if n<6 else 352), max(218 if n<6 else 252,hcard*2.05)
        w=rx*2+wcard+86
        h=ry*2+hcard+12
        hub = wrap(self.spec["title"],27,285,True)
        sub = wrap(self.spec["subtitle"],18,285)
        center = 36.72*len(hub)+24.48*len(sub)+(8 if hub and sub else 0)
        inside = center < ry*.71
        d,top = self.page(w,h,inside)
        x0,y0=w/2,top+h/2
        if inside and center>0:
            y1=d.lines(x0,y0-center/2,hub,27,self.ink,True)
            d.lines(x0,y1+(8 if hub and sub else 0),sub,18,self.mute)
        else:
            icon(d,"cycle",x0,y0,54,self.colors[0],self.colors[1])
        def spot(angle,factor=1.0):
            return x0+factor*rx*math.cos(angle), y0+factor*ry*math.sin(angle)
        for i,k in enumerate(order):
            start = math.tau*i/n-math.pi/2
            end = start+math.tau/n
            a=(start+end)/2
            c=self.colors[i%3]
            d.path([spot(start+(end-start)*j/70) for j in range(71)],shade(c,.83),3)
            d.head(*spot(a+.028),math.atan2(ry*math.cos(a),-rx*math.sin(a)),c,17)
            label=self.edges[k,order[(i+1)%n]]
            if label:
                self.tag(d,*spot(a,.79),label,c,116)
        for i,k in enumerate(order):
            x,y=spot(i*math.tau/n-math.pi/2)
            self.card(d,k,x,y,wcard,hcard,blocks[k],i,True)
        return d.finish()

    def layered(self):
        # DFS back edges go to independent right-hand channels. The remaining DAG
        # is layered and every nonadjacent forward edge gets its own transit points.
        g=self.g
        active=set()
        visited=set()
        back=[]
        def visit(v):
            active.add(v)
            visited.add(v)
            for dest in g.successors(v):
                if dest in active:
                    back.append((v,dest))
                elif dest not in visited:
                    visit(dest)
            active.remove(v)
        for k in g:
            if k not in visited:
                visit(k)
        dag=g.copy()
        dag.remove_edges_from(back)
        rank={}
        for k in nx.topological_sort(dag):
            rank[k]=max((rank[u]+1 for u in dag.predecessors(k)),default=0)
        for k in reversed(list(nx.topological_sort(dag))):
            if dag.in_degree(k)==0 and dag.out_degree(k)>0:
                rank[k]=min(rank[t] for t in dag.successors(k))-1
        # Arrange disconnected inputs on their own row without inventing edges.
        rows=[[] for _ in range(max(rank.values())+1)]
        for k in dag:
            rows[rank[k]].append(k)
        paths, nexts, prevs = {}, defaultdict(list), defaultdict(list)
        for i,(u,v) in enumerate(dag.edges):
            path=[u]
            for j in range(rank[u]+1,rank[v]):
                transit=(i,j)
                rows[j].append(transit)
                path.append(transit)
            path.append(v)
            paths[u,v]=path
            for a,b in zip(path,path[1:]):
                nexts[a].append(b)
                prevs[b].append(a)
        for cycle in range(6):
            sequence = rows if cycle%2==0 else rows[::-1]
            adj = prevs if cycle%2==0 else nexts
            for row,after in zip(sequence,sequence[1:]):
                x={k:(i+.5)/len(row) for i,k in enumerate(row)}
                means={k:(sum(x[v] for v in adj[k])/len(adj[k])) if adj[k] else (i+.5)/len(after)
                       for i,k in enumerate(after)}
                after.sort(key=means.get)
        if max(map(len,rows))>6 or len(back)>5:
            self.warnings.append("分支或回边较多。请用矢量版本查看，并考虑分图展示。")
        if back:
            self.warnings.append("虚线表示返回路径，请核对箭头方向。")
        bw=292 if max(map(len,rows))<4 else 263
        blocks={k:self.textblock(k,bw-98,21) for k in dag}
        row_h=[max(88,max((blocks[k][2]+32 for k in row if k in blocks),default=0)) for row in rows]
        row_w=[[bw if k in g else 44 for k in row] for row in rows]
        widths=[sum(lens)+32*(len(lens)-1) for lens in row_w]
        graph_w=max(554,max(widths))
        xs={}
        for row,lens,rw in zip(rows,row_w,widths):
            offset=42+(graph_w-rw)/2
            for k,val in zip(row,lens):
                xs[k]=offset+val/2
                offset+=val+32
        def port(a,b,adj):
            seq=sorted(adj[a],key=lambda k:xs[k])
            amplitude=min(bw*.68,76*(len(seq)-1))
            return xs[a]+((seq.index(b)/max(1,len(seq)-1))-.5)*amplitude
        chunks=[]
        tags=defaultdict(list)
        for pair,path in paths.items():
            label=self.edges[pair]
            for j,(a,b) in enumerate(zip(path,path[1:])):
                r=rank[pair[0]]+j
                x1=port(a,b,nexts) if a in g else xs[a]
                x2=port(b,a,prevs) if b in g else xs[b]
                chunks.append((r,a,b,x1,x2))
                if label and j==0:
                    lines=wrap(label,17,140,True)
                    tags[r].append(((x1+x2)/2,max(width(v,17,True) for v in lines)+26,
                                    23.12*len(lines)+9,label,x1,x2))
        gaps=[72]*(len(rows)-1)
        # Separate labels sharing a midpoint. An extra rail also reserves the line height.
        label_info=[]
        for r,items in tags.items():
            stacks=[]
            for tx,tw,th,t,x1,x2 in sorted(items):
                level=next((i for i,l in enumerate(stacks) if all(abs(tx-p[0])>(p[1]+tw)/2+7 for p in l)),len(stacks))
                if level==len(stacks):
                    stacks.append([])
                stacks[level].append((tx,tw,th,t,x1,x2))
            heights=[max(p[2] for p in s) for s in stacks]
            gaps[r]=max(92,60+sum(heights)+10*(len(stacks)-1))
            cy=(gaps[r]-sum(heights)-10*(len(stacks)-1))/2
            for line,ht in zip(stacks,heights):
                for tx,tw,th,t,x1,x2 in line:
                    label_info.append((r,x1,x2,cy+ht/2,t))
                cy+=ht+10
        back_w=[]
        for edge in back:
            text=wrap(self.edges[edge],17,128,True)
            back_w.append(max(68,40+max((width(t,17,True) for t in text),default=0)))
        w=graph_w+sum(back_w)+84
        height=sum(row_h)+sum(gaps)+12
        d,top=self.page(w,height)
        ty=[]
        cursor=top+6
        for i,h in enumerate(row_h):
            ty.append(cursor)
            cursor+=h+(gaps[i] if i<len(gaps) else 0)
        for r,a,b,x1,x2 in chunks:
            y1=ty[r]+row_h[r]
            y2=ty[r+1]
            mid=(y1+y2)/2
            col=self.colors[0] if self.kind=="mechanism" else self.mute
            if a not in g:
                d.path([(x1,ty[r]-1),(x1,y1+1)],col,2.3)
            d.path([(x1,y1),(x1,mid,x2,mid,x2,y2-(8 if b in g else 0))],col,2.3)
            if b in g:
                d.head(x2,y2,math.pi/2,col,13)
        for r,x1,x2,dy,text in label_info:
            # Signed associations remain readable without relying on color.
            frac=dy/gaps[r]
            tx=x1+(x2-x1)*(1.5*frac-.25)
            tx=min(w-96,max(96,tx))
            self.tag(d,tx,ty[r]+row_h[r]+dy,text,self.colors[0],140)
        for i,(u,v) in enumerate(back):
            ru,rv=rank[u],rank[v]
            x=graph_w+42+sum(back_w[:i])+back_w[i]/2+4
            c=self.colors[2]
            x1,y1=xs[u]+bw/2,ty[ru]+row_h[ru]/2
            x2,y2=xs[v]+bw/2,ty[rv]+row_h[rv]/2
            if u==v:
                y1+=22
                y2-=22
            if len(rows[ru])>1 or len(rows[rv])>1:
                # Exit via the gap below the source and enter via the gap above the target.
                x1,y1=xs[u]+bw*.38,ty[ru]+row_h[ru]
                x2,y2=xs[v]+bw*.38,ty[rv]
                delta=19
                d.path([(x1,y1),(x1,y1+delta),(x,y1+delta),(x,y2-delta),(x2,y2-delta),(x2,y2-5)],c,2.2,dash=True)
                d.head(x2,y2,math.pi/2,c,12)
            else:
                d.path([(x1,y1),(x-15,y1),(x,y1,x,y1,x,y1-15),(x,y2+15),
                        (x,y2,x,y2,x-15,y2),(x2+7,y2)],c,2.3,dash=True)
                d.head(x2,y2,math.pi,c,13)
            self.tag(d,x,(y1+y2)/2,self.edges[u,v],c,128)
        for r,row in enumerate(rows):
            for k in row:
                if k in g:
                    self.card(d,k,xs[k],ty[r]+row_h[r]/2,bw,row_h[r],blocks[k],r,dag.out_degree(k)==0)
        return d.finish()

    def render(self):
        n=len(self.nodes)
        if self.kind=="feedback" and nx.is_directed_acyclic_graph(self.g):
            self.warnings.append("未发现完整闭环，已按所给关系绘图。可显式添加一条返回边。")
        if self.kind=="branch" and all(self.g.out_degree(k)<=1 for k in self.nodes):
            self.warnings.append("未发现一个起点对应多条路径，已按现有关系绘图。")
        if n>1 and not nx.is_weakly_connected(self.g):
            self.warnings.append("存在未连接的节点组。请检查名称是否一致或补写箭头。")
        linear=all(self.g.in_degree(k)<=1 and self.g.out_degree(k)<=1 for k in self.nodes)
        if linear and nx.is_weakly_connected(self.g):
            simple=nx.is_directed_acyclic_graph(self.g)
            maxlabel=max([width(l,17,True) for l in self.edges.values()]+[0])
            if simple and maxlabel<=55 and (n<=5 or maxlabel==0):
                return self.process(list(nx.topological_sort(self.g)))
            if not simple and 2<=n<=6 and maxlabel<=75:
                order=[next(iter(self.nodes))]
                while len(order)<n:
                    order.append(next(self.g.successors(order[-1])))
                return self.ring(order)
        if n>10:
            self.warnings.append("本图节点较多。插入论文前请按实际栏宽检查字号，必要时将局部流程拆到附图。")
        return self.layered()
