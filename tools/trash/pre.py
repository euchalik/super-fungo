# Trash guy (Eric's Meshy paper ball with earbuds) down to game size; his color picture baked onto a small sheet so the print on the napkin stays sharp
import bpy,bmesh,numpy as np,math,sys
W='/home/claude/work/trash/'; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=sys.argv[-1]); hi=[x for x in bpy.context.scene.objects if x.type=='MESH'][0]; C=bpy.context; sc=C.scene; C.view_layer.objects.active=hi; hi.select_set(True); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
nt=hi.data.materials[0].node_tree; bs=nt.nodes['Principled BSDF']; src=bs.inputs['Base Color'].links[0].from_socket; em=nt.nodes.new('ShaderNodeEmission'); nt.links.new(src,em.inputs[0]); nt.links.new(em.outputs[0],[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0])
lo=hi.copy(); lo.data=hi.data.copy(); lo.name='trash'; sc.collection.objects.link(lo); bpy.ops.object.select_all(action='DESELECT'); lo.select_set(True); C.view_layer.objects.active=lo
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode='OBJECT')
while lo.data.uv_layers: lo.data.uv_layers.remove(lo.data.uv_layers[0])
d=lo.modifiers.new('d','DECIMATE'); d.ratio=13000/len(lo.data.polygons); bpy.ops.object.modifier_apply(modifier='d'); print('lo',len(lo.data.vertices),len(lo.data.polygons))
lo.data.uv_layers.new(name='uv'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT'); lo.data.polygons.foreach_set('use_smooth',[True]*len(lo.data.polygons))
im=bpy.data.images.new('tex',1024,1024); m=bpy.data.materials.new('b'); m.use_nodes=True; t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=im; m.node_tree.nodes.active=t; lo.data.materials.clear(); lo.data.materials.append(m)
sc.render.engine='CYCLES'; sc.cycles.samples=4; sc.view_settings.view_transform='Standard'; hi.select_set(True); lo.select_set(True); C.view_layer.objects.active=lo; b=sc.render.bake; b.use_selected_to_active=True; b.cage_extrusion=.03; b.max_ray_distance=.08; b.margin=8; bpy.ops.object.bake(type='EMIT')
im.filepath_raw=W+'tex.png'; im.file_format='PNG'; im.save(); A=np.array(im.pixels[:],np.float32).reshape(1024,1024,4)
me=lo.data; li=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',li); uv=np.zeros(len(li)*2); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); K=np.zeros((len(me.vertices),3)); n=np.zeros(len(K)); np.add.at(K,li,A[(uv[:,1]*1023).astype(int),(uv[:,0]*1023).astype(int),:3]); np.add.at(n,li,1); K/=n[:,None]
P=np.array([v.co[:] for v in me.vertices]); N=np.array([v.normal[:] for v in me.vertices]); q=(P[:,1]<-.25)&(K.max(1)<.13)&(abs(P[:,2]+.02)<.28)&(P[:,0]<.25)
for s in (P[:,0]<-.17,P[:,0]>-.17): e=P[q&s]; print('eye',len(e),e.min(0).round(3),e.max(0).round(3))
f=P[P[:,2]<P[:,2].min()+.12]
for s in (f[:,0]<-.12,f[:,0]>-.12): print('foot',f[s].min(0).round(3),f[s].max(0).round(3))
for z in np.arange(-.8,.8,.08): r=P[abs(P[:,2]-z)<.025]; print(round(z,2),'x',r[:,0].min().round(2),r[:,0].max().round(2),'mid',(abs(r[:,0]+.08)<.08).sum())
np.savez(W+'lo.npz',P=P,N=N,T=np.array([p.vertices[:] for p in me.polygons]),li=li,uv=uv); 
