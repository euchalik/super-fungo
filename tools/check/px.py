"""Lossless tighter packing for the scenery files: each array is stored as steps from one value to the next, in byte planes.
   python3 tools/check/px.py name name ...   (models/<name>.json, in place; the game undoes it with window.__unpx)"""
import json,base64,zlib,sys,numpy as np
CT={5126:4,5125:4,5123:2,5121:1,5120:1,5122:2}; NC=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16); UT={1:np.uint8,2:np.uint16,4:np.uint32}
def spans(j):
    use={}
    for i,a in enumerate(j['accessors']): use.setdefault(a.get('bufferView'),[]).append(i)
    for i,a in enumerate(j['accessors']):
        b=a.get('bufferView'); v=j['bufferViews'][b] if b is not None else None; w=CT[a['componentType']]; c=NC[a['type']]
        ok=v is not None and len(use[b])==1 and not a.get('byteOffset') and not v.get('byteStride') and 'sparse' not in a and v.get('byteOffset',0)%w==0
        yield i,(v.get('byteOffset',0) if ok else 0),a['count'] if ok else 0,w,c
def zz(d,w): B=8*w; d=d.astype(np.uint64)&((1<<B)-1); s=d>>(B-1); return (((d<<1)&((1<<B)-1))^(s*((1<<B)-1))).astype(UT[w])
def unzz(z,w): z=z.astype(np.uint64); return ((z>>1)^((z&1)*((1<<(8*w))-1))).astype(np.uint64)&((1<<(8*w))-1)
def pl(z,w): return b''.join(((z>>(8*q))&255).astype('u1').tobytes() for q in range(w))
def enc(j,raw):
    out=bytearray(raw); px=[]
    for i,o,n,w,c in spans(j):
        if n<8: px.append(0); continue
        L=n*w*c; A=np.frombuffer(raw,UT[w],n*c,o).reshape(n,c).astype(np.int64); best=(len(zlib.compress(raw[o:o+L],6)),0,raw[o:o+L]); T=[(1,pl(zz(np.diff(A,axis=0,prepend=0).T.ravel(),w),w)),(3,pl(A.T.ravel(),w))]
        if c==1: x=A[:,0]; hw=np.r_[0,np.maximum.accumulate(x)[:-1]+1]; T.append((2,pl(zz(hw-x,w),w)))
        for m,b in T:
            k=len(zlib.compress(b,6)); 
            if k<best[0]: best=(k,m,b)
        px.append(best[1]); out[o:o+L]=best[2]
    return bytes(out),px
def dec(j,raw):
    if 'px' not in j: return raw
    out=bytearray(raw)
    for (i,o,n,w,c),m in zip(spans(j),j['px']):
        if not m: continue
        N=n*c; b=np.frombuffer(raw,'u1',N*w,o).reshape(w,N).astype(np.uint64); z=sum(b[q]<<np.uint64(8*q) for q in range(w)); M=(1<<(8*w))-1
        if m==3: A=z.reshape(c,n)
        elif m==1: A=np.cumsum(unzz(z,w).reshape(c,n),1)&np.uint64(M)
        else:
            d=unzz(z,w).tolist(); hw=0; x=[]
            for e in d:
                v=(hw-e)&M; x.append(v); hw=max(hw,v+1)
            A=np.array(x,np.uint64).reshape(1,n)
        out[o:o+N*w]=A.T.astype(UT[w]).tobytes()
    return bytes(out)
def bin_of(j): u=j['buffers'][0]['uri']; h,b=u.split(',',1); r=base64.b64decode(b); return zlib.decompress(r) if 'zlib' in h else r
if __name__=='__main__':
    import gzip
    for k in sys.argv[1:]:
        f='models/%s.json'%k; s0=open(f,'rb').read(); j=json.loads(s0)
        if 'px' in j: continue
        raw=bin_of(j); e,px=enc(j,raw); j['px']=px; assert dec(j,e)==raw,k; j['buffers'][0]['uri']='data:application/zlib;base64,'+base64.b64encode(zlib.compress(e,9)).decode(); j['buffers'][0]['byteLength']=len(raw); s=json.dumps(j,separators=(',',':')).encode(); open(f,'wb').write(s); print(k,len(gzip.compress(s0,9))//1024,'->',len(gzip.compress(s,9))//1024,flush=True)
