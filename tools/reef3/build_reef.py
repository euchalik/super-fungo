import sys, pickle, numpy as np
sys.path.insert(0,'/home/claude/reef3')
from pieces import *
from glw import write
parts=[]
def add(name, M, uv=None, double=False):
    p=export_part('r3_'+name, M, double); 
    if uv is not None: p['uv']=uv
    parts.append(p); print(name, len(p['idx']))
add('brain', brainC(1))
add('pillar', pillarC(2)); add('table', tableC(3)); add('stag', stagC(4)); add('tube', tubeS(5))
add('soft', softT(6)); add('soft2', softT(7))
m,uv=anemC(7); add('anem', m, uv)
m,uv=anemC(17,36); add('anemLo', m, uv)
add('rock', rockR(8,3)); add('rock2', rockR(18,3)); add('rockLo', rockR(28,2))
add('fan', fanC(9), double=True); add('fan2', fanC(10), double=True); add('fanLo', fanC(11,36,14), double=True)
import pieces as PZ, reeflib as RL
def lo_brain():
    V,F=RL.icosphere(4); return V,F
# low versions for the far and the many
_ico=RL.icosphere
RL.icosphere=lambda sub=4: _ico(min(sub,3)); PZ.icosphere=RL.icosphere
add('brainLo', brainC(3)); RL.icosphere=lambda sub=4: _ico(min(sub,4)); PZ.icosphere=RL.icosphere
add("brain2", brainC(5)); RL.icosphere=_ico; PZ.icosphere=_ico
add('pillarLo', pillarC(12, n=7)); add('stagLo', stagC(14, depth=2))
n=write('/home/claude/reef3/rf3_reef.json', parts)
pickle.dump(parts, open('/home/claude/reef3/reef_parts.pkl','wb')); print('bytes',n, 'tris', sum(len(p['idx']) for p in parts))
parts.append(export_part('r3_pinn', pinnC(21))); parts.append(export_part('r3_pinn2', pinnC(31)))
parts.append(export_part('r3_plate', plateC(22))); parts.append(export_part('r3_plate2', plateC(32,1.3,1.0,8,44)))
for p in parts[-4:]: print(p['name'], len(p['idx']))
n=write('/home/claude/reef3/rf3_reef.json', parts); print('bytes',n,'tris', sum(len(p['idx']) for p in parts))
