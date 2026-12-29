# packhi.py : baked groups (hi_<group>) -> models/pl_seat.json, pl_stuff.json : cleaned of grain (Intel's denoiser), toned like the rest of the cabin, as webp. (v1241)
import sys,json,os,base64,numpy as np,cv2,gzip; sys.path.insert(0,'/home/claude/super-fungo/tools/oak'); import glwq,oidn
W='/home/claude/work/pl/'; M='/home/claude/super-fungo/models/'
def dn(P):
    P=np.ascontiguousarray(P.astype(np.float32)); R=np.zeros_like(P); d=oidn.NewDevice(); oidn.CommitDevice(d); f=oidn.NewFilter(d,'RT'); oidn.SetSharedFilterImage(f,'color',P,oidn.FORMAT_FLOAT3,P.shape[1],P.shape[0]); oidn.SetSharedFilterImage(f,'output',R,oidn.FORMAT_FLOAT3,P.shape[1],P.shape[0])
    try: oidn.RawFunctions.oidnSetFilterBool(f,b'hdr',True)
    except Exception as e: print('hdr',e)
    oidn.CommitFilter(f); oidn.ExecuteFilter(f); print(oidn.GetDeviceError(d)); return R
def fill(P):                                # spots shut in under a fold came out black: they take the color of the cloth beside them
    l=P.max(2); k=np.ones((9,9),np.float32); ok=(l>.02).astype(np.float32); near=cv2.boxFilter(ok,-1,(61,61)); bad=(l>0)&(l<=.02)&(near>.35); w=cv2.GaussianBlur(ok,(0,0),14); s=cv2.GaussianBlur(P*ok[:,:,None],(0,0),14)/np.maximum(w,1e-4)[:,:,None]; Q=P.copy(); Q[bad]=s[bad]*.55; return Q
def deep(P):                                # one cloth all over: every black spot takes the color round it, however wide it is
    ok=(P.max(2)>.03).astype(np.float32); w=cv2.GaussianBlur(ok,(0,0),45); s=cv2.GaussianBlur(P*ok[:,:,None],(0,0),45)/np.maximum(w,1e-5)[:,:,None]; m=float(np.median(P[ok>0].max(1))); s=np.where(w[:,:,None]>.02,s,m*.8); Q=P.copy(); Q[ok==0]=s[ok==0]*.6; return Q
def only(P,g,name):                         # the same for one thing in a shared picture
    H=P.shape[0]; k=np.zeros((H,H),np.uint8)
    for q in np.load(W+f'hi_{g}.npy',allow_pickle=True):
        if q['name']!=name: continue
        for t in q['uv'][q['idx']]: cv2.fillPoly(k,[np.round(np.c_[t[:,0]*H,H-t[:,1]*H]).astype(np.int32)],1)
    k=cv2.dilate(k,np.ones((7,7),np.uint8))>0; B=P*k[:,:,None]; lit=B.max(2)>.09; m=np.median(P[lit],0); w=cv2.GaussianBlur(lit.astype(np.float32),(0,0),30); s=cv2.GaussianBlur(P*lit[:,:,None],(0,0),30)/np.maximum(w,1e-5)[:,:,None]; s=np.where(w[:,:,None]>.03,s,m*.8); a=np.clip(1-B.max(2)/.09,0,1)[:,:,None]*k[:,:,None]; return P*(1-a)+s*.62*a
def dim(C,g,name,k_):                       # one thing in a shared picture, darker: the headphones and the camera came out washed
    H=C.shape[0]; k=np.zeros((H,H),np.uint8)
    for q in np.load(W+f'hi_{g}.npy',allow_pickle=True):
        if q['name']==name:
            for t in q['uv'][q['idx']]: cv2.fillPoly(k,[np.round(np.c_[t[:,0]*H,H-t[:,1]*H]).astype(np.int32)],1)
    m=cv2.GaussianBlur(cv2.dilate(k,np.ones((5,5),np.uint8)).astype(np.float32),(0,0),.8)[:,:,None]; D_=C*k_*(.80+.28*C); return C*(1-m)+D_*m
def speck(C):                               # molded plastic is finely speckled; the denoiser wipes that off, so it goes back on after, on the pale plastic only
    r=np.random.default_rng(4); n=cv2.GaussianBlur(r.normal(size=C.shape[:2]).astype(np.float32),(0,0),.8); n/=n.std(); m=cv2.GaussianBlur(r.normal(size=C.shape[:2]).astype(np.float32),(0,0),2.2); m/=m.std(); hi=C.max(2); pale=np.clip((.16-(hi-C.min(2)))/.08,0,1)*np.clip((hi-.10)/.2,0,1); return C*(1+(.016*n+.012*m)*pale)[:,:,None]
def tm(x): x=np.maximum(0,x); y=x**(1/2.2); return np.where(y<.70,y,.70+.26*(1-np.exp(-(y-.70)/.26)))
EXP={'seat':2.05,'stuff':2.25,'hood':2.0,'aisle':1.9,'soft':2.25,'end':2.2,'cup':2.2,'roof':1.0,'lid':1.0}; Q={'seat':84,'stuff':86,'hood':88,'aisle':84,'soft':86,'end':90,'cup':92,'roof':88,'lid':84}
for g in sys.argv[1:]:
    P=np.load(W+f'hi_{g}_raw.npy'); P=fill(P) if g!='seat' else P; P=deep(P) if g=='hood' else P; P=only(P,g,'pillow') if g=='stuff' else P; hole=P.max(2)<=0; R=dn(np.minimum(P,6)); R=R*.8+np.minimum(P,6)*.2 if 0 else R; C=tm(np.maximum(R,np.array([.004,.005,.008]))*EXP[g]); C=speck(C) if g=='end' else C; C=dim(C,g,'gear',.62) if g=='aisle' else C; C=(C*255).clip(0,255).astype(np.uint8)[:,:,::-1]; f=W+f'hi_{g}.webp'; cv2.imwrite(f,C,[cv2.IMWRITE_WEBP_QUALITY,Q[g]]); cv2.imwrite(W+f'hi_{g}.jpg',C)
    parts=list(np.load(W+f'hi_{g}.npy',allow_pickle=True)); F=M+f'pl_{g}.json'; glwq.write(F,parts); j=json.load(open(F)); j['extras']=dict(res=int(C.shape[0]),tex='data:image/webp;base64,'+base64.b64encode(open(f,'rb').read()).decode()); json.dump(j,open(F,'w'),separators=(',',':')); d=open(F,'rb').read(); print(g,[(p['name'],len(p['idx'])) for p in parts],'tex KB',os.path.getsize(f)//1024,'gz KB',len(gzip.compress(d,9))//1024)
