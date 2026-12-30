import bpy,numpy as np,sys,math; from mathutils import Vector as V, Matrix
n=sys.argv[-1]; W='/home/claude/work/duo/'; Z=np.load(W+n+'_low.npz'); bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
COL=dict(turtle=dict(lid=(68,138,58),ring=(52,112,48)),ant=dict(lid=(120,62,42),ring=(80,190,190)))[n]; L=lambda c:tuple(((x/255+.055)/1.055)**2.4 for x in c)
def ob(nm,p,q,t,col=None,uv=None,ro=.5):
    me=bpy.data.meshes.new(nm); me.from_pydata(p.tolist(),[],t.tolist()); o=bpy.data.objects.new(nm,me); s.collection.objects.link(o); me.polygons.foreach_set('use_smooth',[True]*len(t)); me.normals_split_custom_set_from_vertices(q.tolist()); m=bpy.data.materials.new(nm); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=ro
    if col: b.inputs[0].default_value=(*L(col),1)
    else:
        ul=me.uv_layers.new(name='uv'); lv=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',lv); ul.data.foreach_set('uv',uv[lv].ravel()); ti=m.node_tree.nodes.new('ShaderNodeTexImage'); ti.image=bpy.data.images.load(W+n+'_tex.png'); m.node_tree.links.new(ti.outputs[0],b.inputs[0])
    me.materials.append(m); return o
ob('body',Z['P'],Z['N'],Z['T'],uv=Z['UV']); PT=[]
def eyes(top,bot,ts):
    for o in PT: bpy.data.objects.remove(o)
    PT.clear()
    for k,sd in enumerate((1,-1)):
        S='LR'[k]; O=Z['O'][k]; rt,up,nx=[V(Z[q][k]) for q in ('rt','up','n')]; g=lambda q:(Z[q+S+'_P'],Z[q+S+'_N'],Z[q+S+'_T'])
        PT.append(ob('ball',*g('ball'),(14,14,17),ro=.06)); PT.append(ob('ring',*g('ring'),COL['ring'],ro=.35)); [PT.append(ob(q,*g(q),(250,250,250),ro=.3)) for q in ('glA','glB')]
        for q,ang,sl in (('lidU',-(1-top)*72,ts*sd),('lidD',(1-bot)*66,0)):
            R=Matrix.Translation(V(O))@Matrix.Rotation(math.radians(sl),4,nx)@Matrix.Rotation(math.radians(ang),4,rt)@Matrix.Translation(-V(O)); o=ob(q,*g(q),COL['lid'],ro=.5); o.matrix_world=R; PT.append(o)
s.render.engine='CYCLES'; s.cycles.samples=20; s.render.resolution_x=s.render.resolution_y=430; s.view_settings.view_transform='Standard'; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.82,.88,1); l=bpy.data.lights.new('l','SUN'); l.energy=2; lo=bpy.data.objects.new('l',l); lo.rotation_euler=(.9,.3,-.5); s.collection.objects.link(lo)
c=V((0,-.06,.86 if n=='turtle' else .67)); cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=.46; co=bpy.data.objects.new('c',cd); s.collection.objects.link(co); s.camera=co; i=0
for ex in ((0,0,0),(1,1,0),(.42,.1,24)):
    eyes(*ex)
    for d in ((.12,-1,.05),(-.8,-.6,.1)): d=V(d).normalized(); co.location=c+d*4; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); s.render.filepath=f'/tmp/e{i}.png'; bpy.ops.render.render(write_still=True); i+=1
cd.ortho_scale=1.2; c=V((0,0,.5)); eyes(0,0,0); d=V((-.6,-.8,.15)).normalized(); co.location=c+d*4; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); s.render.filepath='/tmp/e6.png'; bpy.ops.render.render(write_still=True)
import cv2; cv2.imwrite('/tmp/l_%s.jpg'%n,np.hstack([cv2.imread(f'/tmp/e{i}.png') for i in (0,1,2,3,4,5,6)]))
