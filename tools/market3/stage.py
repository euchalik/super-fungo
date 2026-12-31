"""Parts -> Blender: objects with the sheets as skins, the store's lights, pictures, and the light baked to the corners."""
import bpy, numpy as np, math, os
from meshlib import *
AT='/home/claude/work/mk/atlas/'; ROUGH=dict(wax=.22,wax2=.42,peel=.44,skin=.5,matte=.75,leaf=.55,wet=.18,metal=.28,gloss=.12,paint=.35,foil=.24,glow=.5,floor=.18,far=.6,glass=.05,frost=.7)
MT={}
def fresh(): bpy.ops.wm.read_factory_settings(use_empty=True); MT.clear()
def mat(nm):
    if nm in MT: return MT[nm]
    sh,ty=nm.split('_',1); m=bpy.data.materials.new(nm); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; f=[p for p in (AT+sh+'.png',AT+sh+'.jpg') if os.path.exists(p)][0]; im=bpy.data.images.get(os.path.basename(f)) or bpy.data.images.load(f)
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=im; a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='Tint'; x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.clamp_result=False; x.inputs[0].default_value=1; nt.links.new(t.outputs[0],x.inputs[6]); nt.links.new(a.outputs[0],x.inputs[7]); nt.links.new(x.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=ROUGH.get(ty,.6)
    if ty=='metal': b.inputs['Metallic'].default_value=.9
    if ty=='glow': nt.links.new(x.outputs[2],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=2.2
    if ty in ('peel','skin','matte','leaf'):
        bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.05; nt.links.new(t.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
    MT[nm]=m; return m
def ob(name,p,m,smooth=True):
    me=bpy.data.meshes.new(name); n=len(p.V); me.vertices.add(n); me.vertices.foreach_set('co',p.V.astype(np.float32).ravel()); k=len(p.F); me.loops.add(k*3); me.loops.foreach_set('vertex_index',p.F.astype(np.int32).ravel()); me.polygons.add(k); me.polygons.foreach_set('loop_start',np.arange(0,k*3,3)); me.polygons.foreach_set('loop_total',np.full(k,3)); me.update(calc_edges=True)
    uv=me.uv_layers.new(name='UV'); UV=p.UV if p.UV is not None else np.zeros((n,2)); q=UV[p.F.ravel()].copy(); q[:,1]=1-q[:,1]; uv.data.foreach_set('uv',q.astype(np.float32).ravel())
    c=me.color_attributes.new('Tint','FLOAT_COLOR','POINT'); C=np.c_[np.clip(p.C,0,4)**2.2,np.ones(n)]; c.data.foreach_set('color',C.astype(np.float32).ravel())
    me.polygons.foreach_set('use_smooth',[smooth]*k); N=smooth_normals(p.V,p.F)
    if smooth: me.normals_split_custom_set_from_vertices(N.tolist())
    me.materials.append(mat(m)); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def area(x,y,z,sx,sy,pw,col=(1,1,1),rot=(0,0,0),spread=math.pi):
    l=bpy.data.lights.new('A','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=pw; l.color=col; l.spread=spread; o=bpy.data.objects.new('A',l); o.location=(x,y,z); o.rotation_euler=rot; bpy.context.scene.collection.objects.link(o); return o
def world(col=(.5,.55,.62),k=.35):
    w=bpy.data.worlds.new('W'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(*col,1); w.node_tree.nodes['Background'].inputs[1].default_value=k
def render(path,loc,look,W=900,H=600,fov=30,spp=48,view='AgX'):
    import mathutils; sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.max_bounces=5; sc.render.resolution_x=W; sc.render.resolution_y=H; sc.view_settings.view_transform=view; c=bpy.data.cameras.new('C'); c.angle=math.radians(fov); c.sensor_fit='VERTICAL'; c.clip_end=2000; c.angle_y=math.radians(fov); o=bpy.data.objects.new('C',c); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(mathutils.Vector(look)-mathutils.Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.camera=o; sc.render.filepath=path; bpy.ops.render.render(write_still=True)
