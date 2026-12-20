import bpy, pickle, numpy as np, math
from mathutils import Vector
parts={p['name']:p for p in pickle.load(open('/home/claude/reef3/turtle_parts.pkl','rb'))}
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
PIV={'ff':[(0.16,-0.01,0.19,1,-0.35),(0.16,-0.01,-0.19,-1,-0.35)],'bf':[(-0.31,-0.02,0.13,1,-0.1),(-0.31,-0.02,-0.13,-1,-0.1)]}
def add(name,P,F,C):
    V=[(x,-z,y) for x,y,z in P]
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],np.asarray(F).reshape(-1,3).tolist()); me.update()
    for f in me.polygons: f.use_smooth=True
    ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); ca.data.foreach_set('color', np.asarray(C,np.float32).ravel())
    ob=bpy.data.objects.new(name,me); sc.collection.objects.link(ob)
for n in ('f3turtle_shell','f3turtle_head','f3turtle_eye'):
    p=parts[n]; add(n,p['pos'],p['idx'],p['col'])
for k,lst in PIV.items():
    p=parts['f3turtle_'+k]
    for (x,y,z,sz,droop) in lst:
        P=p['pos'].copy(); P[:,2]*=sz; c,s=math.cos(droop),math.sin(droop)
        y2=P[:,1]*c - P[:,2]*s*sz; z2=P[:,1]*s*sz + P[:,2]*c; P[:,1]=y2; P[:,2]=z2
        F=p['idx'] if sz>0 else p['idx'][:,::-1]
        add(k,P+np.array([x,y,z]),F,p['col'])
sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='VERTEX'; sh.show_backface_culling=False; sh.show_cavity=True
sc.render.resolution_x=1200; sc.render.resolution_y=800
w=bpy.data.worlds.new('w'); sc.world=w; w.color=(0.2,0.4,0.55)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=1.25
for nm,loc in [('side',(0,-5,0.02)),('q34',(2.2,-2.8,2.0)),('top',(0,-0.01,5))]:
    cam.location=Vector(loc); cam.rotation_euler=(Vector((0.05,0,0))-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath='/home/claude/reef3/turtle_%s.png'%nm; bpy.ops.render.render(write_still=True)
