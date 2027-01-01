import bpy,pickle,numpy as np,math,json; from mathutils import Vector as V3
D=pickle.load(open('/home/claude/work/bc/party.pkl','rb')); J=json.load(open('/home/claude/work/bc/party.json')); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def put(q,emit,off=(0,0,0),rough=.6,metal=0):
    me=bpy.data.meshes.new('m'); me.from_pydata((q['P']+np.array(off)).tolist(),[],q['F'].tolist()); me.normals_split_custom_set_from_vertices(q['N'].tolist()); a=me.color_attributes.new('c','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[np.clip(q['C'],0,1)**2.2,np.ones(len(q['C']))].ravel()); M=bpy.data.materials.new('m'); M.use_nodes=True; t=M.node_tree; b=t.nodes['Principled BSDF']; v=t.nodes.new('ShaderNodeVertexColor'); v.layer_name='c'; t.links.new(v.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit: t.links.new(v.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
    me.materials.append(M); o=bpy.data.objects.new('m',me); sc.collection.objects.link(o)
for m,q in D.items():
    if m in('tile','core'): q['C']=q['C']*.3+.7; put(q,0,(158.5,2.5,-33.5),.1,1)
    else: put(q,{'neon':6,'glow':5,'bulb':5,'paper':1.2}.get(m,0))
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.10,.14,.30,1); w.node_tree.nodes['Background'].inputs[1].default_value=.9
s=bpy.data.lights.new('s','SUN'); s.energy=1.2; o=bpy.data.objects.new('s',s); o.rotation_euler=V3((-.25,.65,-.75)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
me=bpy.data.meshes.new('g'); me.from_pydata([(100,-20,-44),(200,-20,-44),(200,60,-44),(100,60,-44)],[],[(0,1,2,3)]); sc.collection.objects.link(bpy.data.objects.new('g',me))
c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); sc.camera=o; sc.render.engine='CYCLES'; sc.cycles.samples=40; sc.cycles.use_denoising=True; sc.render.resolution_x,sc.render.resolution_y=1100,760; sc.view_settings.view_transform='Standard'
for i,(cam,look,f) in enumerate([((158.5,-20,-37),(158.5,8,-38.5),36),((149,-10,-36),(158,8,-39.5),44)]): o.location=cam; o.rotation_euler=(V3(look)-V3(cam)).to_track_quat('-Z','Y').to_euler(); c.angle=math.radians(f); sc.render.filepath=f'/tmp/p{i}.png'; bpy.ops.render.render(write_still=True)
