import json,base64,numpy as np
J=json.load(open('/home/claude/super-fungo/turtle_zb.json')); D=lambda s,t:np.frombuffer(base64.b64decode(s),t)
BN=[b['n'] for b in J['bones']]; HB=BN.index('head') if 'head' in BN else None
def mesh(m): return dict(P=D(m['P'],np.float32).reshape(-1,3).astype(float),N=D(m['N'],np.float32).reshape(-1,3).astype(float),UV=D(m['UV'],np.float32).reshape(-1,2),F=D(m['I'],np.uint16).reshape(-1,3).astype(int),J=D(m['J'],np.uint8).reshape(-1,4),W=D(m['W'],np.float32).reshape(-1,4))
M={m['name']:mesh(m) for m in J['meshes']}
