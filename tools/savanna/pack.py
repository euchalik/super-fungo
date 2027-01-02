"""lit scene -> models/sv_set.json + marks; pictures -> data_sv.js. python3.13 pack.py"""
import sys,pickle,json,gzip,numpy as np,cv2,base64; sys.path.insert(0,'/home/claude/super-fungo/tools/cactus'); sys.path.insert(0,'/home/claude/super-fungo/tools/feast2'); sys.path.insert(0,'/home/claude/super-fungo/tools/savanna'); import glqc as glq; from plan import GR,land,W,inside; O='/home/claude/work/sav/'
X=pickle.load(open(O+'lit.pkl','rb')); SC=pickle.load(open(O+'scene.pkl','rb')); g=lambda V,o:np.stack([V[:,0],V[:,2]-(GR if o else 0),-V[:,1]],1); gn=lambda V:np.stack([V[:,0],V[:,2],-V[:,1]],1); parts=[]; UVM={'ground'}
def out(name,q,f,uv,world=True):
    for s in range(0,len(f),21000):
        F=f[s:s+21000]; u,i=np.unique(F,return_inverse=True)
        if q['raw']: col=np.c_[q['C'][u],np.ones(len(u))]
        else: L=np.clip(q['L'][u],0,8); C=np.clip(q['C'][u],0,2); col=np.c_[np.sqrt(np.clip(L*C**2.2/4,0,1)),np.clip(L.mean(1)/2,0,1)]
        parts.append(dict(name=name,mat=name,pos=g(q['P'][u],world),nrm=gn(q['N'][u]),col=col,idx=i.reshape(-1,3),**({'uv':(q['UV'][u]+32)/64} if uv else {})))
cen=lambda P,F:(P[F[:,0]]+P[F[:,1]]+P[F[:,2]])/3
for (n,m),q in X['O'].items():
    P,F=q['P'],q['F']; c=np.floor(np.clip(cen(P,F)[:,0],-40,W+30)/22).astype(int) if n=='set' else np.zeros(len(F),int)
    if m=='ground': d=P[F[:,0],1]; c=np.where(d>42,900,c)
    for k in np.unique(c): out(m if n=='set' else m+'@'+n,q,F[c==k],m in UVM)
for n,o in X['L'].items():
    for m,q in o.items(): out(m+'@L'+n,q,q['F'],False,False)
lz=lambda x,d:float(land(np.array([x]),np.array([d]))[0])
V,U,F,C=[],[],[],[]
for x,d,c,k,fl in sorted(X['CARD'],key=lambda t:-t[1]):
    w=40*k; h=30*k; b=len(V); z=lz(x,min(d,90))-1.5*k; r=.86+.2*((x*7.13+d*3.7)%1); u0,v0=(c%2)/2,(c//2)/2; e=.003; a0,a1=u0+e,u0+.5-e; a0,a1=(a1,a0) if fl else (a0,a1); V+=[[x-w/2,d,z],[x+w/2,d,z],[x+w/2,d,z+h],[x-w/2,d,z+h]]; U+=[[a0,v0+.5-e],[a1,v0+.5-e],[a1,v0+e-.0],[a0,v0+e-.0]]; F+=[[b,b+1,b+2],[b,b+2,b+3]]; C+=[[r*.5]*3+[1]]*4
parts.append(dict(name='card',mat='card',pos=g(np.array(V,float),True),nrm=gn(np.tile([0,-1.,0],(len(V),1))),col=np.array(C),uv=(np.array(U)+32)/64,idx=np.array(F)))
V,U,F,C=[],[],[],[]; r=np.random.default_rng(4)      # the grass going away, rank behind rank, following the ground
for j,(d,k) in enumerate(SC['STRIP']):
    wd=12.; xs=np.arange(-90-d*.7,W+90+d*.7,wd); o=r.uniform(0,1)
    for i,x in enumerate(xs):
        if float(inside(np.array([x+wd/2]),np.array([d]))[0])>-4: continue
        b=len(V); hh=7.6*k; z0,z1=lz(x,min(d,90))-.35,lz(x+wd,min(d,90))-.35; u0=(i*wd/(24*k))+o; u1=u0+wd/(24*k); V+=[[x,d,z0],[x+wd,d,z1],[x+wd,d,z1+hh],[x,d,z0+hh]]; U+=[[u0%8,.935],[u0%8+u1-u0,.935],[u0%8+u1-u0,.014],[u0%8,.014]]; F+=[[b,b+1,b+2],[b,b+2,b+3]]; C+=[[.5*r.uniform(.9,1.05)]*3+[1]]*4
U=np.array(U); parts.append(dict(name='strip',mat='strip',pos=g(np.array(V,float),True),nrm=gn(np.tile([0,-1.,0],(len(V),1))),col=np.array(C),uv=(U+32)/64,idx=np.array(F)))
glq.write('/home/claude/super-fungo/models/sv_set.json',parts); s=open('/home/claude/super-fungo/models/sv_set.json','rb').read(); print(len(parts),'parts',sum(len(p['idx']) for p in parts),'tris',len(gzip.compress(s,9))//1024,'KB gz')
mk=dict(inst=[[i['nm'],*[round(v,2) for v in i['p']],round(i['az'],2),round(i['k'],3),round(i['b'],2)] for i in X['INST']]); json.dump(mk,open(O+'marks.json','w'),separators=(',',':'))
T={}; b=lambda q,ql:'data:image/webp;base64,'+base64.b64encode(cv2.imencode('.webp',q,[cv2.IMWRITE_WEBP_QUALITY,ql])[1].tobytes()).decode(); P='/home/claude/work/po/'
for k,f,ql in (('dust',P+'tx_dust.png',80),('soil',P+'tx_soil.png',80),('litter',P+'tx_litter.png',80),('rock',P+'tx_rock.png',78),('bark','/home/claude/work/ct/tx_bark.png',66),('skin','/home/claude/work/ct/tx_skin.png',60),('cards',O+'cards.png',84),('strip',O+'strip.png',84),('env',O+'env.png',72)): T[k]=b(cv2.imread(f,-1),ql)
for k in('lion','zebra','elephant'):
    f=O+k+'_4k.png'; import os
    if os.path.exists(f): q=cv2.imread(f); T[k]=b(cv2.resize(q,(2048,2048),interpolation=cv2.INTER_AREA),90)
T['back']='data:image/webp;base64,'+base64.b64encode(open(O+'back.webp','rb').read()).decode()
for k in('lion','zebra','elephant'):
  if k not in T: T[k]='data:image/jpeg;base64,'+base64.b64encode(open(O+k+'_tex.jpg','rb').read()).decode()
open('/home/claude/super-fungo/data_sv.js','w').write('window.SV_TEX='+json.dumps(T)+';'); print({k:len(v)//1024 for k,v in T.items()})
