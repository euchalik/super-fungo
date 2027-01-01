"""THE CRAB CLUB's new kit (v1285, Eric: "improve ... the nighttime dance party"): bamboo booth and decks, a neon sign, tiki torches down the whole beach, strung bulbs on real wire, paper lanterns, a mirror ball of real tiles. Old beach frame: x, d (away), z up. -> work/bc/party.pkl + party.json"""
import sys,json,pickle; sys.path.insert(0,'/home/claude/super-fungo/tools/oasis'); from palm import *; import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector as RMI
W='/home/claude/work/bc/'; ME=json.load(open(W+'meas.json')); HX=np.array([h[0] for h in ME['H']]); HD=[-6,-3,0,3,5,7,9,12]; HZ=np.array([h[1:] for h in ME['H']])
def H(x,d): r=[np.interp(x,HX,HZ[:,j]) for j in range(8)]; return float(np.interp(d,HD,r))
O={}; J={}
def add(m,V,F,C,UV=None,N=None):
    V=np.asarray(V,float); F=np.asarray(F,int); C=np.asarray(C,float); C=np.tile(C,(len(V),1)) if C.ndim==1 else C; N=smooth_normals(V,F) if N is None else N; O.setdefault(m,[]).append(dict(P=V,F=F,C=C,N=N,UV=np.zeros((len(V),2)) if UV is None else np.asarray(UV,float)))
def box(m,c,h,col,M=None,bev=.06):
    """a box with soft edges, each corner its own flat-ish light"""
    h=np.array(h,float); b=min(bev,h.min()*.45); V=[];N=[];F=[]
    for ax in range(3):
        for s in(-1,1):
            u,v=[(1,2),(2,0),(0,1)][ax]; k=len(V)
            for a,e in((-1,-1),(1,-1),(1,1),(-1,1)): p=np.zeros(3); p[ax]=s*h[ax]; p[u]=a*(h[u]-b); p[v]=e*(h[v]-b); V.append(p); n=np.zeros(3); n[ax]=s; n[u]=a*.18; n[v]=e*.18; N.append(n)
            F+=[[k,k+1,k+2],[k,k+2,k+3]] if s>0 else [[k,k+2,k+1],[k,k+3,k+2]]
    V=np.array(V); N=nrm(np.array(N)); idx=lambda ax,s,a,e:(ax*2+(s>0))*4+{(-1,-1):0,(1,-1):1,(1,1):2,(-1,1):3}[(a,e)]
    def at(q,ax): u,v=[(1,2),(2,0),(0,1)][ax]; return idx(ax,q[ax],q[u],q[v])
    for ax in range(3):      # the rounded edges and corners
        u,v=[(1,2),(2,0),(0,1)][ax]
        for su in(-1,1):
            for sv in(-1,1): q=np.zeros(3,int); q[u]=su; q[v]=sv; q0=q.copy(); q0[ax]=-1; q1=q.copy(); q1[ax]=1; a,b_,c_,d_=at(q0,u),at(q1,u),at(q1,v),at(q0,v); f=[[a,b_,c_],[a,c_,d_]]; n=np.cross(V[b_]-V[a],V[c_]-V[a]); F+=f if n@q>0 else [t[::-1] for t in f]
    for sx in(-1,1):
        for sy in(-1,1):
            for sz in(-1,1): q=np.array([sx,sy,sz]); a,b_,c_=at(q,0),at(q,1),at(q,2); n=np.cross(V[b_]-V[a],V[c_]-V[a]); F+=[[a,b_,c_]] if n@q>0 else [[a,c_,b_]]
    if M is not None: V=V@np.asarray(M).T; N=N@np.asarray(M).T
    add(m,V+np.array(c,float),F,col,None,N)
def tb(m,P,r,col,n=10): t=tube(np.asarray(P,float),r if np.ndim(r) else np.full(len(P),r),n); add(m,t.V,t.F,col); return t
def rev(m,pts,n,c,col,M=None): r=revolve(pts,n); V=r.V if M is None else r.V@np.asarray(M).T; add(m,V+np.array(c,float),r.F,col)
BAM=np.array([.74,.56,.30]); BAMD=np.array([.52,.36,.17])
def bamboo(a,b,r,sd=0,col=BAM,m='wood',n=10):
    a=np.array(a,float); b=np.array(b,float); L=np.linalg.norm(b-a); q=rnd(sd); z=[];R_=[];C=[]; s=0; c=col*q.uniform(.82,1.12)
    while s<L:      # a joint every so often: a raised ring, darker below it
        e=min(L,s+r*q.uniform(5.5,8.)); 
        for t,k,g in((0,1.13,.62),(.05*(e-s),.99,.86),(.5*(e-s),.965,1.06),(.94*(e-s),1.0,.95)): z.append(s+t); R_.append(r*k); C.append(c*g)
        s=e
    z.append(L); R_.append(r*1.05); C.append(c*.8); P=a+(b-a)/L*np.array(z)[:,None]; t=tube(P,np.array(R_),n); CC=np.repeat(np.array(C),n,0); CC=np.vstack([CC,np.tile(C[-1],(len(t.V)-len(CC),1))]) if len(t.V)>len(CC) else CC[:len(t.V)]; add(m,t.V,t.F,CC)
def lash(c,ax,r,w=.14): ax=nrm(np.array(ax,float)); s=nrm(np.cross(ax,[.3,.1,1.])); u=np.cross(ax,s); [tb('wood',[np.array(c)+ax*(k-1)*w*.9+(s*math.cos(a)+u*math.sin(a))*r for a in np.linspace(0,TAU,13)],w*.55,(.55,.42,.24),6) for k in range(3)]
def blades(c,out,L,k,sd,col=(.66,.50,.26),w=.10,spread=.9):      # dry grass hanging from a line
    r=rnd(sd); V=[];F=[];C=[]
    for i in range(k): u=r.uniform(-1,1); l=L*r.uniform(.6,1.1); p=np.array(c)+np.array([u*spread,0,0]); o=np.array(out)*r.uniform(.05,.30); b=len(V); ww=w*r.uniform(.6,1.2); g=np.array(col)*r.uniform(.6,1.25); V+=[p+[-ww,0,0],p+[ww,0,0],p+[ww*.8+r.uniform(-.1,.1),0,-l*.6]+o*.6,p+[-ww*.8,0,-l*.6]+o*.6,p+[r.uniform(-.15,.15),0,-l]+o]; F+=[[b,b+1,b+2],[b,b+2,b+3],[b+3,b+2,b+4]]; C+=[g*.75,g*.75,g,g,g*1.15]
    V=np.array(V); F=np.array(F); fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])@np.array(out,float); F[fn<0]=F[fn<0][:,::-1]; N=np.tile(nrm(np.array(out,float)+[0,0,.35]),(len(V),1)); add('leaf',V,F,np.clip(np.array(C),0,1),None,N)
# ---- the booth, behind the floor
X0=158.5; top=-40.35; g=-43.9
box('wood',(X0,8.5,-43.15),(5.6,2.6,.45),(.50,.34,.18))
for i in range(23): x=X0-5.5+i*.5; box('wood',(x,8.5,-42.66),(.235,2.62,.08),np.array([.58,.40,.22])*rnd(i).uniform(.8,1.15),None,.03)
for i in range(26): x=X0-4.55+i*.364; bamboo((x,5.95+.0*abs(i-12.5),-43.75),(x,5.95,top-.1),.19,i)
for s in(-1,1):
    for i in range(6): bamboo((X0+s*4.62,6.15+i*.36,-43.75),(X0+s*4.62,6.15+i*.36,top-.1),.19,60+i+s*9)
for z in(-43.3,-41.05): bamboo((X0-4.9,5.70,z),(X0+4.9,5.70,z),.16,int(-z*7),BAMD)
for s in(-1,0,1): [lash((X0+s*4.3,5.72,z),(1,0,0),.21,.10) for z in(-43.3,-41.05)]
for i in range(4): box('wood',(X0,6.15+i*.62,top+.06),(5.05,.29,.10),np.array([.62,.42,.22])*rnd(90+i).uniform(.85,1.12),None,.04)
for i in range(9): blades((X0-4.45+i*1.11,5.66,top-.05),(0,-1,0),.95,26,200+i,spread=.62)
tb('glow',[(X0-5.05,5.80,top+.16),(X0+5.05,5.80,top+.16)],.055,(1.,.35,.75),8)
# decks and mixer, tipped toward you
t=math.radians(24); M=np.array([[1,0,0],[0,math.cos(t),-math.sin(t)],[0,math.sin(t),math.cos(t)]])
for s in(-1,1):
    c=np.array([X0+s*2.35,6.95,top+.58]); box('gear',c,(1.35,1.15,.16),(.055,.055,.065),M,.07); box('gear',c+M@[0,0,-.24],(1.2,1.0,.10),(.03,.03,.035),M)
    V=[];F=[];C=[]; n=48; rr=[0,.14,.16,.40,.42,.95,1.0,1.02]; cc=[(.9,.9,.9),(.9,.9,.9),(1.,.36,.20) if s<0 else (.25,.85,1.),(1.,.36,.20) if s<0 else (.25,.85,1.),(.03,.03,.035),(.045,.045,.05),(.05,.05,.055),(.45,.45,.48)]
    for k,(r_,q) in enumerate(zip(rr,cc)):
        for a in range(n): V.append(np.array([r_*math.cos(a/n*TAU),r_*math.sin(a/n*TAU),-(.05 if k==7 else 0)])); C.append(q)
    for k in range(len(rr)-1):
        for a in range(n): i,j=k*n+a,k*n+(a+1)%n; F+=[[i,i+n,j+n],[i,j+n,j]]
    add('disc%d'%(s>0),V,F,np.array(C)); J['disc%d'%(s>0)]=(c+M@[0,0,.215]).tolist()
    p0=c+M@[1.08,.72,.2]; tb('gear',[p0,p0+M@[0,0,.16],c+M@[.98,.0,.34],c+M@[.60,-.52,.27]],[.10,.06,.045,.05],(.72,.73,.76),8); rev('gear',[(0,0),(.16,0),(.16,.10),(0,.10)],14,p0,(.6,.6,.64),M)
c=np.array([X0,6.95,top+.58]); box('gear',c,(.78,1.15,.20),(.06,.06,.07),M,.07)
for i in range(4):
    for k in range(3): rev('gear',[(0,0),(.085,0),(.075,.10),(0,.11)],10,c+M@[-.48+i*.32,.85-k*.28,.19],[(.85,.3,.25),(.3,.7,.9),(.9,.8,.3)][k],M)
    box('gear',c+M@[-.48+i*.32,-.25-.12*((i*7)%3),.24],(.07,.10,.05),(.85,.85,.88),M,.02); box('gear',c+M@[-.48+i*.32,-.40,.205],(.015,.42,.005),(.01,.01,.01),M,.002)
for s in(-1,1): box('glow',c+M@[s*.66,.35,.205],(.035,.55,.012),(.3,1.,.55),M,.01)
# a few coconuts to drink on the bar
for x in(-4.35,4.2): rev('wood',[(0,0),(.26,.03),(.40,.22),(.42,.44),(.34,.66),(.30,.70),(.26,.66),(0,.60)],16,(X0+x,6.5,top+.14),(.40,.24,.13)); tb('gear',[(X0+x,6.45,top+.7),(X0+x+.18,6.4,top+1.25)],.035,(1.,.4,.5),6)
# ---- the sign: neon tubes on a bamboo frame
ZS=-38.05; YS=9.9
for s in(-1,1): bamboo((X0+s*5.9,YS+.25,-43.9),(X0+s*5.7,YS+.25,-34.9),.24,300+s)
for z in(-39.75,-35.95): bamboo((X0-6.5,YS+.28,z),(X0+6.5,YS+.28,z),.20,310+int(z)); [lash((X0+s*5.8,YS+.2,z),(0,0,1),.27,.11) for s in(-1,1)]
arc=lambda cx,cz,rx,rz,a0,a1,n=14:[(cx+rx*math.cos(math.radians(a)),cz+rz*math.sin(math.radians(a))) for a in np.linspace(a0,a1,n)]
LET={'C':[arc(.46,.9,.46,.9,48,312,18)],'R':[[(0,0),(0,1.8)],[(0,1.8),(.45,1.8)]+arc(.45,1.37,.43,.43,90,-90,9)+[(0,.94)],[(.42,.94),(.88,0)]],'A':[[(0,0),(.47,1.8),(.94,0)],[(.17,.62),(.77,.62)]],'B':[[(0,0),(0,1.8)],[(0,1.8),(.42,1.8)]+arc(.42,1.37,.40,.43,90,-90,9)+[(0,.94)],[(.42,.94)]+arc(.44,.47,.46,.47,90,-90,9)+[(0,0)]],'L':[[(0,1.8),(0,0),(.78,0)]],'U':[[(0,1.8),(0,.5)]+arc(.44,.46,.44,.46,180,360,11)+[(.88,1.8)]]}
def neon(pts,col,r=.075,y=YS): P=[(x,y,z) for x,z in pts]; P=np.array(P); k=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; u=np.linspace(0,k[-1],max(3,int(k[-1]/.10))); Q=np.stack([np.interp(u,k,P[:,i]) for i in range(3)],1); tb('neon',Q,r,col,8)
def word(w,x0,z0,s,col,adv=1.22):
    for ch in w:
        for st in LET[ch]: neon([(x0+a*s,z0+b*s) for a,b in st],col)
        x0+=adv*s
word('CRAB',X0-5.55,ZS-.75,.86,(1.,.25,.55)); word('CLUB',X0+1.62,ZS-.75,.86,(.20,.90,1.))
cx,cz=X0,ZS-.05; K=(1.,.55,.15)      # the crab between the words
neon(arc(cx,cz-.20,.78,.50,0,360,30),K)
for s in(-1,1):
    neon([(cx+s*.66,cz+.08),(cx+s*1.05,cz+.35),(cx+s*1.0,cz+.72)],K); neon(arc(cx+s*.98,cz+1.0,.26,.28,(80 if s<0 else 100),(80 if s<0 else 100)+(300 if s<0 else -300),14),K)
    neon([(cx+s*.22,cz+.27),(cx+s*.26,cz+.58)],K,.055); neon(arc(cx+s*.26,cz+.68,.09,.09,0,360,9),(1.,1.,.9),.05)
    for i in range(3): a=-.10-.22*i; neon([(cx+s*(.74-.10*i),cz+a-.05),(cx+s*(1.05-.06*i),cz+a-.05),(cx+s*(1.18-.05*i),cz+a-.36)],K,.055)
# ---- bulbs on wires, lanterns
crowns=ME['crowns']; runs=[(crowns[i],crowns[i+1],2.6) for i in range(3)]+[([148.,9.2,-27.4],[169.,9.2,-27.4],2.6)]; TK_=[[120.34,2.06,-32.6],[137.1,3.12,-32.6],[152.52,3.52,-32.6],[167.85,4.22,-32.6]]; runs+=[(TK_[i],TK_[i+1],1.5) for i in range(3)]; BC=[(1.,.72,.35),(1.,.35,.55),(.4,.8,1.),(.6,1.,.5),(1.,.85,.4)]; bulbs=[]; lan=[]
for ri,(a,b,sg) in enumerate(runs):
    A=np.array([a[0],a[1]+.4,a[2]-2.6]); B_=np.array([b[0],b[1]+.4,b[2]-2.6]); n=max(6,round(np.linalg.norm((B_-A)[[0,2]])/1.3)); at=lambda u:A+(B_-A)*u-np.array([0,0,sg*4*u*(1-u)]); tb('wire',[at(u) for u in np.linspace(0,1,n*3+1)],.035,(.05,.05,.05),5)
    for k in range(n+1):
        p=at(k/n); c=BC[len(bulbs)%5]
        if ri>=4 and k%4==2 and not 150.5<p[0]<166.5: lan.append((p,BC[(k//4+ri)%5])); continue
        rev('wire',[(0,-.02),(.085,-.02),(.085,-.20),(0,-.20)][::-1],8,p,(.05,.05,.05)); rev('bulb',[(0,-.56),(.10,-.53),(.165,-.42),(.16,-.32),(.08,-.19),(0,-.19)],9,p,c); bulbs.append([*(p-[0,0,.40]),*c])
for p,c in lan:
    R_=.78; n=20; pts=[]; 
    for i in range(23): a=-math.pi/2+math.pi*(.04+.92*i/22); pts.append((R_*math.cos(a)*(1+(.035 if i%2 else 0)),R_*.92*math.sin(a)))
    q=p-np.array([0,0,1.05]); r=revolve(pts,n); add('paper',r.V+q,r.F,np.array(c)*.9+.1); tb('wire',[p,p-[0,0,.35]],.03,(.05,.05,.05),5); [rev('wire',[(0,0),(.16,0),(.16,.06),(0,.06)],12,q+[0,0,z],(.10,.07,.05)) for z in(-.76,.68)]; tb('leaf',[q-[0,0,.72],q-[0,0,1.25]],[.05,.085],np.array(c)*.8,6); bulbs.append([*q,*c]); J.setdefault('lan',[]).append(len(bulbs)-1)
J['bulbs']=[[round(float(v),3) for v in b] for b in bulbs]
# ---- the torches
TO=[(-7.5,6.6),(44,8.0),(57,8.0),(70,8.2),(84,7.8),(97,8.2),(109,7.6),(118,6.2),(128,7.6),(139,6.4),(143.2,2.6),(173.6,2.6),(179,6.4),(188,7.6)]; J['torch']=[]
for i,(x,d) in enumerate(TO):
    z=H(x,d)-.3; r=rnd(700+i); h=r.uniform(6.0,7.2); l=r.uniform(-.25,.25); tp=np.array([x+l,d,z+h]); bamboo((x,d,z),tp,.15,720+i); lash((x+l*.88,d,z+h*.90),(0,0,1),.17,.08)
    n=14; pts=[(.17,-.1),(.24,.10),(.40,.50),(.50,.95),(.47,1.0),(.36,.96),(.30,.70),(0,.62)]; q=revolve(pts[:5]+pts[5:],n); C=np.tile([.56,.38,.18],(len(q.V),1))*(.72+.5*((np.arange(len(q.V))//n+np.arange(len(q.V))%n)%2))[:,None]; add('wood',q.V+tp,q.F,C); [tb('wood',[tp+np.array([math.cos(a)*rr,math.sin(a)*rr,zz]) for a in np.linspace(0,TAU,17)],.05,(.70,.52,.28),6) for rr,zz in((.27,.12),(.42,.52),(.51,.97))]; rev('gear',[(0,.70),(.20,.70),(.20,1.02),(.08,1.10),(0,1.10)],12,tp,(.10,.09,.09)); J['torch'].append([round(float(v),3) for v in tp+[0,0,1.12]])
# ---- the ball: real tiles on a ball, grout between
R_=2.55; rows=26; V=[];F=[];N=[];C=[]; q=rnd(9)
for i in range(rows):
    a0=-math.pi/2+math.pi*i/rows; a1=a0+math.pi/rows; am=(a0+a1)/2; m=max(4,int(round(TAU*math.cos(am)/(math.pi/rows)))); gp=.020/R_
    for k in range(m):
        t0,t1=k/m*TAU,(k+1)/m*TAU; tm=(t0+t1)/2; w=gp/max(.12,math.cos(am)); P=lambda t,a:np.array([math.cos(a)*math.cos(t),math.cos(a)*math.sin(t),math.sin(a)])*R_; n=nrm(P(tm,am)+q.normal(0,.05,3)); b=len(V); V+=[P(t0+w,a0+gp),P(t1-w,a0+gp),P(t1-w,a1-gp),P(t0+w,a1-gp)]; N+=[n]*4; C+=[[q.random()]*3]*4; F+=[[b,b+1,b+2],[b,b+2,b+3]]
add('tile',V,F,np.array(C),None,np.array(N)); s=trimesh.creation.uv_sphere(R_*.975,count=[18,28]); add('core',s.vertices,s.faces,(.03,.03,.04)); rev('core',[(0,R_-.05),(.30,R_-.05),(.22,R_+.22),(0,R_+.24)],14,(0,0,0),(.5,.5,.55))
# ---- bucket towers beside the castle: turned out of a pail, crisp edges a little crumbled
sys.path.insert(0,'/home/claude/super-fungo/tools/feast2'); from sdf import solid as SOL, smin, smax
def pail(x,d,R,h,sd,cone_=False,up=0.):
    def f(p):
        r=np.hypot(p[...,0],p[...,1]); a=np.arctan2(p[...,1],p[...,0]); z=p[...,2]; w=R*(1.10-.20*z/h); q=np.maximum(r-w,np.maximum(z-h,-z-.5))*.97
        q=smin(q,np.maximum(np.abs(r-R*.93)-.34*R*.5,np.abs(z-h-.02)-.24)*.97,.10)      # the rim
        t=np.abs(((a/TAU*9)%1)-.5)*TAU/9*R; q=smin(q,np.maximum(np.maximum(np.abs(r-R*.93)-.26*R*.6,t-.24*R),np.maximum(z-h-.26-.44*R*.8,h-z))*.95,.07)      # its teeth
        q=smax(q,-np.maximum(np.maximum(np.abs(((a/TAU*9)%1)-.5)*TAU/9*r*0+np.abs(p[...,0])-.24*R,-p[...,1]*-1-R*.1*0),np.maximum(np.abs(z-h*.52)-h*.13,R*.72-r)),.10)      # a slit window, front
        if cone_: q=smin(q,np.maximum(r-(R*.66)*(1-np.clip((z-h)/(R*2.2),0,1))-.02,np.maximum(h-z,z-h-R*2.1))*.85,.12)
        return q-.03*np.sin(z*5.2+.4*np.sin(a*3+sd))
    P,N,F=SOL(f,(-R*1.35,-R*1.35,-.5),(R*1.35,R*1.35,h+R*(2.3 if cone_ else .9)),.085 if R>1.3 else .065,9000 if R>1.3 else 6000); k=.95+.05*smooth_noise(P,sd,1.2); add('drip',P+[x,d,(H(x,d) if not up else up)-.25],F,np.array([1.,.97,.93])*k[:,None],None,N)
for x,d,R,h,sd,c in [(12.6,7.0,1.75,5.2,1,True),(9.2,7.9,1.25,3.2,2,False),(17.8,9.6,1.5,7.4,3,True),(32.0,9.0,1.6,6.2,4,True)]: pail(x,d,R,h,sd,c)
# ---- light kept out of the corners
S=[];b=0;FF=[]
for m,l in O.items():
    if m in('tile','core','wire','leaf','disc0','disc1'): continue
    for q_ in l: S.append(q_['P']); FF.append(q_['F']+b); b+=len(q_['P'])
k=len(S); xs=np.arange(-12,196,4.); gr=np.array([[x,d,H(x,d)] for x in xs for d in HD]); nx=len(xs); gf=[[i*8+j,(i+1)*8+j,(i+1)*8+j+1] for i in range(nx-1) for j in range(7)]+[[i*8+j,(i+1)*8+j+1,i*8+j+1] for i in range(nx-1) for j in range(7)]; S.append(gr); FF.append(np.array(gf)+b); RI=RMI(trimesh.Trimesh(np.vstack(S)*10,np.vstack(FF),process=False)); rg=np.random.default_rng(1)
for m,l in O.items():
    if m in('tile','core','wire','neon','glow','bulb','paper','disc0','disc1'): continue
    for q_ in l:
        P,N=q_['P'],nrm(q_['N']); a=np.zeros(len(P))
        for i in range(40): d=rg.normal(0,1,P.shape); d=nrm(d)+N*1.02; d=nrm(d); a+=~RI.intersects_any((P+N*.03)*10,d)
        q_['C']=np.clip(q_['C']*(.34+.70*(a/40))[:,None],0,1)
pickle.dump({m:dict(P=np.vstack([q['P'] for q in l]),N=np.vstack([q['N'] for q in l]),C=np.vstack([q['C'] for q in l]),F=np.vstack([q['F']+o for q,o in zip(l,np.r_[0,np.cumsum([len(q['P']) for q in l])][:-1].astype(int))])) for m,l in O.items()},open(W+'party.pkl','wb')); json.dump(J,open(W+'party.json','w')); print({m:sum(len(q['F']) for q in l) for m,l in O.items()},len(bulbs),'bulbs',len(lan),'lanterns')
