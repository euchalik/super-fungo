import numpy as np, json, base64, zlib, sys
sys.path.insert(0,'/home/claude/lob')
import lobsim as L
def load(path):
    g=json.load(open(path)); uri=g['buffers'][0]['uri']; hd,b=uri.split(',',1); raw=base64.b64decode(b)
    if 'zlib' in hd: raw=zlib.decompress(raw)
    def acc(i):
        a=g['accessors'][i]; bv=g['bufferViews'][a['bufferView']]; n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        dt={5126:np.float32,5123:np.uint16,5125:np.uint32,5121:np.uint8}[a['componentType']]
        o=bv.get('byteOffset',0)+a.get('byteOffset',0); x=np.frombuffer(raw,dt,a['count']*n,o); return x.reshape(-1,n) if n>1 else x
    out={}
    for m in g['meshes']:
        if m['name'].startswith('lb_'):
            pr=m['primitives'][0]; out[m['name'][3:]]=(acc(pr['attributes']['POSITION']).astype(float), acc(pr['indices']).astype(int).reshape(-1,3))
    return out
chain=['t0','t1','t2','t3','t4','t5','fan']
def weights(xw, jx, eps=0.45):
    bi=L.bones.index
    if xw>jx[0]:
        return bi('body'), bi('t0'), max(0,0.5-(xw-jx[0])/(2*eps*(jx[0]-jx[1])))
    if xw<=jx[6]:
        s=(jx[6]-xw)/0.2; return bi('fan'), bi('t5'), max(0,0.5-s/(2*eps))
    for k in range(6):
        if jx[k]>=xw>jx[k+1]:
            ln=jx[k]-jx[k+1]; s=(jx[k]-xw)/ln
            if s<0.5: return bi(chain[k]), (bi(chain[k-1]) if k>0 else bi('body')), max(0,0.5-s/(2*eps))
            return bi(chain[k]), bi(chain[k+1]), max(0,0.5-(1-s)/(2*eps))
def pose(parts, clip, fr, skin=True):
    W0=L.world('idle',0); W=L.world(clip,fr); jx=[W0[L.bones.index(n)][0,3] for n in chain]
    out={}
    for nm,(P,I) in parts.items():
        if nm not in L.bones: continue
        b=L.bones.index(nm); Pw0=P@W0[b][:3,:3].T+W0[b][:3,3]
        if not skin or nm not in chain:
            out[nm]=(P@W[b][:3,:3].T+W[b][:3,3], I); continue
        Q=np.zeros_like(Pw0)
        for i,pw in enumerate(Pw0):
            A,B,w=weights(pw[0],jx)
            ia=np.linalg.inv(W0[A]); ib=np.linalg.inv(W0[B])
            pa=ia[:3,:3]@pw+ia[:3,3]; pb=ib[:3,:3]@pw+ib[:3,3]
            Q[i]=(1-w)*(W[A][:3,:3]@pa+W[A][:3,3]) + w*(W[B][:3,:3]@pb+W[B][:3,3])
        out[nm]=(Q,I)
    return out
