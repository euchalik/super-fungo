"""Crab and lobster remade. Each part is built in the rest pose (idle frame 0) in world space, around the rig's own joints,
then stored in its bone's space so every existing animation still drives it. Smooth, jointed, real anatomy:
 crab: a wide domed carapace with toothed front margin, eye stalks, chunky claws (merus, wrist, swollen palm with a fixed
       finger, a curved moving finger), flattened banded walking legs with knuckles and pointed tips.
 lobster: a spiny tapered carapace with a rostrum and cervical groove, segmented antennae, slim jointed legs, claws;
       the tail shell and fan from v1174 are kept."""
import sys, json, math, numpy as np
sys.path.insert(0,'/home/claude/lob'); sys.path.insert(0,'/home/claude/reef3')
from crust import Rig, g, acc
from reeflib import noise3
from glw import write
TAU=2*math.pi
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def C(*a): return np.array(a,float)
def mixc(a,b,t): t=np.asarray(t,float); return a+(b-a)*t[...,None] if t.ndim else a+(b-a)*t
class MB:
    def __init__(s): s.P=[]; s.F=[]; s.C=[]; s.n=0
    def add(s,P,F,Cc):
        P=np.asarray(P,float); s.P.append(P); s.F.append(np.asarray(F)+s.n); s.C.append(np.asarray(Cc,float)); s.n+=len(P)
    def get(s): return np.vstack(s.P), np.vstack(s.F), np.vstack(s.C)
def perp_frame(ax, upref=np.array([0,1.0,0])):
    ax=ax/np.linalg.norm(ax); u=upref-ax*(upref@ax)
    if np.linalg.norm(u)<1e-3: u=np.array([1.0,0,0])-ax*ax[0]
    u/=np.linalg.norm(u); v=np.cross(ax,u); return u,v
def tube(mb, pts, rad, sides=16, flat=1.0, colf=None, upref=np.array([0,1.0,0]), cap0=True, cap1=True):
    """pts (n,3) centreline, rad (n,), cross-section ellipse: rad along 'u' (perp to axis, toward upref), rad*flat along v"""
    pts=np.asarray(pts,float); n=len(pts); P=[]; T=[]
    for i in range(n):
        ax=pts[min(i+1,n-1)]-pts[max(i-1,0)]; u,v=perp_frame(ax,upref)
        for j in range(sides):
            a=TAU*j/sides; P.append(pts[i]+rad[i]*(u*math.cos(a)+v*math.sin(a)*flat)); T.append((i/(n-1), a))
    P=np.array(P); T=np.array(T); F=[]
    for i in range(n-1):
        for j in range(sides):
            a=i*sides+j; b=i*sides+(j+1)%sides; c=a+sides; d=b+sides; F+=[(a,b,c),(b,d,c)]
    if cap0: c0=len(P); P=np.vstack([P,[pts[0]]]); T=np.vstack([T,[0,0]]); F+=[(c0,(j+1)%sides,j) for j in range(sides)]
    if cap1: c1=len(P); P=np.vstack([P,[pts[-1]]]); T=np.vstack([T,[1,0]]); F+=[(c1,(n-1)*sides+j,(n-1)*sides+(j+1)%sides) for j in range(sides)]
    Cc=colf(P,T) if colf else np.tile(C(0.8,0.8,0.8),(len(P),1))
    mb.add(P,np.array(F),Cc)
def sphere(mb, c, r, col, nu=16, nv=10, scale=(1,1,1)):
    P=[]
    for i in range(nv+1):
        th=math.pi*i/nv
        for j in range(nu): ph=TAU*j/nu; P.append(np.asarray(c)+r*np.array([math.sin(th)*math.cos(ph)*scale[0], math.cos(th)*scale[1], math.sin(th)*math.sin(ph)*scale[2]]))
    F=[]
    for i in range(nv):
        for j in range(nu): a=i*nu+j; b=i*nu+(j+1)%nu; F+=[(a,a+nu,b),(b,a+nu,b+nu)]
    P=np.array(P); Cc=col(P) if callable(col) else np.tile(col,(len(P),1)); mb.add(P,np.array(F),Cc)
def bez(p0,p1,p2,n):
    t=np.linspace(0,1,n)[:,None]; return (1-t)**2*p0+2*(1-t)*t*p1+t*t*p2
# ---------------------------------------------------------------- measurements from the rig
def measure(r):
    W=r.world('idle',0); O=r.posed('idle',0); M={}
    for nm,(P,I,Cc) in O.items():
        b=r.bone_of(nm); J=W[b][:3,3]; c=P.mean(0); u,sv,vt=np.linalg.svd(P-c,full_matrices=False); ax=vt[0]
        if (c-J)@ax<0: ax=-ax
        proj=(P-J)@ax; L=proj.max(); rad=np.median(np.linalg.norm((P-J)-np.outer(proj,ax),axis=1))
        M[nm]=dict(J=J, ax=ax, L=L, r=rad, W=W[b], P=P)
    return W,M
def to_bone(W, P, N=None):
    Mi=np.linalg.inv(W); return P@Mi[:3,:3].T+Mi[:3,3]
def nrms(P,F):
    n=np.zeros_like(P); fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])
    for k in range(3): np.add.at(n,F[:,k],fn)
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9)
OUT={}
def emit(prefix, nm, mb, W):
    P,F,Cc=mb.get(); ao=np.ones(len(P))
    # every piece faces out: per connected piece, flip its triangles if they face into it (the game culls back faces)
    F=np.asarray(F); lab=np.arange(len(P))
    def find(a):
        while lab[a]!=a: lab[a]=lab[lab[a]]; a=lab[a]
        return a
    for f in F:
        a,b,c=find(f[0]),find(f[1]),find(f[2]); lab[b]=a; lab[find(c)]=a
    comp=np.array([find(f[0]) for f in F])
    for k in np.unique(comp):
        m=comp==k; T=P[F[m]]; ctr=P[np.unique(F[m])].mean(0); fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); fc=T.mean(1)
        if (np.einsum('ij,ij->i',fn,fc-ctr)).sum()<0: F[m]=F[m][:,::-1]
    if Cc.shape[1]==4: ao=Cc[:,3]; Cc=Cc[:,:3]
    Pl=to_bone(W,P); Nl=nrms(Pl,F)
    OUT[prefix+nm]=dict(name=prefix+nm, mat=prefix+nm, pos=Pl, nrm=Nl, col=np.c_[np.clip(Cc,0,1),ao], idx=F, double=False)
# ---------------------------------------------------------------- paint: carry each part's own colours over from the old model
def painter(Pold, Cold):
    def paint(P):
        out=np.zeros((len(P),3))
        for i in range(0,len(P),1500):
            d=((P[i:i+1500,None,:]-Pold[None])**2).sum(-1); k=np.argsort(d,1)[:,:5]; w=1/(np.take_along_axis(d,k,1)+1e-4)
            out[i:i+1500]=(Cold[k][...,:3]*w[...,None]).sum(1)/w.sum(1)[:,None]
        return out
    return paint
def detail(P, base, seed, speck=0.10, f=9.0):
    n=noise3(P,f,seed,2); return base*(1-speck+speck*(0.5+0.5*n))[:,None]

def limb_seg(mb, J0, J1, r0, r1, colf, flat=0.7, curve=None, n=14, sides=16, tip=False, knuckle=None, upref=np.array([0,1.0,0])):
    axv=(J1-J0)/np.linalg.norm(J1-J0); A0=J0-axv*r0*0.9          # start inside the previous segment: no gap when the joint bends
    mid=(A0+J1)/2+(curve if curve is not None else 0)
    pts=bez(A0,mid,J1,n); t=np.linspace(0,1,n)
    if tip=='late': rad=r0*np.where(t<0.62,1.0-0.25*t,(0.845)*(1-(t-0.62)/0.38)**0.9)+0.003
    elif tip: rad=r0*(1-t)**0.8+0.004
    else: rad=(r0+(r1-r0)*t)*(1+0.12*np.sin(np.clip(t*1.6,0,1)*math.pi))*(0.75+0.25*ss(0.0,0.12,t))
    tube(mb, pts, rad, sides=sides, flat=flat, colf=colf, upref=upref)
    if knuckle: sphere(mb, J1, knuckle[0]*0.9, knuckle[1])

# ================================================================ CRAB
def build_crab():
    r=Rig('crab'); W,M=measure(r); old=r.posed('idle',0)
    def pc(nm): P,I,Cc=old[nm]; return painter(P,Cc)
    # ---- carapace ----
    mb=MB(); NR,NA=34,120; y0=0.80; cz=0.02
    def outline(a):
        c,s=math.cos(a),math.sin(a)
        rx=1.00; rz=0.74 if s>0 else 0.64
        rr=1/math.sqrt((c/rx)**2+(s/rz)**2)
        front=max(0,s); side=abs(c)
        rr*=1-0.10*front**6                                    # the front edge flatter between the eyes
        teeth=0.035*max(0,math.sin(a*14))**3*ss(0.15,0.55,front)*ss(0.2,0.6,side)   # teeth on the front-side margins
        return rr+teeth
    top=[];bot=[];tt=[]
    for i in range(NR):
        t=i/(NR-1)
        for j in range(NA):
            a=TAU*j/NA; R_=outline(a)*t; x=math.cos(a)*R_; z=cz+math.sin(a)*R_
            h=0.42*(1-t**2.0)**0.7+0.025*math.sin(x*6)*math.cos(z*7)*(1-t)+0.03*ss(0.80,0.93,t)*(1-ss(0.93,1.0,t))     # the dome, its soft regions, a raised rim
            top.append((x,y0+h,z)); bot.append((x,y0-0.17*(1-t**3)**0.6,z)); tt.append(t)
    top=np.array(top); bot=np.array(bot); tt=np.array(tt)
    F=[]
    for i in range(NR-1):
        for j in range(NA):
            a=i*NA+j; b=i*NA+(j+1)%NA; c=a+NA; d=b+NA; F+=[(a,c,b),(b,c,d)]
    F=np.array(F); P=np.vstack([top,bot]); FF=np.vstack([F,F[:,::-1]+len(top)])
    base=np.vstack([C(0.86,0.30,0.12)*np.ones((len(top),1)), C(0.96,0.80,0.62)*np.ones((len(bot),1))])
    hl=np.r_[ss(0.9,0.0,tt)*0.25, np.zeros(len(bot))]
    col=base*(1+hl)[:,None]
    spots=(noise3(P,7.5,3,2)>0.55)&(np.r_[tt,tt]<0.92); col[spots]=mixc(col[spots],C(0.98,0.85,0.60),0.7)
    rim=np.r_[ss(0.9,1.0,tt),np.zeros(len(bot))]; col=mixc(col,C(0.55,0.12,0.05),rim*0.6)
    col=detail(P,col,5,0.14,11)
    ao=np.r_[0.7+0.3*(1-tt**3), np.full(len(bot),0.65)]
    mb.add(P,FF,np.c_[col,ao]); emit('cr_','body',mb,M['body']['W'])
    # mouth parts: two pale plates under the front
    mb=MB(); 
    for sx in (1,-1): sphere(mb,(0.10*sx,0.66,0.58),0.13,C(0.95,0.78,0.60),scale=(0.75,0.35,0.6))
    P,F_,Cc=mb.get(); mb2=MB(); mb2.add(P,F_,np.c_[Cc,np.full(len(P),0.8)]); emit('cr_','mouth',mb2,M['mouth']['W'])
    # ---- eyes ----
    for s_ in 'LR':
        m=M['eye'+s_]; mb=MB(); J=m['J']; E=J+m['ax']*m['L']*0.85
        tube(mb, bez(J,(J+E)/2,E,8), np.linspace(0.055,0.045,8), sides=12, colf=lambda P,T: np.c_[np.tile(C(0.88,0.38,0.14),(len(P),1)),np.ones(len(P))])
        sphere(mb, E+m['ax']*0.03, 0.075, np.r_[C(0.05,0.04,0.04),1.0])
        emit('cr_','eye'+s_,mb,m['W'])
    # ---- walking legs: flattened, banded, knuckled, pointed ----
    def legcol(tint):
        def f(P,T):
            band=ss(0.86,0.99,T[:,0])
            c=mixc(np.tile(tint,(len(P),1)), C(0.95,0.55,0.25), band*0.5)
            c=mixc(c, C(0.98,0.80,0.55), ss(-0.3,-0.9,np.cos(T[:,1]))*0.35)      # paler underneath
            c=detail(P,c,9,0.12,14); return np.c_[c, 0.75+0.25*np.cos(T[:,1])**2]
        return f
    for s_ in 'LR':
        for k in range(4):
            ch=['leg%s%d%s'%(s_,k,x) for x in 'abc']
            for i,nm in enumerate(ch):
                m=M[nm]; mb=MB(); J0=m['J']
                if i<2:
                    J1=M[ch[i+1]]['J']; r0=[0.105,0.085][i]; r1=[0.085,0.062][i]
                    limb_seg(mb,J0,J1,r0,r1,legcol(C(0.80,0.24,0.10)),flat=0.58,knuckle=(r1,np.r_[C(0.82,0.30,0.12),0.85]))
                else:
                    J1=J0+m['ax']*m['L']*1.02
                    limb_seg(mb,J0,J1,0.062,0.0,lambda P,T: np.c_[mixc(np.tile(C(0.85,0.30,0.12),(len(P),1)),C(0.20,0.10,0.05),ss(0.65,1.0,T[:,0])),np.ones(len(P))],flat=0.7,tip=True,curve=np.array([0,0,0.0]))
                emit('cr_',nm,mb,m['W'])
    # ---- claws ----
    for s_ in 'LR':
        a,b,c,d=[M['cl%s%s'%(s_,x)] for x in 'abcd']
        red=C(0.86,0.24,0.10)
        def clawcol(P,T,dark=False):
            cc=np.tile(red,(len(P),1)); cc=mixc(cc,C(0.98,0.62,0.36),ss(-0.2,0.6,-np.cos(T[:,1]))*0.35)   # paler underneath
            cc=detail(P,cc,13,0.16,10); return np.c_[cc,0.8+0.2*np.cos(T[:,1])**2]
        mb=MB(); limb_seg(mb,a['J'],b['J'],0.10,0.12,clawcol,flat=0.7,knuckle=(0.12,np.r_[red,0.85])); emit('cr_','cl%sa'%s_,mb,a['W'])
        mb=MB(); limb_seg(mb,b['J'],c['J'],0.13,0.15,clawcol,flat=0.8,n=8,knuckle=(0.15,np.r_[red,0.85])); emit('cr_','cl%sb'%s_,mb,b['W'])
        # the hand: a swollen palm, then the fixed finger curving toward the moving one
        mb=MB(); J=c['J']; ax=c['ax']; L=c['L']; off=(d['J']-J); off=off-ax*(off@ax)
        palm_end=J+ax*L*0.48+off*0.25
        pts=bez(J-ax*0.08, J+ax*L*0.22+off*0.12, palm_end, 14); t=np.linspace(0,1,14)
        tube(mb, pts, 0.17+0.14*np.sin(np.clip(t*1.15,0,1)*math.pi)**0.7, sides=22, flat=0.62, colf=clawcol, upref=off/ (np.linalg.norm(off)+1e-9))
        ft=J+ax*L*1.02+off*0.62
        def fingercol(P,T): 
            cc=mixc(np.tile(red,(len(P),1)),C(0.12,0.07,0.05),ss(0.35,0.75,T[:,0])); cc=mixc(cc,C(0.96,0.90,0.78),ss(0.86,1.0,T[:,0])); return np.c_[cc,np.ones(len(P))]
        tube(mb, bez(palm_end-ax*0.06-off*0.12, palm_end+ax*L*0.28-off*0.10, ft, 12), 0.12*(1-np.linspace(0,1,12))**0.85+0.006, sides=14, flat=0.65, colf=fingercol)
        emit('cr_','cl%sc'%s_,mb,c['W'])
        mb=MB(); Jd=d['J']; tipd=Jd+d['ax']*d['L']*1.02-off*0.40
        tube(mb, bez(Jd, Jd+d['ax']*d['L']*0.55+off*0.12, tipd, 14), 0.10*(1-np.linspace(0,1,14))**0.85+0.006, sides=14, flat=0.65, colf=fingercol)
        sphere(mb, Jd, 0.085, np.r_[red,0.9]); emit('cr_','cl%sd'%s_,mb,d['W'])
# ================================================================ LOBSTER (front half; the tail is kept from v1174)
def build_lobster():
    r=Rig('lob'); W,M=measure(r); old=r.posed('idle',0)
    pB=painter(old['body'][0], old['body'][2])
    # ---- carapace: tapered cylinder, cervical groove, spines, rostrum ----
    mb=MB(); NI,NJ=40,32; xs=np.linspace(-0.34,0.92,NI)
    pts=[];rad=[];Pl=[]
    for x in xs:
        t=(x+0.34)/1.26
        ry=0.29*(1-ss(0.7,1.0,t)*0.55)*(1-0.06*math.exp(-((x-0.28)/0.04)**2)); rz=0.31*(1-ss(0.65,1.0,t)*0.55)
        cy=0.56+0.04*ss(0.6,1.0,t)
        for j in range(NJ):
            a=TAU*j/NJ; ca,sa=math.cos(a),math.sin(a)
            yy=cy+ry*(ca if ca>0 else ca*0.82); zz=rz*sa*(1-0.12*ca*ca)
            Pl.append((x,yy,zz))
    P=np.array(Pl); F=[]
    for i in range(NI-1):
        for j in range(NJ):
            a=i*NJ+j; b=i*NJ+(j+1)%NJ; c=a+NJ; d=b+NJ; F+=[(a,c,b),(b,c,d)]
    c0=len(P); P=np.vstack([P,[[-0.34,0.56,0]],[[0.94,0.62,0]]])
    F+=[(c0,(j+1)%NJ,j) for j in range(NJ)]+[(c0+1,(NI-1)*NJ+j,(NI-1)*NJ+(j+1)%NJ) for j in range(NJ)]
    F=np.array(F)
    col=pB(P); col=detail(P,col,21,0.18,12)
    groove=np.exp(-((P[:,0]-0.28)/0.02)**2); col=col*(1-0.35*groove)[:,None]
    mb.add(P,F,np.c_[col,np.full(len(P),0.85)])
    # spines on the carapace (forward-pointing cones) and the rostrum
    rng=np.random.default_rng(4)
    for k in range(26):
        x=rng.uniform(-0.25,0.80); a=rng.uniform(-1.2,1.2); t=(x+0.34)/1.26
        ry=0.29*(1-ss(0.7,1.0,t)*0.55); rz=0.31*(1-ss(0.65,1.0,t)*0.55)
        base=np.array([x,0.56+ry*math.cos(a)*0.98,rz*math.sin(a)*0.98]); nrm=np.array([0.0,math.cos(a),math.sin(a)]); tipv=base+nrm*0.05+np.array([0.04,0,0])
        tube(mb,[base,tipv],np.array([0.022,0.002]),sides=6,colf=lambda P,T: np.c_[np.tile(C(0.95,0.75,0.90),(len(P),1)),np.ones(len(P))],cap0=False)
    for sz in (1,-1):
        tube(mb,[np.array([0.86,0.66,0.06*sz]),np.array([1.0,0.70,0.10*sz])],np.array([0.04,0.004]),sides=8,colf=lambda P,T: np.c_[np.tile(C(0.95,0.70,0.85),(len(P),1)),np.ones(len(P))],cap0=False)
    emit('lb_','body',mb,M['body']['W'])
    # antenna bases (on the body bone): thick spiny peduncles out to the first antenna joint
    mb=MB(); pA=painter(old['antl'][0], old['antl'][2])
    for s_,sz in (('L',1),('R',-1)):
        J1=M['ant%s0'%s_]['J']; J0=np.array([0.70,0.58,0.09*sz])
        tube(mb,bez(J0,(J0+J1)/2+np.array([0,0.02,0]),J1,8),np.linspace(0.065,0.045,8),sides=14,colf=lambda P,T: np.c_[detail(P,pA(P),23,0.15,15),np.full(len(P),0.9)])
        sphere(mb,J1,0.05,lambda P: np.c_[pA(P),np.ones(len(P))])
    emit('lb_','antl',mb,M['body']['W'])
    # antennae: segment by segment, each a tapered tube with fine rings and a knuckle
    for s_ in 'LR':
        ch=['ant%s%d'%(s_,i) for i in range(6)]
        for i,nm in enumerate(ch):
            m=M[nm]; J0=m['J']; J1=M[ch[i+1]]['J'] if i<5 else J0+m['ax']*m['L']
            r0=0.040*(1-i/6.5); r1=0.040*(1-(i+1)/6.5)+0.004; mb=MB(); pa=painter(old[nm][0],old[nm][2])
            def acol(P,T,pa=pa): c=pa(P); ring=0.5+0.5*np.cos(T[:,0]*TAU*7); return np.c_[c*(0.85+0.15*ring)[:,None],np.ones(len(P))]
            limb_seg(mb,J0,J1,r0,r1,acol,flat=1.0,n=10,sides=10,knuckle=(r1*1.15,lambda P,pa=pa: np.c_[pa(P),np.ones(len(P))]) if i<5 else None)
            emit('lb_',nm,mb,m['W'])
    # eyes
    for s_ in 'LR':
        m=M['eye'+s_]; mb=MB(); J=m['J']; E=J+m['ax']*m['L']*0.8
        tube(mb,bez(J,(J+E)/2,E,6),np.linspace(0.045,0.04,6),sides=12,colf=lambda P,T: np.c_[np.tile(C(0.75,0.40,0.70),(len(P),1)),np.ones(len(P))])
        sphere(mb,E+m['ax']*0.02,0.055,np.r_[C(0.05,0.04,0.05),1.0]); emit('lb_','eye'+s_,mb,m['W'])
    # walking legs
    for s_ in 'LR':
        for k in range(4):
            a=M['leg%s%da'%(s_,k)]; b=M['leg%s%db'%(s_,k)]; pl=painter(np.vstack([old['leg%s%da'%(s_,k)][0],old['leg%s%db'%(s_,k)][0]]),np.vstack([old['leg%s%da'%(s_,k)][2],old['leg%s%db'%(s_,k)][2]]))
            lc=lambda P,T,pl=pl: np.c_[detail(P,pl(P),31,0.12,16)*(1+0.18*(ss(0.85,1.0,T[:,0])))[:,None],np.ones(len(P))]
            mb=MB(); limb_seg(mb,a["J"],b["J"],0.030,0.025,lc,flat=0.85,n=10,sides=10,knuckle=(0.025,lambda P,pl=pl: np.c_[pl(P),np.ones(len(P))])); emit('lb_','leg%s%da'%(s_,k),mb,a['W'])
            out_=a['ax']-b['ax']*(a['ax']@b['ax']); out_/=np.linalg.norm(out_)+1e-9
            mb=MB(); limb_seg(mb,b["J"],b["J"]+b["ax"]*b["L"],0.022,0.0,lc,flat=0.85,n=14,sides=10,tip="late",curve=out_*0.16); emit('lb_','leg%s%db'%(s_,k),mb,b['W'])
    # claws
    for s_ in 'LR':
        a,b,c=[M['cl%s%s'%(s_,x)] for x in 'abc']
        pc_=painter(np.vstack([old['cl%s%s'%(s_,x)][0] for x in 'abc']),np.vstack([old['cl%s%s'%(s_,x)][2] for x in 'abc']))
        cc=lambda P,T: np.c_[detail(P,pc_(P),41,0.16,12),0.8+0.2*np.cos(T[:,1])**2]
        mb=MB(); limb_seg(mb,a['J'],b['J'],0.11,0.13,cc,flat=0.8,knuckle=(0.15,lambda P: np.c_[pc_(P),np.ones(len(P))])); emit('lb_','cl%sa'%s_,mb,a['W'])
        mb=MB(); J=b['J']; ax=b['ax']; L=b['L']; off=c['J']-J; off=off-ax*(off@ax)
        pe=J+ax*L*0.55; t=np.linspace(0,1,14)
        tube(mb,bez(J,J+ax*L*0.3,pe,14),0.15+0.06*np.sin(t*math.pi*0.9),sides=20,flat=0.7,colf=cc,upref=off/(np.linalg.norm(off)+1e-9))
        ft=J+ax*L*1.0+off*0.5
        fc=lambda P,T: np.c_[mixc(pc_(P),C(0.95,0.75,0.40),ss(0.7,1.0,T[:,0])),np.ones(len(P))]
        tube(mb,bez(pe-ax*0.04,pe+ax*L*0.25+off*0.05,ft,12),0.10*(1-np.linspace(0,1,12))**0.8+0.006,sides=14,flat=0.7,colf=fc)
        emit('lb_','cl%sb'%s_,mb,b['W'])
        mb=MB(); Jc=c['J']; tipc=Jc+c['ax']*c['L']*1.25-off*0.3
        tube(mb,bez(Jc,Jc+c['ax']*c['L']*0.7+off*0.05,tipc,12),0.075*(1-np.linspace(0,1,12))**0.8+0.006,sides=14,flat=0.7,colf=fc)
        sphere(mb,Jc,0.07,lambda P: np.c_[pc_(P),np.ones(len(P))]); emit('lb_','cl%sc'%s_,mb,c['W'])
build_crab(); build_lobster()
# write: new parts replace old; the lobster tail parts (t0..t5, fan) and anything not rebuilt are kept
allparts=[]
for m in g['meshes']:
    nm=m['name']
    if nm in OUT: allparts.append(OUT[nm]); continue
    pr=m['primitives'][0]; A=pr['attributes']; col=acc(A['COLOR_0']).astype(float)/65535 if 'COLOR_0' in A else None
    allparts.append(dict(name=nm,mat=nm,pos=acc(A['POSITION']),nrm=acc(A['NORMAL']),col=col,idx=acc(pr['indices']),double=True,uv=acc(A['TEXCOORD_0']) if 'TEXCOORD_0' in A else None))
missing=[k for k in OUT if k not in [m['name'] for m in g['meshes']]]; print('not in model (dropped):',missing)
write('/home/claude/lob/rf2_crust_new.json', allparts)
j=json.load(open('/home/claude/lob/rf2_crust_new.json')); j['crustRig']=g['crustRig']; json.dump(j,open('/home/claude/lob/rf2_crust_new.json','w'),separators=(',',':'))
print('rebuilt',len(OUT),'parts; tris', sum(len(p['idx']) for p in OUT.values()))
