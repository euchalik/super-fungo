"""baked scene -> models/bq3_*.json: rgb = sqrt(light x tint / 4), a = the light alone / 2 (so the shader can tell them apart)"""
import pickle,numpy as np,glq,gzip; from scipy.sparse import coo_matrix
O=pickle.load(open('/home/claude/work/fe/baked.pkl','rb')); MD='/home/claude/super-fungo/models/'; by={}; ch_=lambda n:n in('kitchen','table','top')
def smooth(L,P,N,F,k):      # the bake's grain taken out, along the surface, never across an edge; the same spot in two pieces keeps one light
    key=np.unique(np.round(np.c_[P*200,N*6]).astype(np.int64),axis=0,return_inverse=True)[1].ravel(); m=key.max()+1; c=np.bincount(key,minlength=m); L=np.stack([np.bincount(key,L[:,i],m)/c for i in range(3)],1); Nk=np.stack([np.bincount(key,N[:,i],m)/c for i in range(3)],1); f=key[F]; I=np.r_[f[:,0],f[:,1],f[:,2]]; J=np.r_[f[:,1],f[:,2],f[:,0]]; w=np.clip((Nk[I]*Nk[J]).sum(1),0,1)**6; A=coo_matrix((np.r_[w,w],(np.r_[I,J],np.r_[J,I])),(m,m)).tocsr(); s=np.asarray(A.sum(1)).ravel()[:,None]
    for _ in range(k): L=np.where(s>.05,.45*L+.55*(A@L)/np.maximum(s,1e-6),L)
    return L[key]
g=lambda V:np.stack([V[:,0],V[:,2],-V[:,1]],1)
for (n,m),d in O.items():
    P,F,N=d['P'],d['F'],d['N']; C=np.clip(d['C'],0,2)
    if n=='table' and m in('votive','wax','flame'):   # candles that stood inside a shaker or a roll step clear of it
        MV={1:(1,0),15:(.5,-2.5),28.5:(3.5,-1.5),110.5:(3.5,-2),125:(0,-1),139:(0,2),153:(0,-2),167:(2,-2),181:(1,-2),195:(0,-2),209:(-.5,-1),223:(2.5,-2),237:(0,-2),251:(.5,1.5)}; P=P.copy(); X=P[:,0].copy()
        for x,(dx,dd) in MV.items(): j=abs(X-x)<1.3; P[j]+=[dx,dd,0]
    if m in('linen','cloth','herb','husk','fleaf','petal','custard'):   # a sheet modeled with a back: the two lie in one plane and fight; keep the side that faces the light and us
        fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); L0=d['L'][F].reshape(len(F),-1).mean(1) if 'L' in d else np.ones(len(F)); sc=np.where(L0<.02,-9,0)-fn[:,1]/np.maximum(np.linalg.norm(fn,axis=1),1e-9)+.6*fn[:,2]/np.maximum(np.linalg.norm(fn,axis=1),1e-9)
        _,ky=np.unique(np.sort(np.unique(P.round(4),axis=0,return_inverse=True)[1].ravel()[F],1),axis=0,return_inverse=True); ky=ky.ravel(); o_=np.lexsort((-sc,ky)); kp=o_[np.r_[True,ky[o_][1:]!=ky[o_][:-1]]]
        if len(kp)<len(F): print(n,m,'one side kept',len(F),'->',len(kp))
        F=F[np.sort(kp)]
    if n=='kitchen': C=C*np.array(dict(tile=(.93,.92,.90),quartz=(.90,.88,.84),ceil=(.86,.85,.82)).get(m,(1,1,1)))
    if 'L' in d: L=smooth(np.clip(d['L'].astype(float),0,8),P,N,F,(3 if n=='top' else 6)); Lm=L.mean(1)
    else: L=np.ones((len(P),3)); Lm=np.ones(len(P))
    if m in('glass','wine','water','flame','strip','lamp','led','screen','oven','votive'): col=np.c_[np.clip(C,0,1),np.ones(len(P))]
    else: col=np.c_[np.sqrt(np.clip(L*C**2.2/4,0,1)),np.clip(Lm/2,0,1)]
    c=np.floor(P[F[:,0],0]/44).astype(int) if ch_(n) else np.zeros(len(F),int)
    for k in np.unique(c):
        f=F[c==k]
        for s in range(0,len(f),21000):
            q=f[s:s+21000]; u,i=np.unique(q,return_inverse=True); e=dict(name=m,mat=m,pos=g(P[u]),nrm=g(N[u]),col=col[u],idx=i.reshape(-1,3))
            if m in('label','pic'): e['uv']=d['UV'][u] if m=='label' else np.c_[.5+.004+.242*d['UV'][u][:,0],.5+.004+.242*(1-d['UV'][u][:,1])]
            if m=='label' and n=='table': j=u%68; ce=np.array([1,2,6,5,3])[(u//68)%5]; e['uv']=np.c_[(ce%4)/4+.004+.242*(j//4)/16,(ce//4)/4+.004+.242*(1-(j%4)/3)]
            by.setdefault(n,[]).append(e)
t=0
for n,ps in by.items(): f=MD+'bq3_%s.json'%n; glq.write(f,ps); b=len(gzip.compress(open(f,'rb').read(),9)); t+=b; print(n,len(ps),sum(len(p['idx']) for p in ps),b//1024,'KB')
print('total',t//1024,'KB')
