import bpy, pickle, numpy as np
from mathutils import Vector
parts=pickle.load(open('/home/claude/reef3/reef_parts.pkl','rb'))
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
for k,p in enumerate(parts):
    ox=(k%5)*2.6; oz=-(k//5)*2.4
    V=[(x+ox, -z, y+oz) for x,y,z in p['pos']]
    me=bpy.data.meshes.new(p['name']); me.from_pydata(V,[],p['idx'].tolist()); me.update()
    for f in me.polygons: f.use_smooth=True
    ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); ca.data.foreach_set('color', np.asarray(p['col'],np.float32).ravel())
    ob=bpy.data.objects.new(p['name'],me); sc.collection.objects.link(ob)
sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='VERTEX'; sh.show_backface_culling=False; sh.show_cavity=True; sh.cavity_type='BOTH'
sc.render.resolution_x=1600; sc.render.resolution_y=1050
w=bpy.data.worlds.new('w'); sc.world=w; w.color=(0.2,0.4,0.55)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=13.5
cam.location=Vector((5.2,-14,4)); cam.rotation_euler=(Vector((5.2,0,-1.9))-cam.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath='/home/claude/reef3/reef_prev.png'; bpy.ops.render.render(write_still=True)
