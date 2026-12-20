import json,base64,zlib,numpy as np
import os
g=json.load(open(os.environ.get('CRUST','/home/claude/super-fungo/models/rf2_crust.json')))
uri=g['buffers'][0]['uri']; hd,b=uri.split(',',1); raw=base64.b64decode(b)
if 'zlib' in hd: raw=zlib.decompress(raw)
def acc(i):
    a=g['accessors'][i]; bv=g['bufferViews'][a['bufferView']]; n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    dt={5126:np.float32,5123:np.uint16,5125:np.uint32,5121:np.uint8}[a['componentType']]
    o=bv.get('byteOffset',0)+a.get('byteOffset',0); x=np.frombuffer(raw,dt,a['count']*n,o); return x.reshape(-1,n) if n>1 else x
class Rig:
    def __init__(s,kind):
        s.kind=kind; s.R=g['crustRig'][kind]; s.bones=[b[0] for b in s.R['bones']]; s.par=[s.bones.index(b[1]) if b[1] else -1 for b in s.R['bones']]
        pre='cr_' if kind=='crab' else 'lb_'; s.pre=pre; s.parts={}
        for m in g['meshes']:
            if m['name'].startswith(pre):
                pr=m['primitives'][0]; A=pr['attributes']
                s.parts[m['name'][3:]]=dict(P=acc(A['POSITION']).astype(float), I=acc(pr['indices']).astype(int).reshape(-1,3), C=acc(A['COLOR_0']).astype(float)/65535 if 'COLOR_0' in A else None)
    def world(s, clip='idle', fr=0):
        c=s.R['clips'][clip]; f=np.array(c['m'],float); nb=len(s.bones); W=[None]*nb
        for b in range(nb):
            A=f[(fr*nb+b)*12:(fr*nb+b)*12+12].reshape(4,3); M=np.eye(4)
            for k in range(3): M[:3,k]=A[k]/np.linalg.norm(A[k])
            M[:3,3]=A[3]; W[b]=M if s.par[b]<0 else W[s.par[b]]@M
        return W
    def bone_of(s,nm):
        return s.bones.index(nm) if nm in s.bones else (s.bones.index('body') if nm in ('mouth','antl') else None)
    def posed(s, clip='idle', fr=0):
        W=s.world(clip,fr); out={}
        for nm,p in s.parts.items():
            b=s.bone_of(nm)
            if b is None: continue
            M=W[b]; out[nm]=(p['P']@M[:3,:3].T+M[:3,3], p['I'], p['C'])
        return out
