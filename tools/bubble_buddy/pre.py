# Bubble Buddy down to game size: welded, body reduced; the eyes made as their own clean solid caps laid on the body where his picture has them
import bpy,numpy as np,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
W_='/home/claude/work/buddy/'; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=W_+'bubble.glb'); C=bpy.context; o=[x for x in C.scene.objects if x.type=='MESH'][0]; C.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); me=o.data
im=me.materials[0].node_tree.nodes['Principled BSDF'].inputs['Base Color'].links[0].from_node.image; W,H=im.size; px=np.array(im.pixels[:],np.float32).reshape(H,W,4); uv=np.zeros(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); li=np.zeros(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',li)
c=px[np.clip((uv[:,1]*H).astype(int),0,H-1),np.clip((uv[:,0]*W).astype(int),0,W-1),:3]; K=np.zeros((len(me.vertices),3)); n=np.zeros(len(K)); np.add.at(K,li,c); np.add.at(n,li,1); K/=n[:,None]
P=np.zeros(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',P); P=P.reshape(-1,3)
bv=BVHTree.FromPolygons(P.tolist(),[p.vertices[:] for p in me.polygons]); V=[];F=[];KK=[]
def cap(cx,cz,a,b,off,dome,col,NR,NA):
    i0=len(V)
    def pt(x,z,r): h=bv.ray_cast(Vector((x,-3,z)),Vector((0,1,0)))[0]; return (x,h.y-off-dome*math.sqrt(max(0,1-r*r)),z)
    V.append(pt(cx,cz,0)); KK.append(col)
    for r in range(1,NR+1):
        for k in range(NA): u=r/NR; an=k/NA*2*math.pi; V.append(pt(cx+a*u*math.cos(an),cz+b*u*math.sin(an),u)); KK.append(col)
    for k in range(NA): F.append((i0,i0+1+k,i0+1+(k+1)%NA))
    for r in range(NR-1):
        for k in range(NA): A=i0+1+r*NA+k; B=i0+1+r*NA+(k+1)%NA; F.append((A,A+NA,B+NA)); F.append((A,B+NA,B))
E=[]
for s in (-1,1):
    f=(P[:,1]<-.3)&(P[:,0]*s>.03); d=f&(K.max(1)<.2)&(np.abs(P[:,2])<.6); lo,hi=np.percentile(P[d],1,axis=0),np.percentile(P[d],99,axis=0); cx,cz=(lo[0]+hi[0])/2,(lo[2]+hi[2])/2; a,b=(hi[0]-lo[0])/2*1.01,(hi[2]-lo[2])/2*1.01
    w=f&(K.min(1)>.6)&(np.hypot((P[:,0]-cx)/a,(P[:,2]-cz)/b)<.80); wc=P[w].mean(0); wr=math.sqrt(max(1e-4,np.var(P[w][:,0])*4)); print('eye',np.round((cx,cz,a,b),3),'glint',np.round(wc,3),round(wr,3),w.sum())
    cap(cx,cz,a,b,.004,.035,(.012,.012,.016),7,36); cap(wc[0],wc[2],wr,wr*1.1,.040,.004,(1,1,1),2,18); E.append((cx,cz,a,b))
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode='OBJECT')
while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
for r in (60000,8000):
    d=o.modifiers.new('d','DECIMATE'); d.ratio=r/len(o.data.polygons); bpy.ops.object.modifier_apply(modifier='d')
me=o.data; nb=len(me.vertices); q=bpy.data.meshes.new('eyes'); q.from_pydata(V,[],F); eo=bpy.data.objects.new('eyes',q); C.scene.collection.objects.link(eo)
for m,k in ((me,None),(q,KK)):
    a=m.color_attributes.new('col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.array([(1,1,1,1)]*len(m.vertices) if k is None else [(*c,0) for c in k],np.float32).ravel())
eo.select_set(True); C.view_layer.objects.active=o; bpy.ops.object.join(); me=o.data; me.materials.clear()
for p in me.polygons: p.use_smooth=True
P=np.array([v.co[:] for v in me.vertices]); z=P[:nb]; 
for h in np.arange(-.95,-.4,.05): s=z[np.abs(z[:,2]-h)<.03]; print(round(h,2),'halfwidth',np.abs(s[:,0]).max().round(3),'min|x|',np.abs(s[:,0]).min().round(3))
o.name='bubble'; print('->',len(me.vertices),len(me.polygons)); np.save(W_+'eyes.npy',np.array(E)); bpy.ops.wm.save_as_mainfile(filepath=W_+'bubble_lo.blend')
