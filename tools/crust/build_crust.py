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
from limbs import chain_tube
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

def put_chain(res, Mmap, prefix, extra=None):
    for own,(P,F,Cc) in res.items():
        mb=MB(); mb.add(P,F,Cc)
        if extra and own in extra:
            for fn in extra[own]: fn(mb)
        emit(prefix, own, mb, Mmap[own if own in Mmap else 'body']['W'])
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
    # ---- eyes: a stalk from inside the shell, the eye on its end ----
    for s_ in 'LR':
        m=M['eye'+s_]; J=m['J']; E=J+m['ax']*m['L']*0.85
        res=chain_tube([J-m['ax']*0.18, J, (J+E)/2, E], [0.06,0.055,0.05,0.045], ['eye'+s_]*3, sides=12, colf=lambda P,T: np.c_[np.tile(C(0.88,0.38,0.14),(len(P),1)),np.ones(len(P))])
        put_chain(res, M, 'cr_', {'eye'+s_:[lambda mb,E=E,ax=m['ax']: sphere(mb, E+ax*0.03, 0.075, np.r_[C(0.05,0.04,0.04),1.0])]})
    # ---- walking legs: ONE smooth surface from inside the shell to the tip, through every joint ----
    def legcol(P,T):
        c=np.tile(C(0.80,0.24,0.10),(len(P),1))
        c=mixc(c, C(0.98,0.80,0.55), ss(-0.3,-0.9,np.cos(T[:,1]))*0.35)
        c=mixc(c, C(0.20,0.10,0.05), ss(0.90,1.0,T[:,0]))
        return np.c_[detail(P,c,9,0.12,14), 0.75+0.25*np.cos(T[:,1])**2]
    for s_ in 'LR':
        for k in range(4):
            a,b,c=[M['leg%s%d%s'%(s_,k,x)] for x in 'abc']
            dA=(b['J']-a['J']); dA/=np.linalg.norm(dA); tip=c['J']+c['ax']*c['L']*1.02
            knots=[a['J']-dA*0.28, a['J'], (a['J']+b['J'])/2, b['J'], (b['J']+c['J'])/2, c['J'], (c['J']+tip)/2, tip]
            radii=[0.11,0.105,0.11,0.085,0.09,0.062,0.045,0.003]
            own=['leg%s%da'%(s_,k)]*3+['leg%s%db'%(s_,k)]*2+['leg%s%dc'%(s_,k)]*2
            put_chain(chain_tube(knots,radii,own,sides=16,flat=0.6,colf=legcol), M, 'cr_')
    # ---- claws: arm, wrist, swollen palm running into the fixed finger, all one surface; the moving finger grows out of the palm ----
    red=C(0.86,0.24,0.10)
    def clawcol(P,T):
        cc=np.tile(red,(len(P),1)); cc=mixc(cc,C(0.98,0.62,0.36),ss(-0.2,0.6,-np.cos(T[:,1]))*0.35)
        cc=mixc(cc,C(0.12,0.07,0.05),ss(0.80,0.93,T[:,0])); cc=mixc(cc,C(0.96,0.90,0.78),ss(0.95,1.0,T[:,0]))
        return np.c_[detail(P,cc,13,0.16,10),0.8+0.2*np.cos(T[:,1])**2]
    for s_ in 'LR':
        a,b,c,d=[M['cl%s%s'%(s_,x)] for x in 'abcd']
        J=c['J']; ax=c['ax']; L=c['L']; off=(d['J']-J); off=off-ax*(off@ax)
        dA=(b['J']-a['J']); dA/=np.linalg.norm(dA)
        P1=J+ax*L*0.22+off*0.12; P2=J+ax*L*0.48+off*0.22; tip=J+ax*L*1.02+off*0.62; F1=P2+(tip-P2)*0.45
        knots=[a['J']-dA*0.25, a['J'], (a['J']+b['J'])/2, b['J'], J, P1, P2, F1, tip]
        radii=[0.10,0.10,0.12,0.14,0.17,0.27,0.24,0.11,0.004]
        own=['cl%sa'%s_]*3+['cl%sb'%s_]+['cl%sc'%s_]*4
        put_chain(chain_tube(knots,radii,own,sides=22,flat=0.62,colf=clawcol,n_per=8), M, 'cr_')
        Jd=d['J']; tipd=Jd+d['ax']*d['L']*1.02-off*0.40
        knots=[Jd-d['ax']*0.16, Jd, Jd+d['ax']*d['L']*0.45+off*0.10, tipd]
        def fcol(P,T):
            cc=mixc(np.tile(red,(len(P),1)),C(0.12,0.07,0.05),ss(0.35,0.75,T[:,0])); cc=mixc(cc,C(0.96,0.90,0.78),ss(0.88,1.0,T[:,0])); return np.c_[cc,np.ones(len(P))]
        put_chain(chain_tube(knots,[0.09,0.10,0.075,0.004],['cl%sd'%s_]*3,sides=16,flat=0.65,colf=fcol,n_per=10), M, 'cr_')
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
    # antennae: one surface from the base in the head out through all six segments, ringed
    for s_,sz in (('L',1),('R',-1)):
        ch=['ant%s%d'%(s_,i) for i in range(6)]; Js=[M[n]['J'] for n in ch]; tip=Js[-1]+M[ch[-1]]['ax']*M[ch[-1]]['L']
        pa=painter(np.vstack([old[n][0] for n in ch+['antl']]),np.vstack([old[n][2] for n in ch+['antl']]))
        base=np.array([0.66,0.57,0.08*sz])
        knots=[base]+Js+[tip]; radii=[0.07,0.05,0.035,0.026,0.019,0.013,0.008,0.003]
        own=['antl']+ch
        def acol(P,T,pa=pa): c=pa(P); ring=0.5+0.5*np.cos(T[:,0]*TAU*28); return np.c_[c*(0.85+0.15*ring)[:,None],np.ones(len(P))]
        put_chain(chain_tube(knots,radii,own,sides=10,colf=acol,n_per=8), M, 'lb_')
    # eyes
    for s_ in 'LR':
        m=M['eye'+s_]; J=m['J']; E=J+m['ax']*m['L']*0.8
        res=chain_tube([J-m['ax']*0.12, J, E], [0.05,0.045,0.04], ['eye'+s_]*2, sides=12, colf=lambda P,T: np.c_[np.tile(C(0.75,0.40,0.70),(len(P),1)),np.ones(len(P))])
        put_chain(res, M, 'lb_', {'eye'+s_:[lambda mb,E=E,ax=m['ax']: sphere(mb, E+ax*0.02, 0.055, np.r_[C(0.05,0.04,0.05),1.0])]})
    # walking legs: hip inside the body, a bent knee, a slender tip
    for s_ in 'LR':
        for k in range(4):
            a=M['leg%s%da'%(s_,k)]; b=M['leg%s%db'%(s_,k)]
            pl=painter(np.vstack([old['leg%s%da'%(s_,k)][0],old['leg%s%db'%(s_,k)][0]]),np.vstack([old['leg%s%da'%(s_,k)][2],old['leg%s%db'%(s_,k)][2]]))
            out_=a['ax']-b['ax']*(a['ax']@b['ax']); out_/=np.linalg.norm(out_)+1e-9
            tip=b['J']+b['ax']*b['L']; knee=b['J']+b['ax']*b['L']*0.55+out_*0.07
            knots=[a['J']-a['ax']*0.14, a['J'], (a['J']+b['J'])/2, b['J'], knee, tip]
            radii=[0.04,0.034,0.03,0.026,0.020,0.003]
            own=['leg%s%da'%(s_,k)]*3+['leg%s%db'%(s_,k)]*2
            lc=lambda P,T,pl=pl: np.c_[detail(P,pl(P),31,0.12,16),np.ones(len(P))]
            put_chain(chain_tube(knots,radii,own,sides=10,flat=0.85,colf=lc,n_per=8), M, 'lb_')
    # claws
    for s_ in 'LR':
        a,b,c=[M['cl%s%s'%(s_,x)] for x in 'abc']
        pc_=painter(np.vstack([old['cl%s%s'%(s_,x)][0] for x in 'abc']),np.vstack([old['cl%s%s'%(s_,x)][2] for x in 'abc']))
        def cc(P,T,pc_=pc_): return np.c_[mixc(detail(P,pc_(P),41,0.16,12),C(0.95,0.75,0.40),ss(0.88,1.0,T[:,0])),0.8+0.2*np.cos(T[:,1])**2]
        J=b['J']; ax=b['ax']; L=b['L']; off=c['J']-J; off=off-ax*(off@ax)
        P1=J+ax*L*0.3; P2=J+ax*L*0.55; tip=J+ax*L*1.0+off*0.5; F1=P2+(tip-P2)*0.45
        knots=[a['J']-a['ax']*0.18, a['J'], (a['J']+J)/2, J, P1, P2, F1, tip]
        radii=[0.10,0.11,0.12,0.14,0.20,0.19,0.09,0.004]
        own=['cl%sa'%s_]*3+['cl%sb'%s_]*4
        put_chain(chain_tube(knots,radii,own,sides=20,flat=0.7,colf=cc,n_per=8), M, 'lb_')
        Jc=c['J']; tipc=Jc+c['ax']*c['L']*1.25-off*0.3
        put_chain(chain_tube([Jc-c['ax']*0.12, Jc, Jc+c['ax']*c['L']*0.7+off*0.05, tipc],[0.07,0.075,0.055,0.003],['cl%sc'%s_]*3,sides=14,flat=0.7,colf=cc,n_per=10), M, 'lb_')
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
