"""-> models/rf_set.json (the reef) and rf_big.json (what moves). Still: rgb color, a open water /1.1, uv (sun, sway). Cut-outs: uv their place on the sheet, a the light. Moving: uv place on the skin picture, a jaw; eyes: rgb = place on the ball"""
import sys,pickle,gzip,numpy as np; sys.path.insert(0,'/home/claude/super-fungo/tools/cactus'); import glqc as glq; import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc; from plan import GR
X=pickle.load(open('/home/claude/work/rf/lit.pkl','rb')); g=lambda V,o:np.stack([V[:,0],V[:,2]-(GR if o else 0),-V[:,1]],1); gn=lambda V:np.stack([V[:,0],V[:,2],-V[:,1]],1)
def out(parts,name,P,N,col,uv,F,world=True,lim=21000):
    for s in range(0,len(F),lim): f=F[s:s+lim]; u,i=np.unique(f,return_inverse=True); parts.append(dict(name=name,mat=name,pos=g(P[u],world),nrm=gn(N[u]),col=col[u],idx=i.reshape(-1,3),uv=uv[u]))
def save(n,parts): glq.write('/home/claude/super-fungo/models/%s.json'%n,parts); s=open('/home/claude/super-fungo/models/%s.json'%n,'rb').read(); print(n,len(parts),'parts',sum(len(p['idx']) for p in parts),'tris',len(gzip.compress(s,9))//1024,'KB gz')
A=[]
for m,q in X['Q'].items():
    P,F,L=q['P'],q['F'],q['L']
    if m=='cut': col=np.c_[np.clip(q['C'],0,1),np.clip(L[:,0]*.45+L[:,1]*.55,0,1)]; uv=q['UV']
    else: col=np.c_[np.clip(q['C'],0,1),np.clip(L[:,0]/1.1,0,1)]; uv=np.c_[L[:,1],q['UV'][:,1] if m=='tent' else 0*L[:,1]]
    cx=P[F].mean(1)[:,0]
    if m not in('rock','sand','far'):      # a coral is never cut in two
        K=np.round(P*200).astype(np.int64); w=np.unique(K,axis=0,return_inverse=True)[1].ravel(); W_=w[F]; n_=w.max()+1; lb=cc(sp.coo_matrix((np.ones(len(F)*2),(np.r_[W_[:,0],W_[:,1]],np.r_[W_[:,1],W_[:,2]])),shape=(n_,n_)),directed=False)[1]; lf=lb[W_[:,0]]; cm=np.bincount(lf,cx)/np.maximum(np.bincount(lf),1); cx=cm[lf]
    c=np.floor(np.clip(cx,-70,360)/(20 if m!='far' else 80)).astype(int)
    for k in np.unique(c): out(A,m,P,q['N'],col,uv,F[c==k])
save('rf_set',A); B=[]
for n,o in X['D'].items():
    for m,q in o.items():
        col=np.c_[np.clip(q['C'],0,1),np.clip(q['W'],0,1)]
        s=0; C=q['C'].copy()
        if m=='eye':
            for c,k in zip(q['c'],q['n']): C[s:s+k]=(q['P'][s:s+k]-np.array(c[:3]))/c[3]*.5+.5; s+=k
            col=np.c_[np.clip(C,0,1),np.zeros(len(C))]
        out(B,m+'@'+n,q['P'],q['N'],col,q['UV'],q['F'],False,60000)
save('rf_big',B); print([p['name'] for p in B])
