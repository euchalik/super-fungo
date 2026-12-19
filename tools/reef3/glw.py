# minimal glTF (embedded, optionally zlib-squeezed) writer the game's xmParts/xmModel read
import json, base64, zlib, numpy as np
def write(path, parts, squeeze=True):
    """parts: list of dict(name, mat, pos(N,3), nrm(N,3), col(N,4) or None, idx(M,3), double)"""
    bufs=bytearray(); acc=[]; bvs=[]; meshes=[]; nodes=[]; mats=[]; mi={}
    def add(arr, ctype, typ, target=None, mm=False):
        nonlocal bufs
        while len(bufs)%4: bufs.append(0)
        b=arr.tobytes(); off=len(bufs); bufs+=b
        bv={"buffer":0,"byteOffset":off,"byteLength":len(b)}
        if target: bv["target"]=target
        bvs.append(bv); a={"bufferView":len(bvs)-1,"componentType":ctype,"count":int(arr.shape[0]) if typ!="SCALAR" else int(arr.size),"type":typ}
        if mm: a["min"]=[float(v) for v in arr.min(0)]; a["max"]=[float(v) for v in arr.max(0)]
        acc.append(a); return len(acc)-1
    for p in parts:
        if p['mat'] not in mi: mi[p['mat']]=len(mats); mats.append({"name":p['mat'],"doubleSided":bool(p.get('double',False))})
        pos=np.asarray(p['pos'],np.float32); nrm=np.asarray(p['nrm'],np.float32); idx=np.asarray(p['idx']).reshape(-1)
        attrs={"POSITION":add(pos,5126,"VEC3",34962,True),"NORMAL":add(nrm,5126,"VEC3",34962)}
        if p.get('uv') is not None: attrs["TEXCOORD_0"]=add(np.asarray(p['uv'],np.float32),5126,"VEC2",34962)
        if p.get('col') is not None:
            c=np.clip(np.asarray(p['col'],np.float32),0,1)
            if c.shape[1]==3: c=np.c_[c,np.ones(len(c),np.float32)]
            q=np.round(c*65535).astype(np.uint16); attrs["COLOR_0"]=add(q,5123,"VEC4",34962); acc[-1]["normalized"]=True
        it=idx.astype(np.uint32 if pos.shape[0]>65535 else np.uint16)
        ia=add(it,5125 if it.dtype==np.uint32 else 5123,"SCALAR",34963)
        meshes.append({"name":p['name'],"primitives":[{"attributes":attrs,"indices":ia,"material":mi[p['mat']]}]})
        nodes.append({"name":p['name'],"mesh":len(meshes)-1})
    raw=bytes(bufs)
    if squeeze: uri="data:application/zlib;base64,"+base64.b64encode(zlib.compress(raw,9)).decode()
    else: uri="data:application/octet-stream;base64,"+base64.b64encode(raw).decode()
    j={"asset":{"generator":"reef3 glw","version":"2.0"},"scene":0,"scenes":[{"nodes":list(range(len(nodes)))}],"nodes":nodes,"meshes":meshes,"materials":mats,
       "accessors":acc,"bufferViews":bvs,"buffers":[{"byteLength":len(raw),"uri":uri}]}
    open(path,'w').write(json.dumps(j,separators=(',',':')))
    return len(raw)
