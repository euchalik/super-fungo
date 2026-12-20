"""Pose the crab and lobster through their clips as the game does (rigid parts, plus the lobster-tail blend) and measure,
for every pair of parts that meet at a joint, how far the child's root surface pulls away from the parent's surface."""
import os, sys, numpy as np
os.environ['CRUST']=sys.argv[1] if len(sys.argv)>1 else '/home/claude/super-fungo/models/rf2_crust.json'
sys.path.insert(0,'/home/claude/lob')
from crust import Rig
from scipy.spatial import cKDTree
for kind in ['crab','lob']:
    r=Rig(kind); worst={}
    clips=list(r.R['clips'].keys())
    for clip in clips:
        n=r.R['clips'][clip]['n']
        for fr in range(0,n,max(1,n//8)):
            O=r.posed(clip,fr)
            for nm,(P,I,C) in O.items():
                b=r.bone_of(nm); p=r.par[b] if nm in r.bones else -1
                if p<0: continue
                pn=r.bones[p]
                if pn not in O: continue
                # the child's root: its vertices within 30% of its length of the joint
                W=r.world(clip,fr); J=W[b][:3,3]
                d=np.linalg.norm(P-J,axis=1); root=P[d<np.percentile(d,12)]
                tree=cKDTree(O[pn][0]); gap=tree.query(root)[0].min()
                worst[nm]=max(worst.get(nm,0),gap)
    bad={k:round(v,3) for k,v in worst.items() if v>0.03}
    print(kind,'joints checked',len(worst),'with a gap > 0.03:',len(bad)); print(' ',dict(sorted(bad.items(),key=lambda kv:-kv[1])[:12]))
