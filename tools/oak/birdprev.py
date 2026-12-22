import bpy, json, base64, zlib, numpy as np, math, sys
J=json.load(open(sys.argv[1])); META=json.load(open(sys.argv[2])); out=sys.argv[3]; which=sys.argv[4]
raw=zlib.decompress(base64.b64decode(J['buffers'][0]['uri'].split(',')[1]))
def acc(i):
    a=J['accessors'][i]; bv=J['bufferViews'][a['bufferView']]; n={'VEC3':3,'VEC4':4,'VEC2':2,'SCALAR':1}[a['type']]
    dt={5126:np.float32,5122:np.int16,5120:np.int8,5121:np.uint8,5123:np.uint16,5125:np.uint32}[a['componentType']]
    x=np.frombuffer(raw,dt,a['count']*n,bv['byteOffset']).astype(float).reshape(-1,n)
    if a.get('normalized'): x/={np.int16:32767,np.int8:127,np.uint8:255,np.uint16:65535}[dt]
    return x
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
for i,m in enumerate(J['meshes']):
    nm=m['name']
    if not nm.startswith(which): continue
    nd=J['nodes'][i]; at=m['primitives'][0]['attributes']
    P=acc(at['POSITION'])*nd['scale']+nd['translation']; C=acc(at['COLOR_0']); I=acc(m['primitives'][0]['indices']).astype(int).reshape(-1,3)
    off=META.get(nm,[0,0,0]); P=P+np.array(off)
    me=bpy.data.meshes.new(nm); me.from_pydata([(p[0],-p[2],p[1]) for p in P],[],[tuple(t) for t in I]); me.update()
    ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT')
    for k,c in enumerate(C): ca.data[k].color=(c[0],c[1],c[2],1)
    for p in me.polygons: p.use_smooth=True
    ob=bpy.data.objects.new(nm,me); sc.collection.objects.link(ob)
sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.color_type='VERTEX'
sc.display.shading.show_cavity=True; sc.render.resolution_x=900; sc.render.resolution_y=700
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
views=json.loads(sys.argv[5])
for k,(pos,tgt) in enumerate(views):
    co.location=pos; d=np.array(tgt)-np.array(pos); co.rotation_euler=(math.atan2(math.hypot(d[0],d[1]),-d[2]),0,math.atan2(d[1],d[0])-math.pi/2)
    sc.render.filepath=out+'_%d.png'%k; bpy.ops.render.render(write_still=True)
