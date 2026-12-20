import json,base64,zlib,numpy as np,sys
sys.path.insert(0,'/home/claude/reef3'); from glw import write
path='/home/claude/super-fungo/models/rf3_fish.json'
g=json.load(open(path)); uri=g['buffers'][0]['uri']; hd,b=uri.split(',',1); raw=base64.b64decode(b)
if 'zlib' in hd: raw=zlib.decompress(raw)
def acc(i):
    a=g['accessors'][i]; bv=g['bufferViews'][a['bufferView']]; n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    dt={5126:np.float32,5123:np.uint16,5125:np.uint32,5121:np.uint8}[a['componentType']]
    o=bv.get('byteOffset',0)+a.get('byteOffset',0); x=np.frombuffer(raw,dt,a['count']*n,o).copy()
    if a.get('normalized') and dt==np.uint16: x=x.astype(np.float32)/65535
    return x.reshape(-1,n) if n>1 else x
NEW={}
for sp in sys.argv[1:]:
    d=json.load(open('/home/claude/eelshark/%s.json'%sp))
    for k,p in d['parts'].items():
        NEW['f3%s_%s'%(sp,k)]=dict(name='f3%s_%s'%(sp,k),mat='f3%s_%s'%(sp,k),pos=np.array(p['pos']),nrm=np.array(p['nrm']),col=np.array(p['col'])[:,:4],
            idx=np.array(p['idx']),double=(k=='fins'),uv=(np.c_[np.array(p['w']),np.zeros(len(p['w']))] if k=='body' else None))
parts=[]; seen=set()
for m in g['meshes']:
    nm=m['name']; sp=nm.split('_')[0][2:]
    if sp in sys.argv[1:]:
        if nm in NEW and nm not in seen: parts.append(NEW[nm]); seen.add(nm)
        continue
    pr=m['primitives'][0]; A=pr['attributes']; mat=g['materials'][pr['material']]
    parts.append(dict(name=nm,mat=mat['name'],pos=acc(A['POSITION']),nrm=acc(A['NORMAL']),col=acc(A['COLOR_0']) if 'COLOR_0' in A else None,
        idx=acc(pr['indices']).reshape(-1,3),double=mat.get('doubleSided',False),uv=acc(A['TEXCOORD_0']) if 'TEXCOORD_0' in A else None))
for nm,p in NEW.items():
    if nm not in seen: parts.append(p)
print('bytes',write(path,parts),'meshes',len(parts))
