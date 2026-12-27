# Hood for Fungo 64: his own sculpt re-laid as one clean quad surface at an N64 triangle count (Blender: voxel remesh, then QuadriFlow,
# then fitted back onto the sculpt), with his own bones. Shoes are their own shells, the dark face a domed disc set in the hood's rim.
# Pictures: four 64x46 tiles (front/back, top/bottom), baked from the sculpt's color and creases.
exec(open('load.py').read())
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
import sys, os
from PIL import Image
bpy.ops.wm.open_mainfile(filepath='/home/claude/work/h64/hood_hi.blend'); C=bpy.context; sc=C.scene; hi=bpy.data.objects['hood']
foot=[i for i,b in enumerate(BN) if b.startswith(('foot','toe'))]; wf=np.where(np.isin(JJ,foot),W,0).sum(1); fs=(wf[I]>.5).sum(1)>=2
bv=BVHTree.FromPolygons(P.tolist(),I.tolist()); fu=np.array(J['faceUV']); isF=(np.abs(UV-fu).max(1)<4e-4); fp=P[isF]; print('face pts',isF.sum(),fp.min(0),fp.max(0))
# ---- bake the four tiles
TW,TH=64,46; X0,X1=-.36,.36; ZM=.5; HH=(X1-X0)*TH/TW
for m in hi.data.materials:
    nt=m.node_tree; tx=[n for n in nt.nodes if n.type=='TEX_IMAGE'][0]; ao=nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.05; ao.samples=24; mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1
    pw=nt.nodes.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=1.7; nt.links.new(ao.outputs['AO'],pw.inputs[0]); em=nt.nodes.new('ShaderNodeEmission'); nt.links.new(tx.outputs[0],mx.inputs[6]); nt.links.new(pw.outputs[0],mx.inputs[7]); nt.links.new(mx.outputs[2],em.inputs[0]); nt.links.new(em.outputs[0],nt.nodes['Material Output'].inputs[0])
cd=bpy.data.cameras.new('b'); cd.type='ORTHO'; cam=bpy.data.objects.new('b',cd); sc.collection.objects.link(cam); sc.camera=cam; sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.view_settings.view_transform='Standard'; sc.render.film_transparent=True
cd.ortho_scale=X1-X0; sc.render.resolution_x=TW*6; sc.render.resolution_y=TH*6; tiles={}
for side in 'FB':
    for k in 'UL':
        zc=ZM+HH/2-.0 if k=='U' else ZM-HH/2; cam.location=(0,-3 if side=='F' else 3,zc); cam.rotation_euler=(math.pi/2,0,0 if side=='F' else math.pi); sc.render.filepath=f'/home/claude/work/h64/t_{side}{k}.png'
        if '--nobake' not in sys.argv: bpy.ops.render.render(write_still=True)
        tiles[side+k]=Image.open(sc.render.filepath).convert('RGBA')
import cv2
A=np.zeros((128,128,3),np.uint8); A[:]=(236,20,30)
ORG={'FU':(0,0),'BU':(64,0),'FL':(0,82),'BL':(64,82)}
for k,(ox,oy) in ORG.items():
    a=np.array(tiles[k]).astype(np.float32); al=a[...,3]>128; rgb=a[...,:3].astype(np.uint8)
    # his painted eyes and face are drawn by the game; fill the tile past his outline with the nearest color
    rgb=cv2.inpaint(rgb,(~cv2.erode(al.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)).astype(np.uint8)*255,3,cv2.INPAINT_TELEA) if (~al).any() else rgb
    A[oy:oy+TH,ox:ox+TW]=cv2.resize(rgb,(TW,TH),interpolation=cv2.INTER_AREA)
# the face and the shoes are their own pieces: no black of theirs left in the cloth's picture (his emblem keeps its lines)
S4=4
for k,(ox,oy) in ORG.items():
    t=cv2.resize(A[oy:oy+TH,ox:ox+TW],(TW,TH)); g=t.max(2)<110; yy,xx=np.mgrid[0:TH,0:TW]; x=X0+(xx+.5)/TW*(X1-X0) if k[0]=='F' else X1-(xx+.5)/TW*(X1-X0); z=(ZM+HH if k[1]=='U' else ZM)-(yy+.5)/TH*HH
    m=(g&(z<.13)) if k[1]=='L' else np.zeros_like(g)
    if k[0]=='F': m|=(np.hypot((x+.049)/.148,(z-.616)/.141)<1.22)&(x<.106)
    if k[0]=='B': m|=g&(z<.75)&(np.abs(x)>.09)
    if k[1]=='L' : m|=g&(z>.4)
    A[oy:oy+TH,ox:ox+TW]=np.where((cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8)) if k[1]=='L' else m.astype(np.uint8))[...,None]>0,np.uint8([238,18,30]),t)
# his emblem solid black, the swirl on his chest a clear shade darker
yy,xx=np.mgrid[0:TH,0:TW]; x=X0+(xx+.5)/TW*(X1-X0); z=(ZM+HH)-(yy+.5)/TH*HH; t=A[0:TH,0:TW]; t[(x>.108)&(x<.24)&(z>.5)&(z<.74)&(t.max(2)<150)]=(6,6,8)
z=ZM-(yy+.5)/TH*HH; t=A[82:82+TH,0:TW]; m=(np.abs(x+.02)<.12)&(z>.2)&(z<.44); q=t.max(2)/255.; t[m]=(t[m]*np.clip(q[m]/.93,0,1)[:,None]**5).astype(np.uint8)
A[54:70,104:120]=(8,8,9); SHOE=(112/128,62/128)
fx,fy=fu*128; A[int(fy)-3:int(fy)+4,int(fx)-3 if fx>3 else 0:int(fx)+4]=(8,8,9)
for ox,oy in ORG.values(): t=Image.fromarray(A[oy:oy+TH,ox:ox+TW]).quantize(16,dither=0); A[oy:oy+TH,ox:ox+TW]=np.array(t.convert('RGB'))   # 16 colors a tile
pal=Image.fromarray(A); pal.save('hood64_tex.png'); pal.convert('RGB').resize((512,512),0).save('tex_big.png')
def uvof(co,front):
    k=('F' if front else 'B')+('U' if co[2]>=ZM else 'L'); return k
def uvat(co,k):
    ox,oy=ORG[k]; u=(co[0]-X0)/(X1-X0) if k[0]=='F' else (X1-co[0])/(X1-X0); ztop=ZM+HH if k[1]=='U' else ZM; v=(ztop-co[2])/HH; return ((ox+.5+min(1,max(0,u))*(TW-1))/128,(oy+.5+min(1,max(0,v))*(TH-1))/128)
# ---- meshes
def obj(n,f):
    v,inv=np.unique(I[f],return_inverse=True); me=bpy.data.meshes.new(n); me.from_pydata(P[v].tolist(),[],inv.reshape(-1,3).tolist()); o=bpy.data.objects.new(n,me); C.scene.collection.objects.link(o); return o
def act(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); C.view_layer.objects.active=o
def flow(o,vox,n):
    act(o); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=vox; bpy.ops.object.modifier_apply(modifier='r'); m=o.modifiers.new('s','SMOOTH'); m.iterations=2; bpy.ops.object.modifier_apply(modifier='s')
    bpy.ops.object.quadriflow_remesh(target_faces=n,use_preserve_sharp=False,use_preserve_boundary=False,seed=1); return o
def fit(o,push,b):
    me=o.data; me.update()
    for v in me.vertices:
        q=b.find_nearest(v.co); 
        if q[0]: v.co=q[0]+v.normal*push
    me.update()
b=flow(obj('body',~fs),.010,470); fit(b,.0035,bv); shoes=[]
cx,cz=(fp[:,0].min()+fp[:,0].max())/2,(fp[:,2].min()+fp[:,2].max())/2; rx,rz=(fp[:,0].max()-fp[:,0].min())/2,(fp[:,2].max()-fp[:,2].min())/2
for v in b.data.vertices:   # the hood sits back behind the face
    e=math.hypot((v.co.x-cx)/rx,(v.co.z-cz)/rz)
    if v.co.y<0 and e<1.16: v.co.y+=.05*min(1,(1.16-e)/.10)
f=fs&(P[I][:,:,0].mean(1)>0); o=flow(obj('shoe',f),.007,60); fit(o,.003,bv)
for v in o.data.vertices: v.co.z=0 if v.co.z<.034 else v.co.z
fp2=P[np.unique(I[fs&(P[I][:,:,0].mean(1)<0)])]; q=np.array([v.co[:] for v in o.data.vertices]); me2=o.data.copy(); o2=bpy.data.objects.new('shoe2',me2); sc.collection.objects.link(o2)   # the other shoe: the same one mirrored, fitted to its place and size
for v,c0 in zip(me2.vertices,q):
    k=(c0-q.min(0))/(q.max(0)-q.min(0)); k[0]=1-k[0]; w=fp2.min(0)+k*(fp2.max(0)-fp2.min(0)); w[2]=c0[2]; v.co=w
me2.flip_normals(); me2.update(); shoes=[o,o2]
# the face: a dome, 14 round
fbv=BVHTree.FromPolygons(P.tolist(),I[isF[I].all(1)].tolist()); V=[];F=[]; N14=14
def fy_(x,z):
    q=fbv.ray_cast(Vector((x,-2,z)),Vector((0,1,0))); 
    if q[0]: return q[0].y
    q=fbv.find_nearest(Vector((x,-.1,z))); return q[0].y
V.append((cx,fy_(cx,cz)-.002,cz))
for r in (.55,1.0):
    for k in range(N14): a=2*math.pi*k/N14; x,z=cx+math.cos(a)*rx*r,cz+math.sin(a)*rz*r; V.append((x,fy_(cx+math.cos(a)*rx*r*.985,cz+math.sin(a)*rz*r*.985)-.002+(.004 if r==1 else 0),z))
for k in range(N14): q=(k+1)%N14; F.append((0,1+k,1+q)); F.append((1+k,1+N14+k,1+N14+q,1+q))
fm=bpy.data.meshes.new('face'); fm.from_pydata(V,[],F); fm.update(); 
if sum(p.normal.y for p in fm.polygons)>0: fm.flip_normals()
face=bpy.data.objects.new('face',fm); sc.collection.objects.link(face)
# the hood's rim round it: a raised ring, its inner edge on the face, its outer edge down in the cloth
RV=[];RF=[]
for r,dy in ((.97,.006),(1.09,-.012),(1.24,.010)):
    for k in range(N14):
        a=2*math.pi*k/N14; x,z=cx+math.cos(a)*rx*r,cz+math.sin(a)*rz*r
        if r<1: y=fy_(x,z)
        else: q=bv.ray_cast(Vector((x,-2,z)),Vector((0,1,0))); y=q[0].y if q[0] else fy_(x,z)+.03
        if r>1: y=max(y,fy_(cx+math.cos(a)*rx*.985,cz+math.sin(a)*rz*.985)-.03)
        RV.append((x,y+dy,z))
for j in range(2):
    for k in range(N14): q=(k+1)%N14; RF.append((j*N14+k,(j+1)*N14+k,(j+1)*N14+q,j*N14+q))
rm=bpy.data.meshes.new('rim'); rm.from_pydata(RV,[],RF); rm.update()
if sum(p.normal.y for p in rm.polygons)>0: rm.flip_normals()
rim=bpy.data.objects.new('rim',rm); sc.collection.objects.link(rim)
# ---- one mesh out: positions, normals, uv, bones
def near(co):
    q=bv.find_nearest(co); t=I[q[2]]; a,b_,c=[Vector(P[i]) for i in t]; v0,v1,v2=b_-a,c-a,q[0]-a; d00,d01,d11,d20,d21=v0.dot(v0),v0.dot(v1),v1.dot(v1),v2.dot(v0),v2.dot(v1); den=d00*d11-d01*d01 or 1e-9; v=(d11*d20-d01*d21)/den; w=(d00*d21-d01*d20)/den; bc=np.clip([1-v-w,v,w],0,1); bc/=bc.sum(); return t,bc
OUT={}; oP,oN,oU,oJ,oW,oH,oI=[],[],[],[],[],[],[]; ht=HT.reshape(-1,2)
def add(key,co,no,uv,kind):
    if key in OUT: return OUT[key]
    t,bc=near(co); acc={}
    for i,q in zip(t,bc):
        for k in range(4): 
            if W[i,k]>0: acc[JJ[i,k]]=acc.get(JJ[i,k],0)+W[i,k]*q
    if kind=='shoe': acc={j:w for j,w in acc.items() if j in foot and BN[j].endswith('.L' if co[0]>0 else '.R')} or {BN.index('foot.L' if co[0]>0 else 'foot.R'):1.0}
    if kind in('face','rim'): acc={BN.index('head'):1.0}
    top=sorted(acc.items(),key=lambda x:-x[1])[:4]; s=sum(w for _,w in top); top+= [(0,0)]*(4-len(top))
    OUT[key]=len(oP); oP.append(co[:]); oN.append(no[:]); oU.append(uv); oJ.append([j for j,_ in top]); oW.append([w/s for _,w in top]); oH.append((ht[t]*bc[:,None]).sum(0)); return OUT[key]
cnt={}
for oi,(o,kind) in enumerate([(b,'body'),(shoes[0],'shoe'),(shoes[1],'shoe'),(face,'face'),(rim,'rim')]):
    me=o.data; me.update(); n0=len(oI)
    for p in me.polygons:
        front=p.normal.y<=0.12 or kind=='rim'; k=uvof(p.center,front); ids=[]
        for vi in p.vertices: v=me.vertices[vi]; ids.append(add((oi,vi,k),v.co,v.normal,tuple(fu) if kind=='face' else SHOE if kind=='shoe' else uvat(v.co,k),kind))
        for j in range(1,len(ids)-1): oI.append((ids[0],ids[j],ids[j+1]))
    cnt[kind]=cnt.get(kind,0)+len(oI)-n0
print('triangles',cnt,sum(cnt.values()),'points',len(oP))
e=lambda a,t:base64.b64encode(np.asarray(a,t).tobytes()).decode()
mesh=dict(name='jw_body',mat='jw_tex',nv=len(oP),col=J['meshes'][0]['col'],tex=J['meshes'][0]['tex'],P=e(oP,np.float32),N=e(oN,np.float32),UV=e(oU,np.float32),J=e(oJ,np.uint8),W=e(oW,np.float32),I=e(oI,np.uint16),hornT=e(np.round(oH),np.uint8))
add_={'drop':[m['name'] for m in J['meshes']],'tex':'data:image/png;base64,'+base64.b64encode(open('hood64_tex.png','rb').read()).decode(),'meshes':[mesh]}
json.dump(add_,open('/home/claude/super-fungo/hood64_add.json','w'),separators=(',',':')); print('KB',os.path.getsize('/home/claude/super-fungo/hood64_add.json')//1024)
# ---- a look, flat-shaded edges off, with its picture on
for o in (hi,b,face,rim,*shoes): o.hide_render=True
me=bpy.data.meshes.new('Hood64'); me.from_pydata([tuple(p) for p in oP],[],oI); uv=me.uv_layers.new()
for p in me.polygons:
    p.use_smooth=True
    for l in p.loop_indices: u=oU[me.loops[l].vertex_index]; uv.data[l].uv=(u[0],1-u[1])
me.normals_split_custom_set_from_vertices([tuple(n) for n in oN]); o=bpy.data.objects.new('Hood64',me); sc.collection.objects.link(o)
mt=bpy.data.materials.new('h64'); mt.use_nodes=True; nt=mt.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load('/home/claude/work/h64/hood64_tex.png'); t.interpolation='Closest'; bs=nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value=.9; nt.links.new(t.outputs[0],bs.inputs['Base Color']); me.materials.append(mt)
wire=bpy.data.materials.new('wire'); wire.use_nodes=True; wire.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.9,.95,1,1); me.materials.append(wire)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.85,.95,1); w.node_tree.nodes['Background'].inputs[1].default_value=.7
L=bpy.data.lights.new('l','SUN'); L.energy=2.5; lo=bpy.data.objects.new('l',L); lo.rotation_euler=(.8,.2,-.5); sc.collection.objects.link(lo)
sc.render.film_transparent=False; sc.render.resolution_x=460; sc.render.resolution_y=560; cd.ortho_scale=1.25; ctr=Vector((0,0,.5)); bpy.ops.wm.save_as_mainfile(filepath='/home/claude/work/h64/hood64.blend')
for i,(a,wf_) in enumerate(((0,0),(45,0),(180,0),(20,1))):
    if wf_: m=o.modifiers.new('w','WIREFRAME'); m.thickness=.004; m.use_replace=False; m.material_offset=1
    r=math.radians(a); cam.location=ctr+Vector((math.sin(r)*4,-math.cos(r)*4,.4)); cam.rotation_euler=(ctr-cam.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'/home/claude/work/h64/lo_{i}.png'; bpy.ops.render.render(write_still=True)
