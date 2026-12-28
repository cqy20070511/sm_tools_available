"""Generate original, seeded layout studies for the figure atlas."""
from pathlib import Path
from io import BytesIO
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Circle,Rectangle,FancyBboxPatch,Polygon
from matplotlib.path import Path as MPath
from matplotlib.patches import PathPatch
from scipy.cluster.hierarchy import linkage,dendrogram
from scipy.spatial import Voronoi
from scipy.stats import gaussian_kde
from PIL import Image
out=Path(__file__).resolve().parents[1]/'figures/atlas'
ink='#172F46';p='#087F82';q='#D95338';r='#6759AC';t='#DBA744';grey='#A5B6C3';light='#E9EFF2'
C=[p,q,r,t,ink]
mpl.rcParams.update({'font.size':9,'text.color':ink,'axes.labelcolor':ink,'axes.edgecolor':grey,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'xtick.color':ink,'ytick.color':ink,'xtick.major.size':0,'ytick.major.size':0,'axes.prop_cycle':plt.cycler(color=C)})
cmap=LinearSegmentedColormap.from_list('seq',['#EFF6F4','#86CEBB',p,ink])
div=LinearSegmentedColormap.from_list('div',[r,'#F8F9F8',q])
def panel(pos,tag='',kind=None):
 a=f.add_axes(pos,projection=kind)
 if not kind:
  a.grid(axis='y',color=light,lw=.7);a.set_axisbelow(True)
 if tag:a.set_title(tag,loc='left',size=9,weight='bold',pad=9,color=ink)
 return a
def clean(a):
 a.set(xlim=(0,1),ylim=(0,1));a.axis('off')
def note(a,x,y,s,col=ink,**kw):a.text(x,y,s,color=col,ha='center',va='center',**kw)
def chart(name):
 global f
 f=plt.figure(figsize=(8.6,5.25),facecolor='white')
 f.text(.058,.901,name,weight='bold',size=17,fontfamily='DejaVu Serif' if B else 'DejaVu Sans')
 f.text(.944,.909,'SIMULATED   /   '+('02' if B else '01'),ha='right',color=p,size=8,weight='bold')
 f.add_artist(plt.Line2D([.058,.945],[.861,.861],color=grey,lw=.6))
def save(key):
 buf=BytesIO();f.savefig(buf,dpi=174);plt.close(f)
 Image.open(buf).convert('RGB').quantize(248).save(out/(key+('-plate' if B else '-focus')+'.png'))
def pair(tags=('a    Group A','b    Group B'),kind=None):
 return [panel([.095+i*.465,.16,.376,.58],tags[i],kind) for i in range(2)]
def main():return panel([.105,.15,.79,.615])
def arrow(a,x,y,u,v,col=ink,rad=0):
 a.annotate('',(u,v),(x,y),arrowprops=dict(arrowstyle='-|>',color=col,lw=1.35,connectionstyle='arc3,rad='+str(rad)))
def box(a,x,y,w,h,label,col=p):
 a.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle='round,pad=0.007,rounding_size=.018',facecolor=col+'18',edgecolor=col,lw=1.1))
 note(a,x,y,label,col,weight='bold',fontsize=9)
def letter(i):return chr(65+i)
for B in (False,True):
 rng=np.random.default_rng(950)
 N=rng.normal;U=rng.uniform
 x=np.arange(1,61)
 for key,title in {'line':'Seasonal signals','convergence':'Optimization traces','fan':'Forecast envelopes','band':'Response uncertainty','learning':'Training profiles','ecdf':'Cumulative share','roc':'Receiver operating curves','pr':'Precision and recall','calibration':'Forecast reliability','acf':'Serial dependence','stack':'Demand by segment','bump':'Changing positions'}.items():
  chart(title)
  def lines(a,j):
   if key in ('roc','pr','ecdf','calibration'):
    z=np.arange(0,1.01,.1 if key=='calibration' else .02)
    for i,col in enumerate(C[:2]):
     y=z**(.23+.18*i+.09*j) if key=='roc' else 1-z**(4-i-j)*.84 if key=='pr' else (z**(1+.55*i+.28*j)) if key=='calibration' else np.sort(rng.beta(1.2+j+i,2,51))
     if key=='ecdf':a.step(y,z,color=col,lw=2,where='post')
     else:
      a.plot(z,y,color=col,lw=2,marker='o' if key=='calibration' else None,ms=4,ls='--' if i else '-')
      if not B:a.scatter(z[30 if len(z)>30 else 5],y[30 if len(z)>30 else 5],s=60,c=col,ec='white',zorder=4)
    if key in ['calibration','roc']:a.plot([0,1],[0,1],':',color=ink)
    a.set(xlim=(0,1),ylim=(0,1.03),xlabel={'pr':'Recall','roc':'False positive rate','ecdf':'Value','calibration':'Estimated probability'}[key])
   elif key=='acf':
    z=np.arange(1,26);v=np.cos(z*.7+j)*np.exp(-z/12)
    if B:a.bar(z,v,color=np.where(v>0,p,q),width=.64)
    else:
     for i in range(len(v)):a.plot([z[i]]*2,[0,v[i]],lw=2,c=p if v[i]>0 else q);a.scatter(z[i],v[i],s=26,facecolor='white',edgecolor=p if v[i]>0 else q,zorder=4)
    a.axhline(0,c=ink,lw=.6);a.set(xlabel='Lag',ylim=(-1,1))
   elif key=='bump':
    v=np.stack([rng.permutation(4)+1 for _ in range(6)])
    for i in range(4):
     a.plot(v[:,i],color=C[i] if B or i==0 else grey,marker='o',ms=8,lw=2.4,alpha=1 if B or i==0 else .56)
     a.text(5.18,v[-1,i],letter(i),va='center')
    a.set(xlim=(-.3,5.7),ylim=(4.4,.6),yticks=range(1,5),xlabel='Round')
   elif key=='stack':
    v=np.array([np.sin(x/9+i*2+j)+1.45+.012*x for i in range(3)])
    if B:a.stackplot(x,*v,colors=C[:3],edgecolor='white',lw=.5)
    else:a.stackplot(x,*v,baseline='wiggle',colors=C[:3],edgecolor='white',lw=1);a.set_yticks([])
    a.set(xlim=(1,60),xlabel='Period')
   elif key in ['fan','band']:
    y=25+np.sin(x/8+j)*5+x*.18
    if not B:
     for i in range(26):a.plot(x,y+N(size=60).cumsum()*.61,c=p,alpha=.12,lw=.75)
    for i in ([2,1] if key=='fan' else [1]):
     w=(x**.5*.7 if key=='fan' else 2+np.cos(x/5))*i
     a.fill_between(x,y-w,y+w,color=p,alpha=.15 if i==2 else .26)
    a.plot(x,y,color=ink,lw=2);a.set(xlabel='Time',ylim=(10,54))
    if B:a.scatter(x[::5],y[::5]+N(0,1.6,12),s=14,c=q)
   else:
    for i in range(2):
     y=65*np.exp(-x/(7+3*i+j))+13+6*i if key=='convergence' else 8+(i*2-1)*17/(1+x/5)+j if key=='learning' else 25+x*.21+6*np.sin(x/6+i+j)+i*4
     if key=='convergence':
      y=np.minimum.accumulate(y+N(0,1.5,60))
      a.step(x,y,where='post',c=C[i],lw=1.9)
     else:a.plot(x,y,c=C[i],lw=2,marker='o' if i==0 else 's',markevery=6,mfc='white',ms=4)
     if not B:a.text(62,y[-1],letter(i),color=C[i],va='center',weight='bold')
    a.set(xlabel='Iterations' if key=='convergence' else 'Sample index',xlim=(0,60 if B else 66))
  if B:
   for j,a in enumerate(pair(('a    Baseline','b    Alternative'))):lines(a,j)
  else:
   state=rng.bit_generator.state;a=panel([.092,.17,.595,.60]);lines(a,0)
   if key in ['convergence','line','learning','roc','pr','ecdf','calibration']:
    rng.bit_generator.state=state;b=panel([.752,.31,.186,.34],'Detail');lines(b,0);b.set_xlabel('')
    if key in ['learning','convergence','line']:b.set(xlim=(42,60),ylim={'line':(28,48),'convergence':(7,24),'learning':(5,11)}[key])
    else:b.set(xlim=(.58,.88),ylim=(.12,1.02))
    b.tick_params(labelsize=7)
    for text in b.texts:text.set_visible(False)
   else:
    b=panel([.74,.23,.2,.48]);clean(b)
    for i,label in enumerate({'fan':['Center','Envelope','Paths'],'band':['Center','Range','Paths'],'stack':['Urban','Coastal','Inland'],'acf':['Positive','Negative'],'bump':['Focus','Peers']}[key]):
     b.plot([0,.2],[.8-i*.23]*2,lw=3,c=([ink,p,'#91C9C4'] if key in ('fan','band') else [p,grey] if key=='bump' else C)[i]);b.text(.27,.8-i*.23,label,va='center')
  save(key)
 for key,title in {'scatter':'Paired observations','hexbin':'Observation density','parity':'Observed and fitted values','residual':'Residual structure','bubble':'Group composition','clusters':'Projected clusters','shap':'Feature effects'}.items():
  chart(title)
  if key=='shap':
   a=panel([.15,.16,.51,.60],'a    Contributions');b=panel([.71,.16,.22,.60],'b    Mean absolute')
   vals=[]
   for i in range(6):
    z=N(size=165);y=(i+1)*z/3+N(0,.5,165);vals.append(abs(y).mean())
    if B:a.violinplot(y,[i],orientation='horizontal',widths=.7,showextrema=False);a.scatter(np.median(y),i,c=q,s=30)
    else:a.scatter(y,N(i,.12,165),c=z,cmap=div,s=10)
   a.axvline(0,c=ink,lw=.7);a.set_yticks(range(6),['Time','Age','Load','Speed','Area','Price']);b.barh(range(6),vals,color=p,height=.47);b.set(ylim=a.get_ylim(),yticks=[])
  else:
   for j,a in enumerate(pair(('a    Sample I','b    Sample II')) if B else [panel([.103,.145,.633,.504])]):
    u=N(size=400);v=u*(.7-.35*j)+N(0,.48,400)
    if key=='residual':v=v-u*.7
    if key=='clusters':
     u=np.r_[u-1,u+1,u];v=np.r_[v,v-.5,v+2]
    if key=='hexbin':a.hexbin(u,v,gridsize=16,cmap=cmap,mincnt=1,edgecolors='white',linewidths=.35)
    else:
     if key=='clusters':a.scatter(u,v,c=np.repeat(C[:3],400),s=8,alpha=.38)
     else:a.scatter(u,v,s=U(12,195,len(u)) if key=='bubble' else 16,facecolors='none' if B else p,edgecolors=q if j else p,lw=.75,alpha=.45)
     if key=='parity':a.plot([-3,3],[-3,3],'--',color=q);a.set(xlim=(-3.5,3.5),ylim=(-3.5,3.5),aspect='equal')
     if key=='residual':a.axhline(0,color=q,lw=1.3)
    if not B:
     if key=='parity':a.set_position([.29,.145,.308,.504])
     b=panel([.103,.675,.633,.118]);d=panel([.75,.145,.153,.504])
     b.hist(u,bins=25,color=ink,rwidth=.87);d.hist(v,bins=22,orientation='horizontal',color=q,rwidth=.85)
     if key=='parity':b.set_position([.29,.675,.308,.118]);d.set_position([.61,.145,.106,.504])
     b.set_xlim(a.get_xlim());d.set_ylim(a.get_ylim());b.axis('off');d.axis('off')
    a.set_xlabel('Observed' if key=='parity' else 'Index X')
  save(key)
 for key,title in {'bar':'Resource allocation','tornado':'Sensitivity ranges','interval':'Estimated effects','paired':'Before and after','gantt':'Production schedule','waterfall':'Net contributions','parallel':'Alternative profiles','rolling':'Validation windows','pareto':'Efficient solutions'}.items():
  chart(title)
  for j,a in enumerate(pair(('a    Design I','b    Design II')) if B else [main()]):
   n=6;y=np.arange(n);v=np.sort(U(12,55,n));labels=list('ABCDEF')
   if key=='bar':
    if B:a.bar(y,v,color=[grey]*5+[p if not j else q]);a.set_xticks(y,labels)
    else:
     a.hlines(y,0,v,color=grey,lw=2);a.scatter(v,y,c=[p]*5+[q],s=84,zorder=3)
     for i,w in enumerate(v):a.text(w+1.5,i,f'{w:.1f}',va='center')
     a.set(xlim=(0,64));a.set_yticks(y,labels)
   if key in ['tornado','interval','paired']:
    w=U(4,21,n);lo=-w if key=='tornado' else v-w;hi=v if key=='tornado' else v+w
    if key=='tornado':
     a.barh(y,lo,color=q,height=.52);a.barh(y,hi,color=p,height=.52);a.axvline(0,c=ink,lw=.8)
     if not B:
      for i in y:a.text(hi[i]+1,i,str(round(hi[i])),va='center',size=8)
    else:
     if B:
      a.vlines(y,lo,hi,color=ink,lw=1.4);a.scatter(y,v if key=='interval' else lo,c=p,s=50,marker='D')
      if key=='paired':a.scatter(y,hi,c=q,s=46)
     else:
      for i in y:
       if i%2==0:a.axhspan(i-.45,i+.45,color=light,zorder=-2)
      a.hlines(y,lo,hi,color=ink,lw=1.3);a.scatter(v if key=='interval' else lo,y,c=p,s=70,marker='D')
      if key=='paired':a.scatter(hi,y,c=q,s=62)
      for i in y:a.text(84,i,f'{v[i] if key=="interval" else hi[i]-lo[i]:.1f}',va='center',size=9)
      a.set_xlim(-12,94)
    if B and key!='tornado':a.set_xticks(y,labels)
    else:a.set_yticks(y,labels)
   if key in ['gantt','rolling']:
    for i in y:
     l=i*3 if key=='gantt' or j else 0;w=4+(i%2) if key=='gantt' else 5+i*3-l
     a.barh(i,w,left=l,height=.49,color=p)
     a.barh(i,2,left=l+w+.4,height=.49,color=q)
     if not B and i<5:arrow(a,l+w,i+.26,l+w,i+.72)
    a.set_yticks(y,labels);a.invert_yaxis();a.set_xlabel('Time')
   if key=='waterfall':
    vals=np.array([40,14,-11,22,-6,8])*(1+j*.25);s=0
    for i,h in enumerate(vals):
     if B:a.bar(i,h,bottom=s,color=p if h>0 else q,width=.78)
     else:a.barh(i,h,left=s,color=p if h>0 else q,height=.65)
     s+=h
    if B:a.bar(6,s,color=ink);a.set_xticks(range(7),labels+['Net'])
    else:a.barh(6,s,color=ink);a.set_yticks(range(7),labels+['Net']);a.invert_yaxis()
   if key=='parallel':
    for i in y:a.axvline(i,c=grey,lw=.7)
    for i in range(26):a.plot(y,U(.04,.95,6),color=grey,alpha=.27,lw=.8)
    a.plot(y,U(.1,.9,6),'o-',c=C[j],lw=2.3);a.set_xticks(y,labels)
   if key=='pareto':
    v=U(1,9,160);z=9/v+U(0,4,160);idx=v.argsort();front=idx[z[idx]==np.minimum.accumulate(z[idx])]
    a.scatter(v,z,s=14,c=grey,alpha=.65);a.step(v[front],z[front],where='post',c=C[j]);a.scatter(v[front],z[front],s=32,c=C[j]);a.set_xlabel('Cost')
    if not B:
     for i in front[::3]:a.annotate(str(i),(v[i],z[i]),xytext=(4,6),textcoords='offset points',fontsize=8)
  save(key)

 for key,title in {'hist':'Response distribution','violin':'Group densities','box':'Group spread','ridge':'Density profiles'}.items():
  chart(title)
  if key=='hist':
   for j,a in enumerate(pair() if B else [main()]):
    v=rng.gamma(3+j,2,400);a.hist(v,bins=20,density=True,facecolor='none' if B else '#B4DAD9',edgecolor=C[j],histtype='step' if B else 'bar',lw=1.65 if B else .6)
    z=np.linspace(0,24,170);a.plot(z,gaussian_kde(v)(z),color=ink,lw=1.8);a.set(xlim=(0,24),xlabel='Value')
    if not B:a.plot(v,np.zeros_like(v),'|',alpha=.3,color=ink)
  else:
   a=main();groups=[rng.gamma(4+i,1.3,100) for i in range(5)]
   for i,v in enumerate(groups):
    y=np.linspace(.01,24,180);dens=gaussian_kde(v)(y);dens=dens/dens.max()
    if B:
     a.fill_betweenx(y,i,i+.35*dens,color=C[i],alpha=.51)
     a.scatter(U(i-.27,i-.065,len(v)),v,c=C[i],s=5,alpha=.47)
     a.boxplot([v],positions=[i],widths=.075,showfliers=False,manage_ticks=False,medianprops=dict(color=q))
    elif key=='ridge':
     a.plot(y,i+dens*.94,color=C[i],lw=2);a.hlines(i,y[0],y[-1],colors=grey,lw=.55);a.scatter(np.median(v),i,s=36,c=C[i])
    else:
     a.fill_between(y,i,i+dens*.37,color=C[i],alpha=.52)
     a.scatter(v,U(i-.29,i-.07,len(v)),c=C[i],s=9,alpha=.45)
     a.boxplot([v],positions=[i],widths=.1,orientation='horizontal',showfliers=False,manage_ticks=False,medianprops=dict(color=q))
   if B:a.set_xticks(range(5),list('ABCDE'))
   else:a.set_yticks(range(5),list('ABCDE'))
  save(key)
 for key,title in {'correlation':'Pairwise association','heatmap':'Activity matrix','calendar':'Weekly rhythms','confusion':'Classification patterns'}.items():
  chart(title)
  for j,a in enumerate(pair(('a    Set I','b    Set II')) if B else [main()]):
   n=4 if key=='confusion' else 7
   m=24 if key=='calendar' else n
   v=U(-1,1,(n,m))
   if key=='correlation':v=np.corrcoef(N(size=(n,8)))
   if key=='confusion':v=rng.integers(0,24,(n,n))+np.eye(n)*50
   if B:
    a.imshow(v,aspect='auto',cmap=div if key!='confusion' else cmap)
    for i,k in np.ndindex(v.shape):
     if abs(v[i,k])>.82 and key!='confusion':a.add_patch(Rectangle((k-.48,i-.48),.96,.96,fill=False,ec=ink,lw=1.3))
     if key=='confusion':note(a,k,i,str(int(v[i,k])),col='white' if v[i,k]>45 else ink)
   else:
    Y,X=np.indices(v.shape)
    a.scatter(X,Y,s=(np.abs(v)/np.abs(v).max()).ravel()*(130 if m==24 else 1260 if n==4 else 460),c=v.ravel(),cmap=div if key!='confusion' else cmap,edgecolor=ink,lw=.34)
    a.set(xlim=(-.6,m-.4),ylim=(n-.35,-.65))
    if key=='confusion':
     for i,k in np.ndindex(v.shape):note(a,k,i,str(int(v[i,k])),col='white' if v[i,k]>45 else ink,size=8)
   a.grid(False);a.set_yticks(range(n),list('ABCDEFG')[:n] if key!='calendar' else 'Mo Tu We Th Fr Sa Su'.split())
   if m!=24:a.set_xticks(range(n),list('ABCDEFG')[:n])
   else:a.set_xticks(range(0,24,4))
  save(key)
 for key,title in {'contour':'Objective landscape','surface':'Response geometry','stream':'Flow field','coverage':'Service footprints','route':'Visit sequence','voronoi':'Nearest facilities','network':'Network structure','tree':'Linkage patterns','radar':'Performance profile','rose':'Directional pattern','ternary':'Mixture space'}.items():
  chart(title)
  kind='polar' if key in ['radar','rose'] else '3d' if key=='surface' else None
  if B:axes=pair(('a    Scenario I','b    Scenario II'),kind)
  elif kind:axes=[panel([.12,.14,.72,.57],'',kind)]
  else:axes=[main()]
  for j,a in enumerate(axes):
   X,Y=np.meshgrid(np.linspace(-3,3,100),np.linspace(-2,2,66));Z=np.sin(X+j)*np.cos(Y*1.45)+.1*X+Y*.14
   if key=='surface':
    a.plot_wireframe(X,Y,Z,rcount=20,ccount=25,color=C[j],lw=.68)
    if not B:a.contour(X,Y,Z,zdir='z',offset=-2,cmap=div,levels=10);a.set_zlim(-2,1.8)
    a.set_box_aspect((1.6,1,.75),zoom=1.14 if not B else .96);a.tick_params(labelsize=7)
   if key=='contour':
    if B:a.contourf(X,Y,Z,12,cmap=div)
    cs=a.contour(X,Y,Z,10,colors=ink if B else None,cmap=None if B else div,linewidths=.45 if B else 1.5)
    if not B:a.clabel(cs,fontsize=8)
   if key=='stream':
    u=-Y+1.2;v=X+j
    a.streamplot(X,Y,u,v,density=.85,color=ink if B else p,linewidth=.95)
    if B:a.contourf(X,Y,np.hypot(u,v),18,cmap=cmap,alpha=.55,zorder=0)
    else:a.quiver(X[::8,::10],Y[::8,::10],u[::8,::10],v[::8,::10],color=q,scale=48)
   if key in ('coverage','route','voronoi'):
    a.grid(False);a.set(xlim=(0,10),ylim=(0,8 if B else 5),aspect='equal')
    sites=np.array([[1.8,1.6],[4.6,3.1],[7.8,2.1],[8,4.5],[2,5.6],[6,6.4]])[:(5+j if B else 3)]
    if key=='route':
     pts=np.array([[.6,.9],[1.4,3],[2.8,2.8],[3.8,1.5],[5.3,3.8],[7.6,3.6],[9.3,1.1]])
     if j:pts[:,1]=7-pts[:,1]
     for i,(x0,y0) in enumerate(pts):
      if i:arrow(a,*pts[i-1],x0,y0,C[j],.23 if not B else 0)
      a.scatter(x0,y0,c=C[j],s=125,zorder=4);note(a,x0,y0,str(i+1),'white',size=7,zorder=5)
    else:
     if key=='voronoi':sites=U([.4,.5],[9.6,7.6 if B else 4.6],(17,2))
     pts=U([0,0],[10,8 if B else 5],(140,2))
     dist=np.linalg.norm(pts[:,None]-sites,axis=2)
     if key=='coverage':
      for i,s in enumerate(sites):
       col=C[i%5] if not B else C[j]
       a.add_patch(Circle(s,1.7,fc=col+'20',ec=col,ls='--' if not B else '-',lw=1.2))
      if not B:
       for point,k,dd in zip(pts,dist.argmin(1),dist.min(1)):
        if dd<=1.7:a.plot(*np.array([point,sites[k]]).T,lw=.5,color=C[k],alpha=.45)
      a.scatter(*pts.T,color=np.where(dist.min(1)<=1.7,ink,grey),s=9)
     else:
      vor=Voronoi(np.vstack([sites,[[-40,-40],[-40,40],[40,-40],[40,40]]]))
      for i,k in enumerate(vor.point_region[:len(sites)]):
       a.fill(*vor.vertices[vor.regions[k]].T,facecolor=cmap(.15+.6*i/len(sites)) if B else 'white',ec=ink if not B else 'white',lw=.7)
      if not B:
       for u,v in vor.ridge_points:
        if max(u,v)<len(sites):a.plot(*sites[[u,v]].T,ls=':',lw=.85,c=q)
     a.scatter(*sites.T,s=95 if key=='coverage' else 21,c=ink if B else q,marker='P' if key=='coverage' else 'o',edgecolor='white',lw=.65,zorder=5)
   if key=='tree':
    dendrogram(linkage(N(size=(16,4)),method='ward'),ax=a,orientation='left' if not B else 'top',leaf_font_size=8,above_threshold_color=ink)
   if key=='network':
    clean(a)
    ang=np.arange(18)*np.pi/9
    if B:pts=np.c_[.49+.42*np.cos(ang),.5+.42*np.sin(ang)]
    else:pts=np.c_[np.linspace(.04,.96,18),np.full(18,.18)]
    for i,z in enumerate(pts):
     for k in rng.choice(18,3,replace=False):
      if k<=i:continue
      v=pts[k];h=np.array([.5,.5]) if B else np.array([(z[0]+v[0])/2,.22+1.45*(v[0]-z[0])])
      a.add_patch(PathPatch(MPath([z,h,v],[1,3,3]),facecolor='none',ec=C[i//6],alpha=.58,lw=1.3))
     a.scatter(*z,c=C[i//6],s=83,edgecolor='white',zorder=3)
   if key in ('rose','radar'):
    n=16 if key=='rose' else 6;ang=np.arange(n)*np.pi*2/n;v=U(.2,.95,n)
    if key=='rose':
     a.bar(ang,v,width=.34,color=C[j] if B else cmap(v),alpha=.88)
     if not B:a.plot(np.r_[ang,ang[0]],np.r_[v,v[0]],'o-',ms=4,c=q)
     a.set_theta_zero_location('N');a.set_theta_direction(-1);a.set_xticks(ang[::2],'N NE E SE S SW W NW'.split())
    else:
     a.fill(ang,v,c=C[j] if B else r,alpha=.26);a.plot(np.r_[ang,ang[0]],np.r_[v,v[0]],'o-',c=C[j] if B else r)
     a.set_xticks(ang,list('ABCDEF'))
     if not B:
      for u,w in zip(ang,v):a.text(u,w+.09,f'{w:.2f}',size=8)
    a.set(ylim=(0,1.05),yticks=[.25,.5,.75,1],yticklabels=[]);a.grid(alpha=.35)
   if key=='ternary':
    clean(a);a.set_aspect('equal');verts=np.array([[.05,.1],[.95,.1],[.5,.88]])
    pts=rng.dirichlet([2,2+j,2],800)@verts
    a.add_patch(Polygon(verts,fc='none',ec=ink));a.hexbin(*pts.T,gridsize=20,cmap=cmap,mincnt=1)
    for pos,label in zip(verts,['A','B','C']):note(a,pos[0],pos[1]+(.06 if label=='C' else -.06),label)
    if not B:a.scatter(*pts.mean(0),marker='*',c=q,s=140)
  save(key)

 for key,title in {'neural':'Network architecture','markov':'State dynamics','flow':'Parallel computation','art-flow':'Study design','art-branch':'Decision logic','art-feedback':'Feedback structure','art-abstract':'Graphical summary','art-mechanism':'Pathway model'}.items():
  chart(title);a=panel([.04,.06,.92,.77]);clean(a)
  if key=='neural':
   if B:
    for i,(label,col) in enumerate(zip(['Input','Encode','Latent','Decode','Output'],[p,p,q,r,r])):
     x0=.1+i*.2;box(a,x0,.45,.145,.24 if i!=2 else .13,label,col)
     if i:arrow(a,x0-.12,.45,x0-.08,.45)
    arrow(a,.30,.6,.70,.6,ink,-.45);note(a,.5,.84,'Skip path')
   else:
    for i,n in enumerate([3,6,2,6,3]):
     pts=np.c_[np.full(n,.09+i*.205),np.linspace(.5-.055*n,.5+.055*n,n)]
     if i:
      for u in last:
       for v in pts:a.plot(*np.array([u,v]).T,c=grey,lw=.64,alpha=.6)
     a.scatter(*pts.T,c=C[i],edgecolor='white',s=245,zorder=4);last=pts;note(a,pts[0,0],.06,str(n)+' units')
  elif key=='markov' or key=='art-feedback':
   labels=['Idle','Active','Peak','Rest'] if key=='markov' else ['Demand','Supply','Reserve','Cost']
   if B:
    for i,(x0,y0) in enumerate([(.28,.78),(.72,.78),(.72,.22),(.28,.22)]):box(a,x0,y0,.21,.15,labels[i],C[i])
    for ar in [(.4,.78,.60,.78),(.72,.68,.72,.32),(.61,.22,.4,.22),(.28,.32,.28,.68)]:arrow(a,*ar)
    note(a,.5,.5,'Cycle',ink,style='italic',fontsize=13)
   else:
    for i in range(4):
     x0=.14+i*.24;box(a,x0,.5,.16,.14,labels[i],C[i])
     if i:arrow(a,x0-.15,.5,x0-.09,.5);arrow(a,x0,.59,x0-.24,.59,C[i],.5)
    arrow(a,.86,.41,.14,.41,ink,-.37)
  elif key=='art-abstract':
   for i,col in enumerate(C[:3]):
    u=.05+i*.315;v=.24 if not B else .13*i+.1
    a.add_patch(Rectangle((u,v),.274,.53,facecolor=col+'0F',ec=col,lw=.65))
    note(a,u+.137,v+.42,['Observations','Model','Forecast'][i],col,weight='bold')
    pts=np.arange(10)*.02+u+.046;y0=v+.13+np.sin(np.arange(10)/2)*.065+np.arange(10)*.013
    if not i:a.scatter(pts,y0+N(0,.025,10),s=22,c=col)
    else:
     a.plot(pts,y0,c=col,lw=2)
     if i==2:a.fill_between(pts,y0-.06,y0+.06,color=col,alpha=.2)
    if i:arrow(a,u-.041,v+.23,u,v+.23)
  else:
   labels={'flow':['Input','Filter','Fit','Merge','Test','Output'],'art-flow':['Data','Prepare','Model','Validate','Review','Results'],'art-branch':['Eligible?','Yes','No','Accept','Revise','Review'],'art-mechanism':['Drivers','Direct','Indirect','Path A','Path B','Outcome']}[key]
   if B:
    pos=[(.5,.89),(.24,.64),(.76,.64),(.24,.36),(.76,.36),(.5,.11)]
    for i in [1,2]:arrow(a,.50,.81,pos[i][0],.72);arrow(a,pos[i][0],.56,pos[i][0],.44);arrow(a,pos[i][0],.28,.5,.19)
   else:
    pos=[(.12,.5),(.37,.7),(.37,.3),(.63,.7),(.63,.3),(.88,.5)]
    for i,lb in enumerate(['01    Source','02    Analysis','03    Result']):
     left=[.008,.25,.77][i];w=[.225,.5,.225][i]
     a.add_patch(Rectangle((left,.1),w,.8,fc=light,alpha=.5,ec='none'));note(a,left+w/2,.83,lb,ink,weight='bold')
    for i in [1,2]:arrow(a,.215,.5,.272,pos[i][1]);arrow(a,.465,pos[i][1],.535,pos[i][1]);arrow(a,.725,pos[i][1],.785,.5)
   for i,pt in enumerate(pos):box(a,*pt,.169,.117,labels[i],[ink,p,r,p,r,q][i])
  save(key)

 chart('Resource flows');a=panel([.04,.06,.92,.77]);clean(a)
 # Ribbon heights use a common scale at both endpoints.
 for j,(lo,hi) in enumerate([(.08,.92)] if not B else [(.07,.47),(.53,.93)]):
  m=np.array([[.17,.06,.05],[.02,.14,.04],[.04,.01,.13]])*(.95+j*.07)
  left=np.cumsum(np.r_[.09,m.sum(1)[:-1]+.065]);right=np.cumsum(np.r_[.09,m.sum(0)[:-1]+.065])
  for i in range(3):
   a.add_patch(Rectangle((lo-.013,left[i]),.013,m[i].sum(),color=C[i]))
   a.add_patch(Rectangle((hi,right[i]),.013,m[:,i].sum(),color=ink))
   note(a,lo-.036,left[i]+m[i].sum()/2,letter(i))
   note(a,hi+.036,right[i]+m[:,i].sum()/2,letter(i+3))
   for k in range(3):
    u=left[i]+m[i,:k].sum();v=right[k]+m[:i,k].sum()
    z=np.linspace(0,1,100);y=u+(v-u)*z*z*(3-2*z)
    a.fill_between(lo+z*(hi-lo),y,y+m[i,k],color=C[i],alpha=.5 if not B else .32,ec='white',lw=.5)
    if not B and i==k:note(a,(lo+hi)/2,(u+v+m[i,k])/2,str(round(m[i,k]*100)),ink,weight='bold')
 save('sankey')
