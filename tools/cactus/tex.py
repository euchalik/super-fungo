"""close-up surfaces (python3 tex.py): granite, sand and dry grass quilted out of his own two photos; agave leaf, bark and pad painted. -> ct/tx_*.png"""
import cv2,numpy as np
O='/home/claude/work/ct/'; A=cv2.imread('/mnt/user-data/uploads/981b74ea-image.jpg').astype(np.float32); B=cv2.imread('/mnt/user-data/uploads/cb965909-image.jpg').astype(np.float32)
def flat(q,s,k=.85): lo=cv2.GaussianBlur(q,(0,0),s,borderType=cv2.BORDER_REFLECT); return np.clip(q*(1-k)+(q/np.maximum(lo,8)*lo.mean((0,1)))*k,0,255)
def quilt(src,N=512,b=64,ov=20,sd=0,tries=260):      # patches laid edge over edge, cut along the seam that shows least; wraps both ways
    r=np.random.default_rng(sd); st=b-ov; n=N//st+(N%st>0); st=N//n; b=st+ov; W=np.zeros((N+b,N+b,3),np.float32); done=np.zeros((N+b,N+b),bool); H,V=src.shape[:2]
    def cut(e): # least-cost path down
        c=e.copy()
        for i in range(1,len(c)): c[i]+=np.minimum(c[i-1],np.minimum(np.r_[1e9,c[i-1][:-1]],np.r_[c[i-1][1:],1e9]))
        p=np.zeros(len(c),int); p[-1]=c[-1].argmin()
        for i in range(len(c)-2,-1,-1): j=p[i+1]; lo=max(0,j-1); p[i]=lo+c[i][lo:j+2].argmin()
        return p
    for i in range(n):
        for j in range(n):
            y,x=i*st,j*st; t=W[y:y+b,x:x+b]; m=done[y:y+b,x:x+b]; best=None
            for _ in range(tries):
                a,c=r.integers(0,H-b),r.integers(0,V-b); q=src[a:a+b,c:c+b]; e=((q-t)**2).sum(2)*m; s=e.sum()
                if best is None or s<best[0]: best=(s,q,e)
            _,q,e=best; k=np.ones((b,b),np.float32)
            if j: p=cut(e[:,:ov]); k[np.arange(b)[:,None]*0+np.arange(b)[:,None],np.arange(b)[None]]=k*(np.arange(b)[None]>=p[:,None])
            if i: p=cut(e[:ov].T); k*=(np.arange(b)[:,None]>=p[None])
            if j==n-1: p=cut(e[:,-ov:][:,::-1]); k*=np.where(done[y:y+b,x+b-1:x+b],np.arange(b)[::-1][None]>=p[:,None],1)
            if i==n-1: p=cut(e[-ov:].T[:,::-1]); k*=np.where(done[y+b-1:y+b,x:x+b],np.arange(b)[::-1][:,None]>=p[None],1)
            k=np.where(m,cv2.GaussianBlur(k.astype(np.float32),(0,0),1.6),1)[...,None]; W[y:y+b,x:x+b]=t*(1-k)+q*k; done[y:y+b,x:x+b]=True
            if j==0: W[y:y+b,N:N+ov]=W[y:y+b,:ov]; done[y:y+b,N:N+ov]=True
            if i==0: W[N:N+ov,x:x+b]=W[:ov,x:x+b]; done[N:N+ov,x:x+b]=True
    return W[:N,:N]
def save(n,q): cv2.imwrite(O+'tx_'+n+'.png',np.clip(q,0,255).astype(np.uint8))
rel=lambda q,g=1.: q/np.maximum(q.mean((0,1)),1)*128*g       # kept as a tone round middle gray: the color is laid on in the model
gray=lambda q,k,lo=30:(lambda g:np.maximum(q*(1-k)+g*k,lo+.4*(np.minimum(q,lo)-lo)))(q.mean(2,keepdims=True))
R1=flat(B[1650:1800,1960:2360],26); save('rock',gray(rel(quilt(cv2.resize(R1,None,fx=1.5,fy=1.5,interpolation=cv2.INTER_CUBIC),512,120,34,1)),.7))
S1=flat(cv2.resize(A[1440:1700,1900:2560],None,fx=1.,fy=1.7,interpolation=cv2.INTER_CUBIC),24); save('sand',gray(rel(quilt(S1,512,130,36,2)),.8,88))
G1=flat(cv2.resize(A[1330:1520,260:1500],None,fx=.9,fy=1.9,interpolation=cv2.INTER_CUBIC),40,.8); save('scrub',quilt(G1,512,130,36,3))
print('photo mean sand',A[1500:1650,2000:2500].mean((0,1))[::-1],'scrub',A[1330:1520,260:1500].mean((0,1))[::-1],'rock',B[1650:1800,1960:2360].mean((0,1))[::-1],'grass',B[1230:1330,1300:1500].mean((0,1))[::-1])
r=np.random.default_rng(5); n=lambda h,w,sx,sy,s=0:(lambda q:(q-q.mean())/q.std())(cv2.GaussianBlur(np.tile(np.random.default_rng(s).normal(0,1,(h,w)).astype(np.float32),(3,3)),(0,0),sigmaX=sx,sigmaY=sy)[h:2*h,w:2*w])
# agave blade: u across, v heart -> tip. A chalky blue-gray bloom, rubbed through in places, the ghost of the next leaf's teeth pressed in, a horny brown edge
H,W=1024,256; u=np.linspace(0,1,W)[None]; v=np.linspace(0,1,H)[:,None]; e=1-abs(u*2-1); bl=.5+.5*np.tanh(n(H,W,14,46,1)*.9); fi=n(H,W,.8,60,2); sp=n(H,W,1.6,2.4,3); band=np.sin(v*34+1.5*np.sin(u*3)+n(H,W,60,30,9)*.8)
C=np.array([112,140,116.])*(1-bl[...,None])+np.array([158,176,160.])*bl[...,None]; C*=(1+.035*fi+.03*band)[...,None]
for k,o in ((.62,0.),(.40,.07)):      # imprints: two pale lines of teeth marks
    for sd in(-1,1):
        x0=.5+sd*k*.5*(1-v*.55); z=(v*22+o*9)%1; pr=np.exp(-((u-x0-sd*.035*np.maximum(0,1-abs(z-.5)*5))/.010)**2)*np.clip((v-.06)*8,0,1)*np.clip((.86-v)*6,0,1); C=C*(1-.30*pr[...,None])+np.array([190,204,186.])*.30*pr[...,None]
sc=np.clip(sp-1.9,0,1); C=C*(1-.7*sc[...,None])+np.array([92,112,128.])*.7*sc[...,None]*1.0        # corky flecks
wh=np.exp(-v/.05)[...,None]; C=C*(1-.8*wh)+np.array([176,214,206.])*.8*wh; ed=np.exp(-e/.035)[...,None]; C=C*(1-.75*ed)+np.array([58,84,112.])*.75*ed; tp=np.clip((v-.93)/.05,0,1)[...,None]; C=C*(1-tp)+np.array([34,44,62.])*tp; save('agave',C)
b=n(512,512,2.2,26,11)*.6+n(512,512,.9,9,12)*.5; cr=np.clip(-n(512,512,1.6,34,13)-1.0,0,1.5); save('bark',np.repeat((128+22*b-60*cr)[...,None],3,2)); p=n(512,512,1.2,1.2,14)*.5+n(512,512,7,7,15)*.7; save('skin',np.repeat((128+9*p)[...,None],3,2))
sh=[cv2.imread(O+'tx_'+k+'.png') for k in('rock','sand','scrub','bark','skin')]; cv2.imwrite('/tmp/tx.jpg',np.hstack([np.tile(x,(2,1,1))[:1024,:512] for x in sh]+[cv2.imread(O+'tx_agave.png')]))
