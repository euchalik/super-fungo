import bpy, pickle, numpy as np, math, sys
from mathutils import Vector
parts=pickle.load(open('/home/claude/reef3/fish_parts.pkl','rb'))
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
names=[]; 
for p in parts:
    sp=p['name'].split('_')[0][2:]
    if sp not in names: names.append(sp)
for p in parts:
    sp=p['name'].split('_')[0][2:]; k=names.index(sp); ox=(k%3)*1.4; oz=-(k//3)*0.9
    P=p['pos']; V=[(x+ox, -z, y+oz) for x,y,z in P]
    me=bpy.data.meshes.new(p['name']); me.from_pydata(V,[],p['idx'].tolist()); me.update()
    for f in me.polygons: f.use_smooth=True
    ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); ca.data.foreach_set('color', np.asarray(p['col'],np.float32).ravel())
    ob=bpy.data.objects.new(p['name'],me); sc.collection.objects.link(ob)
sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='VERTEX'; sh.show_backface_culling=False
sc.render.resolution_x=1500; sc.render.resolution_y=1000
w=bpy.data.worlds.new('w'); sc.world=w; w.color=(0.25,0.45,0.6)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=4.4
def shot(fn, loc, tgt=(1.4,0,-0.9)):
    cam.location=Vector(loc); cam.rotation_euler=(Vector(tgt)-cam.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=fn; bpy.ops.render.render(write_still=True)
shot('/home/claude/reef3/fish_side.png',(1.4,-10,-0.9)); shot('/home/claude/reef3/fish_q34.png',(6,-8,2.5))
