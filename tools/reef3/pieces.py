import numpy as np, math
from reeflib import *
from fishlib import ss
def C(*a): return np.array(a,float)
def lerp(a,b,t): return np.asarray(a)*(1-t)+np.asarray(b)*t

def brainC(seed=1):
    V,F=icosphere(5); V=V.copy()
    keep=V[:,2]>-0.25
    w=V+0.25*np.c_[noise3(V,0.9,seed),noise3(V,0.9,seed+1),noise3(V,0.9,seed+2)]
    field=noise3(w,1.6,seed+3,3)
    m=np.sin(field*26.0)                      # meandering valleys where the field crosses its levels
    ridge=np.abs(m)
    depth=ss(0.0,0.55,1-ridge)                # 1 in a valley
    r=1-0.055*depth+0.01*noise3(V,9,seed+4)
    V=V*r[:,None]; V[:,2]=np.maximum(V[:,2],-0.25)*0.82+0.18
    top=C(0.95,0.88,0.58); groove=C(0.30,0.36,0.16)
    col=lerp(np.tile(top,(len(V),1)),np.tile(groove,(len(V),1)),depth[:,None])
    col*= (0.85+0.15*noise3(V,1.5,seed+9)[:,None]); col=lerp(col, np.tile(C(0.35,0.30,0.18),(len(V),1)), ss(0.05,-0.12,V[:,2])[:,None])
    Fk=F[keep[F].all(1)]; M=Mesh(); M.add(V,Fk,col); return M
def pillarC(seed=2, n=14):
    r=np.random.default_rng(seed); M=Mesh()
    for k in range(n):
        a=k*2.39996+r.uniform(-0.3,0.3); d=0 if k==0 else 0.07*math.sqrt(k); h=r.uniform(0.45,1.0)*(1.1 if k<3 else 1); rad=r.uniform(0.06,0.085)
        cx,cy=math.cos(a)*d, math.sin(a)*d; lean=r.normal(0,0.05,2)
        prof=[(rad*1.1,-0.05)]+[(rad*(1-0.15*(i/10)),h*i/10) for i in range(1,11)]+[(rad*0.75,h+rad*0.35),(rad*0.35,h+rad*0.6),(0.002,h+rad*0.68)]
        P=[];Cc=[];sides=20; nn=len(prof)
        for i,(rr,z) in enumerate(prof):
            for j in range(sides):
                b=TAU*j/sides; fz=z/max(h,1e-6); bump=1+0.10*abs(math.sin(b*9+z*60))*abs(math.sin(z*48-b*4))+0.03*math.sin(z*25)
                p=np.array([cx+lean[0]*z+rr*bump*math.cos(b), cy+lean[1]*z+rr*bump*math.sin(b), z]); P.append(p)
                fuzz=0.5+0.5*math.sin(b*13+z*90)*math.sin(z*55-b*5)
                base=lerp(C(0.70,0.58,0.40),C(0.95,0.86,0.66),min(1,fz*1.1)); base=lerp(base,C(1.0,0.97,0.85),0.35*fuzz)
                Cc.append(base*(0.55+0.45*min(1,0.2+fz)))
        M.add(P,grid_idx(nn,sides,True)[:, ::-1],np.array(Cc))
    return M
def tableC(seed=3):
    r=np.random.default_rng(seed); M=Mesh(); NR,NA=14,64
    # stalk
    lathe(M,[(0.10,-0.05),(0.09,0.15),(0.07,0.35),(0.09,0.48),(0.16,0.55)],12,col=C(0.62,0.55,0.42))
    P=[];Cc=[]; z0=0.56
    for i in range(NR+1):
        t=i/NR; rr=0.05+0.95*t
        for j in range(NA):
            a=TAU*j/NA; wob=1+0.06*math.sin(a*5+seed)+0.04*math.sin(a*11)
            z=z0+0.05*t-0.06*t*t + 0.010*abs(math.sin(a*44+math.sin(t*7)*2))+0.006*math.sin(t*60+a*9)
            P.append((rr*wob*math.cos(a), rr*wob*math.sin(a), z))
            streak=0.5+0.5*math.sin(a*48+t*6)
            Cc.append(lerp(lerp(C(0.48,0.56,0.42),C(0.78,0.86,0.66),0.45*streak+0.25*t),C(0.95,0.98,0.85),ss(0.86,0.99,t)))
    top=grid_idx(NR+1,NA,True); P=np.array(P); n0=len(P)
    # underside a little below, darker
    Pb=P.copy(); Pb[:,2]-=0.045+0.02*np.hypot(P[:,0],P[:,1]); Cb=np.array(Cc)*0.55
    M.add(np.vstack([P,Pb]), np.vstack([top, top[:, ::-1]+n0]), np.vstack([Cc,Cb]))
    # rim: stitch top and bottom edge
    rimI=[]; o=M.n-2*n0
    a0=NR*NA
    for j in range(NA):
        a=a0+j; b=a0+(j+1)%NA; rimI+=[(o+a,o+b,o+n0+a),(o+b,o+n0+b,o+n0+a)]
    M.I.append(np.array(rimI)); 
    # little upturned branchlet fingers on the top
    return M
def stagC(seed=4, depth=4):
    r=np.random.default_rng(seed); M=Mesh()
    def grow(p,d,L,rad,depth):
        e=p+d*L; m=(p+e)/2+r.normal(0,0.02,3)
        tip=depth==0
        tube(M,[p,m,e],[rad,rad*0.9,rad*0.8],6,cap=tip,colf=lambda t,a,q: lerp(C(0.78,0.52,0.30),C(1.0,0.86,0.62),min(1,(q[2]+0.1)*0.9))*(1.15 if tip and t>0.8 else 1))
        if depth==0: return
        for i in range(2 if depth<3 else 3):
            nd=d+np.array([r.normal(0,0.55),r.normal(0,0.55),0.45]); nd/=np.linalg.norm(nd); grow(e,nd,L*r.uniform(0.65,0.85),rad*0.78,depth-1)
    for k in range(5):
        a=r.uniform(0,TAU); d=np.array([math.cos(a)*0.45,math.sin(a)*0.45,1]); d/=np.linalg.norm(d)
        grow(np.array([math.cos(a)*0.06,math.sin(a)*0.06,-0.05]),d,0.30 if depth==4 else 0.38,0.05,depth)
    return M
def tubeS(seed=5):
    r=np.random.default_rng(seed); M=Mesh()
    for k in range(5):
        a=r.uniform(0,TAU); d=0 if k==0 else r.uniform(0.16,0.28); h=r.uniform(0.30,0.62); rad=r.uniform(0.11,0.16)
        cx,cy=math.cos(a)*d,math.sin(a)*d
        out=[(rad*0.8,-0.05)]+[(rad*(0.85+0.55*(i/8)**1.6),h*i/8) for i in range(1,9)]+[(rad*1.45,h+0.015)]
        inn=[(rad*1.32,h+0.008),(rad*1.15,h-0.03),(rad*1.0,h-0.15),(rad*0.85,h*0.5)]
        lathe(M,out,18,colf=lambda t,b,p: lerp(C(0.95,0.72,0.30),C(1.0,0.93,0.55),t)*(0.9+0.1*math.sin(b*9+p[2]*30)),ctr=(cx,cy,0))
        P=[];Cc=[]
        for i,(rr,z) in enumerate(inn):
            for j in range(18):
                b=TAU*j/18; P.append((cx+rr*math.cos(b),cy+rr*math.sin(b),z)); Cc.append(C(0.35,0.16,0.08))
        M.add(P,grid_idx(len(inn),18,True),np.array(Cc))
    return M
def softT(seed=6):
    r=np.random.default_rng(seed); M=Mesh(); col=[C(1.0,0.35,0.45),C(1.0,0.55,0.25),C(0.95,0.40,0.75)][seed%3]
    trunk=C(0.98,0.85,0.88)
    def grow(p,d,L,rad,depth):
        e=p+d*L; tube(M,[p,(p+e)/2,e],[rad,rad*0.92,rad*0.84],7,cap=False,col=trunk)
        if depth==0:
            V,F=icosphere(0); 
            for q in range(4):
                c=e+r.normal(0,0.03,3); s=r.uniform(0.03,0.045); M.add(c+V*s,F,np.tile(col*(0.9+0.2*r.random()),(len(V),1)))
            return
        for i in range(3):
            nd=d+np.array([r.normal(0,0.6),r.normal(0,0.6),0.25]); nd/=np.linalg.norm(nd); grow(e,nd,L*0.7,rad*0.68,depth-1)
    grow(np.array([0,0,-0.05]),np.array([0,0,1.0]),0.35,0.07,3)
    return M
def anemC(seed=7, NT=100):
    r=np.random.default_rng(seed); M=Mesh(); UV=[]
    lathe(M,[(0.30,-0.05),(0.28,0.12),(0.32,0.20),(0.36,0.23)],24,col=C(0.95,0.55,0.62))
    UV+= [(0,0)]*M.n
    disc=Mesh(); lathe(disc,[(0.36,0.23),(0.2,0.26),(0.05,0.27),(0.001,0.27)],24,col=C(0.98,0.80,0.70)); P,I,Cc=disc.arrays(); M.add(P,I,Cc); UV+=[(0,0)]*len(P)
    for k in range(NT):
        t=math.sqrt(r.uniform(0.15,1)); a=r.uniform(0,TAU); x,y=t*0.33*math.cos(a),t*0.33*math.sin(a); L=r.uniform(0.45,0.75); out=r.uniform(0.35,1.0); wv=r.uniform(0,TAU)
        pts=[]; 
        for i in range(7):
            u=i/6; pts.append((x+math.cos(a)*out*L*u*0.8+0.04*math.sin(u*7+wv)*math.sin(a+1.6), y+math.sin(a)*out*L*u*0.8+0.04*math.sin(u*7+wv)*math.cos(a+1.6), 0.26+L*u*(1-0.4*out*u)+0.05*math.sin(u*3)))
        n0=M.n; tube(M,pts,[0.04,0.038,0.035,0.032,0.03,0.03,0.035],5,colf=lambda u,b,p: lerp(C(0.92,0.55,0.75),C(1.0,0.92,0.80),ss(0.6,1.0,u)))
        ph=r.uniform(0,1); cnt=M.n-n0; UV+= [(ph, (min(6,i//5)/6) if i<35 else 1.0) for i in range(cnt)]
    return M, np.array(UV)
def rockR(seed=8, sub=4):
    V,F=icosphere(sub); V=V.copy(); n=noise3(V,1.1,seed,4)*0.22+noise3(V,3.5,seed+5,3)*0.05
    V=V*(1+n)[:,None]; V[:,2]=np.where(V[:,2]<-0.2,-0.2,V[:,2]); V[:,2]=V[:,2]*0.7+0.14; V[:,0]*=1.2
    pat=noise3(V,1.8,seed+11); pat2=noise3(V,3.2,seed+13)
    base=np.tile(C(0.78,0.70,0.60),(len(V),1))
    pink=np.tile(C(0.92,0.55,0.62),(len(V),1)); green=np.tile(C(0.50,0.62,0.38),(len(V),1)); purp=np.tile(C(0.62,0.48,0.72),(len(V),1)); cream=np.tile(C(0.92,0.86,0.72),(len(V),1))
    col=lerp(base,pink,ss(0.25,0.55,pat)[:,None]); col=lerp(col,green,ss(0.35,0.6,-pat)[:,None]*ss(0.1,0.6,V[:,2])[:,None]); col=lerp(col,purp,0.6*ss(0.55,0.8,pat2)[:,None]); col=lerp(col,cream,0.5*ss(0.5,0.8,-pat2)[:,None])
    col*=(0.82+0.18*noise3(V,7,seed+17)[:,None])
    M=Mesh(); M.add(V,F,col); return M
def fanC(seed=9, NA=72, NR=30):
    r=np.random.default_rng(seed); M=Mesh(); P=[];Cc=[]
    col=[C(0.80,0.22,0.50),C(0.95,0.45,0.28),C(0.62,0.30,0.88)][seed%3]
    for i in range(NR+1):
        t=i/NR
        for j in range(NA+1):
            a=-1.2+2.4*j/NA; edge=1+0.12*math.sin(a*5+seed)+0.07*math.sin(a*11)
            rr=0.08+0.95*t*edge*(1-0.18*abs(a))
            P.append((math.sin(a)*rr, 0.06*math.sin(a*2.5+t*2)+0.05*t*t, 0.08+math.cos(a)*rr*1.08))
    P=np.array(P)
    q=P*np.array([1,0,1]); f1=noise3(q*1.0,3.2,seed,2); f2=noise3(q*1.0,3.2,seed+7,2)
    net=np.maximum(ss(0.80,0.97,np.abs(np.sin(f1*9))),ss(0.80,0.97,np.abs(np.sin(f2*9))))
    rib=np.zeros(len(P))
    for i in range(NR+1):
        for j in range(NA+1):
            a=-1.2+2.4*j/NA; rib[i*(NA+1)+j]=ss(0.93,0.995,abs(math.cos(a*4.0)))*(1-0.5*i/NR)
    v=np.clip(np.maximum(net,rib),0,1)
    Cc=np.tile(col,(len(P),1))*(0.38+0.62*v[:,None])
    M.add(P,grid_idx(NR+1,NA+1,False),Cc)
    tube(M,[(0,0,-0.05),(0,0.01,0.12)],[0.045,0.03],6,col=col*0.6)
    return M
def wallC(seed=10):
    """a panel of tiered plating coral (Montipora/Turbinaria scrolls) on a reef backing: 1 unit wide, 1 tall, faces -y"""
    r=np.random.default_rng(seed); M=Mesh()
    # backing: rough sheet
    NX,NZ=48,48; P=[];Cc=[]
    for i in range(NZ):
        for j in range(NX):
            x=-0.5+j/(NX-1); z=i/(NZ-1); P.append((x,0,z))
    P=np.array(P); P[:,1]=0.04*noise3(P*np.array([1,0,1]),2.5,seed)+0.02*noise3(P,7,seed+1)
    col=lerp(np.tile(C(0.55,0.45,0.42),(len(P),1)),np.tile(C(0.75,0.45,0.55),(len(P),1)),ss(0.0,0.5,noise3(P,2.2,seed+2))[:,None])
    M.add(P,grid_idx(NZ,NX,False)[:, ::-1],col)
    cols=[C(0.70,0.50,0.85),C(0.95,0.60,0.40),C(0.60,0.80,0.55),C(0.95,0.75,0.45),C(0.85,0.45,0.60)]
    for k in range(34):
        cx=r.uniform(-0.45,0.45); cz=r.uniform(0.05,0.95); R=r.uniform(0.06,0.14); c=cols[r.integers(len(cols))]
        # a scroll plate: half disc sticking out from the wall, curling up at the rim
        NA,NR=18,6; Pp=[];Cp=[]
        for i in range(NR+1):
            t=i/NR
            for j in range(NA+1):
                a=math.pi*j/NA; x=cx+math.cos(a)*R*t*1.1; y=-math.sin(a)*R*t-0.01; z=cz+0.02*t*t*R*8*(0.5+0.5*math.sin(a))-0.01*t
                Pp.append((x,y,z)); Cp.append(c*(0.6+0.4*t)*(0.9+0.1*math.sin(a*20)))
        Pp=np.array(Pp); n0=len(Pp); Pb=Pp.copy(); Pb[:,2]-=0.012
        I=grid_idx(NR+1,NA+1,False)
        M.add(np.vstack([Pp,Pb]),np.vstack([I[:, ::-1],I+n0]),np.vstack([Cp,np.array(Cp)*0.5]))
    return M
PIECES={}

def pinnC(seed=21, H=10.0):
    """a reef bommie: coral heads grown one on another into a column from the sand up, lumpy, crusted with coralline"""
    r=np.random.default_rng(seed); M=Mesh()
    # the core column
    NZ,NA=48,32; P=[]
    zs=np.linspace(0,H,NZ)
    def rad(z):
        t=z/H; return 1.05+1.0*ss(0.14,0.0,t) - 0.20*ss(0.15,0.55,t) + 0.30*ss(0.75,1.0,t)
    for z in zs:
        for j in range(NA):
            a=TAU*j/NA; P.append((rad(z)*math.cos(a), rad(z)*math.sin(a), z))
    P=np.array(P); I=grid_idx(NZ,NA,True)[:, ::-1]
    ctr=len(P); P=np.vstack([P,[[0,0,H+0.25]]]); I=np.vstack([I,np.array([((NZ-1)*NA+(j+1)%NA,(NZ-1)*NA+j,ctr) for j in range(NA)])])
    d=P.copy(); d[:,2]=0; ln=np.linalg.norm(d,axis=1)+1e-6; nrm=d/ln[:,None]
    q=P*np.array([1,1,0.55])
    # big lumps: each a coral head bulging out of the column
    lump=np.zeros(len(P))
    for k in range(int(H*1.6)):
        z=r.uniform(0.3,H); a=r.uniform(0,TAU); c=np.array([math.cos(a)*rad(z),math.sin(a)*rad(z),z]); rr=r.uniform(0.7,1.3)
        lump+=0.55*np.exp(-((P-c)**2).sum(1)/(rr*rr))
    n=noise3(q,0.35,seed,4)*0.35+noise3(P,1.2,seed+3,3)*0.10+lump
    P[:ctr]+=nrm[:ctr]*n[:ctr,None]; P[:,2]=np.maximum(P[:,2],-0.15)
    pat=noise3(P,0.55,seed+11); pat2=noise3(P,1.1,seed+13)
    base=np.tile(C(0.74,0.66,0.58),(len(P),1)); pink=np.tile(C(0.90,0.52,0.60),(len(P),1)); green=np.tile(C(0.48,0.60,0.38),(len(P),1)); purp=np.tile(C(0.58,0.46,0.70),(len(P),1)); cream=np.tile(C(0.92,0.86,0.72),(len(P),1))
    col=lerp(base,pink,ss(0.25,0.55,pat)[:,None]); col=lerp(col,green,ss(0.35,0.6,-pat)[:,None]); col=lerp(col,purp,0.55*ss(0.55,0.8,pat2)[:,None]); col=lerp(col,cream,0.45*ss(0.5,0.8,-pat2)[:,None])
    col*=(0.80+0.20*noise3(P,2.5,seed+17)[:,None]); col*=(0.62+0.38*ss(0.0,1.6,P[:,2]))[:,None]
    col=col*0.42+0.04     # dark: it is the shadow between the coral heads now
    M.add(P,I,col); return M

def plateC(seed=22, rx=3.0, ry=1.3, NR=18, NA=120):
    """plating coral: one thin wavy plate with an upturned rim, growth rings, no stalk (it grows off the bommie behind)"""
    r=np.random.default_rng(seed); P=[];Cc=[]
    for i in range(NR+1):
        t=i/NR
        for j in range(NA):
            a=TAU*j/NA; wob=1+0.07*math.sin(a*5+seed)+0.05*math.sin(a*13+seed*2)+0.03*math.sin(a*29)
            x=rx*t*wob*math.cos(a); y=ry*t*wob*math.sin(a)
            z=0.10*ss(0.75,1.0,t)+0.012*math.sin(t*38+a*3)+0.02*math.sin(x*1.7+seed)
            P.append((x,y,z))
            ring=0.5+0.5*math.sin(t*46+math.sin(a*7)*1.5)
            Cc.append(lerp(lerp(C(0.46,0.54,0.40),C(0.76,0.84,0.64),0.35*ring+0.3*t),C(0.96,0.98,0.86),ss(0.88,1.0,t)))
    P=np.array(P); n0=len(P); top=grid_idx(NR+1,NA,True)
    tt=np.repeat(np.linspace(0,1,NR+1),NA)
    Pb=P.copy(); Pb[:,2]-=0.05+0.10*ss(0.55,1.0,tt)*(1-ss(0.97,1.0,tt)); Cb=np.array(Cc)*0.55
    M=Mesh(); M.add(np.vstack([P,Pb]), np.vstack([top, top[:, ::-1]+n0]), np.vstack([Cc,Cb]))
    a0=NR*NA; rim=[]
    for j in range(NA):
        a=a0+j; b=a0+(j+1)%NA; rim+=[(a,b,n0+a),(b,n0+b,n0+a)]
    M.I.append(np.array(rim)); return M
