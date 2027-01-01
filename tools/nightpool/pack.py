"""-> models/np_set.json. Still things: rgb = color, a = sky light / 1.2, uv = (warm, pool) as sqrt(v/6). Moving things: rgb = color, uv = place on the painted atlas (or raw numbers). python3.13 pack.py"""
import sys,pickle,json,gzip,numpy as np; sys.path.insert(0,'/home/claude/super-fungo/tools/cactus'); sys.path.insert(0,'/home/claude/super-fungo/tools/feast2'); import glqc as glq; from plan import GR; import pics
X=pickle.load(open('/home/claude/work/np/lit.pkl','rb')); g=lambda V,o:np.stack([V[:,0],V[:,2]-(GR if o else 0),-V[:,1]],1); gn=lambda V:np.stack([V[:,0],V[:,2],-V[:,1]],1); parts=[]
def out(name,P,N,col,uv,F,world=True,lim=21000):
    for s in range(0,len(F),lim): f=F[s:s+lim]; u,i=np.unique(f,return_inverse=True); parts.append(dict(name=name,mat=name,pos=g(P[u],world),nrm=gn(N[u]),col=col[u],idx=i.reshape(-1,3),uv=uv[u]))
enc=lambda v:np.sqrt(np.clip(v/6.,0,1))
for m,q in X['O'].items():
    P,F,L=q['P'],q['F'],q['L']; uv=np.c_[enc(L[:,1]),enc(L[:,2])] if m!='sign' else q['UV']; col=np.c_[np.clip(q['C'] if m!='glow' else q['C']/2.5,0,1),np.clip(L[:,0]/1.2,0,1)]; c=np.floor(np.clip(P[F].mean(1)[:,0],-45,255)/24).astype(int)
    if m not in('deck','soil','lawn','hedge','stucco','fence','shell','tile','wallc'):      # a thing is never cut in two: no cracks between its halves
        import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc; K=np.round(P*200).astype(np.int64); w=np.unique(K,axis=0,return_inverse=True)[1].ravel(); W_=w[F]; n_=w.max()+1; lb=cc(sp.coo_matrix((np.ones(len(F)*2),(np.r_[W_[:,0],W_[:,1]],np.r_[W_[:,1],W_[:,2]])),shape=(n_,n_)),directed=False)[1]; lf=lb[W_[:,0]]; cm=np.bincount(lf,P[F].mean(1)[:,0])/np.maximum(np.bincount(lf),1); c=np.floor(np.clip(cm[lf],-45,255)/24).astype(int)
    if m=='sprig': uv=q['UV']; col=np.c_[enc(L[:,1]),enc(L[:,2]),q['C'][:,0],np.clip(L[:,0]/1.2,0,1)]
    for k in np.unique(c): out(m,P,q['N'],col,uv,F[c==k])
for n,o in X['D'].items():
    for m,q in o.items():
        uv=q['UV'].copy(); k=q.get('kind'); raw=m in('water','spill'); fl=np.zeros(len(uv))
        if k in pics.CELL: cx,cy=pics.CELL[k]; w=np.clip(uv,.005,.995); uv=np.c_[(w[:,0]+cx)/3,(w[:,1]+cy)/2]; fl[:]=1; 
        if k in('orange','lime') : pass
        out(m+'@'+n,q['P'],q['N'],np.c_[np.clip(q['C'],0,1),fl if not raw else np.ones(len(uv))],uv if not raw else np.zeros_like(uv),q['F'],n[0]=='w' or n=='spill',60000)
glq.write('/home/claude/super-fungo/models/np_set.json',parts); s=open('/home/claude/super-fungo/models/np_set.json','rb').read(); print(len(parts),'parts',sum(len(p['idx']) for p in parts),'tris',len(gzip.compress(s,9))//1024,'KB gz')
