# feet.py : six pairs of legs from the row behind. Shoes: real shoes scanned by Google (Google Scanned Objects, CC-BY 4.0), logos taken off, some
# recoloured. Legs and the bare foot: MakeHuman's base body (CC0). Trousers: Blender cloth, dropped on the leg so they crease like cloth.
# One foot each (the game mirrors the other). Local frame: toe tip at y=0, heel toward +y, floor z=0; the shin leans back to the knee.
SRC='/home/claude/work/shoes/'; exec(open(SRC+'foot.py').read().split("if __name__")[0]); import cv2
from mathutils.bvhtree import BVHTree
W='/home/claude/work/shoes/'; GS='ref/mujoco_scanned_objects/models/'; HK=2.72; LEAN=3.3; KN=13.0
KIND=dict(
 boot  =dict(m='Timberland_Mens_Earthkeepers_Newmarket_6Inch_Cupsole_Boot',cloth='denim',hem=5.0,ease=.50,sock='navy'),
 loafer=dict(m='Mens_Tremont_Kiltie_Tassel_Loafer_in_Black_Amaretto',cloth='khaki',hem=5.6,ease=.62,sock='stripe'),
 canvas=dict(m='Mens_Striper_Sneaker_in_White_rnp8HUli59Y',cloth='olive',hem=5.0,ease=.55,sock=None),
 combat=dict(m='MARTIN_WEDGE_LACE_BOOT',cloth='rust',hem=5.9,ease=.50,sock='navy'),
 oxford=dict(m='Timberland_Mens_Earthkeepers_Stormbuck_Plain_Toe_Oxford',cloth='suit',hem=2.5,ease=.75,sock='navy'),
 bare  =dict(m=None,cloth='linen',hem=7.4,ease=.85,sock=None))
CL=dict(denim=(62,92,148),khaki=(196,166,118),olive=(150,156,166),rust=(168,84,48),suit=(62,68,92),linen=(70,150,150)); SKIN={'canvas':(206,150,118),'bare':(224,168,136),'loafer':(150,100,72)}
def sst(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def leg(sub=2):     # the anatomical leg and foot in our frame
    A,fs=humanleg(); F=[f for f in fs if all(A[i,0]>.2 and A[i,2]<4.95 for i in f)]; u=np.unique(sum(F,[])); m={a:i for i,a in enumerate(u)}; P=A[u].copy()
    zc=np.linspace(.75,4.6,40); ctr=[]
    for z in zc: q=P[np.abs(P[:,2]-z)<.42]; ctr.append(((q[:,0].min()+q[:,0].max())/2,(q[:,1].min()+q[:,1].max())/2))
    ctr=np.array(ctr); cx=np.interp(P[:,2],zc,ctr[:,0]); cy=np.interp(P[:,2],zc,ctr[:,1]); w=sst(.7,1.6,P[:,2]); P[:,0]-=2.13*(1-w)+cx*w; P[:,1]-=(cy-ctr[6,1])*w
    P[:,1]-=P[:,1].min(); P*=HK; P[:,1]+=LEAN*sst(2.2,KN,P[:,2]); return P,[[m[i] for i in f] for f in F]
def center(z): return 5.55+LEAN*sst(2.2,KN,z)
def legrad(P):
    zs=np.linspace(2.4,13,30); r=[]
    zz=[]
    for z in zs:
        q=P[np.abs(P[:,2]-z)<.45]
        if len(q)<12: continue
        zz.append(z); r.append((abs(q[:,0]).max(),(q[:,1].max()-q[:,1].min())/2,(q[:,1].max()+q[:,1].min())/2))
    return np.array(zz),np.array(r)
def shoe(k):
    d=W+GS+KIND[k]['m']+'/'; bpy.ops.wm.obj_import(filepath=d+'model.obj',forward_axis='Y',up_axis='Z'); o=bpy.context.selected_objects[0]; o.name='shoe'; me=o.data; P=np.array([v.co[:] for v in me.vertices]); T=cv2.imread(d+'texture.png')[:,:,:3].astype(np.float32); H_,W_=T.shape[:2]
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
    if k=='boot': print('logo',region(lambda c,n:c[1]>ym-.012 and c[2]<.034 and n.y>.5,'flat').sum())
    if k=='canvas': print('logo',region(lambda c,n:c[1]>ym-.014 and c[2]<.034 and n.y>.5,'flat').sum())
    if k=='oxford': print('logo',region(lambda c,n:c[1]>.075 and .045<c[2]<.098 and abs(c[0])>.018,'blur').sum())
    if k=='canvas':
        M=region(lambda c,n:c[2]>.022,''); g=T.mean(2,keepdims=True); B0=cv2.GaussianBlur(T,(0,0),2.5); br=(g[:,:,0]>95)&(B0[:,:,2]-B0[:,:,0]>-1.5); m=(M&br).astype(np.uint8); m=cv2.morphologyEx(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)),cv2.MORPH_OPEN,np.ones((7,7),np.uint8)).astype(np.float32); m=cv2.GaussianBlur(m,(0,0),1)[:,:,None]; T=T*(1-m)+g*np.array([.20,.72,1.04])*m      # marigold canvas
    if k=='loafer': g=T.mean(2,keepdims=True); T=(T*.35+g*np.array([.40,.52,1.12])*.65)*1.02                    # oxblood
    if k=='combat': T=T*.80
    cv2.imwrite(W+f't_{k}.png',np.clip(T,0,255).astype(np.uint8)); s=7.9/(P[:,1].max()-P[:,1].min()); P=(P-np.array([0,P[:,1].min(),P[:,2].min()]))*s; tp=P[P[:,1]<.5][:,0].mean(); print('toe leans',tp.round(2)); bpy.context.view_layer.objects.active=o; FL=False; me.vertices.foreach_set('co',P.ravel()); me.update(); (o.data.flip_normals() if FL else None); smooth(o); return o
def cut(o,fn):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if fn(v.co)],context='VERTS'); bm.to_mesh(o.data); bm.free()
def trousers(k,L,col):
    K=KIND[k]; P=np.array([v.co[:] for v in L.data.vertices]); zs,R=legrad(P); hem=K['hem']; N=64; M=74; top=KN+.9; ez=K['ease']; rows=[]
    for i in range(M):
        z=hem+(top-hem)*i/(M-1); rx,ry,cy=[np.interp(z,zs,R[:,j]) for j in range(3)]; e=ez*(1-.25*(z-hem)/(top-hem)); rx=max(rx,1.35)+e; ry=max(ry,1.4)+e
        rows.append([V((rx*math.cos(a)+.03*math.sin(5*a+i*.6),cy+ry*math.sin(a),z)) for a in [2*math.pi*j/N for j in range(N)]])
    o=grid('tr',rows,True); g=o.vertex_groups.new(name='pin'); g.add([ (M-1)*N+j for j in range(N)]+[(M-2)*N+j for j in range(N)],1,'REPLACE')
    for c in col: act(c); m=c.modifiers.new('col','COLLISION'); c.collision.thickness_outer=.06; c.collision.cloth_friction=12
    act(o); m=o.modifiers.new('cl','CLOTH'); s=m.settings; s.quality=8; s.mass=.35; s.tension_stiffness=22; s.compression_stiffness=22; s.shear_stiffness=8; s.bending_stiffness=.9 if k!='suit' else .5; s.vertex_group_mass='pin'; s.shrink_min=-(.12 if k in('denim',) else .10); s.air_damping=2
    m.collision_settings.collision_quality=4; m.collision_settings.distance_min=.05; m.collision_settings.use_self_collision=True; m.collision_settings.self_distance_min=.04; sc=bpy.context.scene; sc.frame_start=1; sc.frame_end=70; m.point_cache.frame_end=70
    for f in range(1,71): sc.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); Q=np.array([v.co[:] for v in me.vertices]); print(k,'cloth',np.abs(Q-np.array([v.co[:] for v in o.data.vertices])).max().round(2),Q.min(0).round(2),Q.max(0).round(2)); o.modifiers.clear(); o.data=me
    for c in col: c.modifiers.clear()
    # the hem turned up on itself, or a rolled cuff
    row=[V(Q[j]) for j in range(N)]; cy=sum((p.y for p in row))/N; cx=sum((p.x for p in row))/N; ht=1.25 if K['cloth'] in('denim','rust') else .55; L2=[]
    idx=lambda i:[V(Q[i*N+j]) for j in range(N)]; st=(top-hem)/(M-1); n=max(3,int(ht/st)+1); out=[]
    for i in list(range(n)): out.append(i)
    th=.17 if ht>1 else .06
    for (i,t) in [(0,-.04),(0,th*.5)]+[(i,th) for i in out]+[(out[-1],.02)]:
        L2.append([p+V((p.x-cx,p.y-idx_c(Q,i,N),0)).normalized()*t+V((0,0,-.10 if (i==0 and t<th) else 0)) for p in idx(i)])
    c=grid('cuff',L2,True); smooth(c); mod(o,'SOLIDIFY',thickness=.09,offset=-1); smooth(o)
    # knee and thigh going back into the seat behind
    ky=Q[-N:,1].mean(); kn=tube('knee',spline([(0,ky-.05,top-.8),(0,ky+.25,top+.55),(0,ky+1.5,top+1.25),(0,ky+4.5,top+1.2),(0,ky+8,top+1.0)],30),lambda t:2.15+.35*t,28); return join([o,c,kn],'tr')
def idx_c(Q,i,N): return Q[i*N:(i+1)*N,1].mean()
def fabric(kind):
    base=np.array(lin(CL[kind]))
    def fn(p,q):
        n=fb((p.x*.6,p.y*.6,p.z*.35),3); f=1+.16*n
        if kind=='denim': f*=1+.20*max(0,.6-abs(p.z-8.5)/5)+.10*fb((p.x*6,p.y*6,p.z*.8),2)
        if kind=='suit': f*=1+.22*(abs((math.atan2(p.x,p.y-center(p.z))*7/math.pi)%1-.5)<.05)
        return tuple(base*max(.3,f))
    return fn
def bark(tex,uvs): pass
OUT=[]
ONLY=[a for a in sys.argv if a in KIND] or list(KIND)
for k in ONLY:
    K=KIND[k]; sc=fresh(); sc.gravity=(0,0,-9.8); P,F=leg(); S_=[]
    L=mesh('leg',P.tolist(),F); mod(L,'SUBSURF',levels=2); smooth(L); L.data.materials.clear()
    if K['m']:
        sh=shoe(k); hz={'boot':4.6,'combat':4.6,'loafer':1.9,'canvas':1.9,'oxford':2.3}[k]
        for v in L.data.vertices: v.co.y+=.55; v.co.z+=.42
        cut(L,(lambda c:c.z<.75 or c.y<2.9) if k=='loafer' else (lambda c:c.z<hz-1.1 or (c.z<hz+.3 and c.y<4.7))); L.data.update()
        if k in('boot','combat'):
            for v in L.data.vertices: v.co.y+=.1
    if k in('loafer','canvas'):
        for v in L.data.vertices: v.co.x*=1-.22*float(sst(3.2,1.6,v.co.z))
    if K['sock']: # a sock is the leg a touch fatter, ribbed
        for v in L.data.vertices:
            a=math.atan2(v.co.x,v.co.y-center(v.co.z)); v.co+=V((math.sin(a),math.cos(a),0))*(.09+.02*math.sin(a*34))
    tr=trousers(k,L,[L]+([sh] if K['m'] else []))
    zt=max(K['hem']+1.6,5); cut(L,lambda c:c.z>zt+1.5)
    # colours
    c1=lin(SKIN.get(k,(200,150,120)))
    if K['sock']=='stripe':
        pal=[lin(c) for c in ((238,96,72),(250,240,220),(40,150,160),(250,240,220),(246,190,60),(250,240,220))]; sm(L,'leg',(255,255,255),.9); pass
    elif K['sock']: sm(L,'leg',(44,56,96),.9)
    else: sm(L,'leg',SKIN.get(k,(200,150,120)),.6)
    sm(tr,'cloth',(200,200,200),.9); paint(tr,fabric(K['cloth']))
    parts=[]
    if K['m']: parts.append((sh,'shoe',W+f't_{k}.png')); 
    else:
        # ---- the bare foot: its own skin picture (knuckle creases, redder toes and heel), and painted nails set in as real plates
        bv=BVHTree.FromPolygons([v.co[:] for v in L.data.vertices],[p.vertices[:] for p in L.data.polygons]); A,_=humanleg(); px=lambda x,y:((x/1450+1.70-2.13)*HK,(y/1450-1.95+1.91)*HK)
        nails=[]; NP=[((270,102),(370,108),(463,124),(445,237),(423,300),(352,295),(286,284),(264,212)),((606,84),(660,80),(712,92),(716,140),(712,164),(662,166),(612,163),(601,120)),((844,226),(892,220),(944,232),(952,262),(926,296),(884,294),(850,290),(840,262)),((1048,434),(1096,428),(1148,436),(1150,462),(1134,484),(1098,486),(1062,482),(1045,460)),((1262,596),(1304,590),(1346,606),(1350,640),(1328,680),(1296,682),(1262,678),(1254,640))]
        for t_,Q in enumerate(NP):
            q=np.array([px(*a) for a in Q]); c=q.mean(0); hx=(q[:,0].max()-q[:,0].min())/2*1.0; hy=(q[:,1].max()-q[:,1].min())/2*1.04; rows=[]
            for i in range(9):
                r=i/8; row=[]
                for j in range(36):
                    a=2*math.pi*j/36; e=2/3.2; dx=math.copysign(abs(math.cos(a))**e,math.cos(a))*hx*r; dy=math.copysign(abs(math.sin(a))**e,math.sin(a))*hy*r; x,y=c[0]+dx,c[1]+dy-.03; h=bv.ray_cast(V((x,y,6)),V((0,0,-1)))[0]; zc_=bv.ray_cast(V((c[0],c[1]-.03,6)),V((0,0,-1)))[0].z; z=max(h.z if h else 0,zc_-(.16 if t_==0 else .13)); row.append(V((x,y,z+(.075*(1-r**4)+.012 if r<1 else -.05))))
                rows.append(row)
            o=grid('nail',rows,True); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); smooth(o)
            if sum(f.normal.z*f.area for f in o.data.polygons)<0: o.data.flip_normals()
            sm(o,'nail',(232,64,88),.1); nails.append(o)
        nail=join(nails,'nail'); base=np.array(lin(SKIN['bare'])); red=np.array(lin((226,122,100)))
        def skin(p,q):
            w=.62*float(sst(2.0,.3,p.y))*float(sst(1.6,.5,p.z)); w=max(w,.45*float(sst(.55,.1,p.z)),.35*float(sst(6.3,6.9,p.y))*float(sst(1.6,.6,p.z))); w+=.10*fb((p.x*1.1,p.y*1.1,p.z*1.1),3); f=1+.05*fb((p.x*7,p.y*7,p.z*7),2)
            if p.z>.5 and p.y<1.5:                                  # creases over the toe joints
                f*=1-.13*max(0,math.sin(p.y*17+1.0+2.2*fb((p.x*2,0,0),2)))**6*float(sst(1.5,1.0,p.y))*float(sst(.35,.6,p.y))
            return tuple((base*(1-min(1,max(0,w)))+red*min(1,max(0,w)))*f)
        paint(L,skin); parts.append((nail,'nail',None))
    parts+= [(L,'leg',None),(tr,'cloth',None)]
    # ---- light: the open aisle in front, a little from the cabin over it; the floor throws navy up
    if K['m']:
        m=bpy.data.materials.new('shoe'); m.use_nodes=True; t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(W+f't_{k}.png'); m.node_tree.links.new(t.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs[0]); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.55; sh.data.materials.clear(); sh.data.materials.append(m)
    fl=box('floor',(0,5,-.5),(40,40,.5),0); sm(fl,'fl',(40,50,100),.95); st=box('seat',(0,16,10),(12,7,1.2),0); sm(st,'fl',(40,50,100),.95)
    sc.world=bpy.data.worlds.new('w'); sc.world.use_nodes=True; bg=sc.world.node_tree.nodes['Background']; bg.inputs[0].default_value=(.90,.94,1,1); bg.inputs[1].default_value=.62
    a=bpy.data.lights.new('a','AREA'); a.size=16; a.energy=5200; a.color=(1,.97,.92); ao=link(a,'a'); ao.location=(-9,-17,17); ao.rotation_euler=(V((0,3,2))-ao.location).to_track_quat('-Z','Y').to_euler()
    a=bpy.data.lights.new('b','AREA'); a.size=10; a.energy=1300; a.color=(.80,.88,1); ao=link(a,'b'); ao.location=(14,-6,9); ao.rotation_euler=(V((0,3,3))-ao.location).to_track_quat('-Z','Y').to_euler()
    W0=W; preview(W+f'p_{k}.jpg',(-7,-21,11),(0,3.6,3.6),(620,760),40,62,0)
    if 'prev' in sys.argv: continue
    # ---- thin, then bake the light to the corners
    RT=dict(shoe=14000 if k=='loafer' else 9500,leg=5200 if k=='bare' else 1500,cloth=4600,nail=1500); sc.cycles.samples=200; sc.cycles.use_denoising=False; b=sc.render.bake; b.use_pass_direct=True; b.use_pass_indirect=True; b.use_pass_color=False; b.target='VERTEX_COLORS'
    for (o,n,tx) in parts:
        act(o); nt_=sum(len(p.vertices)-2 for p in o.data.polygons)
        if nt_>RT[n]: mod(o,'DECIMATE',ratio=RT[n]/nt_)
        smooth(o); me=o.data; N=len(me.vertices); me.color_attributes.new('lit','FLOAT_COLOR','POINT'); me.color_attributes.active_color=me.color_attributes['lit']; bpy.ops.object.bake(type='DIFFUSE'); C=np.zeros(N*4,np.float32); me.color_attributes['lit'].data.foreach_get('color',C); C=C.reshape(-1,4)[:,:3]
        e=np.zeros(len(me.edges)*2,int); me.edges.foreach_get('vertices',e); e=e.reshape(-1,2)
        for _ in range(2): S1=C*2; c=np.full(N,2.); np.add.at(S1,e[:,0],C[e[:,1]]); np.add.at(S1,e[:,1],C[e[:,0]]); np.add.at(c,e[:,0],1); np.add.at(c,e[:,1],1); C=S1/c[:,None]
        if n in('leg','nail') and not K['sock']: C=C**np.array([.80,.95,1.0])         # light goes a little way into skin
        P=np.zeros(N*3); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); Nn=np.zeros(N*3); me.vertices.foreach_get('normal',Nn); Nn=Nn.reshape(-1,3); me.calc_loop_triangles(); T=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',T); T=T.reshape(-1,3); Lp=np.zeros(len(T)*3,int); me.loop_triangles.foreach_get('loops',Lp); Lp=Lp.reshape(-1,3); f=lambda Z:np.c_[Z[:,0],Z[:,2],-Z[:,1]]
        if tx:
            uv=np.zeros(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); D=np.clip(C*1.0,0,1.6)**(1/2.2)/1.24     # light only, stored /1.24
            key=np.c_[T.ravel(),np.round(uv[Lp.ravel()]*8191)].astype(int); u_,fi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); vi=T.ravel()[fi]; UV=uv[Lp.ravel()[fi]]; OUT.append(dict(name=f'{k}-{n}',mat=f'{k}-{n}',pos=f(P[vi]),nrm=f(Nn[vi]),col=np.c_[D[vi],np.ones(len(vi))],idx=inv.reshape(-1,3),uv=np.c_[UV[:,0],UV[:,1]],double=False))
        else:
            al=np.zeros(N*4,np.float32); me.color_attributes['alb'].data.foreach_get('color',al); D=tm(C*al.reshape(-1,4)[:,:3]); OUT.append(dict(name=f'{k}-{n}',mat=f'{k}-{n}',pos=f(P),nrm=f(Nn),col=np.c_[D,np.ones(N)],idx=T,uv=None,double=False))
        print(OUT[-1]['name'],len(OUT[-1]['pos']),len(T),'light',C.mean(0).round(2),flush=True)
if OUT:
    q={p['name']:p for p in (np.load(W+'feet.npy',allow_pickle=True) if os.path.exists(W+'feet.npy') and len(ONLY)<6 else [])}; q.update({p['name']:p for p in OUT}); np.save(W+'feet.npy',np.array(list(q.values()),dtype=object),allow_pickle=True)
