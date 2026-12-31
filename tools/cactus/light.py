"""the afternoon's light on every corner, traced (embree): a warm sun high on the left, blue sky, sand throwing light back up. python3.13 light.py -> ct/lit.pkl"""
import sys; sys.path.insert(0,"/home/claude/super-fungo/tools/feast2"); import food; import pickle,numpy as np,math,time,json; from scene_grid import ground; import tracer; from tracer import lit,THIN
T0=time.time(); D=pickle.load(open('/home/claude/work/ct/scene.pkl','rb'))
def cat(l,uv): b=0; X=[[],[],[],[],[]]; [ (X[0].append(q['P']),X[1].append(q['N']),X[2].append(q['C']),X[4].append(q.get('UV',np.zeros((len(q['P']),2)))),X[3].append(q['F']+o)) for q,o in zip(l,np.r_[0,np.cumsum([len(q['P']) for q in l])][:-1].astype(int))]; return dict(P=np.vstack(X[0]),N=np.vstack(X[1]),C=np.vstack(X[2]),F=np.vstack(X[3]),UV=np.vstack(X[4]))
O={('set',m):cat(l,0) for m,l in D['S'].items()}
for nm,o in D['LEAF'].items():
    for m,l in o.items(): O[(nm,m)]=cat(l,0)
O[('set','ground')]=ground()
# what throws shade: all of it, and stand-ins for the bushes in the field
V=[];F=[];b=0
for k,q in O.items(): V.append(q['P'].astype(np.float32)); F.append(q['F']+b); b+=len(q['P'])
r=np.random.default_rng(9)
for x,d,c,k,fl in D['CARD']:
    if d>70: continue
    w=D['CELL'][c][0]*k; n=90; p=np.stack([x+r.normal(0,w*.20,n),d+r.normal(0,w*.14,n),r.uniform(.05,.62,n)*w],1); z=w*.055; q=p[:,None]+r.normal(0,z,(n,3,3)); V.append(q.reshape(-1,3).astype(np.float32)); F.append(np.arange(n*3).reshape(-1,3)+b); b+=n*3
tracer.setup(np.vstack(V),np.vstack(F)); print('scene',sum(map(len,F)),round(time.time()-T0),flush=True)
for k,q in O.items():
    n=len(q['P']); L=np.zeros((n,3)); N=q['N']/np.maximum(np.linalg.norm(q['N'],axis=1,keepdims=True),1e-9); t=k[1] in THIN
    if k[1]=='spine':      # a needle takes one light, root to tip
        pass
    for i in range(0,n,200000): L[i:i+200000]=lit(q['P'][i:i+200000],N[i:i+200000],t,10 if k[1] in('ground','rock','agave') else 5,30 if k[1] in('ground','rock','agave') else 18)
    q['L']=L; q['N']=N; print(k,n,np.round(np.percentile(L.mean(1),[5,50,95]),2),round(time.time()-T0),flush=True)
pickle.dump(O,open('/home/claude/work/ct/lit.pkl','wb'))
