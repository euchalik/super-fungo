"""Great Oak v1187: the whole tree, modeled in Blender (bpy + numpy), from the level layout (oak_v2.json).
Everything is one continuous surface where parts meet: the trunk is one surface with the hollow, the shelves, the
knotholes, the lightning scar and the branch collars shaped into it; each limb (with its forks and twigs) is a union of
its branches, voxel-remeshed and smoothed so the forks are filleted like wood, never tubes poking out of tubes.
Output: models/rf3_oaktree.json (game-native space: x, up, -depth, in tiles) + oaktree_meta.json.
Run: python3 oaktree.py [part ...]   (parts: trunk limbs fungus ladder crown ramp props; default all)"""
import bpy, bmesh, numpy as np, json, math, sys, time, mathutils
sys.path.insert(0,'/home/claude/reef3'); sys.path.insert(0,'/home/claude/oak'); import glwq as glw
OUT='/home/claude/super-fungo/models/rf3_oaktree.json'
L=json.load(open('/home/claude/oak/oak_v2.json')); P=L['P']
CX=P['trunk']['cx']; R0=P['trunk']['R']; FRONT=P['trunk']['front']; DB=P['backD']; GR=P['GR']; GY=-GR; TL=32
rng=np.random.default_rng(1187)
HO=P['hollow']
def RofU(u):
    h=np.clip((u-(-100))/(-16-(-100)),0,1); return R0-3.5*h*h*(3-2*h)
def CZ(u): return FRONT+RofU(u)
def frontAt(x,u):
    R=RofU(u); dx=x-CX; return CZ(u) if abs(dx)>=R else CZ(u)-math.sqrt(R*R-dx*dx)
def sstep(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
PARTS=[]; META={}
def part(name, mat, V, N, F, col=None, uv=None, double=False):
    V=np.asarray(V,float); N=np.asarray(N,float)
    nat=np.c_[V[:,0], V[:,2], -V[:,1]]; nn=np.c_[N[:,0], N[:,2], -N[:,1]]     # (x,d,u) tiles -> native (x,u,-d)
    nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9
    PARTS.append(dict(name=name, mat=mat, pos=nat, nrm=nn, col=col, uv=uv, idx=np.asarray(F,np.int64).reshape(-1,3), double=double))

# ------------------------------------------------------------------ helpers: Blender mesh round trips
def to_obj(V,F,name='m'):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V],[],[tuple(f) for f in F]); me.update()
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob); return ob
def from_obj(ob):
    dg=bpy.context.evaluated_depsgraph_get(); e=ob.evaluated_get(dg); me=e.to_mesh()
    me.calc_loop_triangles()
    V=np.array([v.co[:] for v in me.vertices]); N=np.array([v.normal[:] for v in me.vertices])
    F=np.array([t.vertices[:] for t in me.loop_triangles]); e.to_mesh_clear(); return V,N,F
def kill(ob): bpy.data.objects.remove(ob, do_unlink=True)
def tube_mesh(pts, rads, sides=14):
    """a closed tapered tube along pts (x,d,u), rounded ends, for unioning"""
    pts=np.asarray(pts,float); n=len(pts); V=[]; F=[]
    T=np.gradient(pts,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)
    a=np.cross(T[0],[0,0,1.0]);
    if np.linalg.norm(a)<1e-3: a=np.cross(T[0],[1.0,0,0])
    a/=np.linalg.norm(a); frames=[]
    for i in range(n):
        if i: a=a-T[i]*np.dot(a,T[i]); a/=np.linalg.norm(a)
        frames.append((a.copy(), np.cross(T[i],a)))
    for i in range(n):
        u,v=frames[i]
        for k in range(sides):
            th=2*math.pi*k/sides; V.append(pts[i]+rads[i]*(math.cos(th)*u+math.sin(th)*v))
    for i in range(n-1):
        for k in range(sides):
            a0=i*sides+k; a1=i*sides+(k+1)%sides; F.append((a0,a1,a1+sides)); F.append((a0,a1+sides,a0+sides))
    for end,sg in ((0,-1),(n-1,1)):                      # domed caps
        c=len(V); V.append(pts[end]+sg*T[end]*rads[end]*0.9)
        base=end*sides
        for k in range(sides):
            if sg>0: F.append((base+k, base+(k+1)%sides, c))
            else: F.append((base+(k+1)%sides, base+k, c))
    return np.array(V), np.array(F)
def union_remesh(meshes, voxel, smooth=4, target=None, name='u'):
    V=[];F=[];o=0
    for v,f in meshes: V.append(v); F.append(f+o); o+=len(v)
    ob=to_obj(np.vstack(V),np.vstack(F),name)
    m=ob.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=voxel; m.use_smooth_shade=True
    if smooth:
        s=ob.modifiers.new('s','SMOOTH'); s.factor=0.6; s.iterations=smooth
    if target:
        dg=bpy.context.evaluated_depsgraph_get(); n=len(ob.evaluated_get(dg).data.polygons) if False else None
        d=ob.modifiers.new('d','DECIMATE'); d.ratio=1.0; ob['_target']=target
    Vo,No,Fo=from_obj(ob)
    if target and len(Fo)>target:
        ob.modifiers['d'].ratio=target/len(Fo); Vo,No,Fo=from_obj(ob)
    kill(ob); return Vo,No,Fo
def skel_uv(V, skel):
    """bark UVs from the nearest skeleton segment: around = angle/2pi, along = arclength*TL (as the game's tube())"""
    best=np.full(len(V),1e9); U=np.zeros((len(V),2))
    for pts in skel:
        pts=np.asarray(pts,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
        T=np.gradient(pts,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)
        ref=np.cross(T,[0,0,1.0]); bad=np.linalg.norm(ref,axis=1)<1e-3; ref[bad]=np.cross(T[bad],[1.0,0,0]); ref/=np.linalg.norm(ref,axis=1,keepdims=True)
        for i in range(len(pts)-1):
            a=pts[i]; b=pts[i+1]; ab=b-a; L2=max(1e-9,ab@ab)
            t=np.clip(((V-a)@ab)/L2,0,1); q=a+t[:,None]*ab; dv=V-q; dist=np.linalg.norm(dv,axis=1)
            m=dist<best
            if not m.any(): continue
            tt=T[i]*(1-t[m,None])+T[i+1]*t[m,None]; tt/=np.linalg.norm(tt,axis=1,keepdims=True)
            r1=ref[i]*(1-t[m,None])+ref[i+1]*t[m,None]; r1-=tt*np.sum(r1*tt,1,keepdims=True); r1/=np.linalg.norm(r1,axis=1,keepdims=True)+1e-9
            r2=np.cross(tt,r1); d=dv[m]
            ang=np.arctan2(np.sum(d*r2,1),np.sum(d*r1,1))
            U[m,0]=(ang/(2*math.pi))%1.0; U[m,1]=(s[i]+t[m]*(s[i+1]-s[i]))*TL; best[m]=dist[m]
    return U

# ------------------------------------------------------------------ THE TRUNK
def trunk():
    t0=time.time()
    ledges=[l for l in P['ledges'] if l['kind']!='fungus']
    TH0,TH1,K=-2.0,2.0,156
    # height samples: a base step, much finer at every shelf's top edge
    us=set(np.round(np.arange(GY-1.5,-6.0,0.55),3))
    for l in ledges:
        up=-l['row']
        for o in (0.14,0.08,0.05,0.025,0.0,-0.05,-0.12,-0.2,-0.3,-0.45,-0.65,-0.9,-1.2,-1.5,-1.85): us.add(round(up+o,3))
    for ub in (-HO['r1'],-HO['r0']):
        for o in np.arange(-1.5,1.51,0.15): us.add(round(ub+o,3))
    us=np.array(sorted(us)); th=np.linspace(TH0,TH1,K)
    TT,UU=np.meshgrid(th,us)                      # rows = heights, cols = angle
    R=RofU(UU); cz=CZ(UU); h=UU-GY
    nz=lambda a,b,c: np.sin(a*1.7+b*0.31+c)*0.5+np.sin(a*3.1-b*0.17+c*2.3)*0.3+np.sin(a*7.3+b*0.53-c)*0.2
    w=TT*38+np.sin(UU*0.11+TT*3)*0.9+np.sin(UU*0.037)*1.4
    ridge=np.abs(np.sin(w*0.5))**0.6*0.42+np.abs(np.sin(w*1.31+1.3))*0.12
    swell=nz(TT*4,UU*0.08,1.7)*0.55
    lobe=np.maximum(0,np.cos(TT*7+0.4))**2
    flare=np.exp(-np.maximum(0,h)/2.4)*(2.2+3.4*lobe)+np.exp(-np.maximum(0,h)/7)*0.8*lobe
    X0=CX+np.sin(TT)*R                            # where on the trunk, seen from the front
    dr=np.zeros_like(TT); ao=0.55+0.45*np.clip(h/4,0,1); col=np.ones(TT.shape+(3,)); heart=np.zeros_like(TT,bool); scarm=np.zeros_like(TT,bool)
    # THE HOLLOW: a tall open hollow, an arch at top and bottom, its lips rolled out, heartwood inside
    xc=(HO['x0']+HO['x1'])/2; ax=(HO['x1']-HO['x0'])/2; uc=-(HO['r0']+HO['r1'])/2; au=(HO['r1']-HO['r0'])/2
    q=((X0-xc)/ax)**4+((UU-uc)/au)**4                  # <1 inside the opening (a rounded rectangle, like a real hollow's mouth)
    wob=0.06*np.sin(UU*0.9)+0.05*np.sin(X0*1.3+UU*0.3)
    inside=sstep(1.02+wob,0.80+wob,q)                     # 1 deep inside, 0 outside
    lip=np.exp(-((q-1.0-wob)/0.10)**2)                    # the rolled lip all round the mouth
    bowl=np.sqrt(np.clip(1-((X0-xc)/(ax*1.05))**2,0,1))   # deepest in the middle
    dr += -HO['depth']*inside*(0.55+0.45*bowl) + 0.95*lip
    shelfv=HO['depth']*inside*(0.55+0.45*bowl)*1.0+0.95*lip
    ridge_k=1-inside*0.8
    heart|= inside>0.5; ao=ao*(1-0.08*inside)
    # lightning cracks in the hollow's back wall (they flash): narrow grooves
    cracks=[]; crack_lines=[]
    for (cx_,u0,u1,ph) in ((8.5,-108,-96,0.3),(16.0,-104,-88,1.7),(11.5,-92,-82,2.9)):
        xq=cx_+0.9*np.sin(UU*0.7+ph)+0.4*np.sin(UU*2.3+ph*2)
        g=np.exp(-((X0-xq)/0.16)**2)*sstep(u0,u0+1.5,UU)*sstep(u1,u1-1.5,UU)*inside
        dr-=0.45*g; cracks.append(g); crack_lines.append((cx_,u0,u1,ph))
    crack=np.max(np.stack(cracks),0)
    # SHELVES (corbels) out of the bark (or the hollow's wall): flat top at the walk, a sloped underside, reaching to the back path
    for l in ledges:
        up=-l['row']; x0=l['x0']-0.25; x1=l['x1']+1.25
        gx=sstep(x0-0.7,x0+0.2,X0)*sstep(x1+0.7,x1-0.2,X0)
        base_dr=-HO['depth']*inside*(0.55+0.45*bowl)+0.95*lip       # where the surface is before the shelf
        dT=(CZ(UU)-np.cos(TT)*(R))-base_dr*np.cos(TT)                # depth of the surface there
        edge=DB-0.95+0.2*np.sin(X0*1.7+l['row'])+0.1*np.sin(X0*3.9)
        reach=np.clip((dT-edge)/np.maximum(0.4,np.cos(TT)),0,9)
        top=sstep(up+0.12,up+0.0,UU)                              # rises to the top face just above the walk line
        under=sstep(up-1.9,up-0.3,UU)                              # the sloped underside
        prof=np.minimum(top,under)*(1-0.15*sstep(up-0.3,up-1.9,UU))
        prof=prof*(0.80+0.20*sstep(up+0.02,up-0.4,UU))   # a rounded front edge (bullnose)
        add=reach*prof*gx
        # a shelf top is flat: no furrows or swell on it
        shelfv+=add; dr+=add; ridge_k=np.where(add>0.2, ridge_k*np.clip(1-add/1.2,0.05,1), ridge_k)
        ao=ao*(1-0.25*sstep(up-0.25,up-1.6,UU)*gx*np.clip(reach,0,1))
        if l['kind']=='scar':
            col=np.where((gx*top*(UU>up-0.2))[...,None]>0.3, col*np.array([0.55,0.5,0.47]), col)
        if l['kind']=='hollow': heart|=(add>0.15)
    # KNOTHOLES: a raised callus ring round a dark hole going in
    for (kx,ku,rx,ru) in ((3.0,-99.0,0.55,0.75),(21.6,-58.5,0.5,0.7),(4.2,-36.0,0.45,0.62),(21.0,-125.0,0.6,0.8),(2.6,-70.0,0.4,0.55)):
        e=np.sqrt(((X0-kx)/rx)**2+((UU-ku)/ru)**2)
        dr+= 0.45*np.exp(-((e-1.05)/0.28)**2) - 1.1*sstep(0.95,0.6,e)
        ao=ao*(1-0.85*sstep(0.95,0.55,e)); ridge_k=ridge_k*(1-0.9*sstep(1.6,0.9,e))
    # THE LIGHTNING SCAR: a long split down the bark, pale wood in it, rolled callus lips, charred along them
    sc=[l for l in ledges if l['kind']=='scar']
    if sc:
        r0=min(l['row'] for l in sc)-6; r1=max(l['row'] for l in sc)+5; xm=np.mean([(l['x0']+l['x1'])/2 for l in sc])+0.5
        rr=-UU; xs=xm+1.6*np.sin(rr*0.42)+0.7*np.sin(rr*1.3+1); wd=0.85+0.3*np.sin(rr*0.9)*np.sin(rr*0.23)
        span=sstep(r0,r0+2.5,rr)*sstep(r1,r1-2.5,rr); e=np.abs(X0-xs)/wd
        groove=sstep(1.0,0.55,e)*span; lipp=np.exp(-((e-1.25)/0.32)**2)*span
        dr+= -0.55*groove + 0.42*lipp; ridge_k=ridge_k*(1-0.85*sstep(1.8,0.8,e)*span)
        scarm|= groove>0.35
        charm=np.exp(-((e-0.95)/0.22)**2)*span
        col=col*(1-0.85*charm)[...,None]
    # BRANCH COLLARS: the bark swells where each limb goes in
    for lb in P['limbs']:
        if lb.get('deck') or lb.get('_xr') is None: continue
        bx=lb['_xr']+lb['_s']*2.1; bu=-lb['row']-lb['_rR']-2.1
        e=((X0-bx)/1.7)**2+((UU-bu)/1.5)**2; dr+=0.55*np.exp(-e)
    dr+= (ridge*ridge_k)+swell*(1-0.6*inside)+flare
    rad=R+dr
    Xw=CX+np.sin(TT)*rad; Dw=cz-np.cos(TT)*rad
    Pp=np.stack([Xw,Dw,UU],-1)
    # normals from the grid
    dU=np.gradient(Pp,axis=0); dT_=np.gradient(Pp,axis=1); Nn=np.cross(dT_,dU); Nn/=np.linalg.norm(Nn,axis=2,keepdims=True)+1e-9
    # outward check (front faces -d)
    if Nn[len(us)//2,K//2,1]>0: Nn=-Nn
    nr,nc=TT.shape; idx=np.arange(nr*nc).reshape(nr,nc)
    a=idx[:-1,:-1].ravel(); b=idx[:-1,1:].ravel(); c=idx[1:,1:].ravel(); d=idx[1:,:-1].ravel()
    Ftri=np.r_[np.c_[a,b,c],np.c_[a,c,d]]
    circ=round(2*math.pi*R0/8)
    UV=np.stack([(TT-TH0)/(2*math.pi)*circ, (UU-GY+shelfv)*TL],-1).reshape(-1,2)
    # colors: the bark at 0.62 (the material is bright so pale wood can show), heartwood in the hollow warm and dark, the scar's split pale
    base=np.ones(TT.shape+(3,))*0.62
    hw_=np.clip(inside,0,1)[...,None]; base=base*(1-hw_)+np.array([0.74,0.52,0.36])*hw_
    if sc:
        gm=np.clip(groove,0,1)[...,None]; base=base*(1-gm)+np.array([1.0,0.90,0.72])*gm
    col=base*col
    V=Pp.reshape(-1,3); N=Nn.reshape(-1,3); A=np.clip(ao,0.12,1).reshape(-1); C=np.c_[col.reshape(-1,3),A]
    # which faces are heartwood / scar wood / crack
    groups={'trunk':np.ones(len(Ftri),bool)}
    # split into height chunks so the game can cull them
    cu=V[Ftri].mean(1)[:,2]
    for g,mask in groups.items():
        bands=[(-160,-110),(-110,-70),(-70,-35),(-35,10)] if g=='trunk' else [(-160,10)]
        for (ua,ub) in bands:
            m=mask&(cu>=ua)&(cu<ub)
            if not m.any(): continue
            F=Ftri[m]; used=np.unique(F); remap=-np.ones(len(V),int); remap[used]=np.arange(len(used))
            part('%s_%d'%(g,int(-ua)), g, V[used], N[used], remap[F], col=C[used], uv=UV[used])
    # the crack strips: sampled on the carved surface itself, a hair in front of it
    jf=(th>-1.3)&(th<1.3)
    def rowpt(i,x):
        X=Pp[i,jf,0]; o=np.argsort(X); return np.array([x, np.interp(x,X[o],Pp[i,jf,1][o]), np.interp(x,X[o],Pp[i,jf,2][o])])
    def surf(x,u):
        i=max(0,min(len(us)-2,np.searchsorted(us,u)-1)); f=(u-us[i])/(us[i+1]-us[i]); a_=rowpt(i,x); b_=rowpt(i+1,x)
        p=a_*(1-f)+b_*f; p[2]=u; return p
    CV=[];CF=[];CC=[]
    for (cx_,u0,u1,ph) in crack_lines:
        n0=len(CV); uu=np.arange(u0+0.6,u1-0.6,0.12)
        for u in uu:
            xq=cx_+0.9*math.sin(u*0.7+ph)+0.4*math.sin(u*2.3+ph*2); w=0.05+0.04*math.sin(u*3.1+ph)**2
            p=surf(xq,u); CV+= [p+np.array([-w,-0.03,0]), p+np.array([w,-0.03,0])]
            a_=min(1,(u-u0)/2,(u1-u)/2); CC+=[(1,1,1,a_)]*2
        for k in range(len(uu)-1):
            a0=n0+2*k; CF+=[(a0,a0+1,a0+3),(a0,a0+3,a0+2)]
    if CV: part('crack','crack',np.array(CV),np.tile([0,-1.0,0],(len(CV),1)),np.array(CF),col=np.array(CC))
    # the scar's split: pale torn wood laid in the groove (its edges tuck under the rolled lips)
    if sc:
        SV=[];SF=[];SU=[];SC_=[]; uu=np.arange(-r1+2.0,-r0-2.0,0.18)
        for u in uu:
            rr_=-u; xq=xm+1.6*math.sin(rr_*0.42)+0.7*math.sin(rr_*1.3+1); w=(0.85+0.3*math.sin(rr_*0.9)*math.sin(rr_*0.23))*0.95
            row=[]
            for k in range(7):
                f=-1+2*k/6; p=surf(xq+f*w,u); p=p+np.array([0,-0.03-0.12*(1-f*f),0])
                SV.append(p); SU.append((f*0.5+0.5, (u-GY)*TL)); SC_.append((1,1,1,0.75+0.25*(1-abs(f))))
        nr_=7
        for i in range(len(uu)-1):
            for k in range(nr_-1):
                a0=i*nr_+k; SF+=[(a0,a0+1,a0+nr_+1),(a0,a0+nr_+1,a0+nr_)]
        part('scarwood','scarwood',np.array(SV),np.tile([0,-1.0,0],(len(SV),1)),np.array(SF),col=np.array(SC_),uv=np.array(SU))
    print('trunk', len(V), len(Ftri), round(time.time()-t0,1))

# ------------------------------------------------------------------ THE LIMBS (and the top forks)
def limb_skeleton(lb, rng):
    up=-lb['row']; x0=lb['x0']; x1=lb['x1']+1.0; n=x1-x0
    inner=-1 if abs(x0-CX)<abs(x1-CX) else 1
    s=lb['_s']; xr=x1 if s>0 else x0; xt=x0 if s>0 else x1
    wind=lb.get('wind',False)
    rR=0.40 if wind else 0.62; rT=0.17 if wind else 0.26; lb['_rR']=rR
    rad=lambda x: rR+(rT-rR)*abs(x-xr)/n
    dW=lambda x: 0.05+0.06*math.sin(x*1.3)
    # the back part, out of the trunk (a collar flare), curving round to run along
    back=[]; br=[]
    for k in range(6,0,-1):
        t=k/6; x=xr+s*(0.45+1.75*t); bu=up-rR-0.3-1.8*t*t
        d=0.4+(frontAt(x,bu)+1.2-0.4)*t**0.85; back.append((x,d,bu)); br.append(rR*(1+0.7*t**1.5))
    walk=[]; wr=[]; m=int(math.ceil(n*2))
    for k in range(m+1):
        x=xr+(xt-xr)*k/m; r=rad(x); walk.append((x,dW(x),up-r)); wr.append(r)
    main=back+walk; mr=br+wr
    branches=[(main,mr)]; tips=[]
    tdir=1 if xt>xr else -1
    # the tip forks: 2-3 branches growing on outward, up a little and back (never out over the walk toward the camera)
    tip=np.array(walk[-1]); nf=3 if not wind else 2
    for f in range(nf):
        a=rng.uniform(-0.35,0.55); L2=rng.uniform(1.4,2.4)*(1.25 if wind else 1); dd=rng.uniform(0.3,1.4)
        pts=[]; rr=[]
        start=np.array(walk[-3])
        for k in range(7):
            t=k/6; p=start+(tip-start)*min(1,t*3)+np.array([tdir*math.cos(a)*L2*t, dd*t*t, math.sin(a)*L2*0.8*t+0.15*t*t])
            pts.append(p); rr.append(max(0.045, rT*0.85*(1-t)+0.045))
        branches.append((pts,rr)); tips.append(pts[-1])
        # a twig off each fork
        j=pts[3]; e=j+np.array([tdir*rng.uniform(0.4,0.9), rng.uniform(0.4,1.0), rng.uniform(0.2,0.7)])
        branches.append(([j,(j+e)/2+np.array([0,0,0.1]),e],[0.07,0.055,0.045])); tips.append(e)
    # side shoots along the limb: below and behind it, never up into his way
    for k in range(max(1,int(n/3))):
        x=xr+(xt-xr)*rng.uniform(0.25,0.85); r=rad(x); b=np.array([x,dW(x)+r*0.3,up-r*1.1])
        e=b+np.array([rng.uniform(-0.9,0.9), rng.uniform(0.8,1.6), -rng.uniform(0.5,1.2)])
        mid=(b+e)/2+np.array([0,0.2,0.15])
        branches.append(([b,mid,e],[r*0.45,0.08,0.05])); tips.append(e)
    return branches, tips, dict(xr=xr,xt=xt,rR=rR,rT=rT,s=s)

def leaf_cards(tips, rng, n=9, size=(0.75,1.05), seed_dir=None, droop=0.0):
    """leaf sprays at the twig ends, the same shape and UV layout as the game's leaf()"""
    V=[];N=[];F=[];UVs=[];A=[]
    for t in tips:
        for j in range(n):
            d=np.array([rng.uniform(-1,1),rng.uniform(-0.3,1.0),rng.uniform(-0.5,0.9)-droop]); d/=np.linalg.norm(d)
            side=np.array([-d[1],d[0],0.3]); side-=d*np.dot(side,d); side/=np.linalg.norm(side)+1e-9
            nr=np.cross(d,side); Lq=rng.uniform(*size); Wq=0.34; segs=3
            base=np.array(t)+rng.uniform(-0.25,0.25,3)
            row=[]
            for i in range(segs+1):
                tt=i/segs; w=Wq*math.sin(math.pi*min(1,tt*1.05))**0.75*(1-0.25*tt)
                c=base+d*Lq*tt+nr*0.1*Lq*tt*tt; m=c-nr*0.25*w*0.35
                for p,u in ((m,0.5),(c+side*w,0.0),(c-side*w,1.0)):
                    V.append(p); N.append(nr); UVs.append((u,tt)); A.append(0.7+0.3*tt)
                row.append(len(V)-3)
            for i in range(segs):
                m0,m1=row[i],row[i+1]; l0,l1=m0+1,m1+1; r0,r1=m0+2,m1+2
                F+= [(m0,m1,l1),(m0,l1,l0),(m0,r0,r1),(m0,r1,m1)]
    return np.array(V),np.array(N),np.array(F),np.array(UVs),np.array(A)

def limbs():
    t0=time.time(); r=np.random.default_rng(42); meta={}
    for lb in P['limbs']:
        if lb.get('deck'): continue
        br,tips,info=limb_skeleton(lb,r)
        ms=[tube_mesh(p,rr,16) for p,rr in br]
        V,N,F=union_remesh(ms, 0.038, smooth=6, target=6500 if not lb.get('wind') else 5000, name='limb_'+lb['n'])
        # keep the walk exact: the remesh+smooth shaves a little off the top; lift the top surface back to the line
        up=-lb['row']; topm=(N[:,2]>0.6)&(np.abs(V[:,1]-0.08)<0.45)&(V[:,2]>up-0.3)
        if topm.any(): V[topm,2]+= (up-np.percentile(V[topm,2],90))*0.9
        UV=skel_uv(V,[p for p,_ in br])
        ao=0.62+0.38*np.clip(N[:,2]*0.5+0.5,0,1)
        part('limb_'+lb['n'],'limb_'+lb['n'],V,N,F,col=np.c_[np.ones((len(V),3)),ao],uv=UV)
        lv,ln,lf,luv,la=leaf_cards(tips,r,n=7 if lb.get('wind') else 9)
        part('leaf_'+lb['n'],'leaf_'+lb['n'],lv,ln,lf,col=np.c_[np.ones((len(lv),3)),la],uv=luv,double=True)
        meta[lb['n']]=dict(info, row=lb['row'], wind=bool(lb.get('wind')))
        print('limb',lb['n'],len(V),len(F),round(time.time()-t0,1)); sys.stdout.flush()
    META['limbs']=meta

# ------------------------------------------------------------------ BRACKET FUNGI (the G wall)
def ellipsoid(c, rx, ry, rz, sub=3):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1.0)
    V=np.array([v.co[:] for v in bm.verts])*np.array([rx,ry,rz])+np.array(c); F=np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); return V,F
def fungus():
    """bracket fungi: thick, lobed shelves fused out of the bark (unioned and remeshed), a flat top at the walk,
    ochre to rust growth bands on top, a pale pore surface underneath"""
    r=np.random.default_rng(7); meta=[]
    for l in [l for l in P['ledges'] if l['kind']=='fungus']:
        up=-l['row']; x0=l['x0']-0.3; x1=l['x1']+1.3; xc=(x0+x1)/2; hw=(x1-x0)/2
        dT=frontAt(xc,up); reach=dT-(DB-0.65)
        ms=[]; tiers=[(up,hw,reach,0.0,0.34),(up-r.uniform(0.95,1.15),hw*0.55,reach*0.55,r.uniform(-1.2,1.2),0.26),(up-r.uniform(1.7,1.95),hw*0.34,reach*0.38,r.uniform(-1.2,1.2),0.2)]
        for (tu,thw,tre,tdx,th_) in tiers:
            cx=xc+tdx; cd=frontAt(cx,tu)+0.15; ry=tre+0.15
            # set so the dome's surface passes through the walk line at d = DB (a flat plateau behind it, a rim sloping away in front)
            ff=min(0.95,abs(cd-DB)/ry); zc=tu-th_*math.sqrt(max(0.05,1-ff*ff))+0.02
            ms.append(ellipsoid((cx,cd,zc),thw,ry,th_*1.6))
            for k in range(3):     # lobes along the rim
                a=math.pi*(0.25+0.25*k)+r.uniform(-0.1,0.1); lx=cx+math.cos(a)*thw*0.6; ld=cd-math.sin(a)*(tre+0.15)*0.6
                ms.append(ellipsoid((lx,ld,zc-th_*0.25),thw*0.45,tre*0.45,th_*1.0,2))
        V,N,F=union_remesh(ms,0.035,smooth=0,name='fung')
        # flat tops at each tier's walk height, then smooth a little to round the edge
        for (tu,thw,tre,tdx,th_) in tiers:
            near=(np.abs(V[:,0]-(xc+tdx))<thw+0.6)&(V[:,2]>tu-0.3)&(V[:,2]<tu+th_*1.05)
            V[near,2]=np.minimum(V[near,2],tu+0.0)
        # growth ridges: concentric bands raised a little on the tops
        dd=np.array([frontAt(min(max(v[0],-2),27),v[2])-v[1] for v in V]); upf=np.clip(N[:,2],0,1) if len(N)==len(V) else 1
        V[:,2]+=0.025*np.sin(dd*7.5+np.sin(V[:,0]*1.7))*upf*np.clip(dd-0.5,0,1)
        ob=to_obj(V,F,'fung2'); sm=ob.modifiers.new('s','SMOOTH'); sm.factor=0.5; sm.iterations=3
        d_=ob.modifiers.new('d','DECIMATE'); d_.ratio=1.0
        Vo,No,Fo=from_obj(ob)
        if len(Fo)>7000: d_.ratio=7000/len(Fo); Vo,No,Fo=from_obj(ob)
        kill(ob)
        # colors: rings out from the bark on top (ochre, rust, tan, a cream rim), cream pores underneath
        dist=np.array([frontAt(min(max(v[0],-2),27),v[2])-v[1] for v in Vo])
        band=0.5+0.5*np.cos(dist*7.5+np.sin(Vo[:,0]*1.7))
        top=np.clip(No[:,2]*1.5,0,1)[:,None]
        ring=np.array([0.72,0.42,0.18])[None]*(1-np.clip(dist/3,0,1))[:,None]+np.array([0.86,0.62,0.30])[None]*np.clip(dist/3,0,1)[:,None]
        ring=ring*(0.82+0.25*band)[:,None]
        rim=np.clip((dist-np.percentile(dist,92))/0.3,0,1)[:,None]
        ring=ring*(1-rim)+np.array([0.95,0.86,0.66])[None]*rim
        under=np.array([0.90,0.82,0.66])[None]
        C=ring*top+under*(1-top)
        ao=0.65+0.35*np.clip(No[:,2]*0.5+0.5,0,1)
        part('fungus_'+l['n'],'fungus',Vo,No,Fo,col=np.c_[C,ao])
        meta.append(l['n'])
    META['fungus']=meta

# ------------------------------------------------------------------ THE LADDER: chunky, hewn, standing on limb Z, tied to the deck
def ladder():
    TH=P['treehouse']; x=TH['ladder']+0.5; ub=-(TH['ladderBot']+1); ut=-TH['row']+1.1; d=0.32
    ms=[]
    for sx in (-0.42,0.42):
        # a hewn rail: an irregular octagon section, slightly bowed
        pts=[(x+sx+0.03*math.sin(k*0.9), d+0.02*math.sin(k*1.7), ub-0.05+(ut-ub)*k/10) for k in range(11)]
        ms.append(tube_mesh(pts,[0.13]*11,8))
    for k in range(9):
        u=ub+0.55+k*0.78
        if u>ut-0.4: break
        ms.append(tube_mesh([(x-0.5,d+0.02,u),(x,d+0.04,u-0.02),(x+0.5,d+0.02,u)],[0.085,0.095,0.085],10))
    # lashings where the top is tied to the deck's corner post
    for sx in (-0.42,0.42):
        for o in (0,0.18):
            ms.append(tube_mesh([(x+sx-0.17,d,ut-0.55-o),(x+sx,d-0.17,ut-0.55-o),(x+sx+0.17,d,ut-0.55-o),(x+sx,d+0.17,ut-0.55-o),(x+sx-0.17,d,ut-0.55-o)],[0.045]*5,6))
    # the corner post it is tied to, down to the deck's end beam
    ms.append(tube_mesh([(x-0.62,d+0.25,-TH['row']-0.6),(x-0.62,d+0.25,ut+0.3)],[0.15,0.15],8))
    V,N,F=union_remesh(ms,0.03,smooth=2,target=6000,name='ladder')
    UV=np.c_[V[:,0]*0.6+V[:,1]*0.6, V[:,2]*TL]
    gr=0.9+0.1*np.sin(V[:,2]*9+V[:,0]*3)*np.sin(V[:,2]*2.3)
    col=np.c_[np.array([0.50,0.34,0.21])[None]*gr[:,None],np.ones(len(V))]
    part('ladder','wood',V,N,F,col=col,uv=UV)

# ------------------------------------------------------------------ THE CROWN: the trunk's two great forks into leafy boughs, leaf clumps
def crown():
    r=np.random.default_rng(11); ms=[]; tips=[]; skel=[]
    top=-16.0
    stem=[(CX, CZ(-14)-0.2, -30.0),(CX,CZ(-12),-14.0),(CX,CZ(-10)+0.5,-8.0)]
    ms.append(tube_mesh(stem,[RofU(-30)-0.5,RofU(-14)-0.6,RofU(-10)-1.0],28)); skel.append(stem)
    for s in (-1,1):
        pts=[]; rr=[]
        for i in range(9):
            t=i/8; pts.append((CX+s*(2+t*15), CZ(-8)-2+t*4+2.5, -10+t*20)); rr.append(5.2-t*3.6)
        ms.append(tube_mesh(pts,rr,24)); skel.append(pts)
        for k in range(5):     # boughs off the forks
            j=np.array(pts[2+k]); e=j+np.array([s*r.uniform(3,7), r.uniform(-1,4), r.uniform(1,5)])
            bp=[j,(j+e)/2+np.array([0,0,0.8]),e]; ms.append(tube_mesh(bp,[rr[2+k]*0.45,rr[2+k]*0.3,0.35],14)); skel.append(bp); tips.append(e)
    V,N,F=union_remesh(ms,0.22,smooth=5,target=16000,name='crownwood')
    UV=skel_uv(V,skel); ao=0.6+0.4*np.clip(N[:,2]*0.5+0.5,0,1)
    part('crownwood','trunkc',V,N,F,col=np.c_[np.ones((len(V),3)),ao],uv=UV)
    # leaf clumps: a sprig of leaves at a time, built up into big masses behind and to the sides, kept off the path
    def clear(x,d,u):
        if d<2.3 and -1<x<26 and -26<u<-11: return False
        return True
    cl=[]
    for i in range(120):
        a=r.uniform(-1,1)*math.pi; x=CX+math.sin(a)*r.uniform(6,26); d=r.uniform(3,26); u=r.uniform(-25,6)+abs(math.sin(a))*4
        if not clear(x,d,u): continue
        if abs(x-CX)<15 and d<frontAt(min(max(x,-2),27),u)+1.5 and u<-12: continue
        cl.append((x,d,u))
    LV=[];LN=[];LF=[];LU=[];LA=[];o=0
    for (x,d,u) in cl:
        pts=[np.array([x,d,u])+r.normal(0,[1.4,1.0,1.0]) for _ in range(4)]
        v,n,f,uv,a_=leaf_cards(pts,r,n=7,size=(1.1,1.5))
        LV.append(v);LN.append(n);LF.append(f+o);LU.append(uv);LA.append(a_*(0.75 if d>12 else 1)); o+=len(v)
    LV=np.vstack(LV);LN=np.vstack(LN);LF=np.vstack(LF);LU=np.vstack(LU);LA=np.concatenate(LA)
    part('crownleaf','leafC',LV,LN,LF,col=np.c_[np.ones((len(LV),3)),LA],uv=LU,double=True)
    print('crown',len(V),len(LV))

# ------------------------------------------------------------------ THE ROOT RAMP: one great surface root up from the ground, lobed into the earth
def ramp():
    R_=P['ramp']; ry=lambda x: R_['y0'] if x<=R_['x0'] else R_['y1'] if x>=R_['x1'] else R_['y0']+(R_['y1']-R_['y0'])*(x-R_['x0'])/(R_['x1']-R_['x0'])
    rr=1.15; dC=0.25; ms=[]; pts=[(R_['x0']-2.2,dC,GY-0.9)]; rad=[rr*0.75]; x=R_['x0']-0.6
    while x<=R_['xe']-0.4: pts.append((x,dC,-ry(x)-rr)); rad.append(rr); x+=0.5
    pts+= [(R_['xe']+0.3,dC+1.6,-ry(R_['xe'])-rr-0.1),(R_['xe']+0.7,dC+4.0,-ry(R_['xe'])-rr-0.5),(R_['xe']+0.9,frontAt(R_['xe']+0.9,-ry(R_['xe']))+0.8,-ry(R_['xe'])-rr-0.9)]
    rad+= [rr*1.05,rr*1.15,rr*1.3]; ms.append(tube_mesh(pts,rad,20)); skel=[pts]
    x=R_['x0']+2.2; k=0
    while x<=R_['xe']+0.3:
        topu=-ry(x)-rr*0.7
        if topu-GY>0.7:
            sw=0.35 if k%2 else -0.25; lp=[(x,dC-0.1,topu),(x+0.3+sw,dC+0.35,topu-(topu-GY)*0.45),(x+0.6+sw,dC+0.9,GY+0.35),(x+1.0+sw,dC+1.8,GY-0.8)]
            rl=min(1.05,0.62+(topu-GY)*0.08); ms.append(tube_mesh(lp,[rl*0.95,rl,rl*1.15,rl*1.2],14)); skel.append(lp)
        x+=1.45; k+=1
    # roots snaking out across the ground from the trunk's base
    for i in range(10):
        a=r_.uniform(-1.3,1.3)+(math.pi if i%2 else 0); x0=CX+math.sin(a)*(R0+1); d0=CZ(GY)-math.cos(a)*(R0+1); L2=r_.uniform(6,15)
        p=[(x0+math.sin(a)*L2*t+math.sin(t*5+i)*1.2, d0-math.cos(a)*L2*t+math.cos(t*4+i)*0.8, GY+0.25*(1-t)-0.1) for t in np.linspace(0,1,7)]
        if any(q[1]<2.5 and 1<q[0]<23 for q in p): continue
        ms.append(tube_mesh([(x0-math.sin(a)*1.5,d0+math.cos(a)*1.5,GY-0.4)]+p,[1.5]+[1.0*(1-k/7)+0.15 for k in range(7)],14)); skel.append(p)
    V,N,F=union_remesh(ms,0.07,smooth=5,target=18000,name='ramp')
    UV=np.c_[(V[:,1]*0.45+V[:,2]*0.45), V[:,0]*TL*0.8]   # the grain runs along the root
    ao=np.clip(0.5+0.5*np.clip((V[:,2]-GY)/2,0,1),0.4,1)
    part('ramp','root',V,N,F,col=np.c_[np.ones((len(V),3)),ao],uv=UV)
r_=np.random.default_rng(5)

# ------------------------------------------------------------------ FOXFIRE: little glowing mushrooms in the hollow
def props():
    r=np.random.default_rng(3); V=[];F=[];C=[];o=0
    for l in [l for l in P['ledges'] if l['kind']=='hollow']:
        up=-l['row']
        for k in range(int(r.integers(2,4))):
            x=r.uniform(l['x0'],l['x1']+1); u=up-r.uniform(0.35,1.2); d=DB+0.05+r.uniform(0.2,0.9)
            for m in range(int(r.integers(3,6))):
                px=x+r.normal(0,0.18); pu=u+r.normal(0,0.1); s=r.uniform(0.07,0.14)
                # a stem and a cap as one lathe, a smooth profile
                prof=[(0.0,0),(s*0.35,0),(s*0.30,s*0.9),(s*0.9,s*1.05),(s*1.1,s*1.25),(s*0.6,s*1.55),(0.0,s*1.62)]
                nseg=10; base=o
                for (rr,zz) in prof:
                    for j in range(nseg):
                        th=2*math.pi*j/nseg; V.append((px+rr*math.cos(th), d+rr*math.sin(th), pu+zz)); C.append((0.55,1.0,0.85,1))
                for i in range(len(prof)-1):
                    for j in range(nseg):
                        a=base+i*nseg+j; b=base+i*nseg+(j+1)%nseg; F+=[(a,b,b+nseg),(a,b+nseg,a+nseg)]
                o=len(V)
    V=np.array(V); F=np.array(F)
    ob=to_obj(V,F,'fox');
    for p in ob.data.polygons: p.use_smooth=True
    bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bm.to_mesh(ob.data); bm.free()
    Vo,No,Fo=from_obj(ob); kill(ob)
    part('foxfire','foxfire',Vo,No,Fo,col=np.c_[np.tile([0.55,1.0,0.85],(len(Vo),1)),np.ones(len(Vo))])

if __name__=='__main__':
    want=sys.argv[1:] or ['limbs','trunk','fungus','ladder','crown','ramp','props']
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # the limbs first: they settle each limb's root end (the trunk's collars need it)
    r=np.random.default_rng(42)
    for lb in P['limbs']:
        if lb.get('deck'): continue
        x0=lb['x0']; x1=lb['x1']+1.0; inner=-1 if abs(x0-CX)<abs(x1-CX) else 1
        def clash(s):
            xr=x1 if s>0 else x0
            return any(l['x1']+1.5>min(xr,xr+s*2.2)-0 and l['x0']-0.5<max(xr,xr+s*2.2) and lb['row']-2<=l['row']<=lb['row']+4 for l in P['ledges'])
        s=-inner if (clash(inner) and not clash(-inner)) else inner
        lb['_s']=s; lb['_xr']=x1 if s>0 else x0; lb['_rR']=0.40 if lb.get('wind') else 0.62
    for w in want: globals()[w]()
    n=glw.write(OUT if want==['limbs','trunk','fungus','ladder','crown','ramp','props'] else OUT.replace('.json','_'+'_'.join(want)+'.json'), PARTS)
    META['limbsInfo']={lb['n']:dict(xr=lb['_xr'],s=lb['_s']) for lb in P['limbs'] if not lb.get('deck')}
    json.dump(META,open('/home/claude/oak/oaktree_meta.json','w'))
    print('bytes',n,'parts',len(PARTS))
