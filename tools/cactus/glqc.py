# glTF writer with quantized attributes (the game's xmParts reads normalized ints and node translation/scale):
# positions int16 normalized + node scale/translation, normals int8, colors uint8, uv float32, indices uint16 when they fit
PS=12; CS_=4
import json, base64, zlib, numpy as np
def write(path, parts):
    bufs=bytearray(); acc=[]; bvs=[]; meshes=[]; nodes=[]; mats=[]; mi={}
    def add(arr, ctype, typ, target=None, norm=False, mm=False):
        nonlocal bufs
        while len(bufs)%4: bufs.append(0)
        b=arr.tobytes(); off=len(bufs); bufs+=b
        bv={"buffer":0,"byteOffset":off,"byteLength":len(b)}
        if target: bv["target"]=target
        bvs.append(bv); a={"bufferView":len(bvs)-1,"componentType":ctype,"count":int(arr.shape[0]) if typ!="SCALAR" else int(arr.size),"type":typ}
        if norm: a["normalized"]=True
        if mm: a["min"]=[float(v) for v in arr.min(0)]; a["max"]=[float(v) for v in arr.max(0)]
        acc.append(a); return len(acc)-1
    for p in parts:
        if p['mat'] not in mi: mi[p['mat']]=len(mats); mats.append({"name":p['mat'],"doubleSided":bool(p.get('double',False))})
        pos=np.asarray(p['pos'],np.float64); lo=pos.min(0); hi=pos.max(0); c=(lo+hi)/2; h=np.maximum((hi-lo)/2,1e-6)
        q=(np.round((pos-c)/h*32767/PS)*PS).clip(-32767,32767).astype(np.int16)
        attrs={"POSITION":add(q,5122,"VEC3",34962,norm=True,mm=True)}
        n=np.asarray(p['nrm'],np.float64); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
        nq=(np.round(n*127/8)*8).clip(-127,127).astype(np.int8); attrs["NORMAL"]=add(nq,5120,"VEC3",34962,norm=True)
        if p.get('uv') is not None: attrs["TEXCOORD_0"]=add(np.round(np.clip(np.asarray(p["uv"],np.float64),0,1)*65535).astype(np.uint16),5123,"VEC2",34962,norm=True)
        if p.get('col') is not None:
            cc=np.clip(np.asarray(p['col'],np.float32),0,1)
            if cc.shape[1]==3: cc=np.c_[cc,np.ones(len(cc),np.float32)]
            attrs["COLOR_0"]=add((np.round(cc*255/CS_)*CS_).clip(0,255).astype(np.uint8),5121,"VEC4",34962,norm=True)
        idx=np.asarray(p['idx']).reshape(-1); it=idx.astype(np.uint32 if len(pos)>65535 else np.uint16)
        ia=add(it,5125 if it.dtype==np.uint32 else 5123,"SCALAR",34963)
        meshes.append({"name":p['name'],"primitives":[{"attributes":attrs,"indices":ia,"material":mi[p['mat']]}]})
        nodes.append({"name":p['name'],"mesh":len(meshes)-1,"translation":[float(v) for v in c],"scale":[float(v) for v in h]})
    raw=bytes(bufs); uri="data:application/zlib;base64,"+base64.b64encode(zlib.compress(raw,9)).decode()
    j={"asset":{"generator":"oak glwq","version":"2.0"},"scene":0,"scenes":[{"nodes":list(range(len(nodes)))}],"nodes":nodes,"meshes":meshes,"materials":mats,
       "accessors":acc,"bufferViews":bvs,"buffers":[{"byteLength":len(raw),"uri":uri}]}
    open(path,'w').write(json.dumps(j,separators=(',',':'))); return len(raw)
