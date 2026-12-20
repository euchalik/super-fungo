import sys, json, numpy as np, math
sys.path.insert(0,'/home/claude/lob'); sys.path.insert(0,'/home/claude/reef3')
from lobsim import g, acc, R, bones, par, world, parts as OLD
from glw import write
from fishlib import vnormals
TAU=2*math.pi
W0=world('idle',0)
J={nm:W0[bones.index(nm)][:3,3] for nm in ['body','t0','t1','t2','t3','t4','t5','fan']}
chain=['t0','t1','t2','t3','t4','t5','fan']; jx=[J[n][0] for n in chain]   # -0.32 ... -1.72
# old painted colors, in the rest pose, to carry the paint over
oldP=[];oldC=[]
for m in g['meshes']:
    nm=m['name'][3:]
    if m['name'].startswith('lb_') and nm in chain:
        pr=m['primitives'][0]; P=acc(pr['attributes']['POSITION']).astype(float); M=W0[bones.index(nm)]
        oldP.append(P@M[:3,:3].T+M[:3,3]); oldC.append(acc(pr['attributes']['COLOR_0']).astype(float)/65535)
oldP=np.vstack(oldP); oldC=np.vstack(oldC)
def paint(Pw, lift=0.0):
    out=np.zeros((len(Pw),4))
    for i in range(0,len(Pw),2000):
        d=((Pw[i:i+2000,None,:]-oldP[None])**2).sum(-1); k=np.argsort(d,1)[:,:4]; w=1/(np.take_along_axis(d,k,1)+1e-4)
        out[i:i+2000]=(oldC[k]*w[...,None]).sum(1)/w.sum(1)[:,None]
    out[:,:3]=np.clip(out[:,:3]*(1+lift),0,1); return out
def lerp(a,b,t): return a+(b-a)*t
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
# ---- the abdomen: one continuous shell; each segment's tergite flares at its rear and tucks under the one before ----
x0,x1=-0.25,-1.76; NX,NA=150,28
segj=[-0.32]+jx[1:]        # joints along x
def seg_u(x):
    for k in range(len(segj)-1):
        if x<=segj[k] and x>segj[k+1]: return k,(segj[k]-x)/(segj[k]-segj[k+1])
    return (0,(segj[0]-x)/(segj[0]-segj[1])) if x>segj[0] else (len(segj)-2,1.0)
P=[]; 
xs=np.linspace(x0,x1,NX)
for x in xs:
    t=(x0-x)/(x0-x1); H=lerp(0.30,0.18,t); Wd=lerp(0.33,0.205,t); cy=lerp(0.53,0.545,t)
    k,u=seg_u(x); u=min(max(u,0),1)
    fl=0.93+0.10*ss(0.0,0.9,u)**1.3 - 0.10*ss(0.93,1.0,u)   # flare to the rear lip, then the step down into the next
    if x>segj[0]: fl=0.93
    for j in range(NA):
        a=TAU*j/NA; ca,sa=math.cos(a),math.sin(a)
        z=Wd*fl*np.sign(ca)*abs(ca)**0.8
        if sa>=0: y=cy+H*fl*sa**0.85
        else:  # underside: flat middle, the pleura hang down at the sides, pointed at each segment's rear
            pl=0.70+0.30*abs(ca)**0.6*(0.85+0.3*ss(0.3,0.95,u))
            y=cy+H*0.78*sa*pl
        P.append((x,y,z))
P=np.array(P); I=[]
for i in range(NX-1):
    for j in range(NA):
        a=i*NA+j; b=i*NA+(j+1)%NA; c=(i+1)*NA+j; d=(i+1)*NA+(j+1)%NA; I+=[(a,c,b),(b,c,d)]
# close the front (inside the carapace) and the back (under the fan)
for end,ring in ((0,0),(1,NX-1)):
    ci=len(P); P=np.vstack([P,[P[ring*NA:(ring+1)*NA].mean(0)]])
    for j in range(NA):
        a=ring*NA+j; b=ring*NA+(j+1)%NA; I.append((a,b,ci) if end==0 else (b,a,ci))
abdP=P; abdI=np.array(I)
# ---- the tail fan: telson and two uropods a side, thin cupped plates, drooping a little so they read from the side ----
def leaf(base, ang, L, Wl, NI=14, NJ=9, droop=0.10, cup=0.05, rounded=True):
    Pt=[];
    for i in range(NI):
        s=i/(NI-1)
        for jj in range(NJ):
            v=-1+2*jj/(NJ-1)
            wv=Wl*(0.55+0.45*math.sin(min(1,s*1.15)*math.pi*0.5))*(1-(s**6 if rounded else 0)*0.65)
            lx=-L*s; lz=v*wv; ly=-droop*s*s + cup*(v*v)*s
            ca,sa=math.cos(ang),math.sin(ang)
            Pt.append((base[0]+lx*ca - lz*sa*0 + 0, base[1]+ly, base[2]+(-lx)*sa*0+lz))
    Pt=np.array(Pt)
    # rotate the leaf about the base by ang (around y)
    q=Pt-base; ca,sa=math.cos(ang),math.sin(ang); R2=np.array([[ca,0,sa],[0,1,0],[-sa,0,ca]]); Pt=q@R2.T+base
    top=[]; 
    for i in range(NI-1):
        for jj in range(NJ-1):
            a=i*NJ+jj; b=a+1; c=a+NJ; d=c+1; top+=[(a,c,b),(b,c,d)]
    n=len(Pt); Pb=Pt.copy(); Pb[:,1]-=0.022
    I2=np.array(top); Iall=np.vstack([I2, I2[:,::-1]+n])
    rim=[]
    edge=[i*NJ for i in range(NI)]+[(NI-1)*NJ+jj for jj in range(1,NJ)]+[i*NJ+NJ-1 for i in range(NI-2,-1,-1)]
    for e0,e1 in zip(edge[:-1],edge[1:]): rim+=[(e0,e1,e0+n),(e1,e1+n,e0+n)]
    return np.vstack([Pt,Pb]), np.vstack([Iall,np.array(rim)])
fy=0.57; fx=-1.70
leaves=[leaf(np.array([fx,fy,0.0]),0.0,0.46,0.14,droop=0.14)]
for side in (1,-1):
    leaves.append(leaf(np.array([fx+0.01,fy+0.005,0.08*side]), side*0.38,0.44,0.13,droop=0.15))
    leaves.append(leaf(np.array([fx+0.03,fy+0.01,0.14*side]), side*0.80,0.42,0.14,droop=0.16))
fanP=[];fanI=[];o=0
for Pl,Il in leaves: fanP.append(Pl); fanI.append(Il+o); o+=len(Pl)
fanP=np.vstack(fanP); fanI=np.vstack(fanI)
# ---- split into the bones' parts (by where each triangle sits), flat-shaded like the rest of the lantern lobster ----
newparts={}
def put(Pw, I, colw, fan=False):
    cen=Pw[I].mean(1)[:,0]
    for tri,cx in zip(I,cen):
        if fan: nm='fan'
        else:
            nm='t0'
            for k,n in enumerate(chain[:-1]):
                if cx<=segj[k]: nm=n
            if cx<=jx[-1]: nm='t5'
        newparts.setdefault(nm,[]).append(Pw[tri])
for nm in chain: newparts.setdefault(nm,[])
put(abdP,abdI,None); put(fanP,fanI,None,True)
out=[]
for nm,tris in newparts.items():
    T=np.array(tris).reshape(-1,3); n=len(T); I=np.arange(n).reshape(-1,3)
    fn=np.cross(T[1::3]-T[0::3],T[2::3]-T[0::3]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-9; N=np.repeat(fn,3,0)
    col=paint(T, 0.0 if nm!='fan' else 0.05)
    if nm=='fan':  # pale rims on the fan plates
        pass
    M=W0[bones.index(nm)]; Mi=np.linalg.inv(M)
    loc=T@Mi[:3,:3].T+Mi[:3,3]; nl=N@Mi[:3,:3].T; nl/=np.linalg.norm(nl,axis=1,keepdims=True)
    out.append((nm,loc,nl,col,I)); print(nm,len(I))
# ---- write rf2_crust back with the new tail parts, everything else as it was ----
allparts=[]
for m in g['meshes']:
    nm=m['name']; pr=m['primitives'][0]
    if nm.startswith('lb_') and nm[3:] in chain:
        q=[o for o in out if o[0]==nm[3:]][0]
        allparts.append(dict(name=nm,mat=nm,pos=q[1],nrm=q[2],col=q[3],idx=q[4],double=True,uv=np.zeros((len(q[1]),2))))
        continue
    A=pr['attributes']; col=acc(A['COLOR_0']).astype(float)/65535 if 'COLOR_0' in A else None
    allparts.append(dict(name=nm,mat=nm,pos=acc(A['POSITION']),nrm=acc(A['NORMAL']),col=col,idx=acc(pr['indices']),double=True,uv=acc(A['TEXCOORD_0']) if 'TEXCOORD_0' in A else None))
write('/home/claude/lob/rf2_crust.json', allparts)
j=json.load(open('/home/claude/lob/rf2_crust.json')); j['crustRig']=g['crustRig']; json.dump(j,open('/home/claude/lob/rf2_crust.json','w'),separators=(',',':'))
print('ok')
