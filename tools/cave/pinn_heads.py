import json,base64,zlib,numpy as np,sys
sys.path.insert(0,'/home/claude/cave'); sys.path.insert(0,'/home/claude/reef3')
import heads
g=json.load(open('/home/claude/reef3/rf3_reef.json')); uri=g['buffers'][0]['uri']; hd,b=uri.split(',',1); raw=base64.b64decode(b)
if 'zlib' in hd: raw=zlib.decompress(raw)
def acc(i):
    a=g['accessors'][i]; bv=g['bufferViews'][a['bufferView']]; n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    dt={5126:np.float32,5123:np.uint16,5125:np.uint32,5121:np.uint8}[a['componentType']]
    o=bv.get('byteOffset',0)+a.get('byteOffset',0); x=np.frombuffer(raw,dt,a['count']*n,o); return x.reshape(-1,n) if n>1 else x
out={}
for m in g['meshes']:
    if m['name'] not in ('r3_pinn','r3_pinn2'): continue
    pr=m['primitives'][0]; P=acc(pr['attributes']['POSITION']).astype(float); N=acc(pr['attributes']['NORMAL']).astype(float)
    top=P[:,1].max()
    def ok(i): return P[i,1]<top-0.9 and P[i,1]>0.2 and N[i,1]>-0.5
    rng=np.random.default_rng(7 if m['name']=='r3_pinn' else 8)
    # bommie heads: no shelves (the plate on top is the shelf), a bit smaller than on the cave walls
    order=rng.permutation(len(P)); cell={}; L=[]
    for i in order:
        if not ok(i): continue
        p=P[i]; n=N[i]/np.linalg.norm(N[i]); s=rng.uniform(0.7,1.3)
        k=tuple(np.floor(p).astype(int)); clash=False
        for dx in (-1,0,1):
            for dy in (-1,0,1):
                for dz in (-1,0,1):
                    for q,rq in cell.get((k[0]+dx,k[1]+dy,k[2]+dz),[]):
                        if np.linalg.norm(p-q)<(s+rq)*0.62: clash=True
        if clash: continue
        cell.setdefault(k,[]).append((p,s))
        kind=['brain','boulder','fingers','boulder','brain','knob'][int(rng.random()*6)]
        L.append(['%s%d'%(kind,int(rng.integers(0,6))), *[round(float(v),3) for v in p], *[round(float(v),3) for v in n], round(s,3), round(float(rng.uniform(0,6.283)),2)])
    out[m['name'][3:]]=L; print(m['name'],len(L))
    for L_ in L: heads.proto(L_[0][:-1], int(L_[0][-1]))
json.dump(out,open('/home/claude/cave/pinn_heads.json','w'),separators=(',',':'))
print(sorted(heads.PROTOS.keys()))
