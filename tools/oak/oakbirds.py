"""The Great Oak's birds, in Blender: a great horned owl (sits in the hollow; head turns, wings open for the swoop, eyes
glow) and a pileated woodpecker (clings to the trunk and drills the holds; head pecks, wings for its hop up). Units are tiles,
native space (x right, y up, z toward the camera). Each body is one fused surface (union of its volumes, voxel-remeshed and
smoothed); parts that move (head, wings) are their own pieces, with pivots in oakbirds_meta.json.
Big, as birds are to a two-inch Fungo: the owl stands about 8 tiles, the woodpecker is about 6 long."""
import bpy, bmesh, numpy as np, math, json, sys
sys.path.insert(0,'/home/claude/oak'); import glwq
TAU=2*math.pi; rng=np.random.default_rng(21)
PARTS=[]; META={}
def ss(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def ell(c,r,sub=3):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1.0)
    V=np.array([v.co[:] for v in bm.verts])*np.array(r)+np.array(c); F=np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); return V,F
def tube(pts,rads,sides=12):
    pts=np.asarray(pts,float); n=len(pts); V=[];F=[]
    T=np.gradient(pts,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)
    a=np.cross(T[0],[0,0,1.0]);
    if np.linalg.norm(a)<1e-3: a=np.cross(T[0],[1.0,0,0])
    a/=np.linalg.norm(a)
    for i in range(n):
        if i: a=a-T[i]*np.dot(a,T[i]); a/=np.linalg.norm(a)
        b=np.cross(T[i],a)
        for k in range(sides):
            th=TAU*k/sides; V.append(pts[i]+rads[i]*(math.cos(th)*a+math.sin(th)*b))
    for i in range(n-1):
        for k in range(sides):
            p=i*sides+k; q=i*sides+(k+1)%sides; F+=[(p,q,q+sides),(p,q+sides,p+sides)]
    for end,sg in ((0,-1),(n-1,1)):
        c=len(V); V.append(pts[end]+sg*T[end]*rads[end]*0.8); base=end*sides
        for k in range(sides): F.append((base+k,base+(k+1)%sides,c) if sg>0 else (base+(k+1)%sides,base+k,c))
    return np.array(V),np.array(F)
def fuse(ms, voxel, smooth=4, target=None, name='f'):
    V=[];F=[];o=0
    for v,f in ms: V.append(v); F.append(np.asarray(f)+o); o+=len(v)
    V=np.vstack(V); F=np.vstack(F)
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V],[],[tuple(f) for f in F]); me.update()
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob)
    m=ob.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=voxel
    if smooth: s=ob.modifiers.new('s','SMOOTH'); s.factor=0.6; s.iterations=smooth
    d=ob.modifiers.new('d','DECIMATE'); d.ratio=1.0
    def ev():
        dg=bpy.context.evaluated_depsgraph_get(); e=ob.evaluated_get(dg); me2=e.to_mesh(); me2.calc_loop_triangles()
        r=(np.array([v.co[:] for v in me2.vertices]), np.array([t.vertices[:] for t in me2.loop_triangles])); e.to_mesh_clear(); return r
    Vo,Fo=ev()
    if target and len(Fo)>target: d.ratio=target/len(Fo); Vo,Fo=ev()
    for p in ob.data.polygons: p.use_smooth=True
    # smooth normals from the result
    me3=bpy.data.meshes.new(name+'n'); me3.from_pydata([tuple(v) for v in Vo],[],[tuple(f) for f in Fo]); me3.update()
    for p in me3.polygons: p.use_smooth=True
    No=np.array([v.normal[:] for v in me3.vertices]); bpy.data.objects.remove(ob)
    return Vo,No,Fo

def lofty(ys, rx, rz, cz, sides=28, cx=None):
    """a smooth closed body along y: elliptical sections (rx, rz) centered at (cx, y, cz), domed ends"""
    ys=np.asarray(ys,float); n=len(ys); V=[];F=[]
    cx=np.zeros(n) if cx is None else np.asarray(cx,float)
    for i in range(n):
        for k in range(sides):
            a=TAU*k/sides; V.append((cx[i]+rx[i]*math.sin(a), ys[i], cz[i]+rz[i]*math.cos(a)))
    for i in range(n-1):
        for k in range(sides):
            p=i*sides+k; q=i*sides+(k+1)%sides; F+=[(p,p+sides,q+sides),(p,q+sides,q)]
    b=len(V); V.append((cx[0],ys[0]-0.05,cz[0])); t=len(V); V.append((cx[-1],ys[-1]+0.05,cz[-1]))
    for k in range(sides): F.append((b,(k+1)%sides,k)); F.append((t,(n-1)*sides+k,(n-1)*sides+(k+1)%sides))
    return np.array(V),np.array(F)
def prof(ctrl, ys):
    c=np.array(ctrl,float); return np.interp(ys,c[:,0],c[:,1])
def part(name, V, N, F, C, mat=None):
    PARTS.append(dict(name=name, mat=mat or name, pos=V, nrm=N, idx=F, col=np.c_[np.clip(C,0,1), np.ones(len(V))]))
def noise3(P, f=1.0, seed=0):
    x,y,z=(P*f).T; return (np.sin(x*1.7+y*0.9+seed)+np.sin(y*2.3-z*1.1+seed*2)+np.sin(z*3.1+x*1.3-seed))/3

# ======================= GREAT HORNED OWL (about 8 tiles tall, facing the camera +z, feet on the perch at the origin) =======================
def owl():
    # the body: one smooth loft, broad chest, a full belly, narrowing to the feathered legs
    ys=np.linspace(0.25,6.0,46)
    rx=prof([(0.25,0.7),(0.8,1.45),(1.8,1.95),(2.9,2.15),(3.9,2.1),(4.8,1.85),(5.5,1.55),(6.0,1.25)],ys)
    rz=prof([(0.25,0.6),(0.8,1.25),(1.8,1.7),(2.9,1.82),(3.9,1.72),(4.8,1.5),(5.5,1.3),(6.0,1.1)],ys)
    cz=prof([(0.25,0.35),(2.0,0.25),(4.0,0.1),(6.0,0.05)],ys)
    body=[lofty(ys,rx,rz,cz,32)]
    body.append(lofty(np.linspace(0.3,2.4,10), prof([(0.3,0.25),(1.2,0.7),(2.4,0.9)],np.linspace(0.3,2.4,10)), prof([(0.3,0.15),(2.4,0.5)],np.linspace(0.3,2.4,10)), prof([(0.3,-1.9),(2.4,-1.1)],np.linspace(0.3,2.4,10)),20))   # the tail
    for sx in (-0.6,0.6):                                   # feathered legs, chunky toes round the perch
        body.append(lofty(np.linspace(0.05,0.9,8),[0.42]*8,[0.42]*8,[0.4]*8,16,cx=[sx]*8))
        for dx,dz in ((-0.28,0.9),(0.0,1.0),(0.28,0.9),(0.0,-0.55)):
            j=np.array([sx+dx*0.5,0.22,0.45+dz*0.25]); e=np.array([sx+dx,-0.15,dz*0.85])
            body.append(tube([j,(j+e)/2+np.array([0,0.06,0]),e],[0.17,0.14,0.09],10))
    V,N,F=fuse(body,0.05,smooth=8,target=18000,name='owlbody')
    n=noise3(V,2.5,1)*0.5+0.5; n2=noise3(V,7.0,4)*0.5+0.5
    base=np.array([0.42,0.33,0.24])*(0.7+0.35*n+0.15*n2)[:,None]
    bars=0.5+0.5*np.sin(V[:,1]*10.0+np.sin(V[:,0]*3)*0.9+n2*2); front=ss(0.3,1.3,V[:,2])
    breast=np.array([0.76,0.66,0.52])*(1-0.6*(bars>0.82))[:,None]*(0.9+0.2*n2)[:,None]
    C=base*(1-front[:,None])+breast*front[:,None]
    bib=ss(5.25,5.6,V[:,1])*front; C=C*(1-bib[:,None])+np.array([0.93,0.91,0.87])*bib[:,None]
    talon=(V[:,1]<0.0); C[talon]=np.array([0.16,0.13,0.10])
    part('owl_body',V,N,F,C)
    # THE HEAD (turns): broad and round, a dished facial disc, ear tufts, hooked beak; pivot at the neck (0,5.6,0)
    hy=np.linspace(5.2,8.25,30)
    hrx=prof([(5.2,1.45),(5.8,1.72),(6.5,1.85),(7.3,1.75),(7.9,1.35),(8.25,0.5)],hy)
    hrz=prof([(5.2,1.25),(5.8,1.45),(6.5,1.55),(7.3,1.45),(7.9,1.1),(8.25,0.4)],hy)
    hs=[lofty(hy,hrx,hrz,[0.2]*30,32)]
    for sx in (-1,1):
        tp=[(sx*0.95,7.55,0.45),(sx*1.2,8.2,0.35),(sx*1.38,8.8,0.18),(sx*1.45,9.2,0.0)]
        hs.append(tube(tp,[0.5,0.38,0.22,0.09],12))
    hs.append(tube([(0,6.4,1.55),(0,6.15,1.95),(0,5.88,1.95)],[0.24,0.15,0.07],12))
    V,N,F=fuse(hs,0.04,smooth=6,target=14000,name='owlhead')
    for sx in (-0.66,0.66):
        d=np.hypot(V[:,0]-sx,V[:,1]-6.65); m=(V[:,2]>0.9)&(d<1.0)
        V[m,2]-=0.30*np.cos(d[m]/1.0*math.pi/2)**2
    n=noise3(V,3.0,2)*0.5+0.5; n2=noise3(V,8.0,7)*0.5+0.5
    C=np.array([0.40,0.31,0.22])*(0.75+0.3*n+0.15*n2)[:,None]
    dd=np.hypot(np.abs(V[:,0])-0.66,V[:,1]-6.65)
    disc=(V[:,2]>0.95)&(dd<1.1); C[disc]=np.array([0.82,0.55,0.32])*(0.85+0.25*n2[disc])[:,None]
    rim=(V[:,2]>0.85)&(np.abs(dd-1.1)<0.13); C[rim]=np.array([0.12,0.09,0.07])
    brow=(V[:,2]>1.0)&(np.abs(V[:,0])<0.35)&(V[:,1]>6.6)&(V[:,1]<7.4); C[brow]=np.array([0.92,0.90,0.86])
    tuft=V[:,1]>7.75; C[tuft]=np.array([0.25,0.19,0.14])*(0.8+0.4*n[tuft])[:,None]
    bk=(V[:,2]>1.55)&(V[:,1]<6.5)&(np.abs(V[:,0])<0.32); C[bk]=np.array([0.22,0.20,0.19])
    V[:,1]-=5.6
    part('owl_head',V,N,F,C); META['owl_head']=[0,5.6,0]
    # the eyes, set in the dish (they glow); they turn with the head
    eV=[];eF=[];eC=[];o=0
    for sx in (-0.66,0.66):
        v,f=ell((sx,6.65-5.6,1.12),(0.5,0.5,0.32),3); rr=np.hypot(v[:,0]-sx,v[:,1]-(6.65-5.6))
        c=np.where((rr<0.22)[:,None],np.array([0.02,0.02,0.02]),np.array([1.0,0.62,0.06]))
        c=np.where((v[:,2]<1.12)[:,None],np.array([0.1,0.07,0.03]),c); eV.append(v); eF.append(f+o); eC.append(c); o+=len(v)
    V=np.vstack(eV); F=np.vstack(eF); C=np.vstack(eC); N=(V-np.array([0,1.05,0.8])); N/=np.linalg.norm(N,axis=1,keepdims=True)
    part('owl_eyes',V,N,F,C); META['owl_eyes']=[0,5.6,0]
    # the wings: one smooth teardrop each, folded flat along the sides (they open for the swoop); pivot at the shoulder
    for sx,nm in ((-1,'L'),(1,'R')):
        wy=np.linspace(0.6,5.3,30)
        V,F=lofty(wy, prof([(0.6,0.12),(1.6,0.32),(3.5,0.42),(5.3,0.3)],wy), prof([(0.6,0.35),(1.6,0.95),(3.5,1.45),(4.8,1.35),(5.3,0.7)],wy),
                  prof([(0.6,-1.2),(2.5,-0.55),(5.3,-0.1)],wy),24, cx=prof([(0.6,sx*1.2),(2.5,sx*1.95),(4.0,sx*2.05),(5.3,sx*1.6)],wy))
        V,N,F=fuse([(V,F)],0.045,smooth=4,target=6000,name='owlwing')
        n=noise3(V,2.2,3+sx)*0.5+0.5; bars=0.5+0.5*np.sin((V[:,1]-V[:,2]*0.4)*8)
        C=np.array([0.36,0.28,0.20])*(0.72+0.4*n)[:,None]*(1-0.32*(bars>0.8))[:,None]
        tips=V[:,1]<1.3; C[tips]=C[tips]*0.7
        V=V-np.array([sx*1.7,4.9,-0.1])
        part('owl_wing'+nm,V,N,F,C); META['owl_wing'+nm]=[sx*1.7,4.9,-0.1]

# ======================= PILEATED WOODPECKER (clinging upright to the trunk: belly to the bark at -z, back to the camera) =======================
def woodpecker():
    # clinging upright: the body leans out from the bark at the shoulders, belly to the bark (-z), back to the camera
    ys=np.linspace(-0.2,3.4,34)
    rx=prof([(-0.2,0.45),(0.4,0.8),(1.4,0.98),(2.4,0.9),(3.0,0.7),(3.4,0.5)],ys)
    rz=prof([(-0.2,0.4),(0.4,0.7),(1.4,0.85),(2.4,0.78),(3.0,0.6),(3.4,0.45)],ys)
    cz=prof([(-0.2,-0.35),(1.4,0.0),(3.4,0.35)],ys)
    bs=[lofty(ys,rx,rz,cz,28)]
    ty=np.linspace(-2.4,0.3,14)
    bs.append(lofty(ty, prof([(-2.4,0.12),(-1.6,0.42),(0.3,0.55)],ty), prof([(-2.4,0.06),(0.3,0.3)],ty), prof([(-2.4,-1.0),(-1.0,-0.75),(0.3,-0.35)],ty),18))  # the stiff tail
    for sx in (-0.45,0.45):
        j=np.array([sx,1.25,-0.6])
        for dy in (0.4,-0.3):
            e=j+np.array([sx*0.25,dy,-0.42]); bs.append(tube([j,(j+e)/2+np.array([0,0,0.05]),e],[0.15,0.12,0.08],10))
    V,N,F=fuse(bs,0.04,smooth=8,target=12000,name='wpbody')
    n=noise3(V,2.0,5)*0.5+0.5
    C=np.array([0.08,0.08,0.09])*(0.85+0.35*n)[:,None]
    side=(np.abs(V[:,0])>0.75)&(V[:,1]>2.4)&(V[:,1]<3.3)&(V[:,2]<0.3); C[side]=np.array([0.88,0.87,0.83])
    feet=(V[:,2]<-0.75)&(V[:,1]>0.7)&(V[:,1]<1.9); C[feet]=np.array([0.34,0.32,0.32])
    part('wp_body',V,N,F,C)
    # the head (pecks): the red crest swept back, white stripes, the long chisel bill; pivot at the neck (0,3.2,0.35)
    hy=np.linspace(3.0,4.55,18)
    hs=[lofty(hy, prof([(3.0,0.48),(3.5,0.62),(4.1,0.6),(4.55,0.25)],hy), prof([(3.0,0.45),(3.5,0.62),(4.1,0.62),(4.55,0.25)],hy), [0.35]*18,24)]
    hs.append(tube([(0,4.3,0.6),(0,4.7,0.85),(0,4.85,1.25),(0,4.7,1.6)],[0.42,0.4,0.28,0.1],14))
    hs.append(tube([(0,3.95,-0.1),(0,3.88,-0.8),(0,3.82,-1.55)],[0.22,0.15,0.07],12))
    V,N,F=fuse(hs,0.03,smooth=5,target=9000,name='wphead')
    C=np.tile([0.08,0.08,0.09],(len(V),1)).astype(float)
    red=(V[:,1]>4.25)&(V[:,2]>0.0); C[red]=np.array([0.82,0.09,0.06])
    stripe=(np.abs(np.abs(V[:,0])-0.5)<0.13)&(V[:,1]<4.0)&(V[:,1]>3.0); C[stripe]=np.array([0.92,0.92,0.88])
    face=(np.abs(V[:,0])>0.4)&(V[:,1]>3.95)&(V[:,1]<4.2)&(V[:,2]<0.5); C[face]=np.array([0.92,0.92,0.88])
    bl=V[:,2]<-0.3; C[bl]=np.array([0.32,0.32,0.34])
    V=V-np.array([0,3.2,0.35]); part('wp_head',V,N,F,C); META['wp_head']=[0,3.2,0.35]
    for sx,nm in ((-1,'L'),(1,'R')):
        wy=np.linspace(0.2,2.9,20)
        V,F=lofty(wy, prof([(0.2,0.1),(1.5,0.28),(2.9,0.22)],wy), prof([(0.2,0.25),(1.0,0.6),(2.3,0.72),(2.9,0.4)],wy), prof([(0.2,-0.2),(2.9,0.3)],wy),18, cx=prof([(0.2,sx*0.7),(1.5,sx*0.95),(2.9,sx*0.8)],wy))
        V,N,F=fuse([(V,F)],0.035,smooth=3,target=3000,name='wpwing')
        C=np.tile([0.08,0.08,0.09],(len(V),1)).astype(float); wb=(V[:,1]>2.0)&(V[:,1]<2.6); C[wb]=np.array([0.86,0.85,0.82])
        V=V-np.array([sx*0.85,2.6,0.0]); part('wp_wing'+nm,V,N,F,C); META['wp_wing'+nm]=[sx*0.85,2.6,0.0]

if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    owl(); woodpecker()
    n=glwq.write('/home/claude/super-fungo/models/rf3_oakbirds.json', PARTS)
    json.dump(META,open('/home/claude/oak/oakbirds_meta.json','w')); print('bytes',n,[p['name'] for p in PARTS])
