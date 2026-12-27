# his GLBs down to game size: seams welded, reduced with the eyes kept finer, his color picture baked to the corners' colors
import bpy,numpy as np,sys,math
from mathutils import Vector
n=sys.argv[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{n}.glb'); o=[x for x in bpy.context.scene.objects if x.type=='MESH'][0]; C=bpy.context; C.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); me=o.data
mt=me.materials[0]; bc=mt.node_tree.nodes['Principled BSDF'].inputs['Base Color']; im=bc.links[0].from_node.image if bc.links else bpy.data.images[0]; print('colour from',im.name)
W,H=im.size; px=np.array(im.pixels[:],np.float32).reshape(H,W,4); uv=np.zeros(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); li=np.zeros(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',li)
c=px[np.clip((uv[:,1]*H).astype(int),0,H-1),np.clip((uv[:,0]*W).astype(int),0,W-1),:3]; V=np.zeros((len(me.vertices),3),np.float32); cnt=np.zeros(len(V)); np.add.at(V,li,c); np.add.at(cnt,li,1); V/=cnt[:,None]
ca=me.color_attributes.new('col','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.c_[V,np.ones(len(V))].astype(np.float32).ravel())
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode='OBJECT')
P=np.zeros(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); ca=me.color_attributes['col']; K=np.zeros(len(P)*4,np.float32); ca.data.foreach_get('color',K); K=K.reshape(-1,4)[:,:3]
EY={'flame':[(-.224,-.05,.125,.165),(.224,-.05,.125,.165)],'coal':[(-.265,.19,.185,.205),(.30,.19,.185,.205)]}[n]
m=np.zeros(len(P),bool)
for x,z,a,b in EY: m|=(np.hypot((P[:,0]-x)/a,(P[:,2]-z)/b)<1.25)&(P[:,1]<-.2)
print('verts',len(P),'eye',m.sum(),'dark in eye',(K[m].max(1)<.06).mean().round(2))
for i,(x,z,a,b) in enumerate(EY):   # the eye itself: the dark patch's own middle and size
    q=(np.hypot((P[:,0]-x)/a,(P[:,2]-z)/b)<1.5)&(P[:,1]<-.2)&(K.max(1)<(.12 if n=='flame' else .012)); print('eye',i,q.sum(),P[q].min(0).round(3),P[q].max(0).round(3),np.percentile(K[(np.hypot((P[:,0]-x)/a,(P[:,2]-z)/b)<.6)&(P[:,1]<-.2)].max(1),[5,50,95]).round(3)) if q.any() else print('none')
d=o.modifiers.new('d','DECIMATE'); d.ratio=60000/len(me.polygons); bpy.ops.object.modifier_apply(modifier='d')
P=np.array([v.co[:] for v in o.data.vertices]); m=np.zeros(len(P),bool)
for x,z,a,b in EY: m|=(np.hypot((P[:,0]-x)/a,(P[:,2]-z)/b)<1.2)&(P[:,1]<-.2)
vg=o.vertex_groups.new(name='keep'); vg.add(np.flatnonzero(~m).tolist(),1,'REPLACE'); vg.add(np.flatnonzero(m).tolist(),.55,'REPLACE')
d=o.modifiers.new('d','DECIMATE'); d.ratio=13000/len(o.data.polygons); d.vertex_group='keep'; d.vertex_group_factor=1; bpy.ops.object.modifier_apply(modifier='d')
P=np.array([v.co[:] for v in o.data.vertices]); print('->',len(P),len(o.data.polygons),'size',np.round(P.max(0)-P.min(0),3)); o.vertex_groups.clear()
o.name=n; bpy.ops.wm.save_as_mainfile(filepath=f'/home/claude/work/ember/{n}_lo.blend')
