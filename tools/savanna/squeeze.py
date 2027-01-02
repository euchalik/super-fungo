"""the animals, packed small: whole-number steps from one vertex to the next, in byte planes. python3.13 squeeze.py (after animals.py)"""
import json,base64,gzip,numpy as np; D='/home/claude/super-fungo/models/sv_%s.json'
def planes(v,n):      # v: signed steps -> zigzag -> n byte planes
    z=np.where(v>=0,v*2,-v*2-1).astype(np.uint32); return b''.join(((z>>(8*i))&255).astype('u1').tobytes() for i in range(n))
def txt(b): return ''.join(map(chr,[x+35 if x<57 else x+36 for x in b]))
def pack(m):
    g=lambda k,t:np.frombuffer(base64.b64decode(m[k]),t); I=g('idx','u4' if m['i32'] else 'u2').astype(int); P=g('pos','f4').reshape(-1,3); _,first=np.unique(I,return_index=True); order=I[np.sort(first)]; new=np.full(len(P),-1); new[order]=np.arange(len(order)); I=new[I]
    def col(a,n): return txt(planes(np.diff(a,axis=0,prepend=0).T.ravel(),n))
    lo=P.min(0); k=float((P.max(0)-lo).max()/65535*1.0001); uv=g('uv','f4').reshape(-1,2); u0=uv.min(0); uk=float((uv.max(0)-u0).max()/32767)
    hw=np.r_[0,np.maximum.accumulate(I)[:-1]+1]; return dict(n=len(order),t=len(I),lo=lo.tolist(),k=k,u0=u0.tolist(),uk=uk,pos=col(np.round((P[order]-lo)/k).astype(int),3),nrm=col(np.round(g('nrm','f4').reshape(-1,3)[order]*500).astype(int),2),uv=col(np.round((uv[order]-u0)/uk).astype(int),2),sj=txt(g('sj','u1').reshape(-1,4)[order].T.tobytes()),sw=txt(g('sw','u1').reshape(-1,4)[order].T.tobytes()),idx=txt(planes(hw-I,3)))
for k in('lion','zebra','elephant'):
    d=json.load(open(D%k))
    if 'lo' in d['mesh']: continue
    d['mesh']=pack(d['mesh'])
    if d.get('fur'): d['fur']=pack(d['fur'])
    s=json.dumps(d,separators=(',',':'),ensure_ascii=False).encode(); open(D%k,'wb').write(s); print(k,len(gzip.compress(s,9))//1024,'KB gz')
