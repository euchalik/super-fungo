import sys, json, numpy as np
sys.path.insert(0,'/home/claude/reef3')
from species import SPECIES
from glw import write
parts=[]; META={}
for k,fn in SPECIES.items():
    f=fn(); ps,meta=f.finish('f3'+k+'_')
    # Blender/fish space (x fwd, y left, z up) -> game model space (x fwd, y up, z = -y)
    tri=0
    for p in ps:
        P=p['pos']; N=p['nrm']; p['pos']=np.c_[P[:,0],P[:,2],-P[:,1]]; p['nrm']=np.c_[N[:,0],N[:,2],-N[:,1]]; p['idx']=p['idx']
        tri+=len(p['idx'])
    META[k]={g:[v[0],v[2],-v[1]] for g,v in meta.items()}; META[k]['tri']=tri
    parts+=ps
    print(k, tri)
n=write('/home/claude/reef3/rf3_fish.json', parts)
json.dump(META, open('/home/claude/reef3/fish_meta.json','w'))
import pickle; pickle.dump(parts, open('/home/claude/reef3/fish_parts.pkl','wb'))
print('bytes', n)
