"""surfaces cut from Eric's own night photos (python3 tex.py) -> np/tx_*.png; then data_np.js"""
import cv2,numpy as np,sys,base64,json; sys.argv=['x']; R='/home/claude/work/np/ref/'; O='/home/claude/work/np/'
src=open('/home/claude/super-fungo/tools/cactus/tex.py').read(); exec(src[src.index('def flat('):src.index('def save(')]); sys.path.insert(0,'.'); import pics
A=cv2.imread(R+'b829797e-image.jpg').astype(np.float32); B=cv2.imread(R+'7fe00f1a-image.jpg').astype(np.float32); K=cv2.imread(R+'be259975-image.jpg').astype(np.float32); print(A.shape,B.shape,K.shape); sc=A.shape[1]/2212; cut=lambda q,y0,y1,x0,x1:q[int(y0*sc):int(y1*sc),int(x0*sc):int(x1*sc)]; Z=lambda q,k,ky=None:cv2.resize(q,None,fx=k,fy=ky or k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC)
g=lambda q:np.repeat(q.mean(2,keepdims=True)/q.mean()*128,3,2); dn=lambda q:cv2.fastNlMeansDenoisingColored(np.clip(q,0,255).astype(np.uint8),None,5,8,5,15).astype(np.float32); X={}
def b(q,ql): return 'data:image/webp;base64,'+base64.b64encode(cv2.imencode('.webp',np.clip(q,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,ql])[1].tobytes()).decode()
def keep(n,q,ql=74): cv2.imwrite(O+'tx_'+n+'.png',np.clip(q,0,255).astype(np.uint8)); X[n]=b(q,ql); print(n,len(X[n])//1024,q.mean((0,1))[::-1].round(),q.std().round())
keep('conc',g(quilt(flat(Z(dn(cut(A,1085,1340,640,1560)),.9,1.25),60,.7),512,170,50,1)))      # the hot tub's wall: runs and stains
keep('deck',g(quilt(flat(Z(cut(A,1385,1560,420,1500),1.0,2.0),26,.92),512,200,60,2)))      # damp patches on the slabs
keep('hedge',quilt(flat(Z(dn(cut(A,60,620,60,820)),1.0),60,.8),512,160,50,3),80)
keep('fence',quilt(flat(Z(cut(A,190,360,1180,1830),1.3,2.6),70,.6),512,210,70,4),78)
keep('stucco',g(quilt(flat(Z(cut(B,440,560,180,640),1.6,2.6),30,.9),512,150,40,5)),60)
n=256; y,x=np.mgrid[0:n,0:n]; c=32; i=(x//c+y//c)%2; u=np.where(i==0,x%c,y%c)/c; v=np.where(i==0,y%c,x%c)/c; w=110+70*np.sin(np.pi*np.clip((v-.06)/.88,0,1))**.6*(.55+.45*np.sin(np.pi*u))-60*((v<.07)|(v>.93)); w+=10*np.sin(v*np.pi*8); keep('wick',np.repeat((w*128/w.mean())[...,None],3,2),70)
at=(pics.atlas()[...,::-1]*255); cv2.imwrite(O+'atlas.png',at.astype(np.uint8)); X['atlas']=b(at,86)
# the sign on his fence
q=np.zeros((300,400,3),np.uint8); q[:]=(40,205,245); q[:78]=(20,20,20); f=cv2.FONT_HERSHEY_DUPLEX
def tx(t,y,s,c,th=3,x=None): (w_,h_),_=cv2.getTextSize(t,f,s,th); cv2.putText(q,t,(int((400-w_)/2) if x is None else x,y),f,s,c,th,cv2.LINE_AA)
tx('CAUTION',62,2.1,(40,205,245),6); tx('SHALLOW',132,1.5,(15,15,15),4,18); tx('WATER',190,1.5,(15,15,15),4,18); tx('NO DIVING',264,1.5,(15,15,15),4,18); cv2.circle(q,(325,160),44,(15,15,15),7,cv2.LINE_AA); cv2.line(q,(294,129),(356,191),(15,15,15),7,cv2.LINE_AA); cv2.circle(q,(312,146),7,(15,15,15),-1,cv2.LINE_AA); cv2.line(q,(316,152),(336,176),(15,15,15),8,cv2.LINE_AA); cv2.rectangle(q,(3,3),(396,296),(20,20,20),6); X['sign']=b(q,80)
def sprigs(n=512):
    im=np.zeros((n*2,n*2,4),np.float32); rg=np.random.default_rng(11)
    for cell in range(4):
        A=np.zeros((n,n,4),np.float32); yy,xx=np.mgrid[0:n,0:n].astype(np.float32); L_=[]
        for tw in range(3):
            a0=np.pi/2+(tw-1)*.62+rg.uniform(-.15,.15); p=np.array([n/2+rg.uniform(-20,20),n*.93]); 
            for k in range(9):
                a0+=rg.uniform(-.12,.12); p=p+np.array([np.cos(a0),-np.sin(a0)])*n*.078; L_.append((p.copy(),a0+(1 if k%2 else -1)*rg.uniform(.5,1.05),n*rg.uniform(.085,.125)*(1-.035*k),k))
        for p,a,l,k in sorted(L_,key=lambda q:q[3]+rg.uniform(-3,3)):
            c=p+np.array([np.cos(a),-np.sin(a)])*l*.9; u=((xx-c[0])*np.cos(a)-(yy-c[1])*np.sin(a))/l; v=((xx-c[0])*np.sin(a)+(yy-c[1])*np.cos(a))/l; u=np.clip(u,-1.2,1.2); w=.47*np.sqrt(np.clip(1-u*u,0,1))*(1-.22*u); m=np.clip((w-np.abs(v))*l/1.6+.5,0,1)*(np.abs(u)<1); sh=.72+.30*np.clip(v/np.maximum(w,.01),-1,1)*(1 if rg.random()<.5 else -1)+.10*np.sin(u*9+np.abs(v)*16); rib=np.exp(-(v/.035)**2)*.30; edge=np.clip(1-(w-np.abs(v))/.06,0,1)*.18; b=rg.uniform(.62,1.08); base=np.array([.16,.40,.24]) if rg.random()<.75 else np.array([.20,.52,.38]); col=(base*b)[None,None]*(sh+rib-edge)[...,None]+rib[...,None]*np.array([.10,.20,.14]); hl=np.exp(-((v-.16)/.10)**2-((u+.1)/.5)**2)*.12; col=col+hl[...,None]; A[...,:3]=A[...,:3]*(1-m[...,None])+col*m[...,None]; A[...,3]=np.maximum(A[...,3],m)
        y0,x0=(cell//2)*n,(cell%2)*n; im[y0:y0+n,x0:x0+n]=A
    a=im[...,3:]; bl=im[...,:3]*a; f=cv2.GaussianBlur(a[...,0],(0,0),9)[...,None]; im[...,:3]=np.where(a>.5,im[...,:3],cv2.GaussianBlur(bl,(0,0),9)/np.maximum(f,1e-3)); return cv2.resize(np.clip(im*255,0,255),(768,768),interpolation=cv2.INTER_AREA)
q=sprigs(); cv2.imwrite(O+'sprig.png',q.astype(np.uint8)); X['sprig']=b(q,84)
# the evening: clouds of the desert level's sky in the color of his photo 5, its mountains gone dark, the town's lights at their foot
sk=cv2.imread('/home/claude/work/ct/ct_sky.webp').astype(np.float32)/255; mt=cv2.imread('/home/claude/work/ct/ct_mtn.webp',-1).astype(np.float32)/255; print('mtn',mt.shape,'sky',sk.shape); W_,H_=2048,760
q=cv2.resize(sk[:int(sk.shape[0]*.90)],(W_,H_),interpolation=cv2.INTER_AREA); l=q.mean(2); base=cv2.GaussianBlur(l,(0,0),90); cl=np.clip((q[...,2]-q[...,0]*.45)*1.25,0,1); y=np.linspace(0,1,H_)[:,None]; lo=np.array([.115,.10,.20])[None,None]*(1-y[...,None])+np.array([.36,.30,.46])[None,None]*y[...,None]; hi=np.array([.33,.29,.45])[None,None]*(1-y[...,None])+np.array([.72,.60,.72])[None,None]*y[...,None]; c=cl[...,None]; im=lo*(1-c)+hi*c; glow=np.exp(-((1-y)/.16)**2)[...,None]*np.array([.30,.14,.10]); im=im+glow*(.5+.5*c)
a=mt[...,3] if mt.shape[2]>3 else np.ones(mt.shape[:2]); mh=int(W_*mt.shape[0]/mt.shape[1]); m=cv2.resize(mt,(W_,mh),interpolation=cv2.INTER_AREA); al=m[...,3:4] if mt.shape[2]>3 else None
rows=np.flatnonzero((m[...,3]>.5).mean(1)>.97) if al is not None else [0]; bot=mh-int(mh*.06); off=H_-bot; full=np.zeros((H_,W_,4),np.float32); y0=max(0,off); src=m[max(0,-off):bot]; full[y0:y0+len(src)]=src; fa=full[...,3:4]; r=full[...,:3].mean(2,keepdims=True); mc=np.array([.095,.080,.155])+r*np.array([.16,.13,.20]); hz=np.clip((np.linspace(0,1,H_)[:,None,None]-.80)/.2,0,1); mc=mc*(1-.35*hz)+np.array([.26,.20,.31])*.35*hz; im=im*(1-fa)+mc*fa
rg=np.random.default_rng(5)
for i in range(420):
    x=int(rg.uniform(0,W_)); yy=int(H_-6-abs(rg.normal(0,26))); k=rg.uniform(.25,1.); col=np.array([(1.,.72,.38),(1.,.88,.66),(.75,.9,1.),(1.,.5,.25)][int(rg.integers(4))]); im[yy:yy+2,x:x+(2 if k>.7 else 1)]=im[yy:yy+2,x:x+(2 if k>.7 else 1)]*(1-k)+col*k
g_=cv2.GaussianBlur(im.astype(np.float32),(0,0),1.1); im=np.where(np.arange(H_)[:,None,None]>H_-90,np.maximum(im,g_),im); im=np.clip(im[...,::-1]*255,0,255); cv2.imwrite(O+'back.png',im.astype(np.uint8)); X['back']=b(im,84)
open('/home/claude/super-fungo/data_np.js','w').write('window.NP_TEX='+json.dumps(X)+';'); print({k:len(v)//1024 for k,v in X.items()})
