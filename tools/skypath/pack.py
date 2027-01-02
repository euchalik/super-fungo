"""-> models/sk_set.json (the props), data_sk.js (cloud sheets, his evening sky, where each piece goes)"""
import pickle,json,base64,gzip,types,cv2,numpy as np,rectpack
W='/home/claude/work/sky/'; G='/home/claude/super-fungo/'; U='/mnt/user-data/uploads/'; Lg=np.array([.50,-.62,.60]); Lg/=np.linalg.norm(Lg)
glq=types.ModuleType('glq'); exec(open(G+'tools/cactus/glqc.py').read().replace('np.round(n*127/8)*8','np.round(n*127/2)*2').replace('cc*255/CS_','cc*255').replace('*CS_)','*1)').replace('lo=pos.min(0); hi=pos.max(0);','lo,hi=p["box"];'),glq.__dict__)
A=pickle.load(open(W+'props.pkl','rb')); g=lambda V:np.stack([V[:,0],V[:,2],-V[:,1]],1); parts=[]
for n,L in A.items():
    V=np.vstack([a['P'] for a in L]); box=(g(V).min(0),g(V).max(0))
    for m in sorted({a['m'] for a in L}):
        P=[];N=[];F=[];T=[];K=[];o=0
        for a in L:
            if a['m']!=m: continue
            P.append(a['P']);N.append(a['N']);T.append(np.clip(a['uv'],0,1));K.append(np.c_[a['col']**.5,a['sky']]);f=a['F'];q=np.linalg.norm(np.cross(a['P'][f[:,1]]-a['P'][f[:,0]],a['P'][f[:,2]]-a['P'][f[:,0]]),axis=1)>1e-7;F.append(f[q]+o);o+=len(a['P'])
        parts.append(dict(name=f'{n}_{m}',mat=f'{n}_{m}',box=box,pos=g(np.vstack(P)),nrm=g(np.vstack(N)),col=np.clip(np.vstack(K),0,1),idx=np.vstack(F),uv=np.vstack(T)))
glq.write(G+'models/sk_set.json',parts); print({p['name']:len(p['idx']) for p in parts})
B={**pickle.load(open(W+'banks.pkl','rb')),**pickle.load(open(W+'more.pkl','rb'))}; TOP={}
from scipy.ndimage import gaussian_filter as GF, median_filter as MF, grey_closing as GC
for k in [k for k in B if k[1:]=='T']:      # the tops: their lumps shaded by the same low sun, and their heights for the ground he stands on
    a=B[k]; q=a['im']; h=np.where(a['h']<-1.6,np.nan,a['h']); m=np.isnan(h); h=np.where(m,-1.6,h); hs=GF(MF(GC(h,(5,5)),5),1.1); gy,gx=np.gradient(hs*26); n=np.stack([-gx,-gy,np.ones_like(hs)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); sh=np.clip(n@np.array([.62,.34,.55]),0,1); cav=np.clip((hs-GF(hs,7))*2.6+.5,0,1); d=np.linspace(a['d0'],a['d1'],q.shape[0])[:,None]; lam=np.clip((sh-.20)/.55,0,1)
    q=q.copy(); q[...,0]=q[...,0]*(.25+.75*lam)*(.55+.45*cav); q[...,1]=.40+.60*cav*(.5+.5*n[...,2]); q[...,2]=np.clip(q[...,2]*.5*lam*cav,0,1); a['im']=q[::-1]
    wk=(np.abs(d[:,0])<.7); fl=hs[wk]; off=np.median(fl[fl>-.5]); w=np.clip((1.45-np.abs(d-.15))/.75,0,1); w=w*w*(3-2*w); g_=np.clip(hs-off,-1.4,.5); g_=g_*(1-w)+np.clip(g_,-.10,.05)*.5*w; X=np.linspace(0,q.shape[1]-1,int(round((a['x1']-a['x0'])*4))+1); Y=np.linspace(0,q.shape[0]-1,27); from scipy.ndimage import map_coordinates as MC; G_=MC(g_,np.meshgrid(Y,X,indexing='ij'),order=1); TOP[k[0]]=dict(nx=len(X),ny=len(Y),x0=round(a['x0'],3),x1=round(a['x1'],3),d0=round(a['d0'],3),d1=round(a['d1'],3),top=a['top'],h=[int(round(v*100)) for v in G_.ravel()]); a['u0'],a['u1']=a['d0'],a['d1']; pk=rectpack.newPacker(rotation=False); im={}
for k,a in B.items():
    q=a['im']; m=q[...,3]>.012; ys,xs=np.where(m); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; (y0,y1,x0,x1)=(0,q.shape[0],0,q.shape[1]) if k[1:]=='T' or k=='twist' else (y0,y1,x0,x1); sx=(a['x1']-a['x0'])/q.shape[1]; sy=(a['u1']-a['u0'])/q.shape[0]; im[k]=(q[y0:y1,x0:x1],a['x0']+x0*sx,a['x0']+x1*sx,a['u1']-y1*sy,a['u1']-y0*sy); pk.add_rect(x1-x0+8,y1-y0+8,k)
for H in(1800,2048): pk.add_bin(2048,H)
for _ in range(3): pk.add_bin(2048,2048)
pk.pack(); R={}; used={}; sh={}
for b,x,y,w,h,k in pk.rect_list(): used[b]=max(used.get(b,0),y+h)
assert len(pk.rect_list())==len(im)
for b in used: used[b]=int(np.ceil(used[b]/4)*4); sh[b]=np.zeros((used[b],2048,4),np.float32)
for b,x,y,w,h,k in pk.rect_list():
    q,X0,X1,U0,U1=im[k]; sh[b][y+4:y+4+q.shape[0],x+4:x+4+q.shape[1]]=q
    if k=='twist': sh[b][y:y+4,x+4:x+4+q.shape[1]]=q[-4:]; sh[b][y+4+q.shape[0]:y+8+q.shape[0],x+4:x+4+q.shape[1]]=q[:4]
    R[k]=[b,round((x+4)/2048,6),round((y+4)/used[b],6),round(q.shape[1]/2048,6),round(q.shape[0]/used[b],6),*[round(float(v),3) for v in(X0,X1,U0,U1)]]
e=lambda i,q,f='.webp':'data:image/webp;base64,'+base64.b64encode(cv2.imencode('.webp',i,[cv2.IMWRITE_WEBP_QUALITY,q])[1].tobytes()).decode(); S=[]
for b in sorted(sh): 
    q=np.clip(sh[b],0,1); a=q[...,3:]; c=q[...,:3]; f=c.copy()
    for s in(3,9,27): bl=cv2.GaussianBlur(c*a,(0,0),s)/np.maximum(cv2.GaussianBlur(a[...,0],(0,0),s)[...,None],1e-4); w=np.clip(cv2.GaussianBlur(a[...,0],(0,0),s)*40,0,1)[...,None]; f=f if s>3 and False else np.where(a>.03,c,f*(1-w)+bl*w if s==3 else np.where(a+cv2.GaussianBlur(a[...,0],(0,0),3)[...,None]>.02,f,bl))
    o=np.dstack([f[...,2],f[...,1],f[...,0],q[...,3]]); S.append(e((np.clip(o,0,1)*255).astype(np.uint8),80)); print('sheet',b,o.shape,len(S[-1])//1024,'KB')
# fine billows for close up, made to repeat
from banks import tile_noise
r_=np.random.default_rng(9); n_=512; ky,kx=np.meshgrid(np.fft.fftfreq(n_)*n_,np.fft.fftfreq(n_)*n_,indexing='ij'); K_=np.hypot(ky,kx)
def tn(a,b,p): f=np.fft.fft2(r_.normal(0,1,(n_,n_)))*np.where((K_<a)|(K_>b),0,np.maximum(K_,1)**-p); z=np.real(np.fft.ifft2(f)); return z/z.std()
bil=1-np.abs(tn(5,26,1.2)+.35*tn(20,70,1.2)); fin=1-np.abs(tn(18,120,1.1)); o=lambda z:np.clip(128+(z-z.mean())/z.std()*46,0,255); DET=np.dstack([o(tn(3,40,1.9)),o(fin),o(bil)]).astype(np.uint8)
# ---- his sky: two photographs of one evening. The gold one for the start; the blue one comes on as he climbs
a=cv2.imread(U+'44d986db-image.jpg')[:1004]; a=cv2.fastNlMeansDenoisingColored(a,None,4,7,5,15)[:,:1600]; a=cv2.resize(a,(1600,1004))
b=cv2.imread(U+'f7491505-image.jpg'); k=2576/2212; b=b[:int(1000*k),:int(2095*k)]; b=cv2.resize(b,None,fx=1004/b.shape[0],fy=1004/b.shape[0],interpolation=cv2.INTER_AREA); b=cv2.fastNlMeansDenoisingColored(b,None,4,7,5,15).astype(np.float32); h,w=b.shape[:2]; y0=int(.755*h); row=cv2.GaussianBlur(b[y0-60:y0].mean(0)[None],(0,0),sigmaX=60,sigmaY=.1); gold=np.array([150,190,222],np.float32); low=np.array([150,142,148],np.float32)
for y in range(y0-50,h): t=np.clip((y-(y0-50))/50,0,1); t=t*t*(3-2*t); v=(y-y0)/(h-y0); fill=row[0]*(1-max(v,0))+low*max(v,0); b[y]=b[y]*(1-t)+fill*t
b=np.clip(b,0,255).astype(np.uint8); cv2.imwrite('/tmp/sk.png',np.hstack([a,b])); print('sky',a.shape,b.shape)
open(G+'data_sk.js','w').write('window.SKYD='+json.dumps(dict(sheets=S,rect=R,skyA=e(a,88),skyB=e(b,88),top=TOP,det=e(DET,82)),separators=(',',':'))+';\n'); [print(f,len(gzip.compress(open(G+f,'rb').read(),9))//1024,'KB gz') for f in('models/sk_set.json','data_sk.js')]
