"""Original illustrations using synthetic inputs. Run locally when refreshing samples."""
from pathlib import Path
from io import BytesIO
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Circle,Rectangle
from PIL import Image
from scipy.spatial import Voronoi,voronoi_plot_2d
from scipy.cluster.hierarchy import linkage,dendrogram
from sklearn.metrics import roc_curve,precision_recall_curve,auc
out=Path(__file__).resolve().parents[1]/'figures/atlas'
out.mkdir(exist_ok=True)
styles={'lagoon':'#FFFFFF #153653 #098B89 #F17A4D #5764AE #96CACC',
        'clay':'#FFF9EE #422D3C #BA4834 #268173 #97603F #DBAA63',
        'polar':'#12223B #F1F6FA #61DFCA #FFB272 #AC9AFF #517DB2'}
def sheet(name,x='',y='',projection=None):
 global f,a
 f=plt.figure(figsize=(8,5),facecolor=bg)
 a=f.add_axes([.115,.15,.82,.69],projection=projection)
 a.set_facecolor(bg)
 f.text(.06,.908,name,color=ink,weight='bold',size=16)
 f.text(.94,.915,'ILLUSTRATIVE   /   SIMULATED',ha='right',size=8,color=p,weight='bold')
 a.set(xlabel=x,ylabel=y)
 if not projection:
  a.grid(axis='y',alpha=.12);a.set_axisbelow(True)
  a.spines[['top','right']].set_visible(False)
def save(key):
 buf=BytesIO();f.savefig(buf,dpi=200);plt.close(f)
 Image.open(buf).convert('RGB').quantize(240).save(out/f'{key}-{theme}.png',optimize=True)
def legend():a.legend(frameon=False,fontsize=9)
def scale(m,label):f.colorbar(m,ax=a,pad=.025,aspect=24,label=label)
for theme,palette in styles.items():
 bg,ink,p,q,r,t=palette.split();colors=[p,q,r,t]
 plt.rcParams.update({'text.color':ink,'axes.labelcolor':ink,'axes.edgecolor':t,'xtick.color':ink,'ytick.color':ink,'grid.color':ink,'font.size':10,'axes.prop_cycle':plt.cycler(color=colors)})
 cmap=LinearSegmentedColormap.from_list('seq',[bg,t,p,ink])
 div=LinearSegmentedColormap.from_list('div',[p,bg,q])
 rng=np.random.default_rng(32);N=rng.normal
 x=np.arange(1,101)
 sheet('Search efficiency','Objective evaluations','Best cost so far')
 for i,label in enumerate(['Adaptive','Baseline','Hybrid']):
  v=np.minimum.accumulate(20+5*i+80*np.exp(-x[None,:]/(10+6*i))+N(0,6,(35,100)),axis=1)
  lo,mid,hi=np.percentile(v,[10,50,90],axis=0)
  a.fill_between(x,lo,hi,color=colors[i],alpha=.16);a.plot(x,mid,lw=2.4,label=label)
 legend();save('convergence')
 sheet('Resource allocation','Time (h)')
 for i,(l,w) in enumerate([(0,3),(3,5),(3,3),(6,4),(10,2),(12,4)]):
  a.barh(i,w,left=l,height=.58,color=colors[i%4]);a.text(l+w/2,i,str(w)+' h',ha='center',va='center',color=bg,weight='bold')
 a.set_yticks(range(6),['Intake','Sampling','Setup','Training','Review','Dispatch']);a.invert_yaxis();a.axvline(12,ls=':',color=ink);save('gantt')
 sheet('Capacity trade-offs','Normalized criterion','Score')
 for i,v in enumerate([[.4,.88,.52,.63,.24],[.65,.26,.75,.44,.64],[.83,.55,.32,.84,.9],[.3,.42,.63,.51,.78]]):
  a.plot(v,'o-',lw=2.5,label='Plan '+chr(65+i))
 a.set_xticks(range(5),['Cost','Speed','Safety','Access','Stability']);a.set_ylim(0,1.16);a.legend(ncol=4,frameon=False,loc='upper center');save('parallel')
 sheet('Performance profiles',projection='polar')
 a.set_position([.19,.12,.58,.66]);ang=np.linspace(0,2*np.pi,6,endpoint=False)
 for i,v in enumerate([[.85,.46,.8,.64,.44,.81],[.44,.75,.57,.86,.74,.31]]):
  z=np.r_[ang,ang[0]];w=np.r_[v,v[0]];a.fill(z,w,color=colors[i],alpha=.13);a.plot(z,w,'o-',lw=2,label=['Plan A','Plan B'][i])
 a.set_xticks(ang,['Safety','Reach','Cost score','Speed','Stability','Capacity']);a.set_ylim(0,1);a.set_yticks([.5,1]);a.grid(alpha=.22);a.legend(loc=(1.28,.7),frameon=False);save('radar')
 sheet('Impact decomposition','','Cost (k USD)')
 v=[80,-28,18,-16,8];tot=np.cumsum(v)
 for i,h in enumerate(v+[tot[-1]]):
  base=tot[i-1] if 0<i<len(v) else 0
  a.bar(i,h,bottom=base,color=r if i in [0,5] else p if h<0 else q,width=.68)
  a.text(i,base+h/2,str(h) if i in [0,5] else f'{h:+}',ha='center',va='center',weight='bold',color=bg)
  if i<5:a.plot([i+.34,i+.66],[tot[i]]*2,':',color=ink)
 a.set_xticks(range(6),['Initial','Routing','Fuel','Reuse','Labor','Final']);save('waterfall')
 sheet('Relative standing','Evaluation round','Rank')
 order=np.array([rng.permutation(5)+1 for _ in range(5)]).T
 for i,v in enumerate(order):
  a.plot(range(1,6),v,'o-',lw=3,ms=9,color=(colors+[ink])[i]);a.text(5.16,v[-1],'Team '+chr(65+i),va='center')
 a.set(xticks=range(1,6),yticks=range(1,6),xlim=(.8,5.85),ylim=(5.3,.7));save('bump')
 sheet('Demand composition','Week','Units')
 a.stackplot(x,30+9*np.sin(x/8),20+6*np.cos(x/7),x*.31+6,labels=['Urban','Regional','Other'],alpha=.91)
 a.set(xlim=(1,100),ylim=(0,112));a.legend(ncol=3,frameon=False);save('stack')
 sheet('Distribution by operating mode','Delay (min)')
 for i in range(4):
  v=rng.gamma(4+i,1.3+i*.28,95)
  body=a.violinplot(v,[i],orientation="horizontal",widths=.7,showextrema=False)['bodies'][0]
  body.set_facecolor(colors[i]);body.set_alpha(.45);a.scatter(v,N(i,.045,len(v)),s=6,color=colors[i]);a.scatter(np.median(v),i,marker='D',c=ink,s=34,zorder=5)
 a.set_yticks(range(4),['Direct','Hub','Transfer','Mixed']);save('violin')
 sheet('Peak-hour migration','Arrival time (h)')
 u=np.linspace(0,24,300)
 for i in range(8):
  h=np.exp(-.5*((u-7-i*.97)/1.65)**2)+.48*np.exp(-.5*((u-18)/1.6)**2)
  a.fill_between(u,i,i+h*1.75,color=cmap(.26+i*.085),edgecolor=bg,lw=1.3,zorder=10-i)
 a.set_yticks(range(8),['Site '+str(i+1) for i in range(8)]);a.set_xlim(0,24);save('ridge')
 sheet('Weekly load cycle','Hour of day')
 m=np.outer([.9,1,1,.93,1,.63,.5],np.exp(-((np.arange(24)-9)/3)**2)+1.1*np.exp(-((np.arange(24)-18)/4)**2))
 scale(a.imshow(m*90+N(0,3,m.shape),aspect='auto',cmap=cmap),'Load (MW)');a.grid(False);a.set_yticks(range(7),'Mon Tue Wed Thu Fri Sat Sun'.split());save('calendar')
 sheet('Rank association')
 v=N(size=(8,120));v[1:4]+=v[0]*1.3;v[5:]-=v[0]*.8
 cor=np.corrcoef(v.argsort().argsort());labels=list('ABCDEFGH')
 scale(a.imshow(np.ma.masked_array(cor,np.triu(np.ones_like(cor),1)),cmap=div,vmin=-1,vmax=1),'Spearman correlation')
 a.set_xticks(range(8),labels);a.set_yticks(range(8),labels);a.grid(False)
 for i,j in zip(*np.tril_indices(8)):a.text(j,i,f'{cor[i,j]:.2f}',ha='center',va='center',color=bg if abs(cor[i,j])>.72 else ink,fontsize=8)
 save('correlation')
 sheet('Segment hierarchy','','Ward distance')
 dendrogram(linkage(v.T[:16,:3],method='ward'),ax=a,above_threshold_color=ink,leaf_font_size=9);save('tree')
 sheet('Market segments','Component 1','Component 2')
 for i,center in enumerate([[1,2],[4,4],[6,1]]):
  w=N(center,[.77,.59],(80,2));a.scatter(*w.T,s=36,alpha=.63,marker='os^'[i],label='Group '+str(i+1));a.scatter(*w.mean(0),marker='X',s=150,color=ink,edgecolor=bg)
 legend();save('clusters')
 sheet('Service pressure','Distance (km)','Wait (min)')
 v=rng.uniform(8,125,34);w=rng.uniform(1,18,34)
 scale(a.scatter(w,1.6*w+N(13,6,34),s=v*4,c=v,cmap=cmap,edgecolors=ink,lw=.45,alpha=.82),'Trips');save('bubble')
 sheet('Cost landscape','Storage capacity','Fleet size')
 X,Y=np.meshgrid(np.linspace(-3,3,101),np.linspace(-2,2,81));Z=((X+Y*.6)**2+Y**2+2*np.sin(2*X)*np.cos(Y*2))+4
 scale(a.contourf(X+5,Y+4,Z,18,cmap=cmap),'Unit cost');a.contour(X+5,Y+4,Z,10,colors=bg,linewidths=.6);k=np.unravel_index(Z.argmin(),Z.shape);a.scatter(X[k]+5,Y[k]+4,marker='*',color=q,s=190);save('contour')
 sheet('Response surface',projection='3d')
 a.set_position([.12,.065,.76,.795]);a.plot_surface(X,Y,Z,cmap=cmap,edgecolor=bg,lw=.17,rcount=38,ccount=38)
 a.set(xlabel='Factor A',ylabel='Factor B',zlabel='Loss');a.view_init(29,-54);a.set_box_aspect((1.65,1,.72),zoom=1.04)
 for axis in [a.xaxis,a.yaxis,a.zaxis]:axis.pane.fill=False
 save('surface')
 sheet('Flow around an obstacle','East (km)','North (km)')
 u=1-(X*X-Y*Y)/np.maximum(X*X+Y*Y,.64)**2*.64;v=-1.28*X*Y/np.maximum(X*X+Y*Y,.64)**2
 a.streamplot(X,Y,u,v,color=np.hypot(u,v),cmap=cmap,density=1.4,linewidth=1.6);a.add_patch(Circle((0,0),.8,color=q,zorder=6));a.set_aspect('equal');save('stream')
 sheet('Proximity zones','Easting (km)','Northing (km)')
 pts=rng.uniform([0,0],[10,6],(22,2))
 vor=Voronoi(np.vstack((pts,[[-40,-40],[-40,40],[40,40],[40,-40]])))
 for i,k in enumerate(vor.point_region[:22]):a.fill(*vor.vertices[vor.regions[k]].T,color=colors[i%4],alpha=.37,ec=bg,lw=2)
 a.scatter(*pts.T,c=ink,s=22);a.set(xlim=(0,10),ylim=(0,6),aspect='equal');save('voronoi')
 sheet('Facility reach','Easting (km)','Northing (km)')
 centers=np.array([[2,2],[5,4],[8,2.5]]);pts=rng.uniform([0,0],[10,6],(220,2))
 for c in centers:a.add_patch(Circle(c,1.88,facecolor=p,alpha=.17,ec=p,lw=2))
 covered=np.min(np.linalg.norm(pts[:,None]-centers,axis=-1),axis=1)<=1.88
 a.scatter(*pts.T,c=np.where(covered,p,q),s=14);a.scatter(*centers.T,c=ink,marker='P',s=140);a.set(xlim=(0,10),ylim=(0,6),aspect='equal');save('coverage')
 sheet('Community structure')
 groups=[N(c,[.55,.53],(14,2)) for c in [[0,1],[3,2],[4,-.4]]]
 for i,g in enumerate(groups):
  for j,u in enumerate(g):
   for v in g[:j]:
    if j<6 or rng.random()<.2:a.plot(*np.array([u,v]).T,color=colors[i],alpha=.34,lw=1)
  a.plot(*np.array([g[0],groups[i-1][0]]).T,ls='--',color=ink,alpha=.65)
  a.scatter(*g.T,c=colors[i],s=[240]+[76]*13,zorder=3,edgecolor=bg)
 a.axis('off');save('network')
 sheet('Feedforward architecture')
 for i,n in enumerate([4,7,5,2]):
  w=np.stack([np.full(n,i),np.arange(n)-(n-1)/2],1)
  if i:
   for u in last:
    for v in w:a.annotate('',xy=v,xytext=u,arrowprops=dict(arrowstyle='->',shrinkA=10,shrinkB=11,color=t,alpha=.6,lw=.8))
  a.scatter(*w.T,c=colors[i],s=330,edgecolor=bg,zorder=3);a.text(i,-4,['Inputs','Dense 1','Dense 2','Outputs'][i],ha='center',weight='bold');last=w
 a.set(xlim=(-.32,3.32),ylim=(-4.3,3.55));a.axis('off');save('neural')
 y=rng.binomial(1,.24,450);score=N(y*1.45,1)
 for key,title,xl,yl in [('roc','Discrimination','False positive rate','True positive rate'),('pr','Rare-event detection','Recall','Precision')]:
  sheet(title,xl,yl)
  if key=='roc':u,v,_=roc_curve(y,score);a.plot([0,1],[0,1],'--',color=q)
  else:v,u,_=precision_recall_curve(y,score);a.axhline(y.mean(),ls='--',c=q)
  a.plot(u,v,lw=2.3,label=f'Trapezoidal area = {auc(u,v):.3f}');a.fill_between(u,0,v,alpha=.11);a.set(xlim=(0,1),ylim=(0,1.02));a.legend(loc='lower right',frameon=False);save(key)
 sheet('Classification errors','Predicted class','Observed class')
 m=np.array([[78,11,1],[6,90,8],[3,13,67]])
 scale(a.imshow(m,cmap=cmap),'Count');a.grid(False)
 for i,j in np.ndindex(m.shape):a.text(j,i,str(m[i,j]),ha='center',va='center',color=bg if i==j else ink,size=16,weight='bold')
 a.set_xticks(range(3),list('ABC'));a.set_yticks(range(3),list('ABC'));save('confusion')
 sheet('Rolling-origin validation','Time step','Fold')
 for i in range(5):
  a.barh(i,12+4*i,color=p,height=.56,label='Train' if i==0 else None);a.barh(i,4,left=13+4*i,color=q,height=.56,label='Test' if i==0 else None)
 a.set_yticks(range(5),range(1,6));a.invert_yaxis();legend();save('rolling')
 sheet('Learning dynamics','Training samples','Mean absolute error')
 for i,v in enumerate([9-6*np.exp(-x/24),11+12*np.exp(-x/21)]):
  a.plot(x,v,lw=2.5,label=['Training','Validation'][i]);a.fill_between(x,v-7/np.sqrt(x+4),v+7/np.sqrt(x+4),color=colors[i],alpha=.16)
 legend();save('learning')
 sheet('Feature contributions','Contribution to prediction')
 for i in range(6):
  z=N(size=150);w=(z*(-1)**i+N(0,.4,150))*(i+1)/2
  m=a.scatter(w,N(i,.14,150),c=z,cmap=div,vmin=-2.6,vmax=2.6,s=19,alpha=.82)
 a.set_yticks(range(6),['Slope','Density','Speed','Distance','Load','Price']);a.axvline(0,color=ink,lw=.8);scale(m,'Feature value (z)');save('shap')
 sheet('Lag dependence','Lag (days)','Autocorrelation')
 k=np.arange(1,31);v=.88**k*np.cos(k*np.pi*2/7)
 a.axhspan(-.12,.12,color=p,alpha=.12);a.axhline(0,color=ink,lw=.7);a.vlines(k,0,v,color=p,lw=2);a.scatter(k,v,color=p);save('acf')
 sheet('Forecast paths','Time (days)','Inventory (units)')
 paths=100+np.cumsum(N(.18,2,(180,100)),axis=1)
 for alpha,level in [(.16,5),(.22,15),(.33,25)]:
  lo,hi=np.percentile(paths,[level,100-level],axis=0);a.fill_between(x,lo,hi,color=p,alpha=alpha,label=f'{100-2*level}%')
 a.plot(x,np.median(paths,axis=0),color=ink,lw=2);legend();save('fan')
 sheet('Mix feasibility')
 a.axis('off');a.set_aspect('equal');verts=np.array([[0,0],[1,0],[.5,.866]])
 for j,pt in enumerate(verts):
  for frac in np.arange(0,1,.2):a.plot(*((1-frac)*verts[[j-1,j-2]]+frac*pt).T,color=t,lw=.7)
  a.text(*(pt+[0,.055 if j==2 else -.061]),['Solar','Wind','Hydro'][j],ha='center',weight='bold')
 m=rng.dirichlet([2,3,2],280);a.scatter(*(m@verts).T,c=m[:,1]*m[:,0],s=23,cmap=cmap,edgecolor=bg,lw=.25);scale(a.collections[-1],'Mix index');save('ternary')
 sheet('Directional frequency',projection='polar');a.set_position([.2,.113,.6,.68]);a.set_theta_zero_location('N');a.set_theta_direction(-1)
 ang=np.arange(16)*np.pi/8;v=(1+.65*np.cos(ang-1.4)+.32*np.sin(ang*3))*100/16
 a.bar(ang,v,width=.34,color=p,alpha=.84);a.set_xticks(ang[::2],'N NE E SE S SW W NW'.split());a.set_yticks([4,8,12],['4%','8%','12%']);save('rose')
 sheet('State transition probabilities')
 a.axis('off');w=np.array([[.13,.18],[.5,.83],[.87,.18]])
 for i,c in enumerate(w):
  for j,d in enumerate(w):
   if j==i:continue
   prob=[.65,.72,.42][i] if j==(i+1)%3 else 1-[.65,.72,.42][i]
   a.annotate('',d,c,arrowprops=dict(arrowstyle='-|>',color=colors[i],lw=1+prob*3,shrinkA=29,shrinkB=29,connectionstyle='arc3,rad=.22'))
   h=(d-c)*[1.9,1];a.text(*((c+d)/2+np.array([h[1]/1.9,-h[0]])*.125),f'{prob:.2f}',ha='center',va='center',bbox=dict(facecolor=bg,edgecolor='none',pad=1.5))
  a.scatter(*c,s=2900,c=colors[i]);a.text(*c,['Low','Mid','High'][i],color=bg,weight='bold',ha='center',va='center')
 a.set(xlim=(0,1),ylim=(-.09,1.03));save('markov')


