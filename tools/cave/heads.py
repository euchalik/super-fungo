_last_sizes=[]
"""coral heads to cover the cave rock: low-poly prototypes (z up, base at z=0, radius ~1), then packed over a surface"""
import numpy as np, math, sys
sys.path.insert(0,'/home/claude/reef3')
from reeflib import noise3, icosphere, Mesh
TAU=2*math.pi
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def C(*a): return np.array(a,float)
def lerp(a,b,t): return a+(b-a)*t
def dome(sub, seed, flat=0.75):
    V,F=icosphere(sub); V=V.copy(); keep=V[:,2]>-0.3
    F=F[keep[F].all(1)]; V[:,2]=np.maximum(V[:,2],-0.3)*flat+0.3*flat
    return V,F
def brain(seed):
    V,F=dome(3,seed,0.78)
    w=V+0.25*np.c_[noise3(V,0.9,seed),noise3(V,0.9,seed+1),noise3(V,0.9,seed+2)]
    m=np.sin(noise3(w,1.3,seed+3,3)*18); dep=ss(0,0.6,1-np.abs(m))
    V=V*(1-0.07*dep)[:,None]
    pal=[(C(0.90,0.84,0.58),C(0.38,0.40,0.20)),(C(0.74,0.80,0.52),C(0.30,0.36,0.18)),(C(0.86,0.72,0.50),C(0.42,0.30,0.18)),(C(0.80,0.84,0.62),C(0.34,0.42,0.28)),(C(0.90,0.80,0.52),C(0.45,0.36,0.16)),(C(0.66,0.78,0.70),C(0.26,0.36,0.32))][seed%6]
    col=lerp(np.tile(pal[0],(len(V),1)),np.tile(pal[1],(len(V),1)),dep[:,None]); return V,F,col
def boulder(seed):
    V,F=dome(3,seed,0.85)
    knob=np.abs(np.sin(V[:,0]*22+noise3(V,1,seed)*2)*np.sin(V[:,1]*22)*np.sin(V[:,2]*22+1))**0.5   # polyp bumps
    lob=noise3(V,0.7,seed+1,2)
    V=V*(1+0.07*lob+0.035*knob)[:,None]
    pal=[C(0.78,0.66,0.40),C(0.86,0.76,0.42),C(0.62,0.66,0.38),C(0.72,0.56,0.38),C(0.60,0.48,0.70),C(0.50,0.62,0.78)][seed%6]
    col=np.tile(pal,(len(V),1))*(0.62+0.45*knob)[:,None]*(0.9+0.15*lob)[:,None]; return V,F,col
def knob(seed):
    V,F=dome(3,seed,0.5)
    V=V*(1+0.08*noise3(V,1.2,seed,2))[:,None]
    pal=[C(0.80,0.58,0.34),C(0.70,0.62,0.40),C(0.88,0.62,0.30),C(0.62,0.52,0.36),C(0.90,0.50,0.40),C(0.66,0.48,0.62)][seed%6]
    col=np.tile(pal,(len(V),1))*(0.85+0.2*noise3(V,3,seed+5,2))[:,None]; return V,F,col
def fingers(seed):
    r=np.random.default_rng(seed); P=[];F=[];Cc=[]; n=0; sides=8
    pal=[C(0.66,0.50,0.74),C(0.82,0.62,0.66),C(0.84,0.78,0.56),C(0.72,0.70,0.48)][seed%4]
    for k in range(7):
        a=r.uniform(0,TAU); d=0 if k==0 else r.uniform(0.25,0.75); h=r.uniform(0.6,1.3); rad=r.uniform(0.11,0.16)
        cx,cy=math.cos(a)*d,math.sin(a)*d; lean=r.normal(0,0.12,2)
        rings=[(rad*1.1,0),(rad,h*0.5),(rad*0.9,h*0.85),(rad*0.6,h),(0.02,h+rad*0.4)]
        for i,(rr,z) in enumerate(rings):
            for j in range(sides):
                b=TAU*j/sides; P.append((cx+lean[0]*z+rr*math.cos(b), cy+lean[1]*z+rr*math.sin(b), z)); Cc.append(pal*(0.55+0.45*z/(h+0.3)+0.15*(i==4)))
        for i in range(len(rings)-1):
            for j in range(sides):
                a0=n+i*sides+j; b0=n+i*sides+(j+1)%sides; c0=a0+sides; d0=b0+sides; F+=[(a0,b0,c0),(b0,d0,c0)]
        n+=len(rings)*sides
    return np.array(P),np.array(F),np.array(Cc)
def plate(seed):
    r=np.random.default_rng(seed); NR,NA=5,26; P=[];Cc=[]
    pal=[C(0.45,0.62,0.45),C(0.55,0.70,0.70),C(0.75,0.65,0.45),C(0.60,0.50,0.70)][seed%4]
    for i in range(NR+1):
        t=i/NR
        for j in range(NA):
            a=TAU*j/NA; wob=1+0.12*math.sin(a*3+seed)+0.06*math.sin(a*7)
            P.append((1.0*t*wob*math.cos(a)+0.55, 0.8*t*wob*math.sin(a), 0.10*ss(0.7,1,t)+0.03*math.sin(t*20)))
            Cc.append(lerp(pal*0.6,lerp(pal,C(0.95,0.97,0.88),ss(0.85,1,t)),t))
    P=np.array(P); n0=len(P); Fi=[]
    for i in range(NR):
        for j in range(NA):
            a=i*NA+j; b=i*NA+(j+1)%NA; c=a+NA; d=b+NA; Fi+=[(a,c,b),(b,c,d)]
    Fi=np.array(Fi); Pb=P.copy(); Pb[:,2]-=0.05
    return np.vstack([P,Pb]), np.vstack([Fi,Fi[:,::-1]+n0]), np.vstack([Cc,np.array(Cc)*0.5])
PROTOS={}
def proto(kind,seed):
    k=(kind,seed%6)
    if k not in PROTOS: PROTOS[k]={'brain':brain,'boulder':boulder,'knob':knob,'fingers':fingers,'plate':plate}[kind](seed%6)
    return PROTOS[k]
def basis(n):
    n=n/np.linalg.norm(n); a=np.array([0,1.0,0]) if abs(n[1])<0.9 else np.array([1.0,0,0])
    t=np.cross(a,n); t/=np.linalg.norm(t); b=np.cross(n,t); return t,b,n
def cover(V, N, ok, rng, lane=None, avoid=None, up=np.array([0,1.0,0])):
    """V,N: surface vertices/normals (game-native, y up). ok(i): may place here. lane(p)->True if heads must stay flat there.
       returns P,F,C (colour with AO in alpha)"""
    order=rng.permutation(len(V)); cell={}; placed=[]
    def near(p,r):
        k=tuple(np.floor(p/1.0).astype(int)); best=9
        for dx in (-1,0,1):
            for dy in (-1,0,1):
                for dz in (-1,0,1):
                    for q,rq in cell.get((k[0]+dx,k[1]+dy,k[2]+dz),[]):
                        if np.linalg.norm(p-q) < (r+rq)*0.70: return True
        return False
    Pall=[];Fall=[];Call=[]; n=0; global _last_sizes; _last_sizes=[]
    for i in order:
        if not ok(i): continue
        p=V[i]; nv=N[i]/ (np.linalg.norm(N[i])+1e-9)
        if avoid is not None and avoid(p): continue
        flat=lane(p) if lane else False
        if flat: kind='knob'; s=rng.uniform(0.6,1.0)
        else:
            u=float(np.clip(noise3(p[None,:],0.16,91,2)[0]*0.5+0.5+rng.normal(0,0.12),0,0.999))
            if nv@up>0.5: kind=['brain','boulder','fingers','brain','plate'][int(u*5)]
            elif nv@up<-0.5: kind=['knob','boulder'][int(u*2)]
            else: kind=['boulder','plate','brain','fingers','plate','brain'][int(u*6)]
            if kind=='plate' and nv[2]<0.7: kind='brain'    # a shelf seen edge-on reads as a stick: only on faces that look at the camera
            s=rng.uniform(1.0,1.55)*(0.85 if kind=='knob' else 1)
        if near(p,s): continue
        pv=float(noise3(p[None,:],0.11,77,2)[0]); sd_=int((pv*0.5+0.5)*5.99)%6 if rng.random()<0.8 else int(rng.integers(0,6)); Pp,Fp,Cp=proto(kind,sd_)
        t,b,nn=basis(nv); ang=rng.uniform(0,TAU); ca,sa=math.cos(ang),math.sin(ang); t,b=t*ca+b*sa, -t*sa+b*ca
        if kind=='plate':   # a shelf: lies near flat, sticking out of the wall
            h=nv-up*(nv@up); h=h/(np.linalg.norm(h)+1e-9) if np.linalg.norm(h)>1e-3 else t
            nn=up*0.92+h*0.08; nn/=np.linalg.norm(nn); t=h; b=np.cross(nn,t)
            loc=Pp*s; W=p-h*0.45*s+up*rng.uniform(-0.1,0.1); SC=(s,s,s)
        else:
            sz=s
            if flat: sz=min(s, 0.07/0.5)     # flat knob: its top only 0.07 out of the rock
            loc=Pp*np.array([s,s,sz]); W=p-nn*(0.22*s if not flat else 0.0); SC=(s,s,sz)
        Pw=W+loc[:,0:1]*t+loc[:,1:2]*b+loc[:,2:3]*nn
        z=Pp[:,2]/max(Pp[:,2].max(),1e-6); ao=0.45+0.55*ss(0.0,0.6,z)
        _last_sizes.append(len(Pw)); Pall.append(Pw); Fall.append(Fp+n); Call.append(np.c_[np.clip(Cp,0,1),ao]); n+=len(Pw)
        k=tuple(np.floor(p/1.0).astype(int)); cell.setdefault(k,[]).append((p,s)); placed.append((p,s,kind, '%s%d'%(kind,sd_%6), np.r_[t*SC[0], b*SC[1], nn*SC[2], W]))
    return np.vstack(Pall), np.vstack(Fall), np.vstack(Call), placed
