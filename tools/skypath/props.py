"""Things of the air, modeled: the striped balloon he lassos, the kite and its tail of bows, a straw hat, a suitcase, a folded paper boat. -> work/sky/props.pkl. Tiles x,d,u. Each part: P N F uv, col (paint), sky (open sky traced), m kind"""
import sys,math,pickle,numpy as np,trimesh; sys.path[:0]=['/home/claude/super-fungo/tools/practice']
import os; os.chdir('/home/claude/super-fungo/tools/practice'); import rocks as RK; src=open('parts.py').read(); ns={}; exec(src[:src.index('# ---- gate:')],ns); grid,vn,tube,join=[ns[k] for k in('grid','vn','tube','join')]; ss=RK.ss; nr=RK.nr
A={}; r=np.random.default_rng(3); C=lambda h:np.array([int(h[i:i+2],16)/255 for i in(0,2,4)])**2.0
def add(n,P,F,uv,col,kind,N=None,two=False): 
    N=vn(P,F) if N is None else N; col=np.broadcast_to(col,(len(P),3)) if np.ndim(col)<2 else col; A.setdefault(n,[]).append(dict(P=P,N=N,F=F,uv=uv,col=np.array(col),m=kind))
def out(P,F,c): 
    N=vn(P,F); return (F if (N*(P-c)).sum()>0 else F[:,::-1])
# ---- the balloon (x 73, basket top -16.1, its rail is the lasso's hold: u -17..-18)
def env(U,V,R=4.35,top=9.6):
    g=24; th=V*2*np.pi; t=U; prof=np.interp(t,[0,.05,.14,.28,.45,.60,.72,.84,.93,1],[.02,.30,.58,.86,1.,.97,.84,.58,.37,.27]); from scipy.interpolate import PchipInterpolator as I; prof=I([0,.05,.14,.28,.45,.60,.72,.84,.93,1],[.01,.34,.60,.87,1.,.96,.82,.57,.37,.27])(t); z=I([0,.05,.14,.28,.45,.60,.72,.84,.93,1],[0,.012,.07,.19,.38,.56,.70,.84,.94,1])(t); b=1+.035*np.abs(np.sin(th*g/2))**.7*np.sin(np.pi*np.clip(t*1.02,0,1)); return np.stack([R*prof*b*np.cos(th),R*prof*b*np.sin(th),-top*z],-1)
bx,bu=73.,-17.9
P,F,uv=grid(env,(0,1),(0,1),34,193); F=out(P,F,np.array([0,0,-4.])); k=(np.floor(uv[:,1]*24)%4).astype(int); P2=P.copy(); pal=np.array([C('fff1d8'),C('2f9c9a'),C('fff1d8'),C('f2a53a')])
# gores: split the seams so each stripe keeps its own paint
def gore(j):
    Pg,Fg,ug=grid(lambda U,V:env(U,(j+V)/24),(0,1),(0,1),34,9); Fg=out(Pg,Fg,np.array([0,0,-4.])); c=np.broadcast_to(pal[j%4],(len(Pg),3)).copy(); band=ss(.735,.74,ug[:,0])*ss(.80,.795,ug[:,0]); c=c*(1-band[:,None])+C('1e5f74')*band[:,None]; return Pg,Fg,ug,c
for j in range(24): Pg,Fg,ug,c=gore(j); add('balloon',Pg+[bx,1.1,bu+15.1],Fg,ug,c,1)
ring=np.array([[1.17*math.cos(a),1.17*math.sin(a),0] for a in np.linspace(0,2*np.pi,25)]); P,N,F,uv=tube(ring+[bx,1.1,bu+5.45],np.full(25,.05),6,5); add('balloon',P,F,uv,C('8a5a32'),3,N)
for a in np.linspace(0,2*np.pi,9)[:-1]+.2: 
    e=np.array([bx+1.16*math.cos(a),1.1+1.16*math.sin(a),bu+5.45]); b=np.array([bx+1.55*np.sign(math.cos(a))*(abs(math.cos(a))**.5),.35+.72*np.sign(math.sin(a))*(abs(math.sin(a))**.5),bu+1.75]); P,N,F,uv=tube([e,(e+b)/2+[0,0,-.03],b],[.028]*3,5,4); add('balloon',P,F,uv,C('c9a877'),3,N)
def sq(th,a,b,p=5): c,s_=np.cos(th),np.sin(th); k=(np.abs(c)**p+np.abs(s_)**p)**(-1/p); return a*k*c,b*k*s_
def bas(U,V): x,y=sq(V*2*np.pi,1.62+.16*U,.74+.10*U); w=1+.0*U; return np.stack([x+bx,y+.35,bu+1.72*U],-1)
P,F,uv=grid(bas,(0,1),(0,1),26,121); F=out(P,F,np.array([bx,.35,bu+.9])); add('balloon',P,F,uv*[1,1],C('c98d4e'),2)
def ins(U,V): x,y=sq(V*2*np.pi,1.68-.05*U,.74-.03*U); return np.stack([x+bx,y+.35,bu+1.72-1.3*U],-1)
P,F,uv=grid(ins,(0,1),(0,1),6,61); F=out(P,F,np.array([bx,.35,bu+.9]))[:,::-1]; add('balloon',P,F,uv,C('7a4d26'),2)
P,F,uv=grid(lambda U,V:np.stack([sq(V*2*np.pi,1.63*U,.75*U)[0]+bx,sq(V*2*np.pi,1.63*U,.75*U)[1]+.35,bu+.01+0*U],-1),(0.001,1),(0,1),4,61); F=F if vn(P,F)[:,2].mean()<0 else F[:,::-1]; add('balloon',P,F,uv,C('7a4d26'),2)
for z,w_,q in((1.74,.115,C('7b4526')),(.05,.10,C('7b4526')),(.92,.05,C('9a5f34'))): 
    x,y=sq(np.linspace(0,2*np.pi,49),1.64+.16*z/1.72,.76+.10*z/1.72); P,N,F,uv=tube(np.c_[x+bx,y+.35,np.full(49,bu+z)],np.full(49,w_),8,3); add('balloon',P,F,uv,q,3,N)
for X in(-1.25,-.1,1.15): 
    P,F,uv=grid(lambda U,V:np.stack([X+.24*np.sin(np.pi*U)**.45*(1-.25*(1-U))*np.cos(2*np.pi*V)+bx,-.62+.20*np.sin(np.pi*U)**.45*np.sin(2*np.pi*V),bu+.15+.78*U],-1),(0,1),(0,1),12,17); add('balloon',P,out(P,F,np.array([X+bx,-.62,bu+.5])),uv,C('e9d9b8'),1); P,N,F,uv=tube([[X+bx,-.62,bu+.9],[X+bx,-.60,bu+1.3],[X+bx,-.52,bu+1.72]],[.03]*3,5,6); add('balloon',P,F,uv,C('c9a877'),3,N)
P,N,F,uv=tube([[bx-1.5,-.1,bu+.1],[71.2,.2,-19.4],[69.8,.5,-20.9],[68.3,.8,-22.2]],[.035]*4,6,5); add('balloon',P,F,uv,C('d9bd8d'),3,N)
# ---- the kite, and its tail (x 54.5, u -34..-22.3): a two-strand cord, tied with bows
t=np.linspace(0,1,60); u=-34.1+12.2*t; cen=lambda s_:np.c_[54.5+.05*np.sin(s_*9),0*s_-.02+.04*np.cos(s_*11),-34.1+12.2*s_]
for ph in(0,np.pi): q=cen(np.linspace(0,1,150)); w=np.linspace(0,1,150)*150+ph; P,N,F,uv=tube(q+np.c_[.060*np.cos(w),.060*np.sin(w),0*w],np.full(150,.072),7,14); add('kite',P,F,uv,C('f3e3c2'),3,N)
K=np.array([53.9,1.1,-19.0]); ax=nr(np.array([.34,.25,1.])); wx=nr(np.cross(ax,np.array([.18,-1.,.25]))); fx=np.cross(wx,ax); H,Wd=2.5,1.75
def panel(s1,s2,c):
    def f(U,V): 
        y=(1-U)*(H*.72 if s2>0 else -H*1.15)+0*V; x=s1*Wd*V*U; y=(1-U)*(H*.72 if s2>0 else -H*1.15); b=.30*np.sin(np.pi*V*.5)**2*U-.20*U*(1-U); return K+np.einsum('...,k->...k',x,wx)+np.einsum('...,k->...k',y,ax)-np.einsum('...,k->...k',b-.25*np.abs(x)/Wd,-fx)*.9
    P,F,uv=grid(f,(0,1),(0,1),14,10); F=F if vn(P,F)[:,1].mean()<0 else F[:,::-1]; add('kite',P,F,uv,c,1)
panel(-1,1,C('ffcf4d')); panel(1,1,C('2f9c9a')); panel(-1,-1,C('2f9c9a')); panel(1,-1,C('fff1d8'))
a=K+ax*H*.72; b=K-ax*H*1.15; P,N,F,uv=tube([a,K+fx*-.10,b],[.045,.05,.04],6,8); add('kite',P,F,uv,C('8a5a32'),3,N); l,m_=K-wx*Wd,K+wx*Wd; P,N,F,uv=tube([l+fx*.0,K+(-fx)*-.02,m_],[.035,.045,.035],6,8); add('kite',P,F,uv,C('8a5a32'),3,N)
P,N,F,uv=tube([b,b*.5+np.array([54.5,0,-22.0])*.5+[.25,0,-.1],[54.5,0,-22.0]],[.06,.07,.09],6,10); add('kite',P,F,uv,C('f3e3c2'),3,N)
P,N,F,uv=tube([K+[0,-.3,0],[58,2.,-13.],[65,6,-4.],[75,12,6.]],[.020]*4,4,2); add('kite',P,F,uv,C('fff7e6'),3,N)
bc=[C('ffcf4d'),C('2f9c9a'),C('f58fa6'),C('fff1d8'),C('7c8fe0')]
for j in range(8):
    c=cen(np.array([.07+.122*j]))[0]; w=.62-.02*j; a_=r.uniform(-.3,.3)
    for s_ in(-1,1):
        def f(U,V): x=s_*w*U; h=.34*(np.sin(np.pi*np.clip(U,0,1)*.62)**.8+.10); z=h*V*(1-.06*np.cos(V*9)); y=-.10-.14*np.sin(np.pi*U)+.05*np.sin(V*7+U*4); return np.stack([x,y,z+a_*x*.5],-1)+c
        P,F,uv=grid(f,(0,1),(-1,1),11,11); add('kite',P,F if vn(P,F)[:,1].mean()<0 else F[:,::-1],uv,bc[j%5],1)
        def f2(U,V): return np.stack([s_*(.06+.20*U)+.12*V*(.5+U),-.13+.05*np.sin(U*4+V),-.08-.52*U+.06*V*V],-1)+c
        P,F,uv=grid(f2,(0,1),(-1,1),8,5); add('kite',P,F if vn(P,F)[:,1].mean()<0 else F[:,::-1],uv,bc[j%5]*.9,1)
    P,F,uv=grid(lambda U,V:np.stack([.15*np.sin(np.pi*U)*np.cos(2*np.pi*V),-.12+.12*np.sin(np.pi*U)*np.sin(2*np.pi*V),.17*-np.cos(np.pi*U)],-1)+c,(0.02,.98),(0,1),9,13); add('kite',P,out(P,F,c+[0,-.12,0]),uv,bc[j%5]*.8,1)
# ---- floats, water at 0
def lathe(pr,n=61): pr=np.array(pr); from scipy.interpolate import CubicSpline as CS; t=np.r_[0,np.cumsum(np.hypot(*np.diff(pr,axis=0).T))]; t/=t[-1]; c=CS(t,pr); return grid(lambda U,V:np.stack([c(U)[...,0]*np.cos(2*np.pi*V),c(U)[...,0]*np.sin(2*np.pi*V)*.92,c(U)[...,1]+.035*np.sin(4*np.pi*V+1)*np.clip(c(U)[...,0]-.8,0,1)*2],-1),(0,1),(0,1),44,n)
P,F,uv=lathe([(.005,.34),(.35,.345),(.62,.325),(.76,.24),(.80,.10),(.86,.03),(1.05,.03),(1.28,.07),(1.44,.14),(1.47,.12),(1.44,.085),(1.25,.0),(1.0,-.06),(.6,-.10),(.005,-.11)]); add('hat',P,out(P,F,np.array([0,0,.05])) if True else F,uv,C('e8c47e'),4)
P,F,uv=grid(lambda U,V:np.stack([(.795+.03*np.sin(np.pi*U))*np.cos(2*np.pi*V),(.795+.03*np.sin(np.pi*U))*.92*np.sin(2*np.pi*V),.075+.13*U],-1),(0,1),(0,1),5,61); add('hat',P,out(P,F,np.array([0,0,.1])),uv,C('2f9c9a'),1)
def rbox(hx,hy,z0,z1,rd,n=10):
    big=hx>.5; gm,gn=(33,73) if big else (13,29)
    import trimesh.creation as tc; b=tc.box([2*hx,2*hy,z1-z0]); 
    def f(U,V): th=U*np.pi-np.pi/2; ph=V*2*np.pi; d=np.stack([np.cos(th)*np.cos(ph),np.cos(th)*np.sin(ph),np.sin(th)],-1); e=np.sign(d)*np.abs(d)**.28; e=e/np.maximum(np.abs(e).max(-1,keepdims=True),1e-6); q=e*np.array([hx,hy,(z1-z0)/2]); core=np.array([hx-rd,hy-rd,(z1-z0)/2-rd]); c=np.clip(q,-core,core); v=q-c; L_=np.linalg.norm(v,axis=-1,keepdims=True); return c+v/np.maximum(L_,1e-6)*np.minimum(L_,rd)+np.array([0,0,(z0+z1)/2])
    return grid(f,(0.001,.999),(0,1),gm,gn)
P,F,uv=rbox(1.34,.86,-.24,.335,.10); add('case',P,out(P,F,np.array([0,0,.05])),np.c_[P[:,0]*.3+.5,P[:,1]*.3+P[:,2]*.3+.5],C('a5612f'),5)
for X in(-.78,.78): P,F,uv=rbox(.10,.885,-.262,.358,.10); add('case',P+[X,0,0],out(P,F,np.array([0,0,.05])),uv,C('5d3018'),5)
for X in(-.78,.78): P,F,uv=rbox(.13,.03,.02,.19,.03); add('case',P+[X,-.90,0],out(P,F,np.array([0,0,.1])),uv,C('e5b457'),6)
for X in(-1.27,1.27):
    for Y in(-.79,.79): P,F,uv=rbox(.12,.12,-.265,.36,.08); add('case',P+[X,Y,0],out(P,F,np.array([0,0,.05])),uv,C('6b3a1e'),5)
P,N,F,uv=tube([[-.30,-.88,.12],[-.24,-1.03,.13],[0,-1.07,.13],[.24,-1.03,.13],[.30,-.88,.12]],[.045]*5,8,14); add('case',P,F,uv,C('5d3018'),5,N)
for (X,Y,a_,w,h,c) in[(-.25,.1,.3,.30,.20,'f4ead2'),(.33,-.25,-.2,.22,.22,'2f9c9a'),(.05,.48,.1,.26,.15,'f2a53a')]:
    P,F,uv=grid(lambda U,V:np.stack([X+(U*w)*math.cos(a_)-(V*h)*math.sin(a_),Y+(U*w)*math.sin(a_)+(V*h)*math.cos(a_),.341+0*U],-1),(-1,1),(-1,1),5,5); add('case',P,F if vn(P,F)[:,2].mean()>0 else F[:,::-1],uv,C(c),1)
# the paper boat: real folds: a hull of two creased sides, the peak between them
def quad(a,b,c,d,n=9): a,b,c,d=map(np.array,(a,b,c,d)); return grid(lambda U,V:(a*(1-U)[...,None]+b*U[...,None])*(1-V)[...,None]+(d*(1-U)[...,None]+c*U[...,None])*V[...,None]+np.stack([0*U,.03*np.sin(np.pi*U)*np.sin(np.pi*V),0*U],-1),(0,1),(0,1),n,n)
pc=C('fbf6ea'); E0,E1=(-1.62,0,.62),(1.62,0,.62); k0,k1=(-.92,0,-.20),(.92,0,-.20)
for s_ in(-1,1):
    mL,mR=(-.72,s_*.60,.34),(.72,s_*.60,.34)
    for q in((k0,k1,mR,mL),(k0,mL,E0,E0),(k1,E1,mR,mR)): P,F,uv=quad(*q); c0=np.array([0,0,.3]); add('boat',P,out(P,F,c0),uv,pc,7); P=P*[.985,.93,1]+[0,0,.004]; add('boat',P,out(P,F,c0)[:,::-1],uv,pc*.93,7)
for s_ in(-1,1): P,F,uv=quad((-.80,.34+s_*.24,.10),(.80,.34+s_*.24,.10),(.02,.34,1.62),(-.02,.34,1.62)); add('boat',P,out(P,F,np.array([0,.34,.5])),uv,pc,7)
P,F,uv=quad((-1.2,-.34,.24),(1.2,-.34,.24),(1.2,.34,.24),(-1.2,.34,.24)); P[:,0]*=1-.0*P[:,1]; add('boat',P*[.72,1,1],F if vn(P,F)[:,2].mean()>0 else F[:,::-1],uv,pc*.9,7)
for n,L in A.items():
    V=np.vstack([a['P'] for a in L]); o=0; Fq=[]
    for a in L: Fq.append(a['F']+o); o+=len(a['P'])
    M=trimesh.Trimesh(V*10,np.vstack(Fq),process=False); tot=0
    for a in L: a['sky'],a['sun']=RK.sky(a['P'],a['N'],M,20); tot+=len(a['F'])
    print(n,len(L),tot,V.min(0).round(1),V.max(0).round(1),flush=True)
pickle.dump(A,open('/home/claude/work/sky/props.pkl','wb'))
