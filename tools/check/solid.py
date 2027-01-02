"""THE HOLE CHECK (Eric, Dec 31: "The bananas have holes in models this is not acceptable ever and needs to be a constant check on modeling").
Every model file, every piece: (a) faces turned inside out (the game does not draw them: they look like holes), (b) open ends with nothing over them.
python3 solid.py            report on every model     python3 solid.py --fix [names]   turn and close them in the files themselves"""
import json,base64,zlib,sys,glob,os,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import px
from collections import defaultdict
MD='/home/claude/super-fungo/models/'; CT={5120:(np.int8,127),5121:(np.uint8,255),5122:(np.int16,32767),5123:(np.uint16,65535),5125:(np.uint32,1),5126:(np.float32,1)}; NC=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)
class G:
    def __init__(s,f):
        s.f=f; s.j=json.load(open(f)); s.wrap=None
        j=s.j
        if 'buffers' not in j: raise ValueError('not glTF')
        u=j['buffers'][0]['uri']; h,b=u.split(',',1); s.h=h; r=base64.b64decode(b); s.z='zlib' in h; s.raw=zlib.decompress(r) if s.z else r; s.raw=px.dec(j,s.raw)
    def acc(s,i):
        a=s.j['accessors'][i]; v=s.j['bufferViews'][a['bufferView']]; t,m=CT[a['componentType']]; n=NC[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',0); sz=np.dtype(t).itemsize*n
        if st and st!=sz: return np.stack([np.frombuffer(s.raw,t,n,o+k*st) for k in range(a['count'])])
        return np.frombuffer(s.raw,t,a['count']*n,o).reshape(a['count'],n)
def comps(n,F):
    p=np.arange(n)
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
    A=sp.coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),shape=(n,n)); return cc(A,directed=False)[1]
def look(P,F,N=None):
    """-> faces to turn, end loops to close (vertex ids of the welded mesh), welded ids"""
    sc=max(1e-6,np.ptp(P,0).max()); _,first,w=np.unique(np.round(P/(sc*2e-5+1e-4)).astype(np.int64),axis=0,return_index=True,return_inverse=True); w=w.ravel(); W=w[F]; ok=(W[:,0]!=W[:,1])&(W[:,1]!=W[:,2])&(W[:,0]!=W[:,2]); ids=np.flatnonzero(ok); W=W[ok]
    if not len(W): return [],[],w,first
    k=np.sort(W,1); u,inv,cnt=np.unique(k,axis=0,return_inverse=True,return_counts=True); dbl=cnt[inv.ravel()]>1      # a sheet modeled front and back: both sides are there already
    ids=ids[~dbl]; W=W[~dbl]
    if not len(W): return [],[],w,first
    E=np.vstack([W[:,[0,1]],W[:,[1,2]],W[:,[2,0]]]); fi=np.tile(np.arange(len(W)),3); lo=np.minimum(E[:,0],E[:,1]); hi=np.maximum(E[:,0],E[:,1]); dr=(E[:,0]<E[:,1]); key=lo.astype(np.int64)*(w.max()+1)+hi; o=np.argsort(key,kind='stable'); key=key[o]; fi=fi[o]; dr=dr[o]; E=E[o]; b=np.r_[0,np.flatnonzero(np.diff(key))+1,len(key)]; c=np.diff(b); s=b[:-1]
    two=s[c==2]; f1,f2=fi[two],fi[two+1]; same=dr[two]==dr[two+1]
    # patches that agree with themselves; then who disagrees with whom
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
    n=len(W); A=sp.coo_matrix((np.ones((~same).sum()),(f1[~same],f2[~same])),shape=(n,n)); np_,pl=cc(A,directed=False); flip=[]
    if same.any():
        pa,pb=pl[f1[same]],pl[f2[same]]; ar=np.linalg.norm(np.cross(P[first[W[:,1]]]-P[first[W[:,0]]],P[first[W[:,2]]]-P[first[W[:,0]]]),axis=1); PA=np.bincount(pl,ar,np_); adj=defaultdict(set)
        for a,q in zip(pa,pb):
            if a!=q: adj[a].add(q); adj[q].add(a)
        seen={}; 
        for r in sorted(adj,key=lambda a:-PA[a]):
            if r in seen: continue
            seen[r]=0; st=[r]
            while st:
                a=st.pop()
                for q in adj[a]:
                    if q not in seen: seen[q]=1-seen[a]; st.append(q)
        bad=[a for a,v in seen.items() if v]; flip=ids[np.isin(pl,bad)].tolist() if bad else []
    one=s[c==1]; loops=[]
    if len(one):
        nx=defaultdict(list)
        for a,bb in E[one]: nx[bb].append(a)      # walked against the faces: the cap faces out
        used=set(); cm=comps(int(w.max())+1,W); ar=np.linalg.norm(np.cross(P[first[W[:,1]]]-P[first[W[:,0]]],P[first[W[:,2]]]-P[first[W[:,0]]]),axis=1)/2; CA=np.bincount(cm[W[:,0]],ar,cm.max()+1)
        for st in list(nx):
            if st in used: continue
            L=[st]; used.add(st); a=st
            while True:
                q=[x for x in nx.get(a,[]) if x not in used or x==st]
                if not q: L=None; break
                a=q[0]
                if a==st: break
                used.add(a); L.append(a)
                if len(L)>90: L=None; break
            if L is None or len(L)<3: continue
            Q=P[first[L]]; ce=Q.mean(0); D=Q-ce; nn=np.zeros(3); la=0.
            for i in range(len(L)): cr=np.cross(D[i],D[(i+1)%len(L)]); nn+=cr; la+=np.linalg.norm(cr)/2
            pa=np.linalg.norm(nn)/2; 
            if la<1e-7 or pa<.80*la: continue                 # not a flat ring
            if la>.22*CA[cm[L[0]]]: continue                  # a sheet's own outline, not an end
            loops.append((L,nn/(np.linalg.norm(nn)+1e-12),la))
    return flip,loops,w,first
def parts(g):
    for ni,nd in enumerate(g.j.get('nodes',[])):
        if 'mesh' not in nd: continue
        for pi,pr in enumerate(g.j['meshes'][nd['mesh']]['primitives']):
            if 'indices' not in pr or 'POSITION' not in pr['attributes']: continue
            P=g.acc(pr['attributes']['POSITION']); a=g.j['accessors'][pr['attributes']['POSITION']]; P=P.astype(float)/(CT[a['componentType']][1] if a.get('normalized') else 1); P=P*np.array(nd.get('scale',(1,1,1)))+np.array(nd.get('translation',(0,0,0))); yield nd,pr,P,g.acc(pr['indices']).reshape(-1,3).astype(np.int64)

def caps(P,F,fl,w,first):
    """of the faces that disagree with their neighbors: the ones that are the flat end of something (a fan or a disc). Those are holes. Whole sheets are left alone: they are drawn on both sides"""
    if not len(fl): return []
    fl=np.array(fl); W=w[F[fl]]; import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
    n=int(w.max())+1; A=sp.coo_matrix((np.ones(len(W)*2),(np.r_[W[:,0],W[:,1]],np.r_[W[:,1],W[:,2]])),shape=(n,n)); lb=cc(A,directed=False)[1][W[:,0]]; o=[]; Q=P[first]
    for c in np.unique(lb):
        f=np.flatnonzero(lb==c)
        if len(f)>80 or len(f)<4: continue      # (one or two: the tip of a leaf, which has its other side already)
        cr=np.cross(Q[W[f,1]]-Q[W[f,0]],Q[W[f,2]]-Q[W[f,0]]); a=np.linalg.norm(cr,axis=1).sum()
        if np.linalg.norm(cr.sum(0))>.90*a and a>1e-9: o.append(fl[f])
    return o
LOOK=defaultdict(int)
VIEW=np.array([[x,y,1.] for x in(-.75,-.3,0,.3,.75) for y in(-.5,0,.45)]); VIEW/=np.linalg.norm(VIEW,axis=1)[:,None]; RND=np.array([[x,y,z] for x in(-1,0,1) for y in(-1,0,1) for z in(-1,0,1) if x or y or z],float); RND/=np.linalg.norm(RND,axis=1)[:,None]
class Scene:
    def __init__(s,g):
        import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector
        V,F,b=[],[],0
        for _,_,P,f in parts(g): V.append(P); F.append(f+b); b+=len(P)
        s.R=RayMeshIntersector(trimesh.Trimesh(np.vstack(V),np.vstack(F),process=False))
    def seen(s,C,N,R,turns):
        """can anyone see into these ends? (centers, outward normals, radii); turns: the thing is turned about in the game"""
        D=RND if turns else VIEW; n=len(C); vis=np.zeros(n,bool)
        for d in D:
            k=(N@d)>.05
            if not k.any(): continue
            o=C[k]+N[k]*np.maximum(R[k,None]*.08,1e-3)+d*np.maximum(R[k,None]*.05,1e-3); vis[np.flatnonzero(k)[~s.R.intersects_any(o,np.repeat(d[None],k.sum(),0))]]=True
        return vis
SHEET=('leaf','herb','husk','linen','cloth','fin','petal','dry','grass')      # drawn on both sides
OPEN=('glass','jar','cave','ground','floor','clear','socket','gauge','soil')      # these are open on purpose, or have no other side
def is_tube(P,F,L,n,w,fi,cm):
    q=P[fi[np.flatnonzero(cm==cm[L[0]])]]; c=P[fi[L]].mean(0); r=math_r(P[fi[L]]); return ((c-q)@n).max()>4.5*r      # long behind its end: a stalk, a rod, a twig; not a cup
TURNS=lambda m,mod: m.startswith(('it_','sc_','px_','bz')) or mod in('mk3_items','mk3_bits','bq3_props','cr_spin','cr_animals')
def work(g,mod,fix):
    """-> caps turned, ends closed, and where"""
    ps=list(parts(g)); sc=None; tot=[0,0]; by=defaultdict(lambda:[0,0]); todo={}
    for ix,(nd,pr,P,F) in enumerate(ps):
        fl,lp,w,fi=look(P,F); m=g.j['materials'][pr['material']]['name'] if 'material' in pr and 'materials' in g.j else nd.get('name','?'); cp=[] if any(o in m.lower() for o in SHEET) else caps(P,F,fl,w,fi)
        if lp and any(o in m.lower() for o in OPEN): lp=[]
        if lp: cm=comps(int(w.max())+1,w[F]); big=[q for q in lp if not is_tube(P,F,q[0],q[1],w,fi,cm)]; lp=[q for q in lp if is_tube(P,F,q[0],q[1],w,fi,cm)]; LOOK[m]+=len(big)
        if lp:
            sc=sc or Scene(g); C=np.array([P[fi[L]].mean(0) for L,_,_ in lp]); N=np.array([n for _,n,_ in lp]); R=np.array([math_r(P[fi[L]]) for L,_,_ in lp]); v=sc.seen(C,N,R,TURNS(m,mod)); lp=[q for q,k in zip(lp,v) if k]
        if cp or lp: by[m][0]+=len(cp); by[m][1]+=len(lp); tot[0]+=len(cp); tot[1]+=len(lp); todo[ix]=(cp,lp,w,fi)
    if fix and todo: apply(g,ps,todo)
    return tot,by
def math_r(Q): return float(np.linalg.norm(Q-Q.mean(0),axis=1).mean())
def apply(g,ps,todo):
    j=g.j; out=bytearray(); nbv=[]; data=[g.acc(i).copy() for i in range(len(j['accessors']))]; tgt=[j['bufferViews'][a['bufferView']].get('target') for a in j['accessors']]; done=set()
    for ix,(cp,lp,w,fi) in todo.items():
        nd,pr,P,F=ps[ix]; at=pr['attributes']; key=pr['indices']
        if key in done: continue
        done.add(key); F=F.copy(); na=at.get('NORMAL'); ca=at.get('COLOR_0'); nm=CT[j['accessors'][na]['componentType']][1] if na is not None and j['accessors'][na].get('normalized') else 1
        add={k:[data[i]] for k,i in at.items()}; base=len(P); newF=[]
        def put(vs,n):      # copies of these corners, facing n
            nonlocal base
            for k,i in at.items():
                q=data[i][vs].copy()
                if k=='NORMAL': q[:]=np.round(n*nm).astype(q.dtype) if nm!=1 else n.astype(q.dtype)
                add[k].append(q)
            r=np.arange(base,base+len(vs)); base+=len(vs); return r
        for f in cp:
            T=F[f][:,::-1]; Q=P[T]; n=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]).sum(0); n/=np.linalg.norm(n)+1e-12; u,inv=np.unique(T,return_inverse=True); src=u.copy(); capv=set(u.tolist()); oth=np.setdiff1d(np.unique(F),u); oth=oth[oth<len(P)]; r=put(src,n); F[f]=r[inv.reshape(-1,3)]
            if ca is not None:      # its light was taken facing in: take the rim's instead
                lut={}
                for v in oth: lut.setdefault(int(w[v]),v)
                rim=[lut.get(int(w[v])) for v in u]; ok=[q for q in rim if q is not None]
                if ok: mean=data[ca][ok].astype(float).mean(0); add['COLOR_0'][-1][:]=np.array([data[ca][q] if q is not None else mean for q in rim]).astype(data[ca].dtype)
        for L,n,_ in lp:
            r=put(fi[np.array(L)],n); newF.append(np.array([[r[0],r[i],r[i+1]] for i in range(1,len(r)-1)]))
        F=np.vstack([F]+newF); 
        for k,i in at.items(): data[i]=np.concatenate(add[k]); j['accessors'][i]['count']=len(data[i])
        I=F.reshape(-1,1); data[key]=I.astype(np.uint32 if base>65535 else np.uint16); j['accessors'][key]['componentType']=5125 if base>65535 else 5123; j['accessors'][key]['count']=len(I); pi=at['POSITION']; a=j['accessors'][pi]
        if 'min' in a: a['min']=[float(v) for v in data[pi].min(0)]; a['max']=[float(v) for v in data[pi].max(0)]
    for i,a in enumerate(j['accessors']):
        while len(out)%4: out.append(0)
        b=np.ascontiguousarray(data[i]).tobytes(); v=dict(buffer=0,byteOffset=len(out),byteLength=len(b)); 
        if tgt[i]: v['target']=tgt[i]
        nbv.append(v); a['bufferView']=i; a.pop('byteOffset',None); out+=b
    ex=[k for k,v in enumerate(j['bufferViews']) if k not in {a0 for a0 in used_views(g)}]
    if ex: raise ValueError('pictures inside')
    j.pop('px',None); j['bufferViews']=nbv; r=bytes(out); j['buffers']=[dict(byteLength=len(r),uri=g.h+','+base64.b64encode(zlib.compress(r,9) if g.z else r).decode())]; json.dump(j,open(g.f,'w'),separators=(',',':'))
def used_views(g): return g.uv0
if __name__=='__main__':
    fix='--fix' in sys.argv; nm=[a for a in sys.argv[1:] if not a.startswith('--')]; T=[0,0]; k=0; skip=[]
    for f in sorted(glob.glob(MD+'*.json')):
        n=os.path.basename(f)[:-5]
        if nm and n not in nm: continue
        try: g=G(f); g.uv0={a['bufferView'] for a in g.j['accessors']}
        except Exception: skip.append(n); continue
        k+=1
        try: t,by=work(g,n,fix)
        except Exception as e: print(n,'!!',repr(e)[:120]); T[1]+=1; continue
        T[0]+=t[0]; T[1]+=t[1]
        if t[0] or t[1]: print('%-14s caps facing in %5d   ends you can see into %5d  '%(n,*t),' '.join('%s:%d/%d'%(a,*v) for a,v in sorted(by.items(),key=lambda q:-sum(q[1]))[:5]),flush=True)
    print('HOLES: %d models, %d caps facing in, %d open ends%s'%(k,*T,' - fixed' if fix else '')); sys.exit(1 if (T[0] or T[1]) and not fix else 0)
