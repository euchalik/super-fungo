import os, sys
os.environ['CRUST']='/home/claude/lob/rf2_crust_new.json'
sys.path.insert(0,'/home/claude/lob')
import bpy, numpy as np
from mathutils import Vector
from crust import Rig
def run(kind, clip, fr, tag):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
    r=Rig(kind); O=r.posed(clip,fr)
    for nm,(P,I,Cc) in O.items():
        V=[(x,-z,y) for x,y,z in P]
        me=bpy.data.meshes.new(nm); me.from_pydata(V,[],I.tolist()); me.update()
        for f in me.polygons: f.use_smooth=True
        ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); cc=np.c_[Cc[:,:3],np.ones(len(Cc))].astype(np.float32); ca.data.foreach_set('color', cc.ravel())
        ob=bpy.data.objects.new(nm,me); sc.collection.objects.link(ob)
    sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='VERTEX'; sh.show_backface_culling=False; sh.show_cavity=True
    sc.render.resolution_x=700; sc.render.resolution_y=500
    w=bpy.data.worlds.new('w'); sc.world=w; w.color=(0.2,0.4,0.55)
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=5.0
    tgt=Vector((0,0,0.6))
    for nm,loc in [('q34',(3.2,4.5,3.2)),('front',(0.01,8,0.8)) if kind=='crab' else ('side',(0.01,-8,0.8)),('top',(0,0.01,8))]:
        cam.location=Vector(loc); cam.rotation_euler=(tgt-cam.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath='/home/claude/lob/cv_%s_%s_%s.png'%(kind,tag,nm); bpy.ops.render.render(write_still=True)
run('crab','idle',0,'idle'); run('crab','walk',9,'walk'); run('lob','idle',0,'idle'); run('lob','walk',15,'walk')
