import bpy, pickle, numpy as np, math
from mathutils import Vector
parts=[p for p in pickle.load(open('/home/claude/reef3/fish_parts.pkl','rb')) if p['name'].startswith('f3moray_')]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
for p in parts:
    P=p['pos']; V=[(x, -z, y) for x,y,z in P]
    me=bpy.data.meshes.new(p['name']); me.from_pydata(V,[],np.asarray(p['idx']).reshape(-1,3).tolist()); me.update()
    for f in me.polygons: f.use_smooth=True
    ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); ca.data.foreach_set('color', np.asarray(p['col'],np.float32).ravel())
    ob=bpy.data.objects.new(p['name'],me); sc.collection.objects.link(ob)
sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='VERTEX'; sh.show_backface_culling=False; sh.show_cavity=True
sc.render.resolution_x=1400; sc.render.resolution_y=900
w=bpy.data.worlds.new('w'); sc.world=w; w.color=(0.2,0.4,0.55)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=1.15
for nm,loc in [('side',(0,-5,0.05)),('q34',(1.6,-3.2,1.4)),('top',(0,-0.01,5))]:
    cam.location=Vector(loc); cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath='/home/claude/reef3/moray_%s.png'%nm; bpy.ops.render.render(write_still=True)
