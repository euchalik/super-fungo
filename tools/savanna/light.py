"""the afternoon's light on every corner, traced (embree) with every palm standing. Things in the library are lit standing alone, and each place they stand gets how much dimmer it is there. python3.13 light.py -> po/lit.pkl"""
import sys; sys.path.insert(0,"/home/claude/super-fungo/tools/feast2"); import food; import pickle,numpy as np,math,time; sys.path.insert(0,'/home/claude/super-fungo/tools/cactus'); sys.path.insert(0,'/home/claude/super-fungo/tools/savanna'); from plan import *; import tracer; from tracer import lit
THIN={"spine","leafk","petal","grass","horn","wool","frond","straw","frondp","shag"}; T0=time.time(); D=pickle.load(open('/home/claude/work/sav/scene.pkl','rb'))
def cat(l):
    o=np.r_[0,np.cumsum([len(q['P']) for q in l])][:-1].astype(int); g=lambda k,w:np.vstack([q.get(k,np.zeros((len(q['P']),w))) for q in l]); return dict(P=g('P',3),N=g('N',3),C=g('C',3),UV=g('UV',2),F=np.vstack([q['F']+b for q,b in zip(l,o)]),raw=any('raw' in q for q in l))
def ground():
    xs=np.r_[-4000,-1200,np.arange(-400,-40,16.),np.arange(-40,-8,2.),np.arange(-8,176,.9),np.arange(176,276,.5),np.arange(276,W+8,.7),np.arange(W+8,W+50,2.),np.arange(W+50,W+400,16.),W+1200,W+4000]; ds=np.r_[np.arange(-30,-17,2.),np.arange(-17,-6,.7),np.arange(-6,6,.4),np.arange(6,20,.7),np.arange(20,62,.9),np.arange(62,100,2.5),np.arange(100,230,10.),240,400,800,2400]
    X,Q=np.meshgrid(xs,ds,indexing='ij'); Z=land(X,Q)-.02; n=len(ds); P=np.stack([X,Q,Z],-1).reshape(-1,3); i,j=np.meshgrid(np.arange(len(xs)-1),np.arange(n-1),indexing='ij'); a=(i*n+j).ravel(); F=np.vstack([np.c_[a,a+n,a+n+1],np.c_[a,a+n+1,a+1]]); gx,gd=np.gradient(Z,xs,ds); N=np.stack([-gx,-gd,np.ones_like(Z)],-1).reshape(-1,3); s=inside(X,Q)
    g=ss(1.3,2.9,np.abs(Q+.3*np.sin(X*.3)+.2*np.sin(X*.83))); return dict(P=P,F=F,N=N/np.linalg.norm(N,axis=1,keepdims=True),C=np.ones((len(P),3)),UV=np.stack([g,np.clip(s,-8,8)],-1).reshape(-1,2),raw=False)
O={('set',m):cat(l) for m,l in D['S'].items()}; O[('set','ground')]=ground()
for nm,o in D['PIECE'].items():
    for m,l in o.items(): O[(nm,m)]=cat(l)
L={nm:{m:cat(l) for m,l in o.items()} for nm,o in D['LIB'].items()}
hide={'water0','water1','fall','fish','mound','crater','crumb'}
def xf(P,i): c,s=math.cos(i['az']),math.sin(i['az']); return (P*i['k'])@np.array([[c,-s,0],[s,c,0],[0,0,1]]).T+np.array(i['p'])
V=[];F=[];b=0
def th(P,f):
    global b
    V.append(P.astype(np.float32)); F.append(f+b); b+=len(P)
for k,q in O.items():
    if k[0] not in hide: th(q['P'],q['F'])
for i in D['INST']:
    for q in L[i['nm']].values(): th(xf(q['P'],i),q['F'])
r=np.random.default_rng(9)
for x,d,c,k,fl in D['CARD']:
    if d<75 and 0: n=120; p=np.stack([x+r.normal(0,1.6,n),d+r.normal(0,1.6,n),r.uniform(0,22,n)*k],1); q=p[:,None]+r.normal(0,.9,(n,3,3)); th(q.reshape(-1,3),np.arange(n*3).reshape(-1,3))
G=dict(ns=10,na=30)
def do(q,m,big):
    n=len(q['P']); A=np.zeros((n,3)); N=q['N']/np.maximum(np.linalg.norm(q['N'],axis=1,keepdims=True),1e-9); t=m in THIN; ns,na=(10,30) if big else (5,18)
    for i in range(0,n,200000): A[i:i+200000]=lit(q['P'][i:i+200000],N[i:i+200000],t,ns,na)
    q['L']=A; q['N']=N
tracer.setup(np.vstack(V),np.vstack(F)); print('scene',sum(map(len,F)),round(time.time()-T0),flush=True)
for k,q in O.items():
    if q['raw']: q['L']=np.ones((len(q['P']),3)); continue
    do(q,k[1],k[1] in('ground','rock','slab','trunk')); 
    if len(q['P'])>2000: print(k,len(q['P']),np.round(np.percentile(q['L'].mean(1),[5,50,95]),2),round(time.time()-T0),flush=True)
rs=np.random.default_rng(3); S_=[]
for i in D['INST']:      # how much light reaches this one, compared with one standing alone
    g=[]; 
    for m,q in L[i['nm']].items():
        n=min(160,len(q['P'])); j=rs.choice(len(q['P']),n,replace=False); c,s=math.cos(i['az']),math.sin(i['az']); N=q['N'][j]@np.array([[c,-s,0],[s,c,0],[0,0,1]]).T; N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); g.append((m,j,lit(xf(q['P'][j],i),N,m in THIN,4,16)))
    S_.append(g)
print('places',round(time.time()-T0),flush=True)
for nm,o in L.items():      # each alone on open ground
    V=[np.array([[-90,-90,0],[90,-90,0],[90,90,0],[-90,90,0.]],np.float32)]; F=[np.array([[0,1,2],[0,2,3]])]; b=4
    for q in o.values(): V.append(q['P'].astype(np.float32)); F.append(q['F']+b); b+=len(q['P'])
    tracer.setup(np.vstack(V),np.vstack(F))
    for m,q in o.items(): do(q,m,False)
for i,g in zip(D['INST'],S_):
    a=np.concatenate([x[2].mean(1) for x in g]).mean(); c=np.concatenate([L[i['nm']][m]['L'][j].mean(1) for m,j,_ in g]).mean(); i['b']=float(np.clip(a/max(c,.02),.12,1.25))
print('dim',np.round(np.percentile([i['b'] for i in D['INST']],[0,25,50,75,100]),2),round(time.time()-T0)); pickle.dump(dict(O=O,L=L,INST=D['INST'],CARD=D['CARD']),open('/home/claude/work/sav/lit.pkl','wb'))
