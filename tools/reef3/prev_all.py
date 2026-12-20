import bpy, pickle, numpy as np, math, sys
from mathutils import Vector
parts=pickle.load(open('/home/claude/reef3/fish_parts.pkl','rb'))
sp=sys.argv[-1] if len(sys.argv)>1 else 'tang'
def run(sp):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
    for p in parts:
        if not p['name'].startswith('f3%s_'%sp): continue
        P=p['pos']; V=[(x,-z,y) for x,y,z in P]
        me=bpy.data.meshes.new(p['name']); me.from_pydata(V,[],np.asarray(p['idx']).reshape(-1,3).tolist()); me.update()
        for f in me.polygons: f.use_smooth=True
        ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); ca.data.foreach_set('color', np.asarray(p['col'],np.float32).ravel())
        ob=bpy.data.objects.new(p['name'],me); sc.collection.objects.link(ob)
    sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='VERTEX'; sh.show_backface_culling=False; sh.show_cavity=True
    sc.render.resolution_x=600; sc.render.resolution_y=450
    w=bpy.data.worlds.new('w'); sc.world=w; w.color=(0.2,0.4,0.55)
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=1.25
    for nm,loc in [('side',(0,-5,0.02)),('front',(5,0,0.02)),('q34',(2.4,-3.0,1.2)),('top',(0,-0.01,5))]:
        cam.location=Vector(loc); cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath='/home/claude/reef3/pv_%s_%s.png'%(sp,nm); bpy.ops.render.render(write_still=True)
for s_ in ['clown','tang','ytang','idol','cbutter','emperor','anth','parrot','hump','gmoray']: run(s_)
