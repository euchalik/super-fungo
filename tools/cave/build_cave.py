"""Coral caves from the reef's map: marching cubes over a signed-distance field.
 tiles: x right, u up (row r spans u in [-(r+1), -r]), d depth (into the screen). Exported in game-native (x, u, -d)."""
import json, math, sys, numpy as np
from scipy import ndimage
from skimage import measure
sys.path.insert(0,'/home/claude/reef3')
from reeflib import noise3
from glw import write
G=json.load(open('/home/claude/cave/grid.json')); H=len(G); W=len(G[0]); GR=36
EELS=json.load(open('/home/claude/cave/eels.json'))
# mass tiles: solid tiles above the ground (not joined to it from below)
top=[]
for c in range(W):
    r=H-1
    while r>=0 and G[r][c]=='#': r-=1
    top.append(r+1)
mass=np.zeros((H,W),bool)
for c in range(W):
    for r in range(top[c]):
        if G[r][c]=='#' and 0<c<W-1: mass[r,c]=True
lab,n=ndimage.label(mass); comps=[]
for k in range(1,n+1):
    rr,cc=np.where(lab==k); comps.append([rr.min(),rr.max(),cc.min(),cc.max()])
comps.sort(key=lambda q:q[2]); caves=[]
for q in comps:   # pieces that share columns are one cave (a skylight or a band splits them on the map)
    if caves and q[2]<=caves[-1]['c1']+3:
        c=caves[-1]; c['r0']=min(c['r0'],q[0]); c['r1']=max(c['r1'],q[1]); c['c1']=max(c['c1'],q[3])
    else: caves.append(dict(r0=q[0],r1=q[1],c0=q[2],c1=q[3]))
print('caves',caves)
RES=0.22;
SOL=np.array([[ch=='#' for ch in r] for r in G]); FINE=np.kron(SOL,np.ones((20,20),bool))
SDF=(ndimage.distance_transform_edt(~FINE)-ndimage.distance_transform_edt(FINE))*0.05   # + outside solid tiles
def heads_normals(P,F):
    n=np.zeros_like(P); fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])
    for k in range(3): np.add.at(n,F[:,k],fn)
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9)
LANE=1.55
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def C(r,g,b): return np.array([r,g,b],float)
parts=[]; holes_all=[]; HEADS=[]
for ci,cv in enumerate(caves):
    x0,x1=cv['c0']-3,cv['c1']+4; u0,u1=-(GR+1.5),-(cv['r0'])+2.5; d0,d1=-4.0,10.5
    xs=np.arange(x0,x1,RES); us=np.arange(u0,u1,RES); ds=np.arange(d0,d1,RES)
    # 2D: the mass, and the open space inside the cave's box (tunnels, shafts)
    X2,U2=np.meshgrid(xs,us,indexing='ij')
    cidx=np.floor(X2).astype(int); ridx=np.floor(-U2).astype(int)
    ok=(cidx>=0)&(cidx<W)&(ridx>=0)&(ridx<H)
    M2=np.zeros_like(ok); M2[ok]=mass[ridx[ok],cidx[ok]]
    box=(cidx>=cv['c0'])&(cidx<=cv['c1'])&(ridx>=cv['r0'])&(ridx<GR)
    ground=np.zeros_like(ok); ground[ok]=np.array([[ridx[i,j]>=top[cidx[i,j]] for j in range(ridx.shape[1])] for i in range(ridx.shape[0])])[ok]
    T2=box&~M2&~ground                                  # the cave's insides
    def sdf(m): return (ndimage.distance_transform_edt(~m)-ndimage.distance_transform_edt(m))*RES
    s_mass=sdf(M2); s_in=sdf(T2)
    # 3D
    X,Uu,D=np.meshgrid(xs,us,ds,indexing='ij')
    P=np.stack([X,Uu,D],-1).reshape(-1,3)
    nz=lambda f,s,o=4: noise3(P,f,s,o).reshape(X.shape)
    lump=nz(0.35,11+ci,3); fine=nz(1.3,21+ci,3)
    dF=-2.7+0.45*nz(0.25,31+ci,2)                       # the front face of the mass
    dB=9.5+0.5*nz(0.2,41+ci,2)                          # its back
    dW=5.0+0.7*lump+0.25*fine                           # the back wall inside the tunnels
    sA=np.maximum(s_mass[...,None]*np.ones_like(D), np.maximum(dF-D, D-dB))
    sB=np.maximum(s_in[...,None]*np.ones_like(D)-0.0, dW-D)      # the back wall: solid behind dW, inside the cave's box
    k=0.8; h=np.clip(0.5+0.5*(sB-sA)/k,0,1); sd=sB*(1-h)+sA*h-k*h*(1-h)   # smooth union
    # the surface: lumpy coral rock away from his lane; in the lane it keeps to the tiles (it may only draw back a hair)
    disp=0.42*lump+0.10*fine+0.3*np.maximum(0,nz(0.7,51+ci,2))
    inlane=ss(LANE+0.6,LANE,np.abs(D))
    disp=disp*(1-inlane)+np.clip(disp,0.10,0.16)*inlane
    sd=sd+disp
    # (v1180, Eric: "eels ... that go in and out of holes in coral") each eel's burrow: a tube from the hole's mouth straight
    # into the rock, the way it comes out, so the eel slides out in profile (down from a ceiling, sideways out of a wall)
    holes=[]
    for ex,eu,dr,kind in EELS:
        if not (cv['c0']-1<=ex<=cv['c1']+2): continue
        hd=0.0 if kind=='strike' else 1.95
        dv={'down':(0,-1),'up':(0,1),'left':(-1,0),'right':(1,0)}[dr]
        A=np.array([ex-dv[0]*(-0.6), eu-dv[1]*(-0.6), hd]); B=np.array([ex-dv[0]*3.9, eu-dv[1]*3.9, hd])
        AB=B-A; t=np.clip(((X-A[0])*AB[0]+(Uu-A[1])*AB[1]+(D-A[2])*AB[2])/(AB@AB),0,1)
        q=np.sqrt((X-A[0]-t*AB[0])**2+(Uu-A[1]-t*AB[1])**2+(D-A[2]-t*AB[2])**2)
        r=0.56+0.10*ss(0.0,0.12,0.12-t)      # a little wider at the mouth
        sd=np.maximum(sd, r-q)
        holes.append((ex,eu,hd,dv,kind))
    sd[:, :, 0]=1; sd[:, :, -1]=1; sd[0]=1; sd[-1]=1; sd[:, -1]=1
    v,f,nn,_=measure.marching_cubes(sd,0.0,spacing=(RES,RES,RES))
    v+=np.array([x0,u0,d0]); f=f[:, ::-1]
    tri=v[f]; cen=tri.mean(1); fn=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    keep=~((cen[:,2]>8.3)&(fn[:,2]>0)); f=f[keep]          # the far back faces of the mass are never seen
    import pyfqmr; S=pyfqmr.Simplify(); S.setMesh(v.astype(np.float64), f.astype(np.int32))
    S.simplify_mesh(target_count=int(len(f)*0.40), aggressiveness=6, preserve_border=True, verbose=False)
    v,f,_=S.getMesh(); v=np.asarray(v); f=np.asarray(f)
    # colours: coralline crust in patches, darker deep inside, purple and pink by the holes
    pat=noise3(v,0.55,61+ci,3); pat2=noise3(v,1.2,71+ci,3); spot=noise3(v,2.6,81+ci,2)
    def fill(c): return np.tile(c,(len(v),1))
    col=fill(C(0.50,0.42,0.46))                                                  # reef rock: purple-grey
    col=col+(fill(C(0.88,0.40,0.52))-col)*ss(0.15,0.45,pat)[:,None]              # pink coralline crust
    col=col+(fill(C(0.36,0.54,0.32))-col)*ss(0.25,0.55,-pat)[:,None]             # green turf
    col=col+(fill(C(0.50,0.34,0.66))-col)*(0.7*ss(0.45,0.75,pat2))[:,None]       # violet encrusting sponge
    col=col+(fill(C(0.95,0.58,0.24))-col)*(0.8*ss(0.62,0.85,spot))[:,None]       # orange sponge spots
    col=col+(fill(C(0.95,0.86,0.40))-col)*(0.6*ss(0.70,0.90,-spot))[:,None]      # yellow zoanthids
    col*=(0.85+0.15*noise3(v,4.0,91+ci,2))[:,None]
    # inside the cave (under the mass and behind its front): deeper, bluer
    cI=np.floor(v[:,0]).astype(int).clip(0,W-1); rI=np.floor(-v[:,1]).astype(int).clip(0,H-1)
    under=(cI>=cv['c0'])&(cI<=cv['c1'])&(rI>cv['r0'])&(v[:,2]>-1.5)
    depth_in=np.minimum(np.minimum(v[:,0]-cv['c0'], cv['c1']+1-v[:,0]),6)/6
    dark=1-0.42*(under*ss(0,1,depth_in))
    col*=dark[:,None]; col=col*(1-0.25*under[:,None]*ss(0,1,depth_in)[:,None])+C(0.10,0.18,0.30)*0.25*under[:,None]*ss(0,1,depth_in)[:,None]
    # ambient occlusion from the field: in a crease, darker
    occ=ndimage.uniform_filter((sd<0).astype(np.float32),5)
    iv=np.clip((v-np.array([x0,u0,d0]))/RES,0,np.array(sd.shape)-1).astype(int)
    ao=1-0.55*np.clip(occ[iv[:,0],iv[:,1],iv[:,2]]-0.35,0,1)/0.65
    for ex,eu,hd,dv,kind in holes:
        ax=np.array([-dv[0],-dv[1],0.0]); rel=np.c_[v[:,0]-ex, v[:,1]-eu, v[:,2]-hd]
        along=rel@ax; radial=np.linalg.norm(rel-np.outer(along,ax),axis=1)
        inside=ss(-0.25,0.35,along)*ss(1.05,0.72,radial)
        col*= (1-0.92*inside)[:,None]
    col=col*0.42+np.array([0.05,0.04,0.07])
    c4=np.c_[np.clip(col,0,1),ao]
    pos=np.c_[v[:,0],v[:,1],-v[:,2]]
    # normals from the field's gradient
    g=np.gradient(sd,RES); gn=np.stack([gi[iv[:,0],iv[:,1],iv[:,2]] for gi in g],-1); gn/=np.linalg.norm(gn,axis=1,keepdims=True)+1e-9
    nrm=np.c_[gn[:,0],gn[:,1],-gn[:,2]]
    parts.append(dict(name='r3_cave%d'%ci,mat='r3_cave%d'%ci,pos=pos,nrm=nrm,col=c4,idx=f,double=False,uv=None))
    # ---- the coral: heads packed over every face you can see ----
    import heads
    dd=-pos[:,2]
    def ok(i): return dd[i]<8.3 and nrm[i,2]>-0.35
    def lane(p): return abs(-p[2])<1.8
    def avoid(p): return any(abs(p[0]-ex)<1.5 and abs(p[1]-eu)<1.5 and abs(-p[2]-hd)<1.6 for ex,eu,hd,dv,kind in holes)
    HP,HF,HC,placed=heads.cover(pos,nrm,ok,np.random.default_rng(100+ci),lane,avoid)
    # no head may reach into the space he moves in: any vertex in his lane (|d|<1.6) inside an open tile drops that head
    keepF=np.ones(len(HF),bool)
    hx=HP[:,0]; hu=HP[:,1]; hd=-HP[:,2]
    ri=np.clip((-hu/0.05).astype(int),0,SDF.shape[0]-1); cj=np.clip((hx/0.05).astype(int),0,SDF.shape[1]-1)
    badv=(np.abs(hd)<1.6)&(SDF[ri,cj]>0.09)
    # (v1180) nothing in front of his lane may rise over the top of the rock he stands on (it hid him on the lookout)
    mtop=np.array([(-np.where(mass[:,c])[0].min()) if mass[:,c].any() else -99 for c in range(W)])
    cc=np.clip(np.floor(hx).astype(int),0,W-1)
    badv|=(hd<-0.6)&(hu>mtop[cc]-0.35)&(mtop[cc]>-99)
    # heads are contiguous runs of vertices: find each head's vertex range from the faces
    starts=[0]; 
    fv=HF.min(1)
    import itertools
    hid=np.zeros(len(HP),int); 
    off=0; bounds=[]
    for P_ in heads._last_sizes: bounds.append((off,off+P_)); off+=P_
    badh=set(k for k,(a,b) in enumerate(bounds) if badv[a:b].any())
    vk=np.ones(len(HP),bool)
    for k in badh: a,b=bounds[k]; vk[a:b]=False
    keepF=vk[HF].all(1); HF=HF[keepF]
    gn=heads_normals(HP,HF)
    parts.append(dict(name='r3_cavec%d'%ci,mat='r3_cavec%d'%ci,pos=HP,nrm=gn,col=HC,idx=HF,double=True,uv=None))
    print('  coral heads',len(placed)-len(badh),'dropped',len(badh),'tris',len(HF))
    HEADS.extend([[pl[3]]+[round(float(v),3) for v in pl[4]] for k,pl in enumerate(placed) if k not in badh])
    parts.pop()     # the heads go to the game as instances of the prototypes, not as one big mesh
    holes_all+= [dict(cave=ci,x=float(ex),u=float(eu),d=float(hd),dx=dv[0],du=dv[1],kind=kind) for ex,eu,hd,dv,kind in holes]
    print('cave',ci,'verts',len(v),'tris',len(f),'holes',len(holes))
json.dump(dict(caves=[{k:int(vv) for k,vv in c.items()} for c in caves], holes=holes_all), open('/home/claude/cave/cave_meta.json','w'))
import heads as HD
for (kind,sm),(P,F,Cc) in sorted(HD.PROTOS.items()):
    z=P[:,2]/max(P[:,2].max(),1e-6); ao=0.45+0.55*ss(0.0,0.6,z)
    parts.append(dict(name='r3_hp_%s%d'%(kind,sm),mat='r3_hp_%s%d'%(kind,sm),pos=P,nrm=heads_normals(P,F),col=np.c_[np.clip(Cc,0,1),ao],idx=F,double=True,uv=None))
json.dump(HEADS,open('/home/claude/cave/heads.json','w'),separators=(',',':'))
print('heads',len(HEADS),'protos',len(HD.PROTOS))
import pickle; pickle.dump(parts,open('/home/claude/cave/cave_parts.pkl','wb'))
