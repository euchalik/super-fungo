"""Sets the mask in turtle_zb.json. Run it again after tools/duo/turtle.py (it rewrites that file)."""
import json,pickle,base64,numpy as np
G='/home/claude/super-fungo/'; J=json.load(open(G+'turtle_zb.json')); hb=3; O=pickle.load(open('/home/claude/work/tm/mask.pkl','rb')); J['meshes']=[m for m in J['meshes'] if m.get('acc')!='goggles']; e=lambda a,t: base64.b64encode(np.ascontiguousarray(a,t).tobytes()).decode()
by={}
for o in O: by.setdefault(o['n'],[]).append(o)
for n,L in by.items():
    k=0; F=[]
    for o in L: F.append(o['F']+k); k+=len(o['P'])
    P=np.vstack([o['P'] for o in L]); N=np.vstack([o['N'] for o in L]); F=np.vstack(F); assert k<65536; W=np.zeros((k,4)); W[:,0]=1; B=np.zeros((k,4)); B[:,0]=hb
    J['meshes'].append(dict(name=n,mat=L[0]['mat'],col=list(L[0]['col']),nv=k,acc='goggles',bone='head',P=e(P,'f4'),N=e(N,'f4'),UV=e(np.zeros((k,2)),'f4'),J=e(B,'u1'),W=e(W,'f4'),I=e(F.ravel(),'u2')))
json.dump(J,open(G+'turtle_zb.json','w'),separators=(',',':')); print('head bone',hb,[(m['name'],m['nv']) for m in J['meshes']])
