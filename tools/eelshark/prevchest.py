import bpy, math
from mathutils import Vector, Matrix
bpy.ops.wm.open_mainfile(filepath='/home/claude/eelshark/chest.blend')
root=bpy.data.objects.new('root',None); bpy.context.collection.objects.link(root); root.rotation_euler=(math.pi/2,0,0)
for o in list(bpy.data.objects):
    if o.type!='MESH': continue
    o.parent=root
    if o.name=='chest_lid': o.matrix_basis=Matrix.Translation((0,0.78,-0.5))@Matrix.Rotation(-1.75,4,'X')
    mat=bpy.data.materials.new('m'); mat.use_nodes=True; nt=mat.node_tree; bs=nt.nodes['Principled BSDF']
    at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='Col'; nt.links.new(at.outputs['Color'],bs.inputs['Base Color']); o.data.materials.append(mat)
sc=bpy.context.scene; sc.view_settings.view_transform='Standard'; sc.render.resolution_x=800; sc.render.resolution_y=600
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.3,0.42,0.5,1)
L=bpy.data.lights.new('s','SUN'); L.energy=3.5; lo=bpy.data.objects.new('s',L); sc.collection.objects.link(lo); lo.rotation_euler=(0.7,0.2,0.5)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
for n,pos in (('front',(0.9,-3.2,1.6)),('side',(3.0,-1.0,1.3))):
    co.location=Vector(pos); d=Vector((0,0,0.5))-Vector(pos); co.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); cam.lens=45
    sc.render.filepath='/home/claude/eelshark/pv_chest_%s.png'%n; bpy.ops.render.render(write_still=True)
