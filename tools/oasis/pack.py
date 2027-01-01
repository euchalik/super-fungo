"""lit scene -> models/po_set.json. rgb = sqrt(light x tint / 4), a = light / 2; pictures' coordinates kept as (uv+32)/64; raw pieces (water) carry their own numbers. python3.13 pack.py"""
import sys,pickle,json,gzip,numpy as np; sys.path.insert(0,'/home/claude/super-fungo/tools/cactus'); sys.path.insert(0,'/home/claude/super-fungo/tools/feast2'); import glqc as glq,food; from plan import GR
X=pickle.load(open('/home/claude/work/po/lit.pkl','rb')); g=lambda V,o:np.stack([V[:,0],V[:,2]-(GR if o else 0),-V[:,1]],1); gn=lambda V:np.stack([V[:,0],V[:,2],-V[:,1]],1); parts=[]; UVM={'thatch','shag','slab','trunk','ground'}
def out(name,q,f,uv,world=True):
    for s in range(0,len(f),21000):
        F=f[s:s+21000]; u,i=np.unique(F,return_inverse=True)
        if q['raw']: col=np.c_[q['C'][u],np.ones(len(u))]
        else: L=np.clip(q['L'][u],0,8); C=np.clip(q['C'][u],0,2); col=np.c_[np.sqrt(np.clip(L*C**2.2/4,0,1)),np.clip(L.mean(1)/2,0,1)]
        parts.append(dict(name=name,mat=name,pos=g(q['P'][u],world),nrm=gn(q['N'][u]),col=col,idx=i.reshape(-1,3),**({'uv':(q['UV'][u]+32)/64} if uv else {})))
cen=lambda P,F:(P[F[:,0]]+P[F[:,1]]+P[F[:,2]])/3
for (n,m),q in X['O'].items():
    P,F=q['P'],q['F']; c=np.floor(np.clip(cen(P,F)[:,0],-40,230)/22).astype(int) if n=='set' else np.zeros(len(F),int)
    if m=='ground': d=P[F[:,0],1]; c=np.where(d>42,900,c)
    for k in np.unique(c): out(m if n=='set' else m+'@'+n,q,F[c==k],m in UVM)
for n,o in X['L'].items():
    for m,q in o.items(): out(m+'@L'+n,q,q['F'],m in UVM,False)
V,U,F,C=[],[],[],[]; from plan import land; CW=(12.,12.,12.,12.); CH=30.
for x,d,c,k,fl in sorted(X['CARD'],key=lambda t:-t[1]):
    w=15*k; h=30*k; b=len(V); z=float(land(np.array([x]),np.array([min(d,60)]))[0])-1.2; r=.80+.22*((x*7.13+d*3.7)%1); e=.004; a0,a1=c/4+e,(c+1)/4-e; a0,a1=(a1,a0) if fl else (a0,a1); V+=[[x-w/2,d,z],[x+w/2,d,z],[x+w/2,d,z+h],[x-w/2,d,z+h]]; U+=[[a0,.998],[a1,.998],[a1,.002],[a0,.002]]; F+=[[b,b+1,b+2],[b,b+2,b+3]]; C+=[[r*.5]*3+[1]]*4
V=np.array(V,float); parts.append(dict(name='card',mat='card',pos=g(V,True),nrm=gn(np.tile([0,-1.,0],(len(V),1))),col=np.array(C),uv=(np.array(U)+32)/64,idx=np.array(F)))
glq.write('/home/claude/super-fungo/models/po_set.json',parts); s=open('/home/claude/super-fungo/models/po_set.json','rb').read(); print(len(parts),'parts',sum(len(p['idx']) for p in parts),'tris',len(gzip.compress(s,9))//1024,'KB gz')
mk=json.load(open('/home/claude/work/po/marks.json')); mk['inst']=[[i['nm'],*[round(v,2) for v in i['p']],round(i['az'],2),round(i['k'],3),round(i['b'],2)] for i in X['INST']]; json.dump(mk,open('/home/claude/work/po/marks.json','w'),separators=(',',':'))
