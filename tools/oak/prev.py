import bpy, json, math, sys
from mathutils import Vector
sys.path.insert(0,'/home/claude/reef3')
which=sys.argv[sys.argv.index('--')+1]
g=json.load(open('/home/claude/super-fungo/models/rf3_oak.json')); meta=json.load(open('/home/claude/oak/oak_meta.json'))
import base64,zlib,numpy as np
uri=g['buffers'][0]['uri']; hd,b=uri.split(',',1); raw=base64.b64decode(b)
if 'zlib' in hd: raw=zlib.decompress(raw)
def acc(i):
    a=g['accessors'][i]; bv=g['bufferViews'][a['bufferView']]; n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    dt={5126:np.float32,5123:np.uint16,5125:np.uint32,5121:np.uint8}[a['componentType']]
    o=bv.get('byteOffset',0)+a.get('byteOffset',0); x=np.frombuffer(raw,dt,a['count']*n,o).copy()
    if a.get('normalized'): x=x.astype(np.float32)/(65535 if dt==np.uint16 else 255)
    return x.reshape(-1,n) if n>1 else x
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
root=bpy.data.objects.new('root',None); bpy.context.collection.objects.link(root); root.rotation_euler=(math.pi/2,0,0)
for m in g['meshes']:
    nm=m['name']
    if not any(nm.startswith(w) for w in which.split(',')): continue
    pr=m['primitives'][0]; A=pr['attributes']; P=acc(A['POSITION']); I=acc(pr['indices']).reshape(-1,3); C=acc(A['COLOR_0'])
    off=meta.get(nm) or (meta['sq_tail_pivot'] if nm=='sq_tail' else meta['th_swing_pivot'] if nm=='th_swing' else [0,0,0])
    me=bpy.data.meshes.new(nm); me.from_pydata([tuple(p+np.array(off)) for p in P],[],[tuple(map(int,t)) for t in I]); me.update()
    ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT')
    for i,c in enumerate(C): ca.data[i].color=(c[0],c[1],c[2],1)
    for p in me.polygons: p.use_smooth=True
    ob=bpy.data.objects.new(nm,me); bpy.context.collection.objects.link(ob); ob.parent=root
    mat=bpy.data.materials.new('m'); mat.use_nodes=True; nt=mat.node_tree; bs=nt.nodes['Principled BSDF']; at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='Col'; nt.links.new(at.outputs['Color'],bs.inputs['Base Color']); me.materials.append(mat)
sc=bpy.context.scene; sc.view_settings.view_transform='Standard'; sc.render.resolution_x=800; sc.render.resolution_y=500
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.4,0.45,0.5,1)
L=bpy.data.lights.new('s','SUN'); L.energy=3.5; lo=bpy.data.objects.new('s',L); sc.collection.objects.link(lo); lo.rotation_euler=(0.6,0.3,0.4)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
V=json.loads(sys.argv[sys.argv.index('--')+2])
for name,(pos,look,lens) in V.items():
    co.location=Vector(pos); d=Vector(look)-Vector(pos); co.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); cam.lens=lens
    sc.render.filepath='/home/claude/oak/pv_%s.png'%name; bpy.ops.render.render(write_still=True)
