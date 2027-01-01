"""-> models/pr_set.json, data_pr.js. Vertex: r sun (with its angle), g open sky, b cliff or wear; uv: place in the beds, or on the leaf"""
import pickle,json,base64,gzip,types,numpy as np,cv2; import rocks as RK
glq=types.ModuleType('glq'); exec(open('/home/claude/super-fungo/tools/cactus/glqc.py').read().replace('np.round(n*127/8)*8','np.round(n*127/2)*2').replace('cc*255/CS_','cc*255').replace('.round(','.round(') .replace('*CS_)','*1)').replace('lo=pos.min(0); hi=pos.max(0);','lo,hi=p["box"];'),glq.__dict__)
W='/home/claude/work/pr/'; G='/home/claude/super-fungo/'; g=lambda V:np.stack([V[:,0],V[:,2],-V[:,1]],1); parts=[]; ld=lambda n:pickle.load(open(W+n+'.pkl','rb')); R,A,P_,L=ld('rocks'),ld('wood'),ld('parts'),ld('land')
def out(n,a,uv=None,b=None,wrap=0.):
    P,N,F=a['P'],a['N'],a['F']; nl=N@RK.SUN; s=np.clip((nl+wrap)/(1+wrap),0,1)*a['sun'] if wrap==0 else np.abs(nl)*.0+np.clip(np.abs(nl)*.7+.3,0,1)*a['sun']; C=np.c_[s**.5,a['sky'],np.zeros(len(P)) if b is None else b]; fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); F=F[np.linalg.norm(fn,axis=1)>1e-9]
    for q in range(0,len(F),21000): f=F[q:q+21000]; u,i=np.unique(f,return_inverse=True); parts.append(dict(name=n,mat=n,box=(g(P).min(0),g(P).max(0)),pos=g(P[u]),nrm=g(N[u]),col=np.c_[np.clip(C[u],0,1),np.ones(len(u))],idx=i.reshape(-1,3),uv=None if uv is None else uv[u]))
bands=lambda P,sd:np.c_[(P[:,2]+.45*RK.smooth_noise(P*[.16,.16,0],sd+4,1.)+.0075*P[:,0]+75)/105,np.full(len(P),.5)]
for m in RK.MASS: a=R[m.n]; out(m.n,a,bands(a['P'],m.sd))
out('boulders',P_['boulders'],bands(P_['boulders']['P'],5)); out('ground',L,b=L['cl'])
for k in range(3): a=P_[f'gate{k}']; out(f'gate{k}',a,np.c_[(a['P'][:,0]+.5),a['P'][:,2]/3])
out('juniper',A['juniper']); [out('raft',A[f'raft{k}']) for k in range(4)]; a=A['log']; out('log',a,np.c_[a['P'][:,0]*.38+.5,a['P'][:,1]*.38+.5],b=(a['N'][:,2]>.6)*1.); out('vine',P_['vine'])
for n in('leaves','herb','grass','petal','glory','sail'): out(n,P_[n],P_[n]['uv'],wrap=1.)
for n in('stalk','rope','hull','deck','rail','stay'): out(n,P_[n],P_[n]['uv'])
glq.write(G+'models/pr_set.json',parts); t={}; [t.__setitem__(p['mat'],t.get(p['mat'],0)+len(p['idx'])) for p in parts]; print(t,sum(t.values()))
# the beds' colors, painted from his own red rock and told apart bed by bed
r=np.random.default_rng(4); n=2048; pal=np.array([[226,186,148],[214,164,124],[238,208,174],[176,102,74],[232,196,160],[206,146,110],[192,122,90]],float); hard=np.interp(np.linspace(-75,30,n),RK.Ub,RK.BED); c=np.zeros((n,3)); u=0
while u<n: h=int(r.choice([5,9,16,30,46])); k=pal[r.integers(7)]*r.uniform(.92,1.08); c[u:u+h]=k; u+=h
c=cv2.GaussianBlur(c[None],(0,0),sigmaX=1.6,sigmaY=.1)[0]; c=c*(1+.10*hard[:,None])*.78+.22*np.array([218,168,130])*(1+.12*hard[:,None])+r.normal(0,4,(n,1)); band=np.clip(np.repeat(c[None],4,0),0,255).astype(np.uint8)
po='/home/claude/work/po/tx_'; gray=lambda f,s:(lambda q:np.clip(128+(q-q.mean())/q.std()*s,0,255))(cv2.resize(cv2.imread(f,0).astype(np.float32),(512,512),interpolation=cv2.INTER_AREA)); K=np.dstack([gray(po+'ring.png',34),gray(po+'rock.png',36),gray(po+'slab.png',36)])   # b wood rings, g rough stone, r bedded stone
cl=cv2.imread(W+'clouds.png',cv2.IMREAD_UNCHANGED); rects=[]; H,Wd=352,640; cells=[]
for i in range(10):
    q=cl[i//2*H:i//2*H+H,i%2*Wd:i%2*Wd+Wd]; m=q[...,3]>6; ys,xs=np.where(m); y0,y1,x0,x1=max(0,ys.min()-3),min(H,ys.max()+4),max(0,xs.min()-3),min(Wd,xs.max()+4); cells.append(q[y0:y1,x0:x1])
cells=[cells[i] for i in np.argsort([-c.shape[0] for c in cells])]; X=Y=rowh=0; WW=1024; place=[]
for c in cells:
    if X+c.shape[1]>WW: X=0; Y+=rowh; rowh=0
    place.append((X,Y)); X+=c.shape[1]; rowh=max(rowh,c.shape[0])
HH=Y+rowh; sheet=np.zeros((HH,WW,4),np.uint8)
for c,(a,b) in zip(cells,place): sheet[b:b+c.shape[0],a:a+c.shape[1]]=c; rects.append([a/WW,b/HH,c.shape[1]/WW,c.shape[0]/HH,round(c.shape[1]/c.shape[0],3)])
e=lambda im,q:'data:image/webp;base64,'+base64.b64encode(cv2.imencode('.webp',im,[cv2.IMWRITE_WEBP_QUALITY,q])[1].tobytes()).decode(); print('clouds',sheet.shape)
open(G+'data_pr.js','w').write('window.PR_TEX='+json.dumps(dict(band=e(band[...,::-1],96),stone=e(K.astype(np.uint8),84),clouds=e(sheet,84),wing=e(cv2.imread(W+'wings.png',cv2.IMREAD_UNCHANGED),90),glyph=e(cv2.imread(W+'glyph.png'),84)))+';\nwindow.PR_C='+json.dumps(rects)+';\nwindow.PR_PERCH='+json.dumps(P_['perch'].round(3).tolist(),separators=(',',':'))+';\n')
[print(f,len(gzip.compress(open(G+f,'rb').read(),9))//1024,'KB gz') for f in('models/pr_set.json','data_pr.js')]
