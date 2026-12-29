# back.py [prev] : what stands still under the rows behind (Eric: "There should be more feet in the rows behind etc. and bags and stuff all stationary
# background stuff"). The six scanned pairs again, lighter and in other colors, and real scanned bags (Google Scanned Objects, CC-BY 4.0; badges wiped,
# recolored) and a teddy bear. Lit in the cabin's own Blender scene, one mesh -> models/pl_back.json
exec(open('/home/claude/super-fungo/tools/plane/plib.py').read()); sys.path.insert(0,'/home/claude/super-fungo/tools/oak'); import glwq,cv2,gzip,random
SH='/home/claude/work/shoes/'; LG='/home/claude/work/legs/';      # v1239: the new legs, the right way round
GS=SH+'ref/mujoco_scanned_objects/models/'; bpy.ops.wm.open_mainfile(filepath=W+'cabin.blend'); sc=bpy.context.scene; rnd=random.Random(5)
FP={p['name']:p for p in np.load(LG+'feet2.npy',allow_pickle=True)}; KS=['boot','chukka','canvas','combat','oxford','bare']
def tolin(C): return (np.clip(C,0,255)/255.)**2.2
def tint(C,t): g=C.mean(1,keepdims=True); return g*np.array(t)*1.0 if t is not None else C      # C, t: r g b
def samp(T,uv): H,W_=T.shape[:2]; return T[np.clip(((1-uv[:,1])*H).astype(int),0,H-1),np.clip((uv[:,0]*W_).astype(int),0,W_-1)][:,::-1].astype(float)
def make(n,P,F,C,ratio):      # corners, faces, color 0..255 -> a light mesh with its color in 'alb'
    o=mesh(n,P,F); a=o.data.color_attributes.new('alb','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[tolin(C),np.ones(len(C))].astype(np.float32).ravel())
    if ratio<1: mod(o,'DECIMATE',ratio=ratio)
    smooth(o); return o
LIB={}
UVF=True
def foot(k,t,flip,far):
    key=(k,str(t),flip,far)
    if key not in LIB:
        os_=[]
        for p in ('shoe','leg','cloth','nail'):
            q=FP.get(k+'-'+p)
            if q is None: continue
            P=np.c_[q['pos'][:,0]*(-1 if flip else 1),-q['pos'][:,2],q['pos'][:,1]]; F=q['idx'][:,::-1] if flip else q['idx']
            if p=='shoe': T=cv2.GaussianBlur(cv2.imread(LG+f't_{k}.png'),(0,0),3); uv=np.asarray(q['uv']); C=samp(T,uv if UVF else np.c_[uv[:,0],1-uv[:,1]]); w=np.clip((C.max(1)-C.min(1)-28)/45,0,1)[:,None] if k in ('canvas','boot') else 1.; C=(C*(1-w)+w*tint(C,t[0])) if t else C; C=C*1.2
            elif p=='cloth': T=cv2.GaussianBlur(cv2.imread(LG+f'c_{k}.png'),(0,0),4); C=samp(T,np.asarray(q['uv'])%1.0); C=tint(C,t[1]) if t else C; C=C*(118/max(40,C.mean()))**.5
            elif k+p=='bareleg': C=samp(cv2.GaussianBlur(cv2.imread(LG+'t_bare.png'),(0,0),4),np.asarray(q['uv']))*.92      # its color is in the picture now
            else: C=255*np.clip(np.asarray(q['col'])[:,:3]*1.25,0,1)
            os_.append(make(k+p,P.tolist(),F.tolist(),C,{'shoe':.08,'leg':.24 if k=='bare' else .12,'cloth':.12,'nail':.2}[p]*(1 if far else 5)))
        LIB[key]=os_
    return LIB[key]
BAG=dict(pack=('Jansport_School_Backpack_Blue_Streak',.78),cool=('Embark_Lunch_Cooler_Blue',.95),sack=('US_Army_Stash_Lunch_Bag',1.0),duo=('Digital_Camo_Double_Decker_Lunch_Bag',1.0),bear=('Lovable_Huggable_Cuddly_Boutique_Teddy_Bear_Beige',.72))
def bag(k,t,far):
    key=(k,str(t),far)
    if key not in LIB:
        nm,s=BAG[k]; bpy.ops.wm.obj_import(filepath=GS+nm+'/model.obj',forward_axis='Y',up_axis='Z'); o=bpy.context.selected_objects[0]; me=o.data; N=len(me.vertices); P=np.zeros(N*3); me.vertices.foreach_get('co',P); P=P.reshape(-1,3)
        T=cv2.imread(GS+nm+'/texture.png')[:,:,:3]; H,W_=T.shape[:2]; uv=np.zeros(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); li=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',li)
        if k in ('sack','duo'): T=np.repeat(cv2.GaussianBlur(T,(0,0),14).mean(2,keepdims=True)*.5+110*.5+(cv2.GaussianBlur(T,(0,0),1.5).mean(2,keepdims=True)-cv2.GaussianBlur(T,(0,0),14).mean(2,keepdims=True))*.35,3,2).clip(0,255).astype(np.uint8)
        else: T=cv2.GaussianBlur(T,(0,0),2)
        C=np.zeros((N,3)); C[li]=samp(T,uv); lo,hi=P.min(0),P.max(0); u=(P-lo)/(hi-lo)
        if k=='pack': m=(u[:,1]<.16)&(np.abs(u[:,0]-.62)<.17)&(np.abs(u[:,2]-.45)<.11); m|=(C.max(1)-C.min(1)<40)&(C.mean(1)>90); C[m]=np.median(C[(C[:,2]>C[:,0]+50)],0)
        if t: g=C.mean(1); sat=(C.max(1)-C.min(1)); w=np.clip((sat-25)/40,0,1)[:,None] if k in ('pack','cool') else 1.; g0=np.median(g[sat>40]) if k in ('pack','cool') else np.median(g); C=C*(1-w)+w*np.array(t)*np.clip(g/g0,.35,1.6)[:,None]
        F=[list(p.vertices) for p in me.polygons]; bpy.data.objects.remove(o); P=(P-np.array([(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]]))*25*s
        if k in ('bear','sack'):
            from scipy.spatial import cKDTree
            o=mesh('b',P.tolist(),F); mod(o,'REMESH',mode='VOXEL',voxel_size=.16); mod(o,'SMOOTH',factor=.5,iterations=3 if k=='bear' else 9); Q=np.array([v.co[:] for v in o.data.vertices]); F=[list(p.vertices) for p in o.data.polygons]; bpy.data.objects.remove(o); _,ii=cKDTree(P).query(Q,k=5 if k=='bear' else 9); C=np.median(C[ii],1); g=np.random.default_rng(2).normal(0,.045 if k=='bear' else 0,len(Q)); C=C*(1+g[:,None]); P=Q
        LIB[key]=[make(k,P.tolist(),F,C,min(1,({'bear':5200,'sack':1500 if far else 3400}.get(k,1300 if far else 3400))/len(F)))]
    return LIB[key]
OUT=[]; BLOB=[]
# (v1244, Eric: "no clipping") nothing here may cut into a seat leg, a bag bar, a bag or a foot: each thing looks for the nearest free place, or stays away
from mathutils.bvhtree import BVHTree
SEAT_=[]
for o in list(sc.objects):
    if o.type!='MESH' or o.name.startswith(('carpet','top','front','rear','under','wall','bin','ceil','track')): continue
    c=[o.matrix_world@V(b) for b in o.bound_box]; lo=[min(q[k] for q in c) for k in range(3)]; hi=[max(q[k] for q in c) for k in range(3)]
    if lo[2]<15 and hi[1]>3: SEAT_.append((lo,hi,BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])))
_src=open('/home/claude/super-fungo/tools/plane/clip.py').read(); _src=_src[_src.index("def ss(a,b,x)"):_src.index("OBS={}")]; exec(_src); _F1={p['name']:p for p in np.load(LG+'feet.npy',allow_pickle=True)}
for P_ in json.load(open(W+'feetposes.json')):                 # where the front row's feet go
    if (P_['s'] and P_['u']>.34) or (not P_['s'] and round(P_['u']/.066)%4): continue
    for i_,n_ in ((0,'shoe'),(1,'leg'),(2,'cloth')):
        q_=_F1.get(P_['k']+'-'+n_)
        if q_ is not None: v_=pose(P_,q_,i_); SEAT_.append((v_.min(0).tolist(),v_.max(0).tolist(),BVHTree.FromPolygons(v_.tolist(),q_['idx'].tolist())))
print('obstacles',len(SEAT_),flush=True); LOG=[]
def free(shapes,row):                # shapes: (points, faces, tree)
    n=0
    for P,F,t in shapes:
        lo,hi=P.min(0),P.max(0)
        for a,b,ob in SEAT_:
            if any(a[k]>hi[k] or b[k]<lo[k] for k in range(3)): continue
            for f,_ in t.overlap(ob):
                c=P[F[f]].mean(0)
                if row is None or not (c[1]-row>11.8 and c[2]>8.1): return False
    return True
def shp(os_,x,y,rz,rx,lift):
    M=np.array(Matrix.Translation((x,y,lift))@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(rx,4,'X')); L=[]
    for o in os_:
        if not o.get('_c'): o['_c']=1
        P=np.array([v.co[:] for v in o.data.vertices])@M[:3,:3].T+M[:3,3]; F=[list(p.vertices) for p in o.data.polygons]; L.append((P,F,BVHTree.FromPolygons(P.tolist(),F)))
    return L
def settle(items,name,row=None):     # items: put()'s arguments, moved together
    for d in sorted([(dx*.4,dy*.4) for dx in range(-11,12) for dy in range(-11,12)],key=lambda q:math.hypot(q[0],q[1]*1.0)):
        S_=[t for it in items for t in shp(it[0],it[1]+d[0],it[2]+d[1],*it[3:])]
        if free(S_,row):
            for t in S_: SEAT_.append((t[0].min(0).tolist(),t[0].max(0).tolist(),t[2]))
            LOG.append((name,round(items[0][1]),round(items[0][2]),d)); return d
    LOG.append((name,round(items[0][1]),round(items[0][2]),'no room, left out')); return None
def put(os_,x,y,rz=0,rx=0,lift=0):
    M=Matrix.Translation((x,y,lift))@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(rx,4,'X')
    for o in os_:
        c=o.copy(); c.data=o.data.copy(); sc.collection.objects.link(c); c.data.transform(M); c.data.materials.clear(); c.data.materials.append(MT); c['ref']=2; OUT.append(c)
MT=mat('back_p',(1,1,1),.7,0)
def pair(cx,y,k,t=None,far=1):
    row=round((y-3.8)/21)*21; y+=rnd.uniform(-.5,.3); w=2.3+rnd.uniform(-.1,.35); IT=[]
    for s in (0,1): a=(1 if s else -1)*rnd.uniform(.04,.16); d=rnd.uniform(-.8,.3)*s; IT.append((foot(k,t,s==0,far),cx+(w if s else -w),y+d,a*.4,0,0))
    q=settle(IT,k,row)
    if q is None: return
    for it in IT: put(it[0],it[1]+q[0],it[2]+q[1],it[3]); BLOB.append((it[1]+q[0],it[2]+q[1]+3.9,2.6,5.4,.55))
def thing(k,x,y,rz=0,t=None,far=1,rx=0,lift=0):
    lift=-min(t_[0][:,2].min() for t_ in shp(bag(k,t,far),0,0,0,rx,0))      # it stands on the carpet, nothing hangs in the air
    q=settle([(bag(k,t,far),x,y,rz,rx,lift)],k)
    if q is None: return
    x+=q[0]; y+=q[1]; put(bag(k,t,far),x,y,rz,rx,lift); s=BAG[k][1]; r={'pack':(5.0,5.0),'cool':(4.6,3.4),'sack':(3.7,2.9),'duo':(4.1,3.1),'bear':(3.6,3.6)}[k]; BLOB.append((x,y,*r,.62))
X=S.sc; tn=dict(red=(1.55,.42,.36),navy=(.45,.62,1.25),tan=(1.45,1.08,.72),white=(1.75,1.72,1.66),green=(.55,1.0,.62),rose=(1.6,.78,.88),black=(.42,.42,.46),gray=(1,1.02,1.08),plum=(1.0,.55,1.0),teal=(.35,1.1,1.1),must=(1.6,1.1,.35))
T=lambda a,b:(tn[a],tn[b])
CO=(224,92,74); MU=(226,160,52); TE=(44,140,140); PL=(122,66,120); OL=(112,124,74); GR=(86,92,108)
# right behind the front row: the seats without a pair that comes out
thing('pack',X(0)-4.6,18.6,.35,OL,0)      # (v1242) no still feet in the first shots: a real backpack stands there (stuff2.py)
thing('duo',X(3)-4.4,15.4,-.3,PL,0)
thing('bear',X(7)+2.4,8.4,-.35,None,0,1.38); thing('sack',X(7)-3.0,7.4,.25,MU,0)
for i,k,dx,rz,c in ((1,'cool',-3.8,.2,None),(2,'sack',-4.4,-.2,TE),(4,'pack',4.6,-.35,MU),(5,'duo',-4.2,.3,CO),(6,'cool',-4.4,-.25,PL),(8,'pack',-3.9,.3,TE)): thing(k,X(i)+dx,17.4,rz,c,0)
# the next rows
A=[['canvas',('red','gray')],['bare',None],['pack',None],['boot',('tan','black')],['chukka',('black','navy')],['oxford',('black','tan')],['cool',MU],['combat',('red','navy')],['canvas',('white','plum')]]
B=[['chukka',('navy','tan')],['pack',MU],['combat',('tan','gray')],['canvas',('must','navy')],['oxford',('tan','green')],['duo',OL],['boot',('navy','tan')],['bare',None],['pack',CO]]
for r,L in ((1,A),(2,B)):
    for i,(k,c) in enumerate(L):
        y=21*r
        if k in BAG: thing(k,X(i)+rnd.uniform(-1,1),y+5.5,rnd.uniform(-.4,.4),c); continue
        pair(X(i)+rnd.uniform(-.3,1),y+3.8,k,T(*c) if c else None)
        if (i+r)%2==0: q=rnd.choice(('sack','duo','cool')); thing(q,X(i)+rnd.choice((-4.5,4.8)),y+17,rnd.uniform(-.4,.4),rnd.choice((CO,MU,TE,PL,OL)))
for i,(k,c) in enumerate((('pack',TE),('duo',CO),('cool',None),('pack',PL),('sack',MU),('pack',OL),('duo',TE),('pack',CO),('cool',PL))): thing(k,X(i)+rnd.uniform(-2,2),68,rnd.uniform(-.4,.4),c)
for v in LIB.values():
    for o in v: bpy.data.objects.remove(o)
[print('PLACED',*q) for q in LOG]; print('things',len(OUT),'tris',sum(len(o.data.polygons) for o in OUT),flush=True)
sc.render.engine='CYCLES'
if 'where' in sys.argv: sys.exit()
if 'prev' in sys.argv:
    nt=MT.node_tree; at=nt.nodes.new('ShaderNodeVertexColor'); at.layer_name='alb'; nt.links.new(at.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
    for j,(x,l) in enumerate(((68,50),(141,32),(14,50))): preview(SH+f'back{j}.jpg',(x,-6,6),(x,20,3),(900,560),24,l,1.6)
    sys.exit()
o=join(OUT,'back'); act(o); N=len(o.data.vertices); al=np.zeros(N*4,np.float32); o.data.color_attributes['alb'].data.foreach_get('color',al); al=al.reshape(-1,4)[:,:3]
o.data.color_attributes.new('lit','FLOAT_COLOR','POINT'); o.data.color_attributes.active_color=o.data.color_attributes['lit']; sc.cycles.samples=160; sc.cycles.use_denoising=False; b=sc.render.bake; b.use_pass_direct=True; b.use_pass_indirect=True; b.use_pass_color=False; b.target='VERTEX_COLORS'; bpy.ops.object.bake(type='DIFFUSE')
C=np.zeros(N*4,np.float32); o.data.color_attributes['lit'].data.foreach_get('color',C); C=C.reshape(-1,4)[:,:3]; e=np.zeros(len(o.data.edges)*2,int); o.data.edges.foreach_get('vertices',e); e=e.reshape(-1,2)
for _ in range(2): S_=C*2; c=np.full(N,2.); np.add.at(S_,e[:,0],C[e[:,1]]); np.add.at(S_,e[:,1],C[e[:,0]]); np.add.at(c,e[:,0],1); np.add.at(c,e[:,1],1); C=S_/c[:,None]
D=tm(al*(.20+1.9*C)); P=np.zeros(N*3); o.data.vertices.foreach_get('co',P); P=P.reshape(-1,3); n=np.zeros(N*3); o.data.vertices.foreach_get('normal',n); n=n.reshape(-1,3); o.data.calc_loop_triangles(); Tt=np.zeros(len(o.data.loop_triangles)*3,int); o.data.loop_triangles.foreach_get('vertices',Tt)
f=lambda A:np.c_[A[:,0],A[:,2],-A[:,1]]; F=MOD+'pl_back.json'; glwq.write(F,[dict(name='back',mat='back',pos=f(P),nrm=f(n),col=np.c_[D,np.ones(N)],idx=Tt.reshape(-1,3),uv=None,double=False)])
j=json.load(open(F)); j['extras']=dict(blob=[[round(v,2) for v in q] for q in BLOB],credit='Shoes, bags and bear: Google Scanned Objects by Google Research, CC-BY 4.0, changed. Legs: MakeHuman base mesh, CC0.'); json.dump(j,open(F,'w'),separators=(',',':')); d=open(F,'rb').read(); print('mean',D.mean(0).round(2),'KB',len(d)//1024,'gz',len(gzip.compress(d,9))//1024)
