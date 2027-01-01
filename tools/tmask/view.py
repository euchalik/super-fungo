"""python3.13 view.py out.png [mask.pkl] : his head in Blender from front, three quarters, side, top"""
import sys; sys.path.insert(0,'/home/claude/super-fungo/tools/oasis'); from palm import *; from mathutils import Vector as V3; from load import *; import pickle,io,re
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; t=J['tex']; t=t if isinstance(t,str) else t.get('src') or list(t.values())[0]; ex=re.search(r'image/(\w+)',t).group(1); open('/home/claude/work/tm/tex.'+ex,'wb').write(base64.b64decode(t.split(',',1)[1]))
def ob(P,N,F,col,uv=None,a=1,r=.5,sub=0):
    me=bpy.data.meshes.new('m'); me.from_pydata(P.tolist(),[],F.tolist()); me.normals_split_custom_set_from_vertices(N.tolist()); m=bpy.data.materials.new('m'); m.use_nodes=True; T=m.node_tree; b=T.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=r; b.inputs['Alpha'].default_value=a
    if uv is not None: u=me.uv_layers.new(); w=np.c_[uv[:,0],1-uv[:,1]]; u.data.foreach_set('uv',w[F.ravel()].ravel().astype(np.float32)); i=T.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load('/home/claude/work/tm/tex.'+ex,check_existing=True); T.links.new(i.outputs[0],b.inputs['Base Color'])
    me.materials.append(m); o=bpy.data.objects.new('m',me); sc.collection.objects.link(o)
b=M['tt_body']; ob(b['P'],b['N'],b['F'],(1,1,1),b['UV']); q=M['sf_eye_rings']; ob(q['P'],q['N'],q['F'],(.8,.5,.1)); q=M['sf_eye_dome']; ob(q['P'],q['N'],q['F'],(.01,.01,.01),None,1,.1)
if len(sys.argv)>2:
    for P,N,F,c,a,r in pickle.load(open(sys.argv[2],'rb')): ob(P,N,F,c,None,a,r)
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.6,.7,1)
for p,e in(((-2,-4,4),60),((3,-3,2),30)): l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=1.5; o=bpy.data.objects.new('a',l); o.location=p; o.rotation_euler=(V3((0,0,.8))-V3(p)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
h=b['P'][(b['W']*(b['J']==HB)).sum(1)>.5]; C=(h.min(0)+h.max(0))/2; c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=float(np.ptp(h,0).max())*(1.5 if len(sys.argv)<4 else float(sys.argv[3])); o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); sc.camera=o; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.render.resolution_x=sc.render.resolution_y=560; sc.view_settings.view_transform='Standard'; import cv2; R=[]
for d in((0,-1,0),(.7,-.75,.15),(1,0,0),(-.5,-.55,.75),(.35,.95,.3),(0,-.2,1)): v=np.array(d,float); v/=np.linalg.norm(v); o.location=V3(C+v*4); o.rotation_euler=(V3(-v)).to_track_quat('-Z','Y').to_euler(); sc.render.filepath='/tmp/v.png'; bpy.ops.render.render(write_still=True); R.append(cv2.imread('/tmp/v.png'))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[:3]),np.hstack(R[3:])]))
