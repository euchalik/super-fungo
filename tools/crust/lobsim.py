import json,base64,zlib,numpy as np,sys
g=json.load(open('/home/claude/super-fungo/models/rf2_crust.json'))
uri=g['buffers'][0]['uri']; hd,b=uri.split(',',1); raw=base64.b64decode(b)
if 'zlib' in hd: raw=zlib.decompress(raw)
def acc(i):
    a=g['accessors'][i]; bv=g['bufferViews'][a['bufferView']]; n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    dt={5126:np.float32,5123:np.uint16,5125:np.uint32,5121:np.uint8}[a['componentType']]
    o=bv.get('byteOffset',0)+a.get('byteOffset',0); x=np.frombuffer(raw,dt,a['count']*n,o); return x.reshape(-1,n) if n>1 else x
R=g['crustRig']['lob']; bones=[b[0] for b in R['bones']]; par=[bones.index(b[1]) if b[1] else -1 for b in R['bones']]
parts={}
for m in g['meshes']:
    if m['name'].startswith('lb_'):
        pr=m['primitives'][0]; parts[m['name'][3:]]=(acc(pr['attributes']['POSITION']).astype(float), acc(pr['indices']).astype(int) if 'indices' in pr else None)
def world(clip, fr):
    c=R['clips'][clip]; f=np.array(c['m'],float); nb=len(bones); W=[None]*nb
    for b in range(nb):
        A=f[(fr*nb+b)*12:(fr*nb+b)*12+12].reshape(4,3)  # columns: 3 basis cols then translation
        M=np.eye(4); M[:3,0]=A[0]; M[:3,1]=A[1]; M[:3,2]=A[2]; M[:3,3]=A[3]
        for k in range(3): M[:3,k]/=np.linalg.norm(M[:3,k])
        W[b]=M if par[b]<0 else W[par[b]]@M
    return W
def pose(clip,fr):
    W=world(clip,fr); out={}
    for nm,(P,I) in parts.items():
        if nm not in bones: continue
        b=bones.index(nm); M=W[b]; out[nm]=(P@M[:3,:3].T+M[:3,3], I)
    return out
