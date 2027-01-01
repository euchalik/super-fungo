"""surfaces and sky for the oasis, all cut from Eric's own photos (python3 tex.py) -> po/tx_*.png, po_sky.webp"""
import cv2,numpy as np,sys; sys.argv=['x']; R='/home/claude/work/po/ref/'; O='/home/claude/work/po/'
src=open('/home/claude/super-fungo/tools/cactus/tex.py').read(); a=src.index('def flat('); b=src.index('def save('); exec(src[a:b])
im=lambda n:cv2.imread(R+n+'.jpg').astype(np.float32); Z=lambda q,k,ky=None:cv2.resize(q,None,fx=k,fy=ky or k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC)
def save(n,q): cv2.imwrite(O+'tx_'+n+'.png',np.clip(q,0,255).astype(np.uint8)); print(n,q.shape,q.mean((0,1))[::-1].round())
def tone(q,m,k=.8,g=1.12): f=q.mean((0,1)); return (q/np.maximum(f,1))**g*np.array(m)[::-1]*k+q*(1-k)
# the shaggy skirts: his grove, straight on
A=im('6434'); t1=flat(A[330:1000,1165:1400],34,.9); save('thatch',quilt(Z(t1,.92),512,190,60,3,60))
# the red rock: its bands turned to run along u
B=im('6446'); q=B[900:1560,1250:2150]; h,w=q.shape[:2]; M=cv2.getRotationMatrix2D((w/2,h/2),27,1.); q=cv2.warpAffine(q,M,(w,h),borderMode=cv2.BORDER_REFLECT)[150:510,60:800]; cv2.imwrite('/tmp/band.jpg',q); save('slab',quilt(flat(q[60:250,330:],90,.5),512,150,50,4,40))
# gray stream granite, dusty path, damp soil with litter, pebbly bed
C=im('6425'); g=im('6498'); D=im('6494'); E=im('6460'); F=im('6462'); G=im('6431')
cv2.imwrite('/tmp/a.jpg',np.hstack([cv2.resize(x,(420,420)) for x in (C[1540:1800,420:640],D[1150:1500,900:1450],E[1610,None] if 0 else E[1640:1900,1150:1750],F[1150:1500,250:900],G[1600:2000,350:700],D[1240:1420,1250:1600])]))
save('dust',tone(quilt(flat(Z(D[1130:1520,760:1500],.9,1.35),60),512,130,40,5,50),(150,128,102)))
save('soil',quilt(flat(Z(E[1640:1910,1000:1900],.85,1.2),60,.8),512,150,44,6,50))
save('litter',quilt(flat(Z(C[1440:1720,1180:1560],1.25,1.7),80,.7),512,190,60,7,60))
J=im('6493'); K=im('6490'); q=flat(K[1080:1300,2030:2500],40,.8); g_=quilt(Z(q,1.3),512,150,46,8,50); f=g_.mean(2,keepdims=True); f=f/f.mean()*128; save('rock',g_/g_.mean((0,1))*128*.35+f*.65)
# trunk: fine rings going round (made); wood grain for petioles
n=lambda sx,sy,s:(lambda q:(q-q.mean())/q.std())(cv2.GaussianBlur(np.tile(np.random.default_rng(s).normal(0,1,(512,512)).astype(np.float32),(3,3)),(0,0),sigmaX=sx,sigmaY=sy)[512:1024,512:1024])
b=.55*n(30,1.6,1)+.35*n(9,1.,2)+.3*n(1.1,14,3); cr=np.clip(-n(26,1.2,4)-1.1,0,1.4); save('ring',np.repeat((128+20*b-52*cr)[...,None],3,2))
# ---- his valley, whole: the sky carried up past the top of the picture
S=im('6480'); H0,W0=S.shape[:2]; top=S[:150][::-1]; top=cv2.GaussianBlur(top,(0,0),9); S=np.vstack([top,S[:1250]]); cv2.imwrite(O+'po_back.webp',np.clip(S*1.02,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,84]); print('back',S.shape)
# what the water mirrors: the grove's trunks and the bright gaps between them, softened (his photo across the stream)
q=np.hstack([C[:1000],im('6434')[:1000]]); q=cv2.resize(cv2.GaussianBlur(q,(0,0),9),(1024,256),interpolation=cv2.INTER_AREA); q=np.hstack([q,q[:,::-1]]); q=cv2.resize(q,(1024,256),interpolation=cv2.INTER_AREA); cv2.imwrite(O+'po_env.png',np.clip(q,0,255).astype(np.uint8))
