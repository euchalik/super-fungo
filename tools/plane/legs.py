# legs.py : the six pairs of legs, from scratch (v1239, Eric: "Many of the shoes look like you have the left and the right incorrect ... the pants and leg shapes
# look pretty terrible. Please use real human anatomy for the legs and add legs and pants that look good")
# The body is MakeHuman's (CC0) shaped to a man's or a woman's leg. It starts standing in cut trousers (real measurements), then sits down inside them in Blender's
# cloth simulation, so the cloth folds behind the knee, rides up and breaks over the shoe by itself. The LEFT foot is made (big toe toward -x); the game mirrors it.
# Frame: tiles (1 = 4 cm x 1.09), toe tip at y=0, heel toward +y, floor z=0, the shin upright.
exec(open('/home/claude/super-fungo/tools/plane/plib.py').read()); import cv2
from mathutils.bvhtree import BVHTree
WL_='/home/claude/work/legs/'; SRC='/home/claude/work/shoes/'; MH=SRC+'ref/makehuman/makehuman/data/'; GS=SRC+'ref/mujoco_scanned_objects/models/'; HK=2.72
KIND=dict(      # sole: how far the bare sole is over the floor inside the shoe; hem: height of the cloth's end when it stands; r: radii at hem, calf, knee, thigh
 boot  =dict(m='Timberland_Mens_Earthkeepers_Newmarket_6Inch_Cupsole_Boot',sex='male',muscle=.4,sole=.75,cloth='denim',hem=1.7,r=(2.22,2.08,2.10,2.75),sock=(40,48,66)),
 chukka=dict(m='Timberland_Mens_Earthkeepers_Stormbuck_Chukka',sex='male',muscle=.2,sole=.85,cloth='olive',hem=1.5,r=(1.72,1.86,2.02,2.75),sock=(58,64,84)),
 canvas=dict(m='Mens_Striper_Sneaker_in_White_rnp8HUli59Y',sex='female',muscle=.2,sole=.8,cloth='stone',hem=3.5,r=(1.52,1.72,1.86,2.6),sock=None),
 combat=dict(m='MARTIN_WEDGE_LACE_BOOT',sex='female',muscle=.2,sole=.95,cloth='rust',hem=3.0,r=(1.95,1.95,1.95,2.6),sock=(30,30,36)),
 oxford=dict(m='Timberland_Mens_Earthkeepers_Stormbuck_Plain_Toe_Oxford',sex='male',muscle=.0,sole=.9,cloth='suit',hem=.95,r=(1.86,1.98,2.12,2.85),sock=(30,34,54)),
 bare  =dict(m=None,sex='female',muscle=.35,sole=0,cloth=None,hem=0,r=None,sock=None))
def sst(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
_B={}
def body(sex,muscle):
    if not _B:
        vs=[];fs=[];g=''
        for l in open(MH+'3dobjs/base.obj'):
            t=l.split()
            if not t: continue
            if t[0]=='v': vs.append([float(x) for x in t[1:4]])
            elif t[0]=='g': g=t[1]
            elif t[0]=='f' and g=='body': fs.append([int(q.split('/')[0])-1 for q in t[1:]])
        _B['v']=np.array(vs); _B['f']=fs
    A=_B['v'].copy()
    def tg(p,w):
        for l in open(MH+'targets/'+p+'.target'):
            t=l.split()
            if len(t)==4 and t[0][0]!='#': A[int(t[0])]+=w*np.array([float(x) for x in t[1:]])
    tg('macrodetails/caucasian-%s-young'%('male' if sex=='male' else 'female'),1); tg('macrodetails/universal-%s-young-averagemuscle-averageweight'%sex,1); tg('armslegs/l-lowerleg-muscle-incr',muscle)
    if sex=='female': tg('armslegs/l-lowerleg-fat-decr',.15)
    A=np.c_[A[:,0],-A[:,2],A[:,1]]; u=np.unique(sum(_B['f'],[])); A[:,2]-=A[u,2].min(); return A,_B['f']
def leg(sex,muscle):          # the left leg, standing, straight up and down; returns points, faces and the joints
    A,fs=body(sex,muscle); F=[f for f in fs if all(A[i,0]>.02 and A[i,2]<8.4 for i in f)]
    n=len(A); par=list(range(n))
    def fd(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for f in F:
        for q in f[1:]: par[fd(q)]=fd(f[0])
    top=max(set(fd(f[0]) for f in F),key=lambda r:sum(1 for f in F if fd(f[0])==r)); F=[f for f in F if fd(f[0])==top]; u=np.unique(sum(F,[])); m={a:i for i,a in enumerate(u)}; o=mesh('l0',A[u].tolist(),[[m[i] for i in f] for f in F]); mod(o,'SUBSURF',levels=2); P=np.array([v.co[:] for v in o.data.vertices]); FF=[list(p.vertices) for p in o.data.polygons]; bpy.data.objects.remove(o)
    def ctr(z,h=.12): q=P[np.abs(P[:,2]-z)<h]; return np.array([(q[:,0].min()+q[:,0].max())/2,(q[:,1].min()+q[:,1].max())/2])
    # joints by size: the ankle where the leg is thinnest, the knee at the crease above the calf
    zs=np.arange(.6,6.6,.05); wd=[]
    for z in zs: q=P[np.abs(P[:,2]-z)<.13]; wd.append((q[:,0].max()-q[:,0].min())*(q[:,1].max()-q[:,1].min()))
    wd=np.array(wd); ia=int(np.argmin(np.where((zs>.7)&(zs<1.8),wd,9e9))); ic=int(np.argmax(np.where((zs>2.4)&(zs<4.2),wd,0))); ik=int(np.argmin(np.where((zs>zs[ic])&(zs<zs[ic]+1.6),wd,9e9))); za=zs[ia]*.80; zk=zs[ik]+.12
    a=ctr(zs[ia]); k=ctr(zk); hz=7.6; h=ctr(hz)
    print(sex,'ankle z',za.round(2),'calf',zs[ic].round(2),'knee',zk.round(2),'girths cm: ankle',(math.pi*math.sqrt(wd[ia])*10).__round__(1),'calf',(math.pi*math.sqrt(wd[ic])*10).__round__(1),'knee',(math.pi*math.sqrt(wd[ik])*10).__round__(1))
    # upright by a shear along the two bones only: every muscle keeps its place on them
    z=P[:,2]; t=np.clip((z-zs[ia])/(zk-zs[ia]),0,1); off=np.where((z<=zk)[:,None],a+(k-a)*t[:,None],k+(h-k)*np.clip((z-zk)/(hz-zk),0,1.2)[:,None])-a; P[:,:2]-=off
    foot=P[P[:,2]<.35]; P[:,0]-=a[0]; P[:,1]-=foot[:,1].min(); ay=a[1]-foot[:,1].min(); P*=HK
    return P,FF,dict(ankle=(0,ay*HK+.25,za*HK),knee=(0,ay*HK,zk*HK))
def sit(P,J,ang):             # the thigh turned back about the knee; the bend eased over the joint, the kneecap keeps its bulk
    k=np.array(J['knee']); R=P-k; w=sst(-1.3,1.5,R[:,2]); a=np.radians(ang)*w; y=R[:,1]*np.cos(a)+R[:,2]*np.sin(a); z=-R[:,1]*np.sin(a)+R[:,2]*np.cos(a); return np.c_[P[:,0],k[1]+y,k[2]+z]
def shoe(k):
    d=GS+KIND[k]['m']+'/'; bpy.ops.wm.obj_import(filepath=d+'model.obj',forward_axis='Y',up_axis='Z'); o=bpy.context.selected_objects[0]; o.name='shoe'; me=o.data; P=np.array([v.co[:] for v in me.vertices]); T=cv2.imread(d+'texture.png')[:,:,:3].astype(np.float32); H_,W_=T.shape[:2]
    uv=np.zeros(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
    def region(fn,mode):
        M=np.zeros((H_,W_),np.uint8)
        for f in me.polygons:
            c=P[list(f.vertices)].mean(0)
            if fn(c,f.normal): cv2.fillPoly(M,[np.round(np.c_[uv[list(f.loop_indices),0]*W_,(1-uv[list(f.loop_indices),1])*H_]*16).astype(np.int32)],255,cv2.LINE_8,4)
        M=cv2.dilate(M,np.ones((3,3),np.uint8))>0
        if mode=='flat': T[M]=np.median(T[M],0)
        elif mode=='blur': T[M]=np.median(T[M],0)*.75+cv2.GaussianBlur(T,(0,0),9)[M]*.25
        return M
    ym=P[:,1].max()
    if k in('boot','canvas'): print('logo',region(lambda c,n:c[1]>ym-.014 and c[2]<.034 and n.y>.5,'flat').sum())
    if k in('oxford','chukka'): print('logo',region(lambda c,n:c[1]>.055 and .040<c[2]<.098 and abs(c[0])>.018,'blur').sum())
    if k=='canvas':
        M=region(lambda c,n:c[2]>.022,''); g=T.mean(2,keepdims=True); B0=cv2.GaussianBlur(T,(0,0),2.5); br=(g[:,:,0]>95)&(B0[:,:,2]-B0[:,:,0]>-1.5); m=(M&br).astype(np.uint8); m=cv2.morphologyEx(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)),cv2.MORPH_OPEN,np.ones((7,7),np.uint8)).astype(np.float32); m=cv2.GaussianBlur(m,(0,0),1)[:,:,None]; T=T*(1-m)+g*np.array([.20,.66,.94])*m
    if k=='combat': T=T*.80
    if k=='chukka': T=np.clip(T*1.12,0,255)
    cv2.imwrite(WL_+f't_{k}.png',np.clip(T,0,255).astype(np.uint8)); s=7.9/(P[:,1].max()-P[:,1].min()); P=(P-np.array([0,P[:,1].min(),P[:,2].min()]))*s
    # every scan is a RIGHT shoe (its arch lies at +x): turned over into the left one, and squared up so heel and ball lie on the leg's line
    P[:,0]*=-1; q=P[P[:,2]<.7]; hx=np.mean([q[q[:,1]>6.2][:,0].min(),q[q[:,1]>6.2][:,0].max()]); bx=np.mean([q[np.abs(q[:,1]-2.6)<.3][:,0].min(),q[np.abs(q[:,1]-2.6)<.3][:,0].max()]); a=(bx-hx)/(2.6-6.9); P[:,0]-=hx+a*(P[:,1]-6.9)
    me.vertices.foreach_set('co',P.ravel()); me.flip_normals(); me.update(); smooth(o); arch=[]; q=P[P[:,2]<.6]
    e=lambda y,f:f(q[np.abs(q[:,1]-y)<.25][:,0]); print(k,'arch caves in on -x by',round(e(4.6,np.min)-(e(2.7,np.min)*.55+e(6.7,np.min)*.45),2),' on +x by',round((e(2.7,np.max)*.55+e(6.7,np.max)*.45)-e(4.6,np.max),2)); return o,P
if __name__=='__main__' and 'body' in sys.argv:
    for sex,mu in (('male',.3),('female',.3)):
        sc=fresh(); P,F,J=leg(sex,mu); print(J); objs=[]
        for i,a in enumerate((0,90)): o=mesh('l%d'%i,(sit(P,J,a)+np.array([i*9-4.5,0,0])).tolist(),F); smooth(o); sm(o,'skin%d'%i,(224,170,140),.6)
        l=bpy.data.lights.new('s','SUN'); l.energy=3.2; lo=link(l,'s'); lo.rotation_euler=(.9,0,.6); sc.world=bpy.data.worlds.new('w')
        preview(WL_+f'b_{sex}_f.jpg',(0,-60,12),(0,4,9),(620,640),24,75,0); preview(WL_+f'b_{sex}_s.jpg',(60,-14,12),(0,4,9),(620,640),24,75,0)
# ---------------------------------------------------------------- the trousers
def keyed(o,poses):           # the sitting down, as shape keys a few degrees apart: frame 12 standing, frame 72 seated
    o.shape_key_add(name='b'); n=len(poses)
    for i,Q in enumerate(poses):
        k=o.shape_key_add(name='p%d'%i); k.data.foreach_set('co',np.asarray(Q,np.float32).ravel()); f=12+60*i/(n-1); st=60/(n-1)
        for fr,v in ((f-st,0),(f,1),(f+st,0)):
            if (i==0 and fr<f): k.value=1; k.keyframe_insert('value',frame=0); continue
            if i==n-1 and fr>f: k.value=1; k.keyframe_insert('value',frame=200); continue
            k.value=v; k.keyframe_insert('value',frame=fr)
    ad=o.data.shape_keys.animation_data.action
    try: cv_=ad.fcurves
    except Exception: cv_=ad.layers[0].strips[0].channelbags[0].fcurves
    for c in cv_:
        for q in c.keyframe_points: q.interpolation='LINEAR'
ANG=[90*i/9 for i in range(10)]
def trousers(k,Lp,Lf,J,shp):
    K=KIND[k]; hem,(rh,rc,rk,rt)=K['hem'],K['r']; kz=J['knee'][2]; ay=J['ankle'][1]; ky=J['knee'][1]; top=kz+6.2; N=96; st=.175; M=int((top-hem)/st)+1; zs=np.linspace(hem,top,M)
    q=Lp; ctr=[]; 
    for z in zs:
        s_=q[np.abs(q[:,2]-max(z,J['ankle'][2]+.6))<.25]; ctr.append([(s_[:,0].min()+s_[:,0].max())/2,(s_[:,1].min()+s_[:,1].max())/2])
    ctr=np.array(ctr); ctr=np.stack([np.convolve(np.pad(ctr[:,i],8,'edge'),np.ones(17)/17,'valid') for i in (0,1)],1); w=1-sst(hem,hem+3.0,zs)
    if shp is not None: b=shp[(shp[:,2]>hem-.2)&(shp[:,2]<hem+.6)]; cy=(b[:,1].min()+b[:,1].max())/2 if len(b) else ctr[0,1]; ctr[:,1]=ctr[:,1]*(1-w*.75)+cy*w*.75
    R=np.interp(zs,[hem,hem+(kz-hem)*.55,kz,top],[rh,rc,rk,rt]); rnd=np.random.default_rng(3); P=[]
    for i,z in enumerate(zs):
        for j in range(N):
            a=2*math.pi*j/N; e=1+.015*math.sin(3*a+i*.21); P.append((ctr[i,0]+R[i]*.96*math.cos(a)*e,ctr[i,1]+R[i]*1.05*math.sin(a)*e,z+.02*math.sin(2*a+1)))
    P=np.array(P); F=[[i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j] for i in range(M-1) for j in range(N)]; o=mesh('tr',P.tolist(),F); g=o.vertex_groups.new(name='pin'); g.add(list(range((M-3)*N,M*N)),1,'REPLACE'); keyed(o,[sit(P,J,a) for a in ANG])
    zc=J['ankle'][2]-.3 if shp is not None else -9; kp=[i for i in range(len(Lp)) if Lp[i,2]>zc]; mp={a:i for i,a in enumerate(kp)}; Lq=Lp[kp]; B=mesh('col',Lq.tolist(),[[mp[i] for i in f_] for f_ in Lf if all(i in mp for i in f_)]); keyed(B,[sit(Lq,J,a) for a in ANG]); cs=[B]; hg=o.vertex_groups.new(name='hem'); [hg.add(list(range(i*N,i*N+N)),1.0 if i<7 else max(0,1-(i-6)/4),'REPLACE') for i in range(10)]
    if shp is not None: S2=bpy.data.objects['shoe'].copy(); S2.data=S2.data.copy(); link_=bpy.context.scene.collection.objects.link(S2); act(S2); mod(S2,'REMESH',mode='VOXEL',voxel_size=.22); mod(S2,'SMOOTH',factor=.6,iterations=14); mod(S2,'DECIMATE',ratio=min(1,3500/len(S2.data.polygons))); cs.append(S2)
    for c in cs: act(c); c.modifiers.new('c','COLLISION'); c.collision.thickness_outer=.07; c.collision.thickness_inner=.25; c.collision.cloth_friction=6; c.collision.damping=.6
    act(o); m=o.modifiers.new('cl','CLOTH'); s=m.settings; fb_=dict(denim=(.44,6.0),olive=(.36,2.6),stone=(.36,2.8),rust=(.38,3.4),suit=(.32,1.3))[K['cloth']]; s.quality=7; s.vertex_group_bending='hem'; s.bending_stiffness_max=fb_[1]*7; s.mass=fb_[0]; s.tension_stiffness=26; s.compression_stiffness=26; s.shear_stiffness=9; s.bending_stiffness=fb_[1]; s.tension_damping=8; s.compression_damping=8; s.shear_damping=8; s.bending_damping=.8; s.air_damping=2.5; s.vertex_group_mass='pin'; s.pin_stiffness=5
    c=m.collision_settings; c.collision_quality=5; c.distance_min=.05; c.use_self_collision=True; c.self_distance_min=.055; c.self_friction=5
    sc=bpy.context.scene; sc.gravity=(0,0,-22); E=104; sc.frame_start=0; sc.frame_end=E; m.point_cache.frame_start=0; m.point_cache.frame_end=E; t0=__import__('time').time()
    for f in range(0,E+1): sc.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get(); me=o.evaluated_get(dg).to_mesh(); Q=np.array([v.co[:] for v in me.vertices]); print(k,'cloth',M,'x',N,round(__import__('time').time()-t0),'s; hem now',Q[:N,2].min().round(2),Q[:N,2].max().round(2),flush=True)
    for x in cs+[o]: bpy.data.objects.remove(x)
    return Q.reshape(M,N,3)
def assemble(k):
    K=KIND[k]; sc=fresh(); P,F,J=leg(K['sex'],K['muscle']); shp=None
    if K['m']:
        so,shp=shoe(k); heel=P[P[:,2]<1.2][:,1].max(); d=np.array([0,7.9-.55-heel,K['sole']]); P=P+d; J={a:tuple(np.array(b)+d) for a,b in J.items()}
    else: f=7.4/P[P[:,2]<1.2][:,1].max(); P=P*f; J={a:tuple(np.array(b)*f) for a,b in J.items()}; so=None
    C=trousers(k,P,F,J,shp) if K['cloth'] else None
    np.savez(WL_+f'sim_{k}.npz',P=P,F=np.array(F),ankle=J['ankle'],knee=J['knee'],C=C if C is not None else np.zeros(0)); return so,P,F,J,C
def cut_(o,z):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<z],context='VERTS'); bm.to_mesh(o.data); bm.free()
if __name__=='__main__' and 'sim' in sys.argv:
    for k in [a for a in sys.argv if a in KIND] or list(KIND):
        so,P,F,J,C=assemble(k); L=mesh('leg',(sit(P,J,90)-np.array([0,0,0 if not so else 0])).tolist(),F); cut_(L,J['ankle'][2]-.2 if so else -9); smooth(L); sm(L,'skin',(214,160,130),.6)
        if C is not None: M,N=C.shape[:2]; o=mesh('tr',C.reshape(-1,3).tolist(),[[i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j] for i in range(M-1) for j in range(N)]); smooth(o); sm(o,'cl',dict(denim=(70,96,150),olive=(120,122,86),stone=(204,196,178),rust=(170,86,52),suit=(66,72,98))[KIND[k]['cloth']],.9)
        if so: m=bpy.data.materials.new('shoe'); m.use_nodes=True; t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(WL_+f't_{k}.png'); m.node_tree.links.new(t.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs[0]); so.data.materials.clear(); so.data.materials.append(m)
        l=bpy.data.lights.new('s','SUN'); l.energy=3.0; l.angle=.2; lo=link(l,'s'); lo.rotation_euler=(.9,0,.75); bpy.context.scene.world=bpy.data.worlds.new('w')
        preview(WL_+f's_{k}_f.jpg',(-3,-46,9),(0,4,7),(560,700),28,75,0); preview(WL_+f's_{k}_s.jpg',(44,-22,11),(0,5,7),(560,700),28,75,0)
# ---------------------------------------------------------------- fabric, skin, light -> the game's meshes and pictures
CLC=dict(denim=(52,76,126),olive=(112,108,72),stone=(188,174,150),rust=(156,66,36),suit=(44,50,80)); TW,TH_=768,1024
def nz2(h,w,s,rng):
    a=rng.normal(size=(max(2,int(h/s)+2),max(2,int(w/s)+2))).astype(np.float32); a[:,-1]=a[:,0]; return cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC)
def fabric(kind,circ,rowz,knee):       # color (0..1 linear) and relief over the cloth: u around from the outer seam, v up from the hem; rowz: height in tiles for every line of the picture
    H,Wd=len(rowz),TW; rng=np.random.default_rng(4); u=np.linspace(0,1,Wd,False)[None,:].repeat(H,0); X=u*circ; Y=rowz[:,None].repeat(Wd,1); base=np.array(lin(CLC[kind]),np.float32); f=np.ones((H,Wd),np.float32); h=np.zeros((H,Wd),np.float32); C=None
    n1=nz2(H,Wd,90,rng); n2=nz2(H,Wd,16,rng); n3=rng.normal(size=(H,Wd)).astype(np.float32); front=np.exp(-((u-.75)/.13)**2); seam=np.minimum(np.abs(u-.5),np.minimum(u,1-u))*circ
    if kind=='denim':
        tw=np.sin((X*1.0+Y*1.0)*2*math.pi/.17); f*=1+.055*n1+.05*n2+.13*tw*.5+.10*cv2.GaussianBlur(n3,(0,0),sigmaX=.6,sigmaY=5)*2.2; h+=.5*tw
        fade=front*(.55*np.exp(-((Y-knee*.62)/3.6)**2)+.35*np.exp(-((Y-knee)/2.2)**2)); f*=1+.75*fade; f*=1+.35*np.exp(-(Y/.10)**2)+.16*np.exp(-((Y-.95)/.07)**2)*(.5+.5*np.sin(X*9)); st=(224,150,70)
    elif kind=='rust':
        w=np.cos(X*2*math.pi/.20); f*=(1+.20*w)*(1+.05*n1+.06*n2); h+=1.2*w; st=(150,70,40)
    elif kind=='suit':
        f*=1+.035*n1+.05*cv2.GaussianBlur(n3,(0,0),.8)*2; ps=np.exp(-(((X+.4)%.92-.46)/.022)**2); f*=1+.55*ps; cr=np.exp(-((u-.75)*circ/.05)**2)+np.exp(-((u-.25)*circ/.05)**2); f*=1+.30*cr; h+=1.5*cr; st=(50,56,86)
    else:
        tw=np.sin((X*1.0+Y*1.4)*2*math.pi/.13); f*=1+.04*n1+.045*n2+.05*tw+.03*n3; h+=.35*tw; f*=1+.10*front*np.exp(-((Y-knee*.6)/4)**2); st=(108,104,70) if kind=='olive' else (176,164,142)
    f*=1-.42*np.exp(-(seam/.035)**2); f*=1+.10*np.exp(-((seam-.10)/.05)**2); h-=2*np.exp(-(seam/.05)**2)
    C=base[None,None]*np.clip(f,.2,3)[:,:,None]; stc=np.array(lin(st),np.float32)
    ln=[]
    if kind=='denim': ln+= [(np.abs(Y-.78),X),(np.abs(np.where(u<.5,u,2)*circ-.16),Y),(np.abs(np.where(u<.5,u,2)*circ-.30),Y)]
    elif kind!='suit': ln+= [(np.abs(Y-.82),X)]
    for d,al in ln: m=np.exp(-(d/.022)**4)*((al*4.6)%1<.68); C=C*(1-m[:,:,None])+stc*m[:,:,None]; h+=.8*m
    if kind!='suit': C*=(1-.30*np.exp(-((Y-.70)/.03)**2))[:,:,None]           # the step of the turned-in hem
    dx=np.roll(h,-1,1)-np.roll(h,1,1); dy=np.roll(h,-1,0)-h; return C*np.clip(1+.10*(dy*1.2-dx*.5),.6,1.5)[:,:,None]
def light(sc):
    fl=box('floor',(0,5,-.5),(40,40,.5),0); sm(fl,'fl',(46,58,112),.95); st=box('seat',(0,9,17.4),(12,11,.6),0); sm(st,'fl',(120,126,142),.95)
    sc.world=bpy.data.worlds.new('w'); sc.world.use_nodes=True; bg=sc.world.node_tree.nodes['Background']; bg.inputs[0].default_value=(.86,.92,1,1); bg.inputs[1].default_value=.50
    for (n,e,s,c,l) in (('a',5600,9,(1,.965,.90),(-12,-16,13)),('b',1300,8,(.78,.87,1),(15,-7,8)),('c',700,6,(1,.95,.88),(0,-14,3))):
        a=bpy.data.lights.new(n,'AREA'); a.size=s; a.energy=e; a.color=c; ao=link(a,n); ao.location=l; ao.rotation_euler=(V((0,4,4.5))-ao.location).to_track_quat('-Z','Y').to_euler()
def bakevert(o,sm_=2):
    sc=bpy.context.scene; act(o); smooth(o); me=o.data; N=len(me.vertices); me.color_attributes.new('lit','FLOAT_COLOR','POINT'); me.color_attributes.active_color=me.color_attributes['lit']; b=sc.render.bake; b.target='VERTEX_COLORS'; b.use_pass_color=False; bpy.ops.object.bake(type='DIFFUSE'); C=np.zeros(N*4,np.float32); me.color_attributes['lit'].data.foreach_get('color',C); C=C.reshape(-1,4)[:,:3]
    e=np.zeros(len(me.edges)*2,int); me.edges.foreach_get('vertices',e); e=e.reshape(-1,2)
    for _ in range(sm_): S1=C*2; c=np.full(N,2.); np.add.at(S1,e[:,0],C[e[:,1]]); np.add.at(S1,e[:,1],C[e[:,0]]); np.add.at(c,e[:,0],1); np.add.at(c,e[:,1],1); C=S1/c[:,None]
    return C
def arrays(o):
    me=o.data; N=len(me.vertices); P=np.zeros(N*3); me.vertices.foreach_get('co',P); Q=np.zeros(N*3); me.vertices.foreach_get('normal',Q); me.calc_loop_triangles(); T=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',T); Lp=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('loops',Lp); return P.reshape(-1,3),Q.reshape(-1,3),T,Lp
G3=lambda Z:np.c_[Z[:,0],Z[:,2],-Z[:,1]]
def uvpart(o,name,col):        # corners split where the picture's coordinates differ
    P,Q,T,Lp=arrays(o); me=o.data; uv=np.zeros(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); key=np.c_[T,np.round(uv[Lp]*8191)].astype(int); u_,fi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); vi=T[fi]; return dict(name=name,mat=name,pos=G3(P[vi]),nrm=G3(Q[vi]),col=np.c_[col[vi],np.ones(len(vi))],idx=inv.reshape(-1,3),uv=uv[Lp[fi]],double=False)
def nails(L):
    bv=BVHTree.FromPolygons([v.co[:] for v in L.data.vertices],[p.vertices[:] for p in L.data.polygons]); P=np.array([v.co[:] for v in L.data.vertices]); q=P[(P[:,2]<1.6)&(P[:,1]<2.6)]; out=[]
    # each toe: the ridge of its tip, found by the gaps between them
    xs=np.linspace(q[:,0].min(),q[:,0].max(),240); fr=np.array([q[np.abs(q[:,0]-x)<.09][:,1].min() if (np.abs(q[:,0]-x)<.09).any() else 9 for x in xs]); fr=np.convolve(np.pad(fr,3,'edge'),np.ones(7)/7,'valid'); tips=[i for i in range(4,236) if fr[i]==fr[max(0,i-13):i+14].min()]; tips=sorted(tips,key=lambda i:xs[i]); T=[]
    for i in tips:
        if not T or xs[i]-xs[T[-1]]>.35: T.append(i)
    if len(T)>=3:            # the two little toes lie close behind one another: found by their usual spacing from the first three
        g=(xs[T[2]]-xs[T[0]])/1.02; T=T[:3]+[int(np.argmin(abs(xs-(xs[T[2]]+.375*g)))),int(np.argmin(abs(xs-(xs[T[2]]+.735*g))))]
    print('toes at',[(round(float(xs[i]),2),round(float(fr[i]),2)) for i in T])
    for n,i in enumerate(T[:5]):
        big=n==0; hx=.36 if big else (.20 if n<4 else .17); hy=.40 if big else (.20 if n<4 else .17); c=(xs[i],fr[i]+(.46 if big else .30)); rows=[]
        for a in range(9):
            r=a/8; row=[]
            for j in range(36):
                t=2*math.pi*j/36; e=2/3.0; x=c[0]+math.copysign(abs(math.cos(t))**e,math.cos(t))*hx*r; y=c[1]+math.copysign(abs(math.sin(t))**e,math.sin(t))*hy*r; h=bv.ray_cast(V((x,y,5)),V((0,0,-1)))[0]; zc=bv.ray_cast(V((c[0],c[1],5)),V((0,0,-1)))[0].z; row.append(V((x,y,max(h.z if h else 0,zc-(.17 if big else .13))+(.06*(1-r**4)+.012 if r<1 else -.04))))
            rows.append(row)
        o=grid('nail',rows,True); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); smooth(o)
        if sum(f.normal.z*f.area for f in o.data.polygons)<0: o.data.flip_normals()
        out.append(o)
    return join(out,'nail')
def skincol(P,J,bare,fem):
    b=np.array(lin((228,174,142) if bare else (206,152,120) if fem else (212,158,128))); red=np.array(lin((222,112,92))); pale=np.array(lin((240,198,170))); z=P[:,2]; y=P[:,1]; k=J['knee']; a=J['ankle']
    N3=np.array([fb((p[0]*.9,p[1]*.9,p[2]*.5),3) for p in P]); N4=np.array([fb((p[0]*3.5,p[1]*3.5,p[2]*3.5),2) for p in P]); r=.30*np.exp(-(((z-k[2])/1.6)**2+((y-k[1]+1.5)/1.8)**2))+.10*N3+.06*N4
    r+=.42*sst(1.5,.2,y)*sst(1.6,.4,z)*bare+.38*np.exp(-(((y-a[1]-1.4)/.9)**2+((z-.7)/.8)**2))*bare+.16*np.exp(-((z-a[2])/.7)**2); pl=.30*np.exp(-((y-(k[1]-1.4))/.5)**2)*sst(a[2]+1,a[2]+3,z)*sst(k[2]-1,k[2]-3,z); r=np.clip(r,0,.8)[:,None]; pl=np.clip(pl,0,1)[:,None]
    return (b*(1-r)+red*r)*(1-pl)+pale*pl
SPLAY=dict(boot=8,chukka=7,canvas=5,combat=6,oxford=9,bare=6)
if __name__=='__main__' and 'bake' in sys.argv:
    OUT=[]; JN={}; ONLY=[a for a in sys.argv if a in KIND] or list(KIND); LY=WL_+'feet.npy'
    for k in ONLY:
        K=KIND[k]; sc=fresh(); D=np.load(WL_+f'sim_{k}.npz'); P,F,C=D['P'],D['F'],D['C']; J=dict(ankle=D['ankle'],knee=D['knee']); parts=[]; light(sc); sc.cycles.samples=200 if 'fast' not in sys.argv else 40; sc.render.engine='CYCLES'; sc.cycles.use_denoising=False; b=sc.render.bake; b.use_pass_direct=True; b.use_pass_indirect=True
        S=sit(P,J,90); an=J['ankle']; hem0=C[0,:,2].min() if len(C) else 0; so=None
        if K['m']:
            so,_=shoe(k); m=bpy.data.materials.new('shoe'); m.use_nodes=True; t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(WL_+f't_{k}.png'); m.node_tree.links.new(t.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs[0]); so.data.materials.clear(); so.data.materials.append(m); act(so); mod(so,'DECIMATE',ratio=min(1,9500/len(so.data.polygons)))
        L=mesh('leg',S.tolist(),F.tolist()); op=dict(boot=3.6,combat=3.6,chukka=2.6,canvas=1.9,oxford=2.0,bare=-9)[k]; bm=bmesh.new(); bm.from_mesh(L.data); top=(C[0,:,2].max()+2.2) if len(C) else 99; bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<op-.6 or (v.co.z<op+1.5 and v.co.y<an[1]-1.75 and K['m'])or v.co.z>top or v.co.y>J['knee'][1]+7],context='VERTS'); bm.to_mesh(L.data); bm.free()
        if K['sock']:
            q=np.array([v.co[:] for v in L.data.vertices]); a=np.arctan2(q[:,0],q[:,1]-an[1]); nn=np.zeros(len(q)*3); L.data.vertices.foreach_get('normal',nn); q=q+nn.reshape(-1,3)*(.075+.018*np.sin(a*30))[:,None]; L.data.vertices.foreach_set('co',q.ravel()); L.data.update()
        elif K['m']:            # the ankle goes down into the shoe, not through its sides
            q=np.array([v.co[:] for v in L.data.vertices]); w=sst(op+1.4,op-.4,q[:,2])*.20; q[:,0]*=1-w; q[:,1]=an[1]+(q[:,1]-an[1])*(1-w); L.data.vertices.foreach_set('co',q.ravel()); L.data.update()
        sm(L,'skin',(200,160,140),.6); smooth(L); nl=None
        if k=='bare': nl=nails(L); sm(nl,'nail',(232,64,88),.1)
        T_=None
        if len(C):
            M,N=C.shape[:2]; hemr=int(round(1.0/.175)); circ=np.linalg.norm(np.diff(np.r_[C[6],C[6][:1]],axis=0),axis=1).sum(); sl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C.mean(1),axis=0),axis=1))]; kz=J['knee'][2]-hem0; vk=lambda s:np.where(s<kz,.92*s/kz,.92+.08*(s-kz)/max(.1,sl[-1]-kz))
            cen=C.mean(1,keepdims=True); inn=[]                           # turned in at the hem: the cloth's own thickness and the dark inside
            nrm=C-cen; nrm[:,:,2]=0; nrm/=np.linalg.norm(nrm,axis=2,keepdims=True)+1e-9
            rows=[C[i] for i in range(M)]; vv=[float(vk(s)) for s in sl]; R_=len(rows); Vt=np.array(rows).reshape(-1,3); fs=[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(R_-1) for j in range(N)]; o=mesh('tr',Vt.tolist(),fs); uvl=o.data.uv_layers.new(name='uv'); li=0
            uvs=np.zeros((len(fs)*4,2),np.float32)
            for i in range(R_-1):
                for j in range(N): uvs[li:li+4]=((j/N,vv[i]),((j+1)/N,vv[i]),((j+1)/N,vv[i+1]),(j/N,vv[i+1])); li+=4
            uvl.data.foreach_set('uv',uvs.ravel()); smooth(o); sm(o,'cloth',(170,170,170),.9)
            im=bpy.data.images.new('lt',TW//2,TH_//2,float_buffer=True); mt=o.data.materials[0]; nt=mt.node_tree; ti=nt.nodes.new('ShaderNodeTexImage'); ti.image=im; nt.nodes.active=ti; act(o); b.target='IMAGE_TEXTURES'; b.margin=6; b.use_pass_color=False; bpy.ops.object.bake(type='DIFFUSE'); A=np.array(im.pixels[:],np.float32).reshape(TH_//2,TW//2,4)[:,:,:3]      # bottom line first: v=0 at row 0
            Ag=A.mean(2); md=cv2.medianBlur((np.clip(Ag/1.5,0,1)*255).astype(np.uint8),31).astype(np.float32)/255*1.5; bad=cv2.dilate(((Ag<.62*md)&(Ag<md-.05)).astype(np.uint8),np.ones((5,5),np.uint8)); A[:TH_//2-60]=np.where((bad>0)[:TH_//2-60,:,None],A[:TH_//2-60]*0+md[:TH_//2-60,:,None]*np.array([.97,1.0,1.06],np.float32),A[:TH_//2-60]); A=cv2.GaussianBlur(cv2.medianBlur(A,3),(0,0),.9); A=cv2.resize(A,(TW,TH_),interpolation=cv2.INTER_CUBIC); v=(np.arange(TH_)+.5)/TH_; rz=np.where(v<.92,v/.92*kz,kz+(v-.92)/.08*(sl[-1]-kz)); Cq=fabric(K['cloth'],circ,rz,kz); g=A.mean(); print(k,'light on cloth',A.mean((0,1)).round(2)); T_=tm(np.clip(Cq*np.clip(A,0,None)**1.25*1.02,0,None)); T_=np.clip(T_,0,1); T_[:3]*=.8; cv2.imwrite(WL_+f'c_{k}.png',(T_[::-1,:,::-1]*255).astype(np.uint8))
            act(o); nt_=sum(len(p.vertices)-2 for p in o.data.polygons); mod(o,'DECIMATE',ratio=min(1,8200/nt_)); smooth(o); parts.append((o,'cloth'))
        if so: parts.append((so,'shoe'))
        parts.append((L,'leg')); 
        if nl: parts.append((nl,'nail'))
        ya=math.radians(SPLAY[k]); R=np.array([[math.cos(ya),-math.sin(ya),0],[math.sin(ya),math.cos(ya),0],[0,0,1]]); pv=np.array([0,6.6,0]); tn=lambda Q:(Q-pv)@R.T+pv; X=[]
        for o,n in parts:
            act(o)
            if n=='leg':
                nt_=sum(len(p.vertices)-2 for p in o.data.polygons); lim=11000 if k=='bare' else 3200
                if nt_>lim: mod(o,'DECIMATE',ratio=lim/nt_)
            if n=='cloth': N0=len(o.data.vertices); X.append(uvpart(o,f'{k}-cloth',np.ones((N0,3)))); continue
            Cc=bakevert(o); Pq=arrays(o)[0]
            if n=='shoe': X.append(uvpart(o,f'{k}-shoe',np.clip(Cc*.80,0,1.6)**(1/2.2)/1.24)); continue
            if n=='leg': al=np.array([lin(K['sock'])]*len(Pq)) if K['sock'] else skincol(Pq,J,k=='bare',K['sex']=='female'); Cc=Cc if K['sock'] else Cc**np.array([.82,.95,1.0])
            else: al=np.array([lin((232,64,88))]*len(Pq))
            P_,Q_,T1,_=arrays(o); X.append(dict(name=f'{k}-{n}',mat=f'{k}-{n}',pos=G3(P_),nrm=G3(Q_),col=np.c_[tm(Cc**1.15*al*(.62 if k=='bare' else .66)),np.ones(len(P_))],idx=T1.reshape(-1,3),uv=None,double=False))
        g3=np.array([[math.cos(ya),0,math.sin(ya)],[0,1,0],[-math.sin(ya),0,math.cos(ya)]])         # the same turn in the game's axes (x, up, -depth): the toes point outward
        for p in X:
            q=p['pos'].copy(); d=-q[:,2]; x=q[:,0]; xn=math.cos(ya)*x-math.sin(ya)*(d-6.6); dn=6.6+math.sin(ya)*x+math.cos(ya)*(d-6.6); q[:,0]=xn; q[:,2]=-dn; p['pos']=q; n_=p['nrm'].copy(); nd=-n_[:,2]; nx=n_[:,0]; n_[:,0]=math.cos(ya)*nx-math.sin(ya)*nd; n_[:,2]=-(math.sin(ya)*nx+math.cos(ya)*nd); p['nrm']=n_; print(p['name'],len(p['pos']),len(p['idx']),p['pos'].min(0).round(1),p['pos'].max(0).round(1),flush=True)
        sh=[p for p in X if p['name'].endswith('shoe') or (k=='bare' and p['name'].endswith('leg'))][0]['pos']; low=sh[sh[:,1]<2.5]; dy=(-low[:,2]).min()
        for p in X: p['pos'][:,2]+=dy               # the toe tip back at 0
        JN[k]=dict(a=[round(float(an[1]-dy),2),round(float(an[2]),2)],k=[round(float(J['knee'][1]-dy),2),round(float(J['knee'][2]),2)],b=2.7,hem=round(float(hem0),2)); OUT+=X
    Q={p['name']:p for p in (np.load(LY,allow_pickle=True) if os.path.exists(LY) else [])}; Q.update({p['name']:p for p in OUT}); np.save(LY,np.array(list(Q.values()),dtype=object),allow_pickle=True); JO=json.load(open(WL_+'joints.json')) if os.path.exists(WL_+'joints.json') else {}; JO.update(JN); json.dump(JO,open(WL_+'joints.json','w')); print(JN)
