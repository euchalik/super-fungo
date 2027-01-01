"""the grove's things: the light bird (a sculpture in lamps, like the ones at the zoo), fireflies, star lanterns, cafe bulbs on their sockets, plug and outlet, what the ants carry. -> work/sl/parts.pkl"""
import sys,pickle,math,numpy as np
sys.path.insert(0,'/home/claude/super-fungo/tools/carousel'); sys.path.insert(0,'/home/claude/super-fungo/tools/feast2')
from machine import K,lathe,box,nr; from sdf import solid,smin,smax; from scipy.spatial import cKDTree
O='/home/claude/work/sl/'; TAU=2*math.pi; r=np.random.default_rng(8); D={}
ell=lambda p,c,R:(lambda q:(np.linalg.norm(q,axis=-1)-1)*min(R))((p-np.array(c,float))/np.array(R,float))
def cone(p,a,b,ra,rb): a=np.array(a,float); b=np.array(b,float); v=b-a; t=np.clip(((p-a)@v)/(v@v),0,1); return np.linalg.norm(p-a-t[...,None]*v,axis=-1)-(ra+(rb-ra)*t)
def chain(p,P,k=.12):
    d=None
    for a,b in zip(P[:-1],P[1:]): e=cone(p,a[:3],b[:3],a[3],b[3]); d=e if d is None else smin(d,e,k)
    return d
def spread(P,N,gap,keep):      # lamps evenly over a surface
    o=r.permutation(len(P)); T=cKDTree(P); dead=np.zeros(len(P),bool); out=[]
    for i in o:
        if dead[i] or not keep[i]: continue
        out.append(i); dead[T.query_ball_point(P[i],gap)]=True
    return P[out]+N[out]*.05
def shine(P,N,B,h=.9):
    T=cKDTree(B); S=np.zeros(len(P))
    for i,l in enumerate(T.query_ball_point(P+N*.02,h)):
        if l: v=B[l]-P[i]; d2=(v*v).sum(1); S[i]=(np.maximum(0,.22+.78*(v@N[i])/np.sqrt(d2+1e-6))/(d2+.012)).sum()
    return S
# ---- the bird. x ahead, y away, z up; z=0 the top of its back, where he stands
def body(p):
    d=ell(p,(-.05,0,-.60),(1.62,.66,.60)); d=smin(d,chain(p,[(1.0,0,-.42,.46),(1.55,0,-.05,.34),(1.92,0,.48,.25),(2.12,0,.86,.22)],.2),.25); d=smin(d,ell(p,(2.30,0,1.02),(.40,.29,.29)),.10); d=smin(d,chain(p,[(2.58,0,1.02,.13),(2.98,0,.90,.02)]),.05)
    for i in range(7): a=(i-3)/3; d=smin(d,chain(p,[(-1.25,a*.16,-.48,.20),(-2.05,a*.62,-.30+.10*(1-a*a),.14),(-2.95,a*1.18,-.02+.26*(1-a*a),.10),(-3.35,a*1.36,.10+.30*(1-a*a),.02)]),.07)
    return d
P,N,F=solid(body,(-3.6,-1.7,-1.5),(3.2,1.7,1.6),.055,9000); ok=~((P[:,2]>-.20)&(np.abs(P[:,0])<1.35)&(N[:,2]>.6)); B=spread(P,N,.165,ok); D['bird.body']=dict(P=P,N=N,F=F,S=shine(P,N,B),B=B)
def wing(p):      # out along -y (toward us), leading edge ahead
    d=chain(p,[(.55,0,-.35,.20),(.85,-.9,-.22,.15),(.70,-1.9,-.16,.10),(.15,-2.9,-.16,.04)]); 
    for i in range(11):
        t=i/10; y=-.18-2.55*t; x0=.62+.22*math.sin(t*2.6)-.62*t**2.2; L=(1.55-.35*t) if t<.55 else 1.36+.55*(t-.55); ang=.10+1.0*t**1.5; d=smin(d,chain(p,[(x0,y,-.24,.10),(x0-L*.6*math.cos(ang),y-L*.6*math.sin(ang)*.7,-.25,.115),(x0-L*math.cos(ang),y-L*math.sin(ang)*.7,-.28,.03)]),.05)
    return d
P,N,F=solid(wing,(-1.6,-4.2,-.7),(1.3,.4,.2),.05,7000); B=spread(P,N,.17,np.abs(N[:,2])>.2); D['bird.wing']=dict(P=P,N=N,F=F,S=shine(P,N,B),B=B)
def put(o,m,P,N,F,C): o.put(m,P,N,F,C)
# ---- the firefly: he bounces on its back (z=0)
o=K(); f=lambda p:smin(smin(ell(p,(.42,0,-.26),(.36,.33,.27)),ell(p,(.80,0,-.24),(.20,.20,.18)),.08),chain(p,[(.92,.08,-.12,.03),(1.12,.16,.12,.02)]),.03); f2=lambda p:smin(f(p),chain(p,[(.92,-.08,-.12,.03),(1.12,-.16,.12,.02)]),.03)
P,N,F=solid(f2,(-.1,-.5,-.7),(1.3,.5,.3),.035,2400); o.put('dark',P,N,F,np.where((P[:,0:1]>.62),[.16,.07,.05],[.30,.10,.05]))
g=lambda p:ell(p,(-.30,0,-.30),(.60,.36,.33))-.018*np.cos(p[...,0]*19); P,N,F=solid(g,(-1.1,-.6,-.8),(.5,.6,.2),.035,2200); o.put('glow',P,N,F,(.92,1.,.42))
for s in(-1,1):
    for c in((.88,s*.16,-.18),): P,N,F=solid(lambda p:np.linalg.norm(p-np.array(c),axis=-1)-.10,np.array(c)-.15,np.array(c)+.15,.03,200); o.put('glass',P,N,F,(.95,.9,.8))
    for j,(a,l) in enumerate(((.5,1.25),(-.35,1.0))):
        n=10; t=np.linspace(0,1,n); w=np.sin(np.clip(t*1.05,0,1)*math.pi)**.6*.24; ax=np.array([math.sin(a)*-.6,s*.85,.45]); ax/=np.linalg.norm(ax); sd=nr(np.cross(ax,[0,0,1.])); c0=np.array([.42,s*.12,-.04]); L=c0+ax*(t*l)[:,None]+sd*w[:,None]; Q=c0+ax*(t*l)[:,None]-sd*w[:,None]; V=np.r_[L,Q]; f_=[[i,i+1,n+i+1] for i in range(n-1)]+[[i,n+i+1,n+i] for i in range(n-1)]; o.put('wing',V,np.tile(np.cross(ax,sd),(2*n,1)),f_,(.75,.9,1.),np.c_[np.r_[t,t],np.r_[0*t,0*t+1]])
D['fly']=o.done()
# ---- a star lantern: folded paper points on a round heart, lit from inside
o=K(); gr=(1+5**.5)/2; I=nr(np.array([(a*1.,b*gr,0) for a in(-1,1) for b in(-1,1)]+[(0,a*1.,b*gr) for a in(-1,1) for b in(-1,1)]+[(b*gr,0,a*1.) for a in(-1,1) for b in(-1,1)])); W=nr(np.array([(a,b,c) for a in(-1,1) for b in(-1,1) for c in(-1,1)],float).tolist()+[]) if 0 else nr(np.array([(a*1.,b*1.,c*1.) for a in(-1,1) for b in(-1,1) for c in(-1,1)]))
def spike(d,L,w,col,tw=0):
    u=nr(np.cross(d,[.3,.5,.81])); v=np.cross(d,u); n=5; A=[d*.34+(u*math.cos(k/n*TAU+tw)+v*math.sin(k/n*TAU+tw))*w for k in range(n)]
    for k in range(n): q=np.array([A[k],A[(k+1)%n],d*L]); nn=nr(np.cross(q[1]-q[0],q[2]-q[0])); nn=nn if nn@(q.mean(0)-d*.3)>0 else -nn; f=[[0,1,2]] if np.cross(q[1]-q[0],q[2]-q[0])@nn>0 else [[0,2,1]]; o.put('paper',q,np.tile(nn,(3,1)),f,np.array(col)*(1-.10*(k%2)),[[0,0],[1,0],[.5,1]])
for d in I: spike(d,1.12,.235,(1.,.80,.42))
for d in W: spike(d,.86,.19,(1.,.52,.30),.6)
P,N,F=solid(lambda p:np.linalg.norm(p,axis=-1)-.36,(-.5,)*3,(.5,)*3,.07,500); o.put('paper',P,N,F,(1.,.7,.4)); lathe(o,'dark',[(.07,.98),(.07,1.30),(.03,1.34)],(0,0,0),8,(.1,.1,.1)); lathe(o,'dark',[(.018,1.3),(.018,9.)],(0,0,0),5,(.1,.1,.12)); D['star']=o.done()
# ---- a cafe bulb hanging under its cord (z=0 the cord)
o=K(); lathe(o,'dark',[(.05,.08),(.13,.05),(.15,-.05),(.15,-.30),(.13,-.34)],(0,0,0),12,(.10,.09,.08)); lathe(o,'brass',[(.115,-.33),(.125,-.37),(.110,-.40),(.125,-.43),(.105,-.46)],(0,0,0),12,(.80,.58,.28)); lathe(o,'glass',[(.10,-.45),(.14,-.52),(.27,-.66),(.33,-.82),(.31,-.97),(.20,-1.10),(.05,-1.15),(.0,-1.155)],(0,0,0),18,(1,1,1))
t=np.linspace(0,1,40); c=np.c_[.11*np.cos(t*TAU*2.5),.11*np.sin(t*TAU*2.5),-.60-.34*np.abs(np.sin(t*TAU*1.5))]; 
for a,b in zip(c[:-1],c[1:]): v=b-a; u=nr(np.cross(v,[.3,1,.2]))*.016; w_=nr(np.cross(v,u))*.016; q=np.array([a+u,a-u*.5+w_,a-u*.5-w_,b+u,b-u*.5+w_,b-u*.5-w_]); o.put('fil',q,nr(np.r_[q[:3]-a,q[3:]-b]),[[i,(i+1)%3,3+(i+1)%3] for i in range(3)]+[[i,3+(i+1)%3,3+i] for i in range(3)],(1,.8,.4))
D['cafe']=o.done()
# ---- the plug the ant pulled, and the box it belongs in (z=0 the branch)
ax=np.array([[0,0,1.],[0,1,0],[1,0,0]]); o=K(); lathe(o,'dark',[(.05,-.75),(.07,-.62),(.11,-.42),(.27,-.34),(.30,-.28),(.30,.02),(.24,.08)],(0,0,0),16,(.72,.22,.06),axis=ax)
for s in(-1,1): box(o,'brass',(.24,s*.11,0),(.18,.022,.055),None,(.90,.70,.36),.01)
D['plug']=o.done(); o=K(); box(o,'dark',(0,0,1.0),(.16,.42,.52),None,(.13,.14,.16),.06); box(o,'dark',(-.17,0,1.0),(.03,.34,.43),None,(.62,.20,.06),.02); box(o,'dark',(0,.05,.25),(.06,.09,.30),None,(.10,.10,.11),.02)
for z in(.82,1.20):
    for s in(-1,1): box(o,'dark',(-.205,s*.11,z),(.008,.03,.07),None,(.01,.01,.01),.002)
D['outlet']=o.done()
# ---- the ants' loads: a great round lamp to carry, colored ones to kick and throw
def lamp(R,col,cap=(.35,.33,.30)):
    o=K(); q=[(R*math.sin(a),-R*math.cos(a)) for a in np.linspace(.02,math.pi*.90,15)]; lathe(o,'globe',[(0.0,-R)]+q,(0,0,0),22,col); lathe(o,'brass',[(R*.33,R*.93),(R*.36,R*1.0),(R*.31,R*1.05),(R*.36,R*1.10),(R*.31,R*1.16),(R*.34,R*1.22),(R*.16,R*1.30),(.0,R*1.32)],(0,0,0),14,(.80,.62,.34)); return o.done()
q=lamp(.56,(1.,.82,.50)); 
for m in q.values(): m['P'][:,2]+=.56
D['ax_roll']=q; D['ax_berry']=lamp(.40,(1.,.20,.24)); D['ax_pea']=lamp(.30,(.30,1.,.50)); D['ax_seed']=lamp(.30,(.35,.65,1.)); D['ax_petal']=D['ax_roll']
pickle.dump(D,open(O+'parts.pkl','wb')); print({k:(len(v['F']),len(v['B'])) if 'F' in v else sum(len(m['F']) for m in v.values()) for k,v in D.items()})
