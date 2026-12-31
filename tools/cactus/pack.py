"""lit scene -> models/ct_set.json (chunks across the level, the walked blades apart, the field's cards). rgb = sqrt(light x tint / 4), a = light / 2. python3.13 pack.py"""
import sys,pickle,json,gzip,numpy as np; sys.path.insert(0,'/home/claude/super-fungo/tools/feast2'); import glqc as glq,food; O=pickle.load(open('/home/claude/work/ct/lit.pkl','rb')); D=pickle.load(open('/home/claude/work/ct/scene.pkl','rb')); from scene_grid import hg
GR=44; g=lambda V:np.stack([V[:,0],V[:,2]-GR,-V[:,1]],1); gn=lambda V:np.stack([V[:,0],V[:,2],-V[:,1]],1); parts=[]
def out(name,q,f,uv):
    for s in range(0,len(f),21000):
        F=f[s:s+21000]; u,i=np.unique(F,return_inverse=True); L=np.clip(q['L'][u],0,8); C=np.clip(q['C'][u],0,2); parts.append(dict(name=name,mat=name,pos=g(q['P'][u]),nrm=gn(q['N'][u]),col=np.c_[np.sqrt(np.clip(L*C**2.2/4,0,1)),np.clip(L.mean(1)/2,0,1)],idx=i.reshape(-1,3),**({'uv':q['UV'][u]} if uv else {})))
for (n,m),q in O.items():
    P,F=q['P'],q['F']; c=np.floor(np.clip(P[F[:,0],0],-60,200)/22).astype(int) if n=='set' else np.zeros(len(F),int)
    if m=='ground': d=P[F[:,0],1]; c=np.where(d>16,900,np.where(d<-9,901,c))
    for k in np.unique(c): out(m if n=='set' else m+'@'+n,q,F[c==k],m=='agave')
V,U,F,C=[],[],[],[]
for x,d,c,k,fl in sorted(D['CARD'],key=lambda t:-t[1]):
    w=D['CELL'][c][0]*k; b=len(V); z=float(hg(x,d))*max(0,min(1,1-(d-40)/60))-max(0,d-60)*.004-.04*w-.05; r=.88+.24*((x*7.13+d*3.7)%1); j,i=divmod(c,4); e=.004; a0,a1=(i+e*4)/4,(i+1-e*4)/4; a0,a1=(a1,a0) if fl else (a0,a1); V+=[[x-w/2,d,z],[x+w/2,d,z],[x+w/2,d,z+w],[x-w/2,d,z+w]]; v0,v1=(j+1-e*2)/2,(j+e*2)/2; U+=[[a0,v0],[a1,v0],[a1,v1],[a0,v1]]; F+=[[b,b+1,b+2],[b,b+2,b+3]]; C+=[[r*.5]*3+[1]]*4
V=np.array(V,float); parts.append(dict(name='card',mat='card',pos=g(V),nrm=gn(np.tile([0,-1.,0],(len(V),1))),col=np.array(C),uv=np.array(U),idx=np.array(F)))
glq.write('/home/claude/super-fungo/models/ct_set.json',parts); s=open('/home/claude/super-fungo/models/ct_set.json','rb').read(); print(len(parts),'parts',sum(len(p['idx']) for p in parts),'tris',len(gzip.compress(s,9))//1024,'KB gz')
