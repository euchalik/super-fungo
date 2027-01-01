"""THE TURTLE'S DIVING MASK (v1284, Eric: "Turtle needs a mask for the underwater level that fits his face"). Cut to his own head: every edge is found by shooting rays at his face.
One wraparound window (his eyes sit on the sides), a soft clear skirt pressed to brow, cheeks and snout, a fat rim, a strap round the back with its buckles, a snorkel. python3.13 mask.py -> work/tm/mask.pkl; put.py sets it in turtle_zb.json"""
import sys,pickle,math,re; sys.path.insert(0,'/home/claude/super-fungo/tools/oasis'); from palm import *; from load import *; import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector as RMI; from scipy.ndimage import gaussian_filter as GF, map_coordinates as MC
b=M['tt_body']; w=(b['W']*(b['J']==HB)).sum(1); keep=(w[b['F']]>.2).all(1); P=[b['P']]; F=[b['F'][keep]]; k=len(b['P'])
for n in('sf_eye_rings','sf_eye_dome'): P.append(M[n]['P']); F.append(M[n]['F']+k); k+=len(M[n]['P'])
HD=RMI(trimesh.Trimesh(np.vstack([p*100 for p in P]),np.vstack(F),process=False)); YC=-.085      # (rays like big numbers: everything times 100)
def dirn(a): return np.stack([np.sin(a),-np.cos(a),0*a],-1)
def rh(a,z):      # how far out his face is, seen from the middle of his head
    a=np.asarray(a,float).ravel(); z=np.asarray(z,float).ravel(); d=dirn(a); o=(np.array([0,YC,0])+d*.6+np.c_[0*a,0*a,z])*100; l,i,_=HD.intersects_location(o,-d,multiple_hits=False); r=np.full(len(a),np.nan); r[i]=np.hypot(l[:,0],l[:,1]-YC*100)/100; return r
# his face as a map: angle round (0 = nose, + his left) by height
AA=np.radians(np.arange(-180,181,2.)); ZZ=np.arange(.80,1.0005,.004); G=rh(*[q.ravel() for q in np.meshgrid(AA,ZZ,indexing='ij')]).reshape(len(AA),len(ZZ)); bad=np.isnan(G); G[bad]=.02
def look(T,a,z):
    a,z=np.broadcast_arrays(np.asarray(a,float),np.asarray(z,float)); return MC(T,[(np.degrees(np.asarray(a))+180)/2,(np.asarray(z)-.80)/.004],order=1,mode='nearest')
# the window's outline: wide open at the eyes, a little lower over the snout
AM=math.radians(101)
def loop(t,s=1.):      # t round the outline, s its size
    c,q=np.cos(t),np.sin(t); e=3.0; a=AM*np.sign(c)*np.abs(c)**(2/e); side=np.clip(np.abs(a)/math.radians(62),0,1); side=side*side*(3-2*side); lo=.900*(1-side)+.855*side; hi=.962*(1-side)+.981*side; m=(lo+hi)/2; h=(hi-lo)/2; z=m+h*np.sign(q)*np.abs(q)**(2/2.6); return a*(1+(s-1)*.10/AM*1.0/.17),m+(z-m)*(1+(s-1)) if s!=1 else z
# the glass: his face smoothed into one clean curve, standing clear of eyes and brow
Gf=G.copy()
for c in range(1,len(ZZ)): Gf[:,c]=np.where(bad[:,c],Gf[:,c-1]-.012,Gf[:,c])      # over the crown: carry on his slope
from scipy.ndimage import maximum_filter as MF
Gs=GF(Gf,(9,6),mode=('wrap','nearest')); Gs=np.maximum(Gs,GF(MF(Gf,(5,5),mode=('wrap','nearest')),(3,3),mode=('wrap','nearest'))); Gs=GF(Gs,(6,6),mode=('wrap','nearest')); Gs=np.maximum(Gs,MF(Gf,(3,3),mode=('wrap','nearest'))+.006-.021); Gs=GF(Gs,(3,3),mode=('wrap','nearest'))
def rg(a,z): bow=np.clip(1-((np.asarray(z)-.918)/.08)**2,-1,1); return look(Gs,a,z)+.019+.006*bow
pt=lambda a,z,r: np.stack([np.sin(a)*r,YC-np.cos(a)*r,z*np.ones_like(a)],-1)
O=[]
def add(nm,mat,col,V,F,a=1.,r=.4,out=True):
    V=np.asarray(V,float); F=np.asarray(F,int); N=smooth_normals(V,F); O.append(dict(n=nm,mat=mat,col=col,P=V,F=F,N=N,a=a,r=r))
def quads(nu,nv,wrap): i,j=np.meshgrid(np.arange(nu if wrap else nu-1),np.arange(nv-1),indexing='ij'); A=(i*nv+j).ravel(); B=(((i+1)%nu)*nv+j).ravel(); return np.vstack([np.c_[A,B,B+1],np.c_[A,B+1,A+1]])
def outward(V,F,c=(0,YC,.91)):
    fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); return F if (fn*(V[F].mean(1)-np.array(c))).sum()>0 else F[:,::-1]
n=200; t=np.arange(n)/n*TAU; a0,z0=loop(t); r0=rg(a0,z0); R0=pt(a0,z0,r0)      # the rim's own line
T=nrm(np.roll(R0,-1,0)-np.roll(R0,1,0)); od=nrm(pt(a0,z0,1.)-pt(a0,z0,0.)); ot=nrm(np.cross(T,od)); ce=pt(np.zeros(1),np.array([.92]),.0)[0]; cen=pt(a0*.0+np.clip(a0,-.9,.9)*.8,z0*0+.918,r0*.9); ot=np.where((ot*(R0-cen)).sum(1,keepdims=True)<0,-ot,ot); od=nrm(np.cross(ot,T)); od=np.where((od*dirn(a0)).sum(1,keepdims=True)<0,-od,od)
# window: a grid from its middle line to the rim
nr=16; V=[]
for j in range(nr): s=j/(nr-1); a=a0*s**.9; zc=.918+(z0-.918)*(s**.9); V.append(pt(a,zc,rg(a,zc)))
V=np.stack(V,1).reshape(-1,3); Fq=quads(n,nr,True); Fq=outward(V,Fq); add('sf_acc_goggles_clear_glass','acc_glass',(.85,.95,1.,.02),V,Fq,.28,.05)
# rim: a fat soft-cornered band, one skin, thicker at the brow; a step where the glass sits
pr=np.array([(-.0075,-.004),(-.0085,.003),(-.0060,.0085),(.000,.0105),(.0075,.0095),(.0120,.0045),(.0130,-.002),(.0105,-.0085),(.0030,-.0115),(-.0045,-.0100)]); K=len(pr); pc=np.array([pr[i]*(1-f)+pr[(i+1)%K]*f for i in range(K) for f in(0,.5)]); 
for _ in range(2): pc=(np.roll(pc,1,0)+2*pc+np.roll(pc,-1,0))/4
k=1.18+.16*np.clip(np.sin(t),0,1); V=(R0[:,None]+ot[:,None]*(pc[None,:,0:1]*k[:,None,None])+od[:,None]*(pc[None,:,1:2]*k[:,None,None])).reshape(-1,3); m=len(pc); i,j=np.meshgrid(np.arange(n),np.arange(m),indexing='ij'); A=(i*m+j).ravel(); B=(((i+1)%n)*m+j).ravel(); C=(i*m+(j+1)%m).ravel(); E=(((i+1)%n)*m+(j+1)%m).ravel(); Fq=np.vstack([np.c_[A,B,E],np.c_[A,E,C]])
fn=np.cross(V[Fq[:,1]]-V[Fq[:,0]],V[Fq[:,2]]-V[Fq[:,0]]); Fq=Fq if (fn*(V[Fq].mean(1)-np.repeat(R0,m,0)[Fq].mean(1))).sum()>0 else Fq[:,::-1]; add('sf_acc_goggles_mframe','acc_silicone',(1.,.66,.06,.3),V,Fq)
# skirt: from under the rim to his face, flaring to a soft lip that lies on the skin all the way round
def skin(a,z): r=rh(a,z); return np.where(np.isnan(r),.02,r)
ls=7; rows=[]
CC=np.array([0,-.075,.885])
def press(Q,up):      # straight down onto his skin, toward the middle of his head: clean on a sloping brow where a level ray only grazes
    d=nrm(CC-Q); o=Q-d*.15; l,i_,_=HD.intersects_location(o*100,d,multiple_hits=False); q=np.full((len(Q),),np.nan); q[i_]=np.linalg.norm(l/100-CC,axis=1); q=np.array([np.nanmedian(np.take(q,np.arange(k_-2,k_+3),mode='wrap')) for k_ in range(len(q))]); m_=np.array([np.nanmax(np.take(q,np.arange(k_-1,k_+2),mode='wrap')) for k_ in range(len(q))]); q=np.maximum(GF(q,2,mode='wrap'),q*.5+m_*.5-.001); return CC-d*(q+up)[:,None]
root=R0-od*.006; foot=press(root-ot*.002,.0012); rc=np.hypot(foot[:,0],foot[:,1]-YC)
for j in range(ls): s=j/(ls-1); e=s**1.15; rows.append(root*(1-e)+foot*e+ot*(.0075*math.sin(s*math.pi))+od*(0))
lip=press(foot+ot*.0075,.0016); rows.append(lip); V=np.stack(rows,1).reshape(-1,3); Fq=quads(n,ls+1,True); fn=np.cross(V[Fq[:,1]]-V[Fq[:,0]],V[Fq[:,2]]-V[Fq[:,0]]); Fq=Fq if (fn*(V[Fq].mean(1)-cen[np.minimum(Fq[:,0]//(ls+1),n-1)])).sum()>0 else Fq[:,::-1]; add('sf_acc_goggles_skirt','acc_glass',(.85,.95,1.,.05),V,Fq,.45,.3)
# strap: a flat band from rim to rim round the back of his head, two buckles
q=np.linspace(AM*.985,TAU-AM*.985,90); aw=(q+math.pi)%TAU-math.pi; u=(q-q[0])/(q[-1]-q[0]); zs=.922+.026*np.sin(u*math.pi); H_=.0165*(1-.15*np.sin(u*math.pi)); rb=np.array([np.nanmax(rh(np.full(5,x),np.linspace(z-h,z+h,5))) for x,z,h in zip(aw,zs,H_)]); rb=np.maximum(rb,GF(rb,2)); rb=GF(rb,1.5)+.0035; en=np.minimum(u,1-u)/.06; rr_=rg(np.sign(aw)*AM,np.full(len(aw),.918))-.004; e=np.clip(1-en,0,1); e=e*e*(3-2*e); rb=rb*(1-e)+rr_*e; sec=[]
def edge(k_):
    r=rh(aw,zs+k_*H_); r=np.where(np.isnan(r),rb-.0035,r); r=GF(np.maximum(r,GF(r,2)),1.5)+.0022; r=np.maximum(r,rb-.016); return r*(1-e)+rr_*e
ER={k_:edge(k_) for k_ in(-1,-.86,0,.86,1)}
for s,d in((-1,0),(-1,.5),(-.86,1),(0,1.08),(.86,1),(1,.5),(1,0),(0,0)): sec.append(pt(aw,zs+s*H_,ER[s]+d*.0065))
V=np.stack(sec,1).reshape(-1,3); m=8; i,j=np.meshgrid(np.arange(len(q)-1),np.arange(m),indexing='ij'); A=(i*m+j).ravel(); B=A+m; C=(i*m+(j+1)%m).ravel(); E=C+m; Fq=np.vstack([np.c_[A,B,E],np.c_[A,E,C]]+[[[0,j,j+1] for j in range(1,m-1)],[[len(V)-m,len(V)-m+j+1,len(V)-m+j] for j in range(1,m-1)]]); mid=np.repeat(np.stack(sec,1).mean(1),m,0); fn=np.cross(V[Fq[:,1]]-V[Fq[:,0]],V[Fq[:,2]]-V[Fq[:,0]]); nq=2*len(A); Fq=Fq if (fn[:nq]*(V[Fq[:nq]].mean(1)-mid[Fq[:nq]].mean(1))).sum()>0 else Fq[:,::-1]; add('sf_acc_goggles_strap','acc_silicone',(.10,.14,.30,.4),V,Fq)
import bpy,bmesh
def block(c,h,bev,M_,nm,mat,col):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2); [setattr(v,'co',v.co.__class__((v.co.x*h[0],v.co.y*h[1],v.co.z*h[2]))) for v in bm.verts]; bmesh.ops.bevel(bm,geom=list(bm.edges),offset=bev,segments=3,affect='EDGES',profile=.6); bmesh.ops.triangulate(bm,faces=bm.faces); bm.verts.index_update(); V=np.array([v.co[:] for v in bm.verts])@np.asarray(M_).T+np.array(c); add(nm,mat,col,V,[[v.index for v in f.verts] for f in bm.faces]); bm.free()
for s in(-1,1): i=int(np.argmin(np.abs(aw-s*(AM+.16)))); i=min(max(i,2),len(aw)-3); ps=pt(aw[i:i+1],zs[i:i+1],rb[i]+.0065)[0]; x=nrm(pt(aw[i+1:i+2],zs[i+1:i+2],rb[i+1])[0]-pt(aw[i-1:i],zs[i-1:i],rb[i-1])[0]); o_=nrm(dirn(aw[i:i+1])[0]-x*(dirn(aw[i:i+1])[0]@x)); z_=np.cross(x,o_); block(ps,(.0125,.0055,.0215),.0035,np.stack([x,o_,z_],1),'sf_acc_goggles_buckle','acc_silicone',(1.,.66,.06,.3))
# snorkel: from the corner of his mouth, under the rim, up past his temple; a white splash cap with a yellow band
from scipy.interpolate import make_interp_spline as MS
am=math.radians(58); zm=.836; r_m=float(skin([am],[zm])[0]); p0=pt(np.array([am]),np.array([zm]),r_m-.010)[0]; d0=dirn(np.array([am]))[0]; X=np.array([p0,p0+d0*.030+[0,0,-.004],p0+d0*.056+[.004,.014,-.010],[.183,-.118,.830],[.196,-.074,.868],[.200,-.049,.930],[.198,-.030,1.000],[.188,-.014,1.075]]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]; L=MS(s,X,3)(np.linspace(0,s[-1],56)); f=np.linspace(0,1,56); rd=.0155*(1+.0*f)+.006*np.exp(-((f-.05)/.05)**2); tb=tube(L,rd,16); add('sf_acc_goggles_snorkB','acc_snork',(1.,.66,.06,.25),tb.V,tb.F)
d=nrm(L[-1]-L[-3]); x=nrm(np.cross(d,[0,1,0])); y=np.cross(d,x); c=revolve([(0,-.004),(.0205,-.004),(.0225,0),(.0225,.050),(.0210,.055),(.0155,.057),(.0140,.053),(.0135,.030),(0,.028)],20); add('sf_acc_goggles_white','acc_silicone',(.95,.96,.97,.35),c.V@np.stack([x,y,d],0)+L[-1]-d*.006,c.F)
c=revolve([(.0160,0),(.0195,.002),(.0195,.016),(.0160,.018)],20); kp=L[34]; d=nrm(L[35]-L[33]); x=nrm(np.cross(d,[0,1,0])); y=np.cross(d,x); add('sf_acc_goggles_clip','acc_silicone',(.10,.14,.30,.4),c.V@np.stack([x,y,d],0)+kp,c.F)
# the keeper: holds the snorkel to the strap
i=int(np.argmin(np.abs(aw-(AM+.02)))); q0=pt(aw[i:i+1],zs[i:i+1],rb[i]+.002)[0]; q1=L[int(np.argmin(np.abs(L[:,2]-zs[i])))]; tb=tube(np.array([q0,(q0+q1)/2,q1]),[.010,.0085,.010],10); add('sf_acc_goggles_clip','acc_silicone',(.10,.14,.30,.4),tb.V,tb.F)
# proof of fit: nothing of his face through the glass, no gap under the lip
g=next(o for o in O if o['n'].endswith('_glass')); aa=np.arctan2(g['P'][:,0],-(g['P'][:,1]-YC)); gap=np.hypot(g['P'][:,0],g['P'][:,1]-YC)-skin(aa,g['P'][:,2]); print('glass clears him by',gap.min().round(4),'to',gap.max().round(4)); print('rim stands',(r0-rc).min().round(3),(r0-rc).max().round(3)); print({o['n']:len(o['F']) for o in O})
for o in O:      # the snorkel goes on his right, the side you see when he runs
    if re.search('snorkB|white|clip',o['n']): o['P']=o['P']*[-1,1,1]; o['N']=o['N']*[-1,1,1]; o['F']=o['F'][:,::-1]
pickle.dump([(o['P'],o['N'],o['F'],o['col'][:3],o['a'],o['r']) for o in O],open('/home/claude/work/tm/view.pkl','wb')); pickle.dump(O,open('/home/claude/work/tm/mask.pkl','wb'))
