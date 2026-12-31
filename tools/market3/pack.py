"""baked parts -> models/mk3_*.json (light x tint in the corner colors, root-coded, 3 = white in full light)"""
import pickle,numpy as np,os,sys,gzip; sys.path.insert(0,'.'); import glq
from scipy.sparse import coo_matrix
O=pickle.load(open('/home/claude/work/mk/out/baked.pkl','rb')); MD='/home/claude/super-fungo/models/'; import world as W_
for key,p in W_.build().items():      # colors and skins can be retouched without baking again
    if key in O and len(O[key]['P'])==len(p.V) and np.abs(O[key]['P']-p.V).max()<1e-6: O[key]['UV']=p.UV; O[key]['C']=p.C
    else: print('not the baked shape',key)
DYN=('items','scale','dinobox'); LM=4.0; by={}
_OLD=('can','soda','cereal','milk','eggs','bread','jar','cheese')      # the belt has its own now (belt.py)
for (m,k),d in O.items():
    if m=='items' and k.split('__')[0][3:] in _OLD: continue
    P,F=d['P'],d['F']; F=F[d['keep']] if 'keep' in d else F
    if not len(F): continue
    raw=k in('fglass','glassd') or k.endswith('glass'); C=np.clip(d['C'],0,4); N=d.get('N')
    if N is None: from meshlib import smooth_normals; N=smooth_normals(P,F)
    if raw: col=np.c_[np.clip(C,0,1),np.ones(len(P))]
    else:
        L=d['L'].astype(float); I=np.r_[F[:,0],F[:,1],F[:,2]]; J=np.r_[F[:,1],F[:,2],F[:,0]]; w=np.clip((N[I]*N[J]).sum(1),0,1)**4; A=coo_matrix((np.r_[w,w],(np.r_[I,J],np.r_[J,I])),(len(P),len(P))).tocsr(); s=np.asarray(A.sum(1)).ravel()[:,None]
        if m not in DYN:
            for _ in range(1): L=np.where(s>0,(L*1.0+A@L*.5/np.maximum(s,1e-6)*1.0)/1.5,L)
        if m not in DYN: L=1.22*np.clip(L,0,None)**.82/(1+.24*np.clip(L,0,None))+.012
        if m=='produce': L=L*(1-.42*np.clip((P[:,1]-3.0)/1.4,0,1))[:,None]
        if m=='freezer' and 'frost' in k: bk=np.clip((P[:,1]-4.5)/3.5,0,1)[:,None]; L=L*(.72-.36*bk)*(1+bk*np.array([-.22,-.06,.16]))
        T=C**2.2; col=np.c_[np.sqrt(np.clip(L*T/(LM if m not in DYN else 2.),0,1)),np.clip(L.mean(1)/(1 if m in DYN else .9),0,1)]
    UV=d['UV'] if d['UV'] is not None else np.zeros((len(P),2)); g=lambda V:np.stack([V[:,0],V[:,2],-V[:,1]],1); ch=np.zeros(len(F),int) if m in DYN or m=='bananas' else np.floor(P[F[:,0],0]/44).astype(int)
    for c in np.unique(ch):
        f=F[ch==c]
        for s0 in range(0,len(f),21000):
            f2=f[s0:s0+21000]; u,inv=np.unique(f2,return_inverse=True); by.setdefault(m,[]).append(dict(name=k+'#%d'%c,mat=k,pos=g(P[u]),nrm=g(N[u]),col=col[u],uv=UV[u],idx=inv.reshape(-1,3)))
tt=0
for m,ps in by.items(): f=MD+'mk3_%s.json'%m; glq.write(f,ps); b=len(gzip.compress(open(f,'rb').read(),9)); tt+=b; print(m,len(ps),'pieces',sum(len(p['idx']) for p in ps),'tris',b//1024,'KB')
Ls=np.concatenate([d['L'][:,1] for (m,k),d in O.items() if 'L' in d and m=='produce']); print('light pct',np.percentile(Ls,[5,25,50,75,95,99]),'total KB',tt//1024)
