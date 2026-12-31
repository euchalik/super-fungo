import json,base64,zlib,numpy as np
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; NC=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)
def load(f):
    j=json.load(open(f)); u=j['buffers'][0]['uri']; b=base64.b64decode(u.split(',')[1]); b=zlib.decompress(b) if 'zlib' in u[:40] else b
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; n=NC[a['type']]; t=np.dtype(CT[a['componentType']]); o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',0) or t.itemsize*n
        r=np.lib.stride_tricks.as_strided(np.frombuffer(b,np.uint8,offset=o)[:],(a['count'],t.itemsize*n),(st,1)).copy().view(t).reshape(a['count'],n)
        if a.get('normalized'): r=r.astype(float)/{np.int8:127,np.uint8:255,np.int16:32767,np.uint16:65535}[t.type]
        return r
    out=[]
    for n in j['nodes']:
        if 'mesh' not in n: continue
        for p in j['meshes'][n['mesh']]['primitives']:
            A=p['attributes']; P=acc(A['POSITION']).astype(float)*np.array(n.get('scale',[1,1,1]))+np.array(n.get('translation',[0,0,0])); out.append(dict(mat=j['materials'][p['material']]['name'],P=P,N=acc(A['NORMAL']).astype(float),C=acc(A['COLOR_0']) if 'COLOR_0' in A else None,F=acc(p['indices']).reshape(-1,3).astype(int)))
    return out
