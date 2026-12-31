"""Packages, better made: cartons with soft edges and glued flaps, cans, bottles, crinkled bags, jugs, tubs, bars."""
import numpy as np, math
from meshlib import *; from meshlib import densify
import produce as PR
DIM=dict(F=(2048,4096),G=(2048,4096),P=(2560,2560),N=(2048,2560),C=(2048,2304),D=(2048,2048))
def rc(sh,x,y,w,h): return (sh,x,y,w,h)
def G(c,r,w=1,h=1): return rc('G',c*512,r*512,w*512,h*512)
def PK(i): return rc('P',(i%8)*320,(i//8)*320,320,320)
def NN(i): return rc('N',(i%4)*512,(i//4)*512,512,512)
NB=dict(bread=rc('N',0,2048,512,512),jam=rc('N',512,2048,512,512),tub=rc('N',1024,2048,512,512),eggs=rc('N',1536,2048,512,512))
def DP(i): return rc('N',(i%2)*1024,1536+(i//2)*128,1024,128)
BAG=lambda i:rc('C',(i%4)*512,(i//4)*512,512,512); MAG=lambda i:rc('C',i*256,1024,256,352); BAR=lambda i:rc('C',(i%4)*512,1376+(i//4)*96,512,96); GUM=lambda i:rc('C',i*341,1568,341,228); RAIL=rc('C',0,2180,2048,64)
UI=rc('C',0,1796,640,384); BANK=rc('C',640,1796,512,200); PIN=rc('C',1152,1796,240,384); SEVEN=rc('C',1392,1796,256,384); TOTAL=rc('C',1648,1796,400,384)
ART=dict(cereal=(G(0,5),G(1,5)),pops=(G(2,5),G(2,5)),broc=(G(3,5),G(3,6)),milk=(G(0,6),G(1,6)),pizza=(G(0,7),G(1,7)),dino=(rc('D',1024,0,1024,1024),rc('D',0,1024,1024,1024)))
SIGN=dict(oranges=G(0,3),onions=G(1,3),bananas=G(2,3),apples=G(0,4),pineapple=G(1,4),melons=G(2,4),frigid=G(3,4),tomatoes=NN(0),potatoes=NN(1),cabbage=NN(2),lemons=NN(3),nothrow=NN(4),peppers=NN(5),farms=NN(6),fresh=NN(7))
def uv(r,u,v,pad=2.):
    sh,x,y,w,h=r; W,H=DIM[sh]; return np.stack([(x+pad+np.clip(u,0,1)*(w-2*pad))/W,(y+h-pad-np.clip(v,0,1)*(h-2*pad))/H],-1)
def lay(p,r,u=None,v=None): q=p.copy(); q.UV=uv(r,p.UV[:,0] if u is None else u,p.UV[:,1] if v is None else v); return q
flat=PR.flat; D=PR.D
def paint(p,c): q=flat(p,'white'); q.C=np.broadcast_to(np.array(c,float)/.9,q.C.shape).copy() if np.ndim(c)==1 else np.asarray(c)/.9; return q
def panel(w,h,r,at=(0,0,0),M=None,sub=None,sheet_mat=None):
    """a flat printed face, up in u, facing the camera"""
    a=sub or (0,0,1,1); V=np.array([[-w/2,0,0],[w/2,0,0],[w/2,0,h],[-w/2,0,h]],float); p=Part(V,[[0,1,2],[0,2,3]],UV=uv(r,np.array([a[0],a[2],a[2],a[0]]),np.array([a[1],a[1],a[3],a[3]]))); return p.xf(M=M,t=at)
def carton(w,h,dp,front,side=None,top=None,lod=1,e=None,ssub=(0,0,1,1),fsub=(0,0,1,1),tsub=(.1,.1,.9,.9)):
    """base at 0. lod1: rounded edges and the lid's glued flap; the print wraps the edge a hair"""
    side=side or front; top=top or side; e=e if e is not None else (.05 if lod else 0); H=np.array([w/2,dp/2,h/2]); parts={}
    def face(ax,sg,r,s):
        a1,a2={1:(0,2),0:(1,2),2:(0,1)}[ax]; n=6 if lod else 2; g=np.linspace(-1,1,n)
        if lod: g=np.array([-1,-1+2*e/1,-.4,.4,1-2*e/1,1]); 
        if lod: ga=np.r_[-1,-(H[a1]-e)/H[a1],0,(H[a1]-e)/H[a1],1]; gb=np.r_[-1,-(H[a2]-e)/H[a2],0,(H[a2]-e)/H[a2],1]
        else: ga=gb=np.array([-1.,1.])
        A,B=np.meshgrid(ga,gb,indexing='ij'); q=np.zeros(A.shape+(3,)); q[...,ax]=sg*H[ax]; q[...,a1]=A*H[a1]; q[...,a2]=B*H[a2]; q=q.reshape(-1,3)
        if lod: inn=H-e; c=np.clip(q,-inn,inn); d=q-c; L=np.linalg.norm(d,axis=1,keepdims=True); q=c+np.where(L>1e-9,d/np.maximum(L,1e-9),0)*e
        uu=(A.ravel()+1)/2; vv=(B.ravel()+1)/2
        if (ax==1 and sg>0) or (ax==0 and sg<0): uu=1-uu
        F=grid_faces(len(ga),len(gb),False); N=np.cross(q[F[:,1]]-q[F[:,0]],q[F[:,2]]-q[F[:,0]]); 
        if N[:,ax].sum()*sg<0: F=F[:,::-1]
        p=Part(q,F,UV=uv(r,s[0]+(s[2]-s[0])*uu,s[1]+(s[3]-s[1])*vv)); parts.setdefault(r[0]+'_paint',[]).append(p)
    face(1,-1,front,fsub); face(0,-1,side,ssub); face(0,1,side,ssub); face(2,1,top,tsub)
    if lod: face(1,1,front,fsub)
    o={k:join(v).xf(t=(0,0,h/2)) for k,v in parts.items()}
    if lod and top is not None: fl=panel(w*.94,dp*.55,top,M=rot_x(-math.pi/2),sub=(.12,.2,.88,.7)).xf(t=(0,dp*.02-dp*.28+dp*.28,h+.008)); 
    return o
def fr(r): return -math.pi/2-2*math.pi*(.5 if r==G(0,2,2) else .25)
def can(r,R=.9,H=2.7,lod=1,soda=False,v0=.06,v1=.94,yaw=0,glass=None):
    n={2:56,1:28}.get(lod,12)
    if soda: pr=[(0,.18),(R*.6,.10),(R*.78,0),(R*.92,.04),(R,.2),(R,H-.5),(R*.95,H-.34),(R*.83,H-.16),(R*.80,H-.05),(R*.82,H),(R*.76,H),(R*.72,H-.07),(0,H-.07)]; a,b=.2,H-.5
    else: pr=[(0,.05),(R*.9,.05),(R*.98,0),(R*1.02,.05),(R*.985,.13),(R*.985,H-.13),(R*1.02,H-.05),(R*.98,H),(R*.92,H-.05),(0,H-.06)]; a,b=.13,H-.13
    if not lod: pr=[(0,0),(R,0),(R,a),(R,b)]+([(R*.82,H)] if soda else [(R,H)])+[(0,H)]
    m=revolve(pr,n); wall=revolve([(R*1.003,a),(R*1.003,(a+b)/2),(R*1.003,b)],n if lod else 14); lb=lay(wall,r,(wall.UV[:,0]*1.0)%1.0001,v0+(v1-v0)*(wall.V[:,2]-a)/(b-a)).xf(M=rot_z(fr(r)+yaw))
    fz=m.V[m.F][:,:,2].mean(1); keep=(fz<a+.001)|(fz>b-.001)|(fz<.0); m=Part(m.V,m.F[keep|((fz<a)|(fz>b))],UV=m.UV); o=[('F_metal',flat(m,'chrome')),(r[0]+('_gloss' if soda else '_paint'),lb)]
    if lod and not soda: o.append(('F_metal',flat(join([revolve([(R*x-.03,H-.055),(R*x,H-.03),(R*x+.03,H-.055)],n) for x in (.35,.55,.74)]),'steel')))
    if lod and soda: o.append(('F_metal',flat(join([box(.17,.26,.02,.01).xf(t=(0,.06,H-.04)),revolve([(.1,H-.03),(.14,H-.02),(.1,H-.02)],10).xf(t=(0,.2,0))]),'steel')))
    return D(*o)
def bottle(r,R=1.2,H=7.4,col=(.95,.55,.12),cap=(.92,.4,.12),lod=1,kind='soda',yaw=0,glass=False):
    n=26 if lod else 12; P_=dict(soda=[(0,.06),(.45,0),(.82,.06),(1,.09),(1,.36),(.985,.40),(.985,.60),(1,.64),(.93,.70),(.62,.83),(.36,.91),(.30,.925),(.30,.955)],
      glass=[(0,.02),(.86,0),(1,.03),(1,.50),(.94,.58),(.55,.70),(.36,.80),(.33,.955)],squat=[(0,.01),(.9,0),(1,.04),(1,.72),(.94,.80),(.62,.88),(.55,.90),(.55,.955)])[kind]
    a,b=dict(soda=(.38,.62),glass=(.08,.47),squat=(.10,.68))[kind]; b0=revolve(densify([(x*R,z*H) for x,z in P_],.4 if lod else 9),n,(lambda th,t,r_,z:1+.055*np.cos(5*th)*sstep(.08*H,0,z)) if kind=='soda' and lod else None); w=revolve([(R*1.02,a*H),(R*1.02,b*H)],n)
    lb=lay(w,r,None,.04+.92*(w.V[:,2]/H-a)/(b-a)).xf(M=rot_z(fr(r)+yaw)); cr=R*dict(soda=.35,glass=.36,squat=.60)[kind]; cp=revolve([(cr,.935*H),(cr*1.02,.94*H),(cr*1.02,.995*H),(cr*.9,H),(0,H)],n if lod else 8,(lambda th,t,r_,z:1+.03*np.cos(24*th)) if lod else None)
    q=paint(b0,col); z=q.V[:,2]/H; q.C*=(.72+.5*sstep(0,.5,z)*sstep(1,.6,z))[:,None]; return D(('F_gloss',q),(r[0]+'_paint',lb),('F_paint',paint(cp,cap)))
def bag(r,w=4.2,h=5.4,dp=1.7,lod=1,seed=0,cr=.05):
    """a pillow bag: crimped top and bottom, puffed belly, pulled creases running in from the corners"""
    nu,nv=(25,29) if lod else (9,9); rr=rng(seed); ph=rr.uniform(0,6.28,4)
    def f(u,v,s=-1):
        x=(u-.5)*2; y=(v-.5)*2; e=np.clip(1-np.abs(y)**5,0,1)**.7*np.clip(1-np.abs(x)**3.2,0,1)**.62; cr_=cr*(np.sin(x*11+ph[0]+y*2)*np.abs(y)**2.5+.6*np.sin((x+y*.6)*9+ph[1])*np.abs(x)+.5*np.sin((x-y*.7)*12+ph[2])*np.abs(x*y)); wd=1-.10*np.abs(np.cos(y*1.57))
        rip=.05*np.sin(u*70)*(np.abs(y)>.93); return np.stack([x*w/2*wd,s*(dp/2*e*(1+.9*cr_)+.02+rip*.5*(s<0)),v*h],-1)
    a=sheet(lambda u,v:f(u,v,-1),nu,nv); b=sheet(lambda u,v:f(u,v,1),nu,nv); b.F=b.F[:,::-1]; b.UV[:,0]=1-b.UV[:,0]; return {r[0]+'_foil':lay(join([a,b]),r)}
def jug(r,w=3.0,h=5.6,dp=2.0,col=(1,1,1),lod=1):
    n=24 if lod else 10; pr=[(0,0),(.92,0),(1,.05),(1,.62),(.9,.74),(.55,.86),(.27,.92),(.27,.95)]; sq=lambda th,t,R,z:(np.abs(np.cos(th))**4+np.abs(np.sin(th))**4)**-.25; b=revolve(densify([(a*w/2,z*h) for a,z in pr],.6 if lod else 9),n,sq).xf(s=(1,dp/w,1)); o=[('F_paint',paint(b,col)),(r[0]+'_paint',panel(w*.80,h*.50,r,(-.0,-dp/2*1.012,h*.08))),('F_paint',paint(revolve([(w*.16,h*.93),(w*.16,h),(0,h)],12),(.2,.42,.84)))]
    if lod: o.append(('F_paint',paint(tube([[w*.18,0,h*.88],[w*.42,0,h*.90],[w*.46,0,h*.72],[w*.44,0,h*.6]],.16,8),col)))
    return D(*o)
def milk(lod=1,w=2.5,h=5.3):
    a,s=ART['milk']; o=carton(w,h,w,a,s,G(2,6),lod); r=1.1; V=[]; q=[]
    for sg in (-1,1): p=Part(np.array([[-w/2,sg*w/2,h],[w/2,sg*w/2,h],[w/2,0,h+r],[-w/2,0,h+r]]),[[0,1,2],[0,2,3]] if sg<0 else [[0,2,1],[0,3,2]],UV=uv(G(2,6),np.array([0,1,1,0]) if sg<0 else np.array([1,0,0,1]),np.array([.35,.35,1,1]))); q.append(p)
    for sx in (-1,1): q.append(Part(np.array([[sx*w/2,-w/2,h],[sx*w/2,w/2,h],[sx*w/2*.9,0,h+r*.92]]),[[0,1,2]] if sx>0 else [[0,2,1]],UV=uv(G(2,6),np.array([.3,.7,.5]),np.array([.02,.02,.1]))))
    return D(*o.items(),('G_paint',join(q)),('F_paint',paint(box(w/2,.05,.22,.02).xf(t=(0,0,h+r+.18)),(.95,.95,.94))),('F_paint',paint(revolve([(.38,0),(.38,.26),(.32,.3),(0,.3)],16 if lod else 8).xf(M=rot_x(.85),t=(.4,-.62,h+.5)),(.13,.33,.75))))
def tub(r,R=1.5,H=2.5,lod=1,lid=(.93,.42,.1)):
    n=30 if lod else 14; w=revolve([(R*.88,.05),(R*.98,H*.80)],n); return D((r[0]+'_paint',lay(w,r).xf(M=rot_z(fr(r)))),('F_paint',paint(revolve([(R*1.03,H*.78),(R*1.05,H*.80),(R*1.05,H*.97),(R*1.0,H),(R*.9,H*.97),(0,H*.97)],n),lid)),('F_paint',paint(revolve([(0,0),(R*.86,0),(R*.88,.06)],n),(.9,.9,.88))))
def jar(lod=1):
    r=NB['jam']; n=32 if lod else 14; g=revolve(densify([(0,.04),(.86,0),(1.05,.12),(1.08,.4),(1.08,1.95),(.98,2.25),(.84,2.34)],.2),n); lb=lay(revolve([(1.092,.42),(1.092,1.9)],n),r).xf(M=rot_z(fr(r))); ld=revolve([(.86,2.34),(.96,2.36),(.97,2.44),(.97,2.88),(.90,2.96),(.80,2.94),(0,2.96)],n,lambda th,t,R,z:1+.012*np.cos(30*th)*(z<2.9)); return D(('F_gloss',paint(g,(.55,.045,.06))),('N_paint',lb),('F_metal',flat(ld,'brass')))
def bread(lod=1):
    nu,nv=(54,30) if lod else (14,10)
    def f(u,v): a=v*2*np.pi; cs=np.cos(a); sn=np.sin(a); top=sn>0; r_=np.where(top,1+.17*np.abs(sn)**.5,1/np.maximum(np.maximum(np.abs(cs),np.abs(sn)),.72)); e=np.sqrt(np.clip(np.minimum(np.minimum(u,1-u)*7,1),0,1))*.94+.04; sl=1-.022*np.abs(np.sin(u*np.pi*15))**6*top; w=1+.012*np.sin(u*38+v*21); return np.stack([(u-.5)*6.4,cs*r_*1.5*e*sl*w,1.33+sn*r_*1.28*e*sl*w],-1)
    p=sheet(f,nu,nv); v=p.UV[:,1]; q=lay(p,NB['bread'],p.UV[:,0],np.where(v<.5,.98-(v*2)*.0-np.abs(v-.75)*0,0)+0); side=np.abs(((v+.25)%1)*2-1); q=lay(p,NB['bread'],p.UV[:,0],1-side); return D(('N_foil',q),('F_foil',paint(tube([[3.1,0,1.35],[3.55,0,1.42],[4.25,.1,1.6]],[.95,.2,.55],12),(.90,.86,.76))),('F_paint',paint(box(.1,.28,.28,.03).xf(t=(3.6,0,1.42)),(.86,.14,.12))))
def cheese(): 
    n=20; a=np.linspace(-.42,.42,n); R=3.9; o=[]
    def wall(p0,p1,h0=0,h1=1.9,m=14,k=8):
        def f(u,v): x=p0[0]+(p1[0]-p0[0])*u; y=p0[1]+(p1[1]-p0[1])*u; return np.stack([x,y,h0+(h1-h0)*v],-1)
        return sheet(f,m,k)
    tip=np.array([-2.0,0]); A=tip+R*np.array([math.cos(-.42),math.sin(-.42)]); B=tip+R*np.array([math.cos(.42),math.sin(.42)]); f1=wall(tip,A); f2=wall(B,tip); arc=sheet(lambda u,v:np.stack([tip[0]+R*np.cos(-.42+.84*u),R*np.sin(-.42+.84*u),1.9*v],-1),n,3); tp=Part(np.r_[[[tip[0],0,1.9]],np.c_[tip[0]+R*np.cos(a),R*np.sin(a),a*0+1.9]],[[0,i+1,i+2] for i in range(n-1)]); r=rng(4)
    ho=[]
    for (u,z,q) in ((.25,.6,.17),(.45,1.25,.26),(.68,.55,.30),(.82,1.4,.18),(.58,1.62,.10),(.35,1.5,.12),(.9,.7,.13)): 
        p=tip+(A-tip)*u; nn=np.array([math.sin(-.42),-math.cos(-.42)]); h=revolve([(q,0),(q*.92,-.03),(q*.6,-.1),(0,-.14)],16); M=np.array([[math.cos(-.42),0,nn[0]],[math.sin(-.42),0,nn[1]],[0,1,0.]]); ho.append(paint(h.xf(M=M,t=(p[0]+nn[0]*.012,p[1]+nn[1]*.012,z)),(.80,.55,.13)))
    return D(('F_wax2',paint(join([f1,f2,tp]),(.98,.80,.30))),('F_wax2',join(ho)),('F_paint',paint(arc,(.80,.16,.10))))
def eggs(lod=1):
    L,W=7.6,2.6
    def tray(u,v): cu=np.abs(np.sin(u*np.pi*6))**.8*np.abs(np.sin(v*np.pi*2))**.8; e=np.minimum(np.minimum(u,1-u)*40,1)*np.minimum(np.minimum(v,1-v)*14,1); return np.stack([(u-.5)*L,(v-.5)*W,1.22-1.0*cu*e],-1)
    pulp=(.62,.61,.57); o=[('F_matte',paint(sheet(tray,61,21,double=True),pulp))]
    for sg in (-1,1): o.append(('F_matte',paint(sheet(lambda u,v:np.stack([(u-.5)*L,sg*(W/2-.10*(1-v)+.10*np.abs(np.sin(u*np.pi*6))*(1-v)),v*1.24],-1),49,4,double=True),pulp)))
    r=rng(3); t=np.linspace(0,np.pi,14); egg=revolve(np.c_[.56*np.sin(t)*(1-.10*-np.cos(t)),.66-.66*np.cos(t)],18)
    for i in range(6):
        for j in range(2): o.append(('F_skin',paint(egg.xf(M=euler(0,r.uniform(-.1,.1),r.uniform(-.1,.1)),t=((i+.5)/6*L-L/2,(j+.5)/2*W-W/2,.42)),np.array([(.93,.90,.84),(.80,.60,.42),(.88,.74,.58)][int(r.integers(3))]))))
    def lid(u,v): d=np.abs(np.sin(u*np.pi*6))**.7*np.abs(np.sin(v*np.pi*2))**.7*.42; e=np.minimum(np.minimum(u,1-u)*26,1)*np.minimum(np.minimum(v,1-v)*10,1); return np.stack([(u-.5)*L,(v-.5)*W,(.5+d)*np.maximum(e,0)**.5],-1)
    l=sheet(lid,49,17,double=True); q=lay(l,NB['eggs'],l.u,1-l.v).xf(M=rot_x(-1.9)); q.V[:,2]*=1; mn=q.V[:,2].min(); q.V+=[0,W/2+.55,1.2-mn]; o.append(('N_paint',q)); return D(*o)
def bar(i,w=4.4,h=.95,dp=.6):
    r=BAR(i); 
    def f(u,v): x=(u-.5)*2;y=(v-.5)*2; e=np.where(np.abs(x)>.88,.10,1)*np.clip(1-np.abs(y)**6,0,1)**.5; return np.stack([x*w/2,-dp*e*(1+.05*np.sin(x*17+i)),(v)*h],-1)
    return {'C_foil':lay(sheet(f,21,7),r)}
def gum(i,w=2.0,h=1.34,dp=.5): return carton(w,h,dp,GUM(i),GUM(i),GUM(i),1,.07,ssub=(.02,.1,.1,.9),tsub=(.1,.02,.9,.12))
def mag(i,w=3.6,h=4.95): 
    p=sheet(lambda u,v:np.stack([(u-.5)*w,-.07-.05*np.sin(u*np.pi),v*h],-1),7,2); s=box(w/2,.06,h/2).xf(t=(0,0,h/2)); return D(('C_gloss',lay(p,MAG(i))),('F_matte',paint(s,(.93,.92,.88))))
def egg_far(): pass
