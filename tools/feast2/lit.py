"""Blender side: objects, stand-in materials for looking, the evening's lights, the light baked to the corners"""
import bpy, numpy as np, math, sys; sys.path.insert(0,'.')
from meshlib import *
KIND=dict(tile=(.93,.93,.93,.35,0),groove=(1,1,1,.8,0),quartz=(.90,.88,.84,.16,0),steel=(1,1,1,.22,1),brushed=(1,1,1,.32,1),void=(1,1,1,.8,0),wood=(1,1,1,.42,0),dark=(1,1,1,.4,0),led=(1,1,1,.4,0),cab=(1,1,1,.07,0),cabin=(1,1,1,.4,0),strip=(1,1,1,.4,0),alu=(1,1,1,.35,1),frost=(1,1,1,.5,0),ceil=(.86,.85,.82,.9,0),lamp=(1,1,1,.4,0),wall=(1,1,1,.8,0),gloss=(1,1,1,.12,0),pic=(1,1,1,.4,0),cloth=(1,1,1,.95,0),foil=(1,1,1,.3,.6),label=(1,1,1,.6,0),ceramic=(1,1,1,.15,0),glass=(1,1,1,.05,0),woodp=(1,1,1,.5,0),oven=(1,1,1,.4,0),screen=(1,1,1,.4,0))
EMIT=dict(strip=14.,lamp=5.,oven=1.4,led=3.,screen=1.5)
def fresh(): bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(k):
    if k in bpy.data.materials: return bpy.data.materials[k]
    r,g,b,ro,me=KIND.get(k,(1,1,1,.6,0)); m=bpy.data.materials.new(k); m.use_nodes=True; nt=m.node_tree; P=nt.nodes['Principled BSDF']; a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='Tint'; x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[6].default_value=(r**2.2,g**2.2,b**2.2,1); nt.links.new(a.outputs[0],x.inputs[7]); nt.links.new(x.outputs[2],P.inputs['Base Color']); P.inputs['Roughness'].default_value=ro; P.inputs['Metallic'].default_value=me
    if k in EMIT: nt.links.new(x.outputs[2],P.inputs['Emission Color']); P.inputs['Emission Strength'].default_value=EMIT[k]
    if k=='glass': P.inputs['Transmission Weight'].default_value=1; P.inputs['IOR'].default_value=1.1
    if k=='cab': P.inputs['Coat Weight'].default_value=.6
    if k in('label','pic'): im=bpy.data.images.load('/home/claude/work/fe/labels.png',check_existing=True); t=nt.nodes.new('ShaderNodeTexImage'); t.image=im; nt.links.new(t.outputs[0],P.inputs['Base Color'])
    if k=='tile':
        tc=nt.nodes.new('ShaderNodeTexCoord'); v=nt.nodes.new('ShaderNodeTexVoronoi'); v.distance='CHEBYCHEV'; v.inputs['Scale'].default_value=1.25; v.inputs['Randomness'].default_value=.45; nt.links.new(tc.outputs['Object'],v.inputs['Vector']); w=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(v.outputs['Color'],w.inputs[0]); ma=nt.nodes.new('ShaderNodeMath'); ma.operation='MULTIPLY_ADD'; nt.links.new(v.outputs['Distance'],ma.inputs[0]); ma.inputs[1].default_value=-1.4; nt.links.new(w.outputs[0],ma.inputs[2]); bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.55; bp.inputs['Strength'].default_value=.7; nt.links.new(ma.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],P.inputs['Normal'])
    return m
def ob(name,p,k,N=None):
    me=bpy.data.meshes.new(name); n=len(p.V); f=len(p.F); me.vertices.add(n); me.vertices.foreach_set('co',p.V.astype(np.float32).ravel()); me.loops.add(f*3); me.loops.foreach_set('vertex_index',p.F.astype(np.int32).ravel()); me.polygons.add(f); me.polygons.foreach_set('loop_start',np.arange(0,f*3,3)); me.polygons.foreach_set('loop_total',np.full(f,3)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',[True]*f); N=smooth_normals(p.V,p.F) if N is None else N; me.normals_split_custom_set_from_vertices(N.tolist())
    uv=me.uv_layers.new(name='UV'); U=(p.UV if p.UV is not None else np.zeros((n,2)))[p.F.ravel()].copy(); U[:,1]=1-U[:,1]; uv.data.foreach_set('uv',U.astype(np.float32).ravel()); c=me.color_attributes.new('Tint','FLOAT_COLOR','POINT'); c.data.foreach_set('color',np.c_[np.clip(p.C,0,4)**2.2,np.ones(n)].astype(np.float32).ravel()); me.materials.append(mat(k)); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def area(x,d,u,sx,sy,pw,col,aim,spread=math.pi,name='A'):
    import mathutils; l=bpy.data.lights.new(name,'AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=pw; l.color=col; l.spread=spread; o=bpy.data.objects.new(name,l); o.location=(x,d,u); o.rotation_euler=mathutils.Vector(aim).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o
WARM=(1,.76,.46); CAN=(1,.84,.62); DUSK=(.36,.52,1.0)
def evening():
    w=bpy.data.worlds.new('W'); bpy.context.scene.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(.34,.42,.66,1); b.inputs[1].default_value=.10
    for a,c in ((-32,101),(203,298)): area((a+c)/2,120.5,35.0,c-a,1.5,(c-a)*118,WARM,(0,.42,-1),math.radians(165),'strip')       # under the cabinets
    area(152,120.5,71.6,94,1.5,94*125,WARM,(0,.45,-1),math.radians(165),'strip')
    for x in (4.,62.,120.,178.,236.,290.):
        for d in (64.,8.): area(x,d,99,9,9,9000,CAN,(0,.05,-1),math.radians(105),'can')
    area(-30,-60,60,90,90,110000,DUSK,(.75,1,-.12),math.pi,'dusk'); area(150,-150,70,300,60,60000,(.55,.62,.95),(0,1,-.15),math.pi,'fill')
def cam(loc,look,W,H,fov):
    import mathutils; sc=bpy.context.scene; c=bpy.data.cameras.new('C'); c.sensor_fit='VERTICAL'; c.angle=math.radians(fov); c.clip_end=5000; o=bpy.data.objects.new('C',c); o.location=loc; o.rotation_euler=(mathutils.Vector(look)-mathutils.Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); sc.camera=o; sc.render.resolution_x=W; sc.render.resolution_y=H
def shot(path,spp=48,ex=0.):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.max_bounces=5; sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=ex; sc.render.filepath=path; bpy.ops.render.render(write_still=True)
