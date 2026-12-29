# ground.py : the true top of everything he stands on in the cabin, read off the finished models (models/pl_set.json) by dropping rays where his feet go;
# -> /home/claude/work/pl/ground.json {row: [first x*4, heights in tiles over the floor ...]}. The game draws him on these. (v1238, Eric: "fungo is floating")
exec(open('/home/claude/super-fungo/tools/plane/plib.py').read()); sys.path.insert(0,'/home/claude/super-fungo/tools/plane'); W0_=W; from spec import *; W=W0_; MOD='/home/claude/super-fungo/models/'
from mathutils.bvhtree import BVHTree
j=json.load(open(MOD+'pl_set.json')); L=json.load(open(W+'level.json')); G=L['rows']; X=j['extras']; sys.path.insert(0,'/home/claude/super-fungo/tools/oak')
print([k for k in j], list(j['mesh'].keys())[:4] if isinstance(j.get('mesh'),dict) else '')
PT={p['name']:p for p in np.load(W+'packed.npy',allow_pickle=True)}
for h in ('seat','stuff','hood','aisle','soft','end','roof'):
    if os.path.exists(W+f'hi_{h}.npy'): PT.update({'h-'+p['name']:p for p in np.load(W+f'hi_{h}.npy',allow_pickle=True)})
V_=[];F_=[];n=0
def add(nm,dx=0,dz=0,dd=0):
    global n
    p=PT.get(nm)
    if p is None: return
    q=np.c_[p['pos'][:,0]+dx,-p['pos'][:,2]+dd,p['pos'][:,1]+dz]; V_.append(q); F_.append(p['idx']+n); n+=len(q)
for m in ('h-roof','h-gear','cab-cab_k','h-still','h-belts','h-hood','h-aisle','h-end'): add(m)
for x,d,_ in X['place']['seat']:
    if d==0: add('h-seat',x)
for x,d,_ in X['place']['arm']:
    if d==0 and x!=161: add('h-arm',x)
for nm,(a,b) in X['piv'].items(): add('h-'+nm,a,b)
T=BVHTree.FromPolygons(np.vstack(V_).tolist(),np.vstack(F_).tolist())
def lane(z): return 7.2 if z>37.5 else 6.6 if z>TOP-1.2 else 2.6 if z>TOP-6 else 0
out={}; miss=0; big=[]
for r in range(2,GR+1):
    z=GR-r; xs=[]
    for i in range(WL*4,WR*4):
        x=i/4+.125; c=int(x); s=lambda rr,cc:G[rr][cc]
        solid=s(r,c) in '#=' and s(r-1,c) not in '#='
        if not solid: xs.append(None); continue
        ln=next((q[3] for q in PERCH if q[0]<=x<q[1] and q[2]==z),lane(z)); hs=[]
        for y in ((ln-.35,ln,ln+.35) if ln<6 else (ln-1.3,ln-.8,ln-.35,ln,ln+.35)):      # on the seat tops also the hump in front, or it would hide his shoes
            h=T.ray_cast(V((x,y,z+1.25)),V((0,0,-1)))[0]
            if h is not None and h.z>z-1.7: hs.append(h.z)
        xs.append(max(hs) if hs else None)
        if not hs: miss+=1; big.append((r,round(x,1),'none'))
        elif abs(max(hs)-z)>.22: big.append((r,round(x,1),round(max(hs)-z,2)))
    if any(v is not None for v in xs):
        k=[i for i,v in enumerate(xs) if v is not None]; a,b=k[0],k[-1]; out[r]=[WL*4+a]+[None if v is None else round(v,2) for v in xs[a:b+1]]
json.dump(out,open(W+'ground.json','w')); print('rows',list(out),'missing',miss)
import itertools
for (r,t),g in itertools.groupby(big,lambda q:(q[0],q[2])): g=list(g); print('row',r,'x',g[0][1],'-',g[-1][1],t)

# the cloth he climbs: how far back its front lies, every half tile
CL=[]
for i,w in list(VWIDE.items())+[('towel',2)]:
    x0=TOWEL[0] if i=='towel' else int(sc(i))-w; nx=9 if i=='towel' else (2*w+1)*2+1; z0=30.5 if i=='towel' else 12.5; nz=33 if i=='towel' else 32; D=[]
    for j in range(nz):
        for k in range(nx):
            h=T.ray_cast(V((x0+k*.5,-.6 if z0+j*.5>15.4 or i!=5 else 2.7,z0+j*.5)),V((0,1,0)))[0]; D.append(round(max(.6,min(4.6,(h.y if h else 3.2)))-.42,2))
    A=np.array(D).reshape(nz,nx); A[:-3]=np.minimum(A[:-3],np.median(A)+1.2); B_=A.copy()
    for _ in range(2): B_[1:-1]=(B_[:-2]+2*B_[1:-1]+B_[2:])/4
    CL.append(dict(x=x0,z=z0,nx=nx,nz=nz,d=[round(float(v),2) for v in B_.ravel()])); print('cloth',i,x0,B_.min().round(2),B_.max().round(2))
json.dump(CL,open(W+'cloth.json','w'))
