import json,base64,numpy as np,bpy,io,math
from mathutils import Matrix,Vector
J=json.load(open('/home/claude/super-fungo/hood_zb.json')); D=lambda s,t:np.frombuffer(base64.b64decode(s),t)
m=J['meshes'][0]; P=D(m['P'],np.float32).reshape(-1,3); N=D(m['N'],np.float32).reshape(-1,3); UV=D(m['UV'],np.float32).reshape(-1,2); JJ=D(m['J'],np.uint8).reshape(-1,4); W=D(m['W'],np.float32).reshape(-1,4); I=D(m['I'],np.uint16).reshape(-1,3).astype(int); HT=D(m['hornT'],np.uint8)
BN=[b['n'] for b in J['bones']]
