"""green sea turtle (Chelonia mydas), from the Australian Museum and NatureFiji photos: a smooth heart-shaped shell of olive-brown
scutes with sunburst streaks, pale yellow plastron, a short rounded head with a beak, the scales of head and flippers dark with
pale borders; long paddle front flippers, short rounded rear ones. Game model space: x forward, y up, z sideways; length ~1."""
import numpy as np, math, pickle, json, sys
sys.path.insert(0,'/home/claude/reef3')
from glw import write
TAU=2*math.pi
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def C(*a): return np.array(a,float)
def mix(a,b,t): return a+(b-a)*np.asarray(t)[...,None]
def nrms(P,F):
    n=np.zeros_like(P); fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])
    for k in range(3): np.add.at(n,F[:,k],fn)
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9)
def grid(nr,na,closed=True):
    F=[]
    for i in range(nr-1):
        for j in range(na if closed else na-1):
            a=i*na+j; b=i*na+(j+1)%na; c=a+na; d=b+na; F+=[(a,c,b),(b,c,d)]
    return np.array(F)
def scales(u,v,f=1.0):   # dark scales with pale borders, from two coordinates on the skin
    q=np.abs(np.sin(u*f))*np.abs(np.sin(v*f+0.6*np.sin(u*f*0.5)))
    return ss(0.08,0.30,q)    # 1 inside a scale, 0 on its border
parts=[]
# ---- the shell ----
NR,NA=30,96
def outline(a):   # heart-shaped: wide at the shoulders, a point at the tail
    c,s=math.cos(a),math.sin(a)
    rx=0.30 if c>0 else 0.36; rz=0.25
    r=1/math.sqrt((c/rx)**2+(s/rz)**2)
    r*=1+0.06*max(0,-c)**3-0.04*max(0,c)**4 + 0.02*math.cos(2*a)
    return r
top=[];bot=[]
for i in range(NR):
    t=i/(NR-1)
    for j in range(NA):
        a=TAU*j/NA; r=outline(a)*t; x=math.cos(a)*r-0.04; z=math.sin(a)*r
        h=0.135*(1-t**2.4)**0.55; top.append((x,h,z)); bot.append((x,-0.055*(1-t**3)**0.5,z))
top=np.array(top); bot=np.array(bot); F=grid(NR,NA)
P=np.vstack([top,bot]); Ft=np.vstack([F, F[:,::-1]+len(top)])
# shell colours: scutes (5 vertebral down the middle, 4 costal a side, a ring of marginals), seams dark, each scute streaked
x=top[:,0]; z=top[:,2]; tt=np.repeat(np.linspace(0,1,NR),NA); ang=np.tile(np.linspace(0,TAU,NA,endpoint=False),NR)
vert=np.abs(z)<0.075+0.02*np.cos(x*12)
vx=np.floor((x+0.38)/0.13); cx=np.floor((np.abs(z)-0.075)/0.0)*0 if False else None
seam=np.zeros(len(top))
k1=(x+0.38)/0.13; seam=np.maximum(seam, vert*ss(0.88,0.98,np.abs(k1-np.round(k1))*2))           # between vertebrals
seam=np.maximum(seam, ss(0.012,0.0,np.abs(np.abs(z)-(0.075+0.02*np.cos(x*12)))))                  # vertebral edges
k2=(x+0.30)/0.15; seam=np.maximum(seam, (~vert)*(tt<0.86)*ss(0.86,0.97,np.abs(k2-np.round(k2))*2))   # between costals
seam=np.maximum(seam, ss(0.012,0.0,np.abs(tt-0.87)))                                              # the marginal ring
k3=ang/TAU*26; seam=np.maximum(seam,(tt>0.87)*ss(0.85,0.97,np.abs(k3-np.round(k3))*2))
# the sunburst streaks in each scute
cxs=np.where(vert,np.round(k1),np.round(k2)); local=np.where(vert,(k1-np.round(k1)),(k2-np.round(k2)))
streak=0.5+0.5*np.sin(np.arctan2(np.abs(z)-np.where(vert,0,0.16),local+1e-3)*9+cxs*1.7)
base=mix(C(0.30,0.24,0.10),C(0.66,0.52,0.22),streak*ss(0.0,0.8,1-np.abs(local)*2))
base=mix(base,C(0.42,0.40,0.18),0.35*ss(0.3,0.9,np.sin(x*31+z*17)*np.sin(z*23-x*9)))
base=mix(base,C(0.20,0.15,0.08),ss(0.85,1.0,tt)*0.4)
shellC=mix(base,C(0.16,0.12,0.06),seam*0.55)
plaC=np.tile(C(0.92,0.85,0.55),(len(bot),1))*(0.85+0.15*scales(bot[:,0]*30,bot[:,2]*30))[:,None]
col=np.vstack([shellC,plaC]); ao=np.r_[0.75+0.25*(1-tt**4), np.full(len(bot),0.7)]
parts.append(dict(name='f3turtle_shell',mat='f3turtle_shell',pos=P,nrm=nrms(P,Ft),col=np.c_[np.clip(col,0,1),ao],idx=Ft,double=False))
# ---- head and neck: a short thick neck mostly under the shell, a rounded head wider than tall, a short blunt beak ----
NU,NV=28,36; Hp=[]; lat=[]
cx,cy=0.335,0.012; RX,RY,RZ=0.090,0.052,0.062
for i in range(NU+1):
    th=math.pi*i/NU
    for j in range(NV):
        ph=TAU*j/NV; ex=math.cos(th); ey=math.sin(th)*math.sin(ph); ez=math.sin(th)*math.cos(ph)
        xl=ex   # -1 back .. 1 front
        tap=1-0.38*max(0,xl)**2                           # narrows to the snout
        y=ey*RY*tap*(0.92 if ey>0 else 1.0) - 0.012*max(0,xl)**3
        if ey>0: y*=1-0.25*max(0,xl)                      # the brow slopes down to the beak
        z=ez*RZ*tap*(1+0.12*max(0,-xl))                   # broad at the back of the skull
        Hp.append((cx+ex*RX, cy+y, z)); lat.append(xl)
Hp=np.array(Hp); lat=np.array(lat); Fh=grid(NU+1,NV)
# the neck: a tube from under the shell to the back of the head
nP=[]; 
for i in range(8):
    s_=i/7; xn=0.17+0.10*s_; rr=0.060-0.008*s_
    for j in range(NV): ph=TAU*j/NV; nP.append((xn, 0.0+rr*0.80*math.sin(ph), rr*math.cos(ph)))
nP=np.array(nP); Fn=grid(8,NV)+len(Hp)
Hp=np.vstack([Hp,nP]); Fh=np.vstack([Fh,Fn]); lat=np.r_[lat,np.full(len(nP),-1.2)]
skin=mix(C(0.86,0.78,0.52),C(0.26,0.20,0.10),scales(Hp[:,0]*38,Hp[:,2]*38+Hp[:,1]*30))   # big head scales
skin=mix(skin,C(0.86,0.80,0.60),ss(0.005,-0.025,Hp[:,1]))                                 # pale throat and chin
skin=mix(skin,C(0.20,0.16,0.08),ss(0.86,0.98,lat))                                        # the beak
mouth=(np.abs(Hp[:,1]-(cy-0.012))<0.0045)&(lat>0.55); skin[mouth]=C(0.10,0.08,0.05)
parts.append(dict(name='f3turtle_head',mat='f3turtle_head',pos=Hp,nrm=nrms(Hp,Fh),col=np.c_[np.clip(skin,0,1),np.full(len(Hp),0.95)],idx=Fh,double=False))
# eyes
def sphere(c,r,nu=10,nv=8):
    P=[]; 
    for i in range(nv+1):
        th=math.pi*i/nv
        for j in range(nu): ph=TAU*j/nu; P.append((c[0]+r*math.sin(th)*math.cos(ph), c[1]+r*math.cos(th), c[2]+r*math.sin(th)*math.sin(ph)))
    return np.array(P), grid(nv+1,nu)
eP=[];eF=[];o=0
for sz in (1,-1):
    p,f=sphere((0.368,0.026,0.047*sz),0.0115); eP.append(p); eF.append(f+o); o+=len(p)
eP=np.vstack(eP); eF=np.vstack(eF)
parts.append(dict(name='f3turtle_eye',mat='f3turtle_eye',pos=eP,nrm=nrms(eP,eF),col=np.c_[np.tile(C(0.06,0.05,0.04),(len(eP),1)),np.ones(len(eP))],idx=eF,double=False))
# ---- flippers (pivot at the origin, reaching out along +z) ----
def flipper(L, chord, sweep, NS=22, NC=9, rounded=False):
    P=[];U=[];V=[]
    for i in range(NS):
        s=i/(NS-1)
        c=chord*((1-s)**0.5*(0.55+0.45*math.sin(min(1,s*2.2)*math.pi/2)) if not rounded else chord*math.sqrt(max(0,1-s**2.2)))+0.008
        ze=L*s; xe=-sweep*s**1.4+0.01*math.sin(s*3)          # swept back toward the tip
        for j in range(NC):
            v=j/(NC-1)
            xx=xe+c*0.35-c*v                                   # leading edge at the front
            thick=0.022*(1-s*0.6)*(1-v)**0.6*(v)**0.3+0.003
            P.append((xx, thick, ze)); U.append(s); V.append(v)
    P=np.array(P); n=len(P); Pb=P.copy(); Pb[:,1]=-P[:,1]*0.7
    Ft=[]
    for i in range(NS-1):
        for j in range(NC-1):
            a=i*NC+j; b=a+1; c_=a+NC; d=c_+1; Ft+=[(a,b,c_),(b,d,c_)]
    Ft=np.array(Ft); rim=[]
    edge=[i*NC for i in range(NS)]+[(NS-1)*NC+j for j in range(1,NC)]+[i*NC+NC-1 for i in range(NS-2,-1,-1)]
    for e0,e1 in zip(edge[:-1],edge[1:]): rim+=[(e0,e1+n,e1),(e0,e0+n,e1+n)]
    PP=np.vstack([P,Pb]); FF=np.vstack([Ft,Ft[:,::-1]+n,np.array(rim)])
    U=np.r_[U,U]; V=np.r_[V,V]
    colr=mix(C(0.88,0.80,0.55),C(0.30,0.23,0.12),scales(PP[:,2]*55,PP[:,0]*55))
    colr=mix(colr,C(0.80,0.74,0.52),ss(0.0,-0.004,PP[:,1])*0.5)
    return PP,FF,np.c_[np.clip(colr,0,1),0.85+0.15*U]
for nm,(L,ch,sw,rd) in {'f3turtle_ff':(0.46,0.13,0.20,False),'f3turtle_bf':(0.19,0.13,0.06,True)}.items():
    P,F,Cc=flipper(L,ch,sw,rounded=rd); parts.append(dict(name=nm,mat=nm,pos=P,nrm=nrms(P,F),col=Cc,idx=F,double=True))
for p in parts: print(p['name'],len(p['idx']))
fish=pickle.load(open('/home/claude/reef3/fish_parts.pkl','rb')); fish=[p for p in fish if not p['name'].startswith('f3turtle_')]
pickle.dump(parts,open('/home/claude/reef3/turtle_parts.pkl','wb'))
print('bytes',write('/home/claude/reef3/rf3_fish.json', fish+parts))
