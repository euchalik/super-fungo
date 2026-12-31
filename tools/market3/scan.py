"""Turntable photos of real fruit (Fruits-360 original size, Mihai Oltean, CC BY-SA 4.0) -> unwrapped skins.
Each frame gives the strip down its middle; the strips side by side are the skin all the way round.
The light of the photo is taken out (a wide blur of its brightness divided away)."""
import glob, cv2, re, sys, os, numpy as np
SRC='/home/claude/work/mk/ref/f360'; OUT='/home/claude/work/mk/scan'
def frames(f, r=0):
    return sorted(glob.glob('%s/*/%s/r%d_*.jpg'%(SRC,f,r)), key=lambda p:int(re.search(r'_(\d+)\.jpg',p)[1]))
def unwrap(f, W=1024, H=512, r=0, lat0=.985, deshade=1.0, x_deshade=1.0):
    fs=frames(f,r); n=len(fs); acc=np.zeros((H,W,3),np.float32); wt=np.zeros((H,W,1),np.float32)
    v=np.sin(np.linspace(-1,1,H)*np.pi/2*lat0)
    half=np.pi/12
    for k,p in enumerate(fs):
        i=cv2.imread(p).astype(np.float32); m=(i.min(2)<236).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9),np.uint8))
        nl,lab,st,_=cv2.connectedComponentsWithStats(m)
        if nl<2: continue
        b=1+np.argmax(st[1:,4]); m=(lab==b); rows=np.where(m.sum(1)>i.shape[1]*.14)[0]; y0,y1=rows[0],rows[-1]
        yy=(y0+y1)/2+v*(y1-y0)/2*.985
        xs=np.arange(i.shape[1]); w=m.sum(1).clip(1); cx=(m*xs).sum(1)/w; hw=w/2
        cx=cv2.GaussianBlur(cx.astype(np.float32).reshape(-1,1),(1,31),0).ravel(); hw=cv2.GaussianBlur(hw.astype(np.float32).reshape(-1,1),(1,31),0).ravel()
        cxi=np.interp(yy,np.arange(len(cx)),cx); hwi=np.interp(yy,np.arange(len(hw)),hw)
        c=k/n*W; span=half/(2*np.pi)*W; u=np.arange(int(c-span),int(c+span)+1); a=(u-c)/W*2*np.pi
        X=(cxi[:,None]+hwi[:,None]*np.sin(a)[None]).astype(np.float32); Y=np.repeat(yy[:,None],len(u),1).astype(np.float32)
        s=cv2.remap(i,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); w_=np.clip(1-np.abs(a)/half,0,1)[None,:,None]**6
        acc[:,u%W]+=s*w_; wt[:,u%W]+=w_
    t=acc/np.maximum(wt,1e-4)
    L=t.max(2)+4; big=cv2.copyMakeBorder(L,H,H,W//2,W//2,cv2.BORDER_REFLECT); big[:, :W//2]=0; 
    big=np.concatenate([L[:,-W//2:],L,L[:,:W//2]],1); big=np.concatenate([big[::-1],big,big[::-1]],0)
    lo=cv2.GaussianBlur(big,(0,0),H/7)[H:2*H,W//2:W//2+W]; row=lo.mean(1,keepdims=True)
    g=lo.mean()/lo; t=t*(1+(g-1)*deshade)[...,None]
    return np.clip(t,0,255).astype(np.uint8)
if __name__=='__main__':
    for f in sys.argv[1:]: cv2.imwrite('%s/%s.png'%(OUT,f.replace(' ','_')),unwrap(f)); print(f)
