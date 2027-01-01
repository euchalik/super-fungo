"""look at the carved figures in Blender: python3.13 lookc.py out.png name [yaw...]"""
import bpy,sys,math,pickle,numpy as np
O='/home/claude/work/cs/out/'; A=pickle.load(open(O+'an.pkl','rb')); out=sys.argv[1]; n=sys.argv[2]; yaws=[float(v) for v in sys.argv[3:]] or [0,35,-35,180]
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; a=A[n]; P,F,uv,N=a['P'],a['F'],a['uv'],a['N']
me=bpy.data.meshes.new('m'); me.from_pydata(P.tolist(),[],F.tolist()); ul=me.uv_layers.new(); L=F.reshape(-1); u=uv[L].copy(); u[:,1]=1-u[:,1]; ul.data.foreach_set('uv',u.reshape(-1)); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.normals_split_custom_set_from_vertices(N.tolist()); ob=bpy.data.objects.new('m',me); S.collection.objects.link(ob)
m=bpy.data.materials.new('m'); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(O+f'tx_{n}.png'); t.links.new(i.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.35; me.materials.append(m)
c=(P.min(0)+P.max(0))/2; r=np.ptp(P,0).max()
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.72,.68,1); w.node_tree.nodes['Background'].inputs[1].default_value=.7
for d,e in(((.5,-.6,1),3.),((-.8,-.5,.4),.9)):
    l=bpy.data.lights.new('s','SUN'); l.energy=e; l.angle=.15; o=bpy.data.objects.new('s',l); S.collection.objects.link(o); from mathutils import Vector; o.rotation_euler=Vector(d).to_track_quat('Z','Y').to_euler()
cd=bpy.data.cameras.new('c'); cd.lens=70; cam=bpy.data.objects.new('c',cd); S.collection.objects.link(cam); S.camera=cam; S.render.engine='CYCLES'; S.cycles.samples=24; S.cycles.use_denoising=False; S.render.resolution_x=S.render.resolution_y=700; S.view_settings.view_transform='Standard'; ims=[]
from PIL import Image
for k,y in enumerate(yaws):
    q=math.radians(y); D=r*2.25; p=Vector((c[0]+math.sin(q)*D,c[1]-math.cos(q)*D,c[2]+r*.12)); cam.location=p; cam.rotation_euler=(p-Vector(c)).to_track_quat('Z','Y').to_euler(); S.render.filepath=f'/tmp/lc{k}.png'; bpy.ops.render.render(write_still=True); ims.append(Image.open(f'/tmp/lc{k}.png').convert('RGB'))
W=Image.new('RGB',(1400,700*((len(ims)+1)//2)))
for k,im in enumerate(ims): W.paste(im,(k%2*700,k//2*700))
W.save(out)
