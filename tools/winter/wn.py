import json,zlib,base64,numpy as np
import os
F=os.environ.get('WNF','/home/claude/super-fungo/models/wn_props.json')
d=json.load(open(F)); raw=bytearray(zlib.decompress(base64.b64decode(d['buffers'][0]['uri'].split(',',1)[1])))
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def acc(i):
    a=d['accessors'][i]; bv=d['bufferViews'][a['bufferView']]; t=np.dtype(CT[a['componentType']]); n=NC[a['type']]; o=bv.get('byteOffset',0)+a.get('byteOffset',0); st=bv.get('byteStride',t.itemsize*n)
    return np.array([np.frombuffer(raw,t,n,o+st*k) for k in range(a['count'])]) if st!=t.itemsize*n else np.frombuffer(raw,t,a['count']*n,o).reshape(-1,n).copy()
