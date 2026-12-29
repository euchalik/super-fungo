# clip.py : (v1244, Eric: "one of the top things is no clipping") every foot through its whole step and kick, against everything in the cabin and against its pair.
# feetx.js (in work/) writes the poses as the running game works them out; the shapes are the ones the game draws. Prints what touches what; exit code 1 if anything does.
exec(open('/home/claude/super-fungo/tools/plane/plib.py').read()); from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=W+'cabin.blend'); PO=json.load(open(W+'feetposes.json')); FT={p['name']:p for p in np.load('/home/claude/work/legs/feet2.npy',allow_pickle=True)}
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def rt(v,a): c,s=np.cos(a),np.sin(a); return np.stack([v[...,0]*c-v[...,1]*s,v[...,0]*s+v[...,1]*c],-1)
def pose(P,part,part_i):          # the same sums as PL_FVS in build.js
    p=part['pos']; q=np.c_[-p[:,2],p[:,1]]; A=np.array(P['J'][:2]); K=np.array(P['J'][2:]); A2=np.array(P['Q'][:2]); K2=np.array(P['Q'][2:]); R=P['R']; b=P['b']; hem=P['h']
    wt=np.zeros(len(q)) if part_i==0 else ss(-1.4,1.9,(q[:,0]-K[0])+(q[:,1]-K[1])); wb=(1-ss(b-.7,b+.7,q[:,0]))*(1-ss(1.8,3.2,q[:,1]))*(part_i<2); B=np.array([b,.4]); f=B+rt(q-B,R[3]*wb); ax=(K-A)/(K[1]-A[1]); w_=lambda y:R[2]+(R[0]-R[2])*ss(A[1]-P['a'][0],A[1]+P['a'][1],y); sy=f[:,1]; c=np.repeat(A2[None],len(q),0).astype(float); e=A2.astype(float).copy(); dq=(sy-A[1])/8; dk=(K[1]-A[1])/8
    for i in range(8): c+=rt(ax[None]*dq[:,None],w_(A[1]+dq*(i+.5))); e+=rt(ax*dk,w_(A[1]+dk*(i+.5)))
    lw=c+rt(f-(A[None]+ax[None]*(sy-A[1])[:,None]),w_(sy))+(K2-e)[None]*ss(A[1],K[1],sy)[:,None]; th=K2+rt(q-K,R[1]); r=lw*(1-wt[:,None])+th*wt[:,None]
    hm=(1-ss(hem,hem+5,q[:,1])) if part_i==2 else np.zeros(len(q)); r=r+np.array(P['W'][:2])*(hm*hm)[:,None]; up=np.clip((q[:,1]-.3)/max(1,K[1]),0,1.2); return np.c_[P['x']+P['sd']*(p[:,0]+P['W'][2]*up*up+1.5*np.clip((q[:,1]-A[1])/(K[1]-A[1]),0,1)), -P['z']+r[:,0], r[:,1]]
OBS={}
def near(x0):
    if x0 in OBS: return OBS[x0]
    L=[]
    for o in bpy.context.scene.objects:
        if o.type!='MESH' or o.name.startswith(('carpet','top','front','rear','under','wall','bin','ceil')): continue
        c=[o.matrix_world@V(b) for b in o.bound_box]; lo=[min(q[k] for q in c) for k in range(3)]; hi=[max(q[k] for q in c) for k in range(3)]
        if hi[0]<x0-6 or lo[0]>x0+6 or hi[1]<-8 or lo[1]>20 or lo[2]>19: continue
        M=o.matrix_world; L.append((o.name,BVHTree.FromPolygons([M@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])))
    OBS[x0]=L; return L
bad={}; pair={}; n=0; SINK={}
for P in PO:
    x0=round(P['x']); T=[]; TV={}
    for i,nm in ((0,'shoe'),(1,'leg'),(2,'cloth')):
        q=FT.get(P['k']+'-'+nm)
        if q is None: continue
        v=pose(P,q,i); idx=q['idx']; SINK.setdefault(P['k']+'-'+nm,[]).append((float(v[:,2].min()),P['u'],P['kick'],P['s'])); TV[nm]=(v,idx); T.append((nm,BVHTree.FromPolygons(v.tolist(),idx.tolist())))
    n+=1
    for nm,t in T:
        for on,ob in near(x0):
            h=t.overlap(ob)
            if h: Q_=[TV[nm][0][TV[nm][1][a]].mean(0) for a,_ in h]; h=[z for z,c in zip(h,Q_) if not (c[1]>11.8 and c[2]>8.1)]      # up there their calves lie against the front of their own seat and they sit on it, hidden behind the legs
            if h: k=(P['k'],nm,on.split('.')[0]); e=bad.setdefault(k,[0,0,[]]); e[0]+=1; e[1]=max(e[1],len(h)); e[3:]=[tuple(np.round(np.mean([np.array(TV[nm][0])[TV[nm][1][a]].mean(0) for a,_ in h[:60]],0)-[x0,0,0],1))]; e[2].append((('kick' if P['kick'] else 'step') if not P['s'] else 'rest',P['u']))
    dT=dict(T)
    for nm in ('shoe','leg'):            # and its own trouser leg
        if nm in dT and 'cloth' in dT:
            h=dT[nm].overlap(dT['cloth'])
            if h: k=(P['k'],nm,'its own trouser leg'); e=bad.setdefault(k,[0,0,[]]); e[0]+=1; e[1]=max(e[1],len(h)); e[2].append((('kick' if P['kick'] else 'step') if not P['s'] else 'rest',P['u']))
    key=(P['i'],P['kick'],P['u'])
    if key in pair:
        for a,ta in pair.pop(key):
            for b_,tb in T:
                h=[z for z in ta.overlap(tb) if TV[b_][0][TV[b_][1][z[1]]].mean(0)[2]<10.4]      # higher up the knees may touch, behind the seat
                if h: k=(P['k'],a+' x '+b_,'its pair'); e=bad.setdefault(k,[0,0,[]]); e[0]+=1; e[1]=max(e[1],len(h)); e[2].append(('both',P['u']))
    else: pair[key]=T
print('poses',n)
for k,L in SINK.items():      # (v1246) nothing goes into the carpet, and what rests is on it
    lo=min(L); r=[a[0] for a in L if a[3]]; print('floor',k,'lowest',round(lo[0],3),lo[1:],'at rest up to',round(max(r),3) if r else '')
    if lo[0]<-.005: bad[(k,'carpet','carpet')]=[1,1,[('sinks',lo[1])],(round(lo[0],3),)]
for k,e in sorted(bad.items(),key=lambda t:-t[1][1]): print('CLIP',k,'in',e[0],'poses, up to',e[1],'faces; e.g.',e[2][0],e[2][-1],sorted(set(z[0] for z in e[2])),'at',e[3] if len(e)>3 else '')
print('CLEAN' if not bad else 'NOT CLEAN'); sys.exit(1 if bad else 0)
