import bpy,bmesh,json,math,base64,numpy as np
from mathutils import Vector,noise,kdtree,Matrix
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; COL=S.collection
def mod(o,t,**k):
    m=o.modifiers.new(t,t); [setattr(m,a,b) for a,b in k.items()]; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier=t)
def mk(n,bm):
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(n,me); COL.objects.link(o); [setattr(p,'use_smooth',True) for p in me.polygons]; return o
# the coin: one turned surface; a fat soft rim, a groove, and the stone's face swelling a little in the middle. Its axis is z
prof=[(0,.150),(.20,.148),(.40,.138),(.58,.120),(.70,.098),(.745,.090),(.775,.100),(.80,.140),(.835,.185),(.885,.205),(.935,.190),(.975,.140),(.995,.070),(1.0,0)]
prof=prof+[(r,-z) for r,z in prof[-2::-1]]; n=72; bm=bmesh.new(); rs=[]
for r,z in prof:
    if r==0: rs.append([bm.verts.new((0,0,z))]); continue
    rs.append([bm.verts.new((r*k*math.cos(a),r*k*math.sin(a),z)) for a in [q/n*6.2832 for q in range(n)] for k in [1+(.010*math.sin(3*a+.6)+.007*math.sin(7*a))*(r>.8)]])
for A,B in zip(rs,rs[1:]):
    for q in range(n):
        a=A[q%len(A)],A[(q+1)%len(A)]; b=B[q%len(B)],B[(q+1)%len(B)]; f=[a[0],a[1],b[1],b[0]]; f=[x for i,x in enumerate(f) if x not in f[:i]]; bm.faces.new(f)
coin=mk('coin',bm)
L=json.load(open('letters.json')); objs=[coin]
for i,g in enumerate(L):
    P=np.array([p for s in g['subs'] for p in s]); c=P.mean(0)
    for _ in range(4000): d=P-c; k=np.hypot(*d.T).argmax(); c=c+d[k]*.004                  # smallest circle round the letter
    R=np.hypot(*(P-c).T).max(); s=.80/R
    cu=bpy.data.curves.new('c','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=.055; cu.bevel_depth=.05; cu.bevel_resolution=4; cu.offset=-.062
    for sub in g['subs']:
        q=sub[::2]; q=q[:-1] if math.dist(q[-1],q[0])<11 else q; q=[((x-c[0])*s,-(y-c[1])*s) for x,y in q]; sp=cu.splines.new('POLY'); sp.points.add(len(q)-1); sp.use_cyclic_u=True
        for pt,(x,y) in zip(sp.points,q): pt.co=(x,y,0,1)
    o=bpy.data.objects.new('L%d'%i,cu); COL.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.convert(target='MESH'); o=bpy.context.object
    mod(o,'WELD',merge_threshold=.002); mod(o,'REMESH',mode='VOXEL',voxel_size=.0105)
    bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); seen=set(); best=[]
    for v0 in bm.verts:
        if v0 in seen: continue
        st=[v0]; seen.add(v0); isl=[]
        while st:
            v=st.pop(); isl.append(v)
            for e in v.link_edges:
                w=e.other_vert(v)
                if w not in seen: seen.add(w); st.append(w)
        if len(isl)>len(best): best=isl
    kb=set(best); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in kb],context='VERTS'); bm.to_mesh(o.data); bm.free(); mod(o,'SMOOTH',factor=.5,iterations=6)
    pts=[((x-c[0])*s,-(y-c[1])*s,0) for sub in g['subs'] for x,y in sub]; kd=kdtree.KDTree(len(pts)); [kd.insert(p,j) for j,p in enumerate(pts)]; kd.balance()
    for v in o.data.vertices:                                                             # puffed: fat in the middle of every stroke, rolling off to its edge
        e=min(1,kd.find((v.co.x,v.co.y,0))[2]/.17); v.co.z=(v.co.z*(1+.85*(1-(1-e)**2))) if v.co.z>0 else v.co.z
    mod(o,'SMOOTH',factor=.5,iterations=3); mod(o,'TRIANGULATE'); mod(o,'DECIMATE',ratio=min(1,3000/len(o.data.polygons)))
    for v in o.data.vertices:                                                             # sat on the stone, following its swell
        v.co.x*=.74; v.co.y*=.74; v.co.z*=.86; r=math.hypot(v.co.x,v.co.y); v.co.z+=.148-.05*(r/.7)**2.2+.036        # (v1215, Eric: "The letters are too big in the coin")
    [setattr(p,'use_smooth',True) for p in o.data.polygons]; o.data.update(); o.name='L%d'%i; objs.append(o); print(o.name,len(o.data.vertices),len(o.data.polygons),[round(x,2) for x in o.dimensions])
mod(coin,'TRIANGULATE')
out={}
for o in objs:
    me=o.data; V=np.array([v.co[:] for v in me.vertices]); N=np.array([v.normal[:] for v in me.vertices]); T=np.array([p.vertices[:] for p in me.polygons],np.uint16); b=lambda a:base64.b64encode(a.tobytes()).decode()
    out[o.name if o is not coin else 'coin']={'p':b(np.round(V/1.2*32767).astype(np.int16)),'n':b(np.round(N*127).astype(np.int8)),'i':b(T.ravel())}
json.dump(out,open('/home/claude/super-fungo/models/ltr_coin.json','w'),separators=(',',':'))
import os; print(os.path.getsize('/home/claude/super-fungo/models/ltr_coin.json'))
# look at them
def M(c,r): m=bpy.data.materials.new('m'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; return m
mc,ml=M((.04,.05,.16),.3),M((.92,.9,.86),.45)
for i in range(5):
    k=coin.copy(); COL.objects.link(k); k.data=coin.data; k.location=((i-2)*2.15,0,0); k.rotation_euler=(-.15,(-.45,.0,.4,-.25,.3)[i],0); objs[i+1].location=k.location; objs[i+1].rotation_euler=k.rotation_euler; objs[i+1].data.materials.append(ml)
coin.data.materials.append(mc); coin.hide_render=True
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.5,.6,.8,1); W.node_tree.nodes['Background'].inputs[1].default_value=.6
l=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); l.data.energy=3.5; l.rotation_euler=(math.radians(-40),math.radians(-30),0); COL.objects.link(l)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); cam.location=(0,0,22); cam.data.lens=70; COL.objects.link(cam); S.camera=cam
S.render.engine='CYCLES'; S.cycles.samples=24; S.render.resolution_x=1500; S.render.resolution_y=400; S.view_settings.view_transform='Standard'; S.render.filepath='/home/claude/work/coins_bl.png'; bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/work/ltr_coin.blend')
