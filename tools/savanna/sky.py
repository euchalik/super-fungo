"""the sky over the plain: late sun from the left, fair-weather cumulus with flat bases in ranks going away, blue hills. -> sav/back.webp, env.png"""
import sys; sys.path.insert(0,'/home/claude/super-fungo/tools/skypath'); sys.argv=['x']; import banks as B,numpy as np,cv2
B.LF=np.array([-.62,-.30,.72]); B.LF/=np.linalg.norm(B.LF); r=np.random.default_rng(6)
def cu(sd,w,h):
    r=np.random.default_rng(sd); S=[]; 
    for i in range(int(w*2.4)): x=r.uniform(-.5,.5)*w; k=(1-(2*x/w)**2)**.7; q=r.uniform(.5,1.05); S.append([x,r.normal(0,.5),q*.55,q])
    n=int(w*h*1.1)
    for i in range(n): x=r.normal(0,.20)*w; k=max(0,1-(2*x/w)**2); u=r.uniform(.1,1)**1.1*h*k*(.6+.4*np.sin(x*2.1+sd)**2); q=r.uniform(.55,1.15)*(1-.35*u/h); S.append([x,r.normal(0,.45),u+.4,q])
    S=B.boil(S,r,6,(.38,.66),.35); S=np.array(S); S[:,2]=np.maximum(S[:,2],S[:,3]*.62); im=B.shoot(S,0,46,.30,None,-99.,20); q=im['im']; z=im['u0']+(q.shape[0]-np.arange(q.shape[0])-.5)/46; q[...,3]*=np.clip((z-.05)/.35,0,1)[:,None]; return q
C=[cu(s,w,h) for s,w,h in ((1,9,4.2),(2,6.5,2.6),(3,11,3.4),(4,5,1.8),(5,8,5.0),(6,4,1.3))]
W,H=3072,1400; HZ=1150      # row of the horizon
y=np.arange(H)[:,None]; e=np.clip((HZ-y)/HZ,0,1); hx=np.array([1.00,.86,.62]); mid=np.array([.66,.76,.83]); up=np.array([.22,.42,.70]); k1=np.clip(e/.34,0,1)[...,None]**.8; k2=np.clip((e-.20)/.8,0,1)[...,None]**.85; im=(hx*(1-k1)+mid*k1)*(1-k2)+up*k2; im=np.repeat(im,W,1); x=np.arange(W)[None,:]/W; gl=np.exp(-((x-.16)/.22)**2)*np.exp(-(e/.5)**2); im=im+gl[...,None]*np.array([.16,.08,-.02])
ci=lambda s,a,b:(lambda q:(q-q.mean())/q.std())(cv2.GaussianBlur(np.tile(np.random.default_rng(s).normal(0,1,(H,W)).astype(np.float32),(1,3)),(0,0),sigmaX=a,sigmaY=b)[:,W:2*W])
cr=np.clip(.5*ci(1,90,9)+.35*ci(2,34,4)+.3*ci(3,150,26)-.35,0,2)*np.clip((1-np.abs(y/H-.30)/.32),0,1); im=im+(np.array([1.,.97,.92])-im)*np.clip(cr*.34,0,.5)[...,None]
def over(q,cx,by,w,hz):
    q=q.copy(); v=1-np.arange(q.shape[0])/q.shape[0]; q[...,0]*=(.45+.55*np.clip(v*3.2,0,1))[:,None]; q[...,1]*=(.66+.34*np.clip(v*3.2,0,1))[:,None]
    h=int(q.shape[0]*w/q.shape[1]); w=int(w); q=cv2.resize(q,(w,h),interpolation=cv2.INTER_AREA); R,G,Bb,a=[q[...,i:i+1] for i in range(4)]; c=np.array([.60,.66,.78])*(.66+.50*G)+np.array([.74,.60,.42])*R*.90+np.array([1.,.82,.50])*Bb*.18; m=c.max(-1,keepdims=True); c=np.where(m>.85,c*(.85+.15*(1-np.exp(-(m-.85)*2.5)))/np.maximum(m,.01),c); c=c*(1-hz)+np.array([.93,.86,.74])*hz; x0=int(cx-w/2); y0=int(by-h)
    for j0 in(-W,0,W):
        X0=x0+j0; a0,a1=max(0,X0),min(W,X0+w); b0,b1=max(0,y0),min(H,y0+h)
        if a1<=a0 or b1<=b0: continue
        s=np.s_[b0-y0:b1-y0,a0-X0:a1-X0]; A=a[s]*(1-hz*.35); im[b0:b1,a0:a1]=im[b0:b1,a0:a1]*(1-A)+c[s]*A
for by,w0,n,hz in ((1095,110,20,.62),(1055,180,13,.48),(985,290,8,.32),(850,470,5,.16),(600,700,4,.05),(300,900,2,.0)):
    for i in range(n): over(C[int(r.integers(6))][:,::(1 if r.uniform()<.5 else 1)],(i+r.uniform(.1,.9))*W/n,by+r.uniform(-.02,.02)*by,w0*r.uniform(.6,1.25),hz)
for k,(a,c,sd) in enumerate(((46,(.66,.70,.76),1),(28,(.60,.62,.62),2),(9,(.80,.74,.58),3))):      # hills: a long escarpment, and the plain running out to it
    xx=np.arange(W)/W*2*np.pi; rr=np.random.default_rng(sd); h=sum(rr.uniform(.3,1)/j**.9*np.sin(j*xx+rr.uniform(0,6)) for j in range(1,26)); h=(h-h.min())/(h.max()-h.min()); h=HZ+6-a*(.25+.75*h); m=np.clip(y-h[None],0,1)[...,None]; im=im*(1-m)+np.array(c)*m
g=np.clip((y-HZ)/250,0,1)[...,None]; im[HZ:]=(np.array([.885,.815,.66])*(1-g)+np.array([.86,.77,.58])*g)[HZ:]
out=np.clip(im,0,1)[...,::-1]*255; cv2.imwrite('/home/claude/work/sav/back.webp',out.astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,86]); env=cv2.resize(out[200:1180],(1024,256),interpolation=cv2.INTER_AREA); cv2.imwrite('/home/claude/work/sav/env.png',env.astype(np.uint8)); cv2.imwrite('/tmp/back.jpg',cv2.resize(out,(1536,700)))
