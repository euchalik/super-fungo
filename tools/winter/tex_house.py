"""(v1204, Eric: "They look vector. That's shit") tiling textures for the street's houses, so they read as painted wood, brick and
fieldstone, not flat colour: tx_hwood (painted boards: grain, brush streaks, paint worn at the edges, dirt in the low lap),
tx_hbrick (running bond, each brick its own tone, sunk mortar), tx_hstone (fieldstone, rounded stones in grey mortar).
Mostly brightness, so each part's own colour (vertex colour) shows through."""
import numpy as np, cv2, os
OUT='/home/claude/super-fungo/models'; R=np.random.default_rng(5); N=512
def tnoise(n, s, oct=4):
    acc=np.zeros((n,n)); a=1.0; tot=0
    for o in range(oct):
        k=s*2**o; g=R.random((k,k)); g=np.tile(g,(1,1)); up=cv2.resize(np.tile(g,(3,3)).astype(np.float32),(n*3,n*3),interpolation=cv2.INTER_CUBIC)[n:2*n,n:2*n]
        acc+=up*a; tot+=a; a*=0.5
    return acc/tot
# --- painted wood: horizontal grain streaks, brush strokes, worn paint flecks
y=np.arange(N)[:,None]; x=np.arange(N)[None,:]
grain=tnoise(N,4)*0.5+0.5*np.sin((y + 18*tnoise(N,3))*0.9)*0.5
streak=cv2.blur(R.random((N,N)).astype(np.float32),(61,1))
wear=(tnoise(N,40,3)>0.74).astype(np.float32); wear=cv2.GaussianBlur(wear,(0,0),0.8)
fine=cv2.blur(R.random((N,N)).astype(np.float32),(25,1)); wood=0.84+0.10*(grain-0.5)+0.16*(streak-0.5)+0.12*(fine-0.5)-0.07*wear+0.06*(tnoise(N,32,2)-0.5)
cv2.imwrite(os.path.join(OUT,'wn_tx_hwood.jpg'),(np.clip(np.dstack([wood,wood,wood]),0,1)*255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,88])
# --- brick: 8 courses, running bond; colour baked in
img=np.zeros((N,N,3),np.float32); bh=N//8; bw=N//4
for r in range(8):
    off=(bw//2)*(r%2)
    for c in range(-1,5):
        x0=c*bw+off; tone=np.array([0.62,0.27,0.18])*(0.75+0.45*R.random())+np.array([0.04,0.02,0.0])*R.random()
        img[r*bh+3:(r+1)*bh-3, max(0,x0+3):min(N,x0+bw-3)]=tone
mort=(img.sum(2)==0); img[mort]=[0.55,0.53,0.50]
img*= (0.85+0.3*tnoise(N,24,3))[...,None]
cv2.imwrite(os.path.join(OUT,'wn_tx_hbrick.jpg'),(np.clip(img[...,::-1],0,1)*255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,88])
# --- fieldstone: voronoi stones (tiling), each rounded with its own grey/brown
pts=R.random((36,2))*N; P=np.concatenate([pts+np.array([dx,dy])*N for dx in (-1,0,1) for dy in (-1,0,1)])
yy,xx=np.mgrid[0:N,0:N]; d=np.full((N,N),1e9); d2=np.full((N,N),1e9); idx=np.zeros((N,N),int)
for i,(px,py) in enumerate(P):
    dd=np.hypot(xx-px,yy-py); m=dd<d; d2=np.where(m,d,np.minimum(d2,dd)); idx=np.where(m,i%36,idx); d=np.minimum(d,dd)
edge=np.clip((d2-d)/10,0,1); tones=np.array([[0.50,0.50,0.52],[0.45,0.42,0.40],[0.58,0.56,0.54],[0.40,0.41,0.45],[0.52,0.47,0.42]])[R.integers(0,5,36)]*(0.8+0.4*R.random((36,1)))
st=tones[idx]*(0.55+0.45*np.sqrt(edge))[...,None]*(0.85+0.3*tnoise(N,20,3))[...,None]
st=np.where((edge<0.12)[...,None], np.array([0.30,0.30,0.31]), st)
cv2.imwrite(os.path.join(OUT,'wn_tx_hstone.jpg'),(np.clip(st[...,::-1],0,1)*255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,88])
print('ok')
