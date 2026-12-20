import bpy, math, sys, json
from mathutils import Vector, Matrix
SP=sys.argv[sys.argv.index('--')+1]; OPEN=float(sys.argv[sys.argv.index('--')+2])
bpy.ops.wm.open_mainfile(filepath='/home/claude/eelshark/%s.blend'%SP)
meta=json.load(open('/home/claude/eelshark/%s.json'%SP))
hx,hy=meta.get('hinge',[0,0])
# blender: model x fwd, y up, z side -> rotate so y is up in Blender (Z up)
root=bpy.data.objects.new('root',None); bpy.context.collection.objects.link(root); root.rotation_euler=(math.pi/2,0,0)
for o in list(bpy.data.objects):
    if o.type=='MESH':
        o.parent=root
        if o.name.endswith('_body') and OPEN and o.data.uv_layers:
            import math as _m
            me=o.data; W={}
            for l in me.loops: W[l.vertex_index]=me.uv_layers[0].data[l.index].uv[0]
            for v in me.vertices:
                w=W.get(v.index,0)
                if w>0:
                    a=-OPEN*w; x,y=v.co.x-hx,v.co.y-hy; v.co.x=hx+x*_m.cos(a)-y*_m.sin(a); v.co.y=hy+x*_m.sin(a)+y*_m.cos(a)
            me.update()
        if o.name.endswith('_jaw') and OPEN:
            # rotate about the hinge (z axis in model space)
            o.matrix_basis = Matrix.Translation((hx,hy,0)) @ Matrix.Rotation(-OPEN,4,'Z') @ Matrix.Translation((-hx,-hy,0))
        mat=bpy.data.materials.new('m'+o.name); mat.use_nodes=True; nt=mat.node_tree; bs=nt.nodes['Principled BSDF']
        at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='Col'; nt.links.new(at.outputs['Color'],bs.inputs['Base Color']); bs.inputs['Roughness'].default_value=0.45
        o.data.materials.append(mat)
sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
sc.view_settings.view_transform='Standard'; sc.render.resolution_x=800; sc.render.resolution_y=500
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.32,0.45,0.55,1); w.node_tree.nodes['Background'].inputs[1].default_value=0.9
L=bpy.data.lights.new('s','SUN'); L.energy=3.5; lo=bpy.data.objects.new('s',L); sc.collection.objects.link(lo); lo.rotation_euler=(0.6,0.3,0.4)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
VIEWS=json.loads(sys.argv[sys.argv.index('--')+3])
for name,(pos,look,lens) in VIEWS.items():
    co.location=Vector(pos); d=Vector(look)-Vector(pos); co.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); cam.lens=lens
    sc.render.filepath='/home/claude/eelshark/pv_%s_%s.png'%(SP,name); bpy.ops.render.render(write_still=True)
