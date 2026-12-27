# tileable surface pictures: handmade glazed tile, sponge skin, terry loops, leaf veins, bark, foam skin (RG = slope, B = shade)
import numpy as np,cv2
W='/home/claude/work/b2/'; rg=np.random.default_rng(3)
def pn(n,f,s,o=4):   # tileable noise
    r=np.random.default_rng(s); out=np.zeros((n,n),np.float32); a=1
    for k in range(o):
        g=r.normal(size=(f,f)).astype(np.float32); g=np.pad(g,2,mode='wrap'); q=cv2.resize(g,None,fx=n/f,fy=n/f,interpolation=cv2.INTER_CUBIC); c=int(2*n/f); out+=a*q[c:c+n,c:c+n]; a*=.5; f*=2
        if f>n//2: break
    return out/out.std()
def blur(a,s): k=int(s*4)|1; return cv2.GaussianBlur(np.pad(a,k,mode='wrap'),(0,0),s)[k:-k,k:-k]
def save(n,h,shade,amp,q=88):   # height -> slope + shade
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*amp; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*amp; e=lambda g:np.clip(127.5+127.5*g/np.sqrt(1+g*g),0,255); cv2.imwrite(W+n+'.jpg',np.dstack([np.clip(shade*255,0,255),e(gy),e(gx)]).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,q])
N=1024
# TILE: 4 courses of 4 (each 5 x 2.5 tiles of the game); every one set a hair off, its glaze pooled and dimpled its own way
h=np.zeros((N,N),np.float32); sh=np.zeros((N,N),np.float32); y,x=np.mgrid[0:N,0:N].astype(np.float32); un=pn(N,5,1,3); fine=pn(N,60,2,2)
R=8;C=4; th,tw=N/R,N/C
for r in range(R):
    for c in range(-1,C+1):
        x0=c*tw+(tw/2 if r%2 else 0); y0=r*th; cc=c%C; q=np.random.default_rng(100+r*17+cc); lx=(x-x0-tw/2); ly=(y-y0-th/2); a=q.normal(0,.006); lx2=lx+ly*a; ly2=ly-lx*a; gw=4.6; ex=tw/2-gw-np.abs(lx2)+1.4*np.sin(y*.05+q.uniform(0,6)); ey=th/2-gw-np.abs(ly2)+1.2*np.sin(x*.035+q.uniform(0,6)); d=np.minimum(ex,ey); rr=11.; cx=np.minimum(ex,rr)-rr; cy=np.minimum(ey,rr)-rr; d=np.where((ex<rr)&(ey<rr),rr-np.hypot(cx,cy),d); m=d>0
        pil=np.clip(d/15,0,1); pil=1-(1-pil)**2.4; tilt=lx/tw*q.normal(0,.22)+ly/th*q.normal(0,.13); bow=.05*(1-(lx/tw*2)**2)
        h[m]=(pil*1.0+tilt+bow+.045*un+.010*fine)[m]; tone=q.normal(0,.022); warm=.965+tone
        sh[m]=(warm-.075*np.exp(-np.clip(d,0,99)/5)+.012*un-.02*np.clip(-tilt,0,1))[m]
        fl=q.random()
        if fl<.35:
            for _ in range(3): px,py=x0+q.uniform(.1,.9)*tw,y0+q.uniform(.15,.85)*th; sp=np.exp(-((x-px)**2+(y-py)**2)/q.uniform(2,7)); sh-=.10*sp*m
g=sh==0; gr=.80+.030*pn(N,120,5,2)+.02*pn(N,12,6,2); sh=np.where(g,gr,sh); h=np.where(g,-.10+.03*pn(N,100,7,2),h); save('t_tile',blur(h,1.6)*2.5,blur(sh,.6),1.0,90)
# SPONGE skin: pores of every size between thin walls
N=512; h=np.ones((N,N),np.float32)
for n_,r0,r1 in((90,9,20),(420,4,9),(2600,1.6,4.2)):
    for _ in range(n_):
        px,py=rg.uniform(0,N,2); r=rg.uniform(r0,r1); a=rg.uniform(0,3.14); e=rg.uniform(.7,1.35); s=int(r*1.6)+2; ys=np.arange(int(py)-s,int(py)+s+1); xs=np.arange(int(px)-s,int(px)+s+1); Y,X=np.meshgrid(ys,xs,indexing='ij'); u=((X-px)*np.cos(a)+(Y-py)*np.sin(a))/e; v=(-(X-px)*np.sin(a)+(Y-py)*np.cos(a))*e; d=np.hypot(u,v)/r; k=1-np.sqrt(np.clip(1-d*d,0,1))*min(1,r/9+.35); iy,ix=np.ix_(ys%N,xs%N); h[iy,ix]=np.minimum(h[iy,ix],k)
h=blur(h,.8)+.06*pn(N,40,8,3); sh=np.clip(.50+.50*h,0,1)*(1+.04*pn(N,6,9,2)); save('t_sponge',h*3.4,np.clip(sh,0,1),1)
# TERRY: twisted loops, packed, leaning every way
h=np.zeros((N,N),np.float32)
for _ in range(9000):
    px,py=rg.uniform(0,N,2); L=rg.uniform(6,10); w=rg.uniform(2.0,3.0); a=rg.normal(1.57,.75); s=13; ys=np.arange(int(py)-s,int(py)+s+1); xs=np.arange(int(px)-s,int(px)+s+1); Y,X=np.meshgrid(ys,xs,indexing='ij'); u=((X-px)*np.cos(a)+(Y-py)*np.sin(a)); v=(-(X-px)*np.sin(a)+(Y-py)*np.cos(a)); d=np.abs(np.hypot(u/L*w*1.9,v)-w*1.2)/w; k=np.sqrt(np.clip(1-d*d,0,1))*(.6+.4*rg.random())+.12*np.sin(u*1.6+v)*(d<1); iy,ix=np.ix_(ys%N,xs%N); h[iy,ix]=np.maximum(h[iy,ix]*.93,k)
save('t_terry',blur(h,.7)*3.0,np.clip(.52+.52*blur(h,.8),0,1),1)
# LEAF: u along the blade, v across (0..1); midrib, side veins leaving it at a slant and joining near the edge
H,Wd=512,1024; v,u=np.mgrid[0:H,0:Wd].astype(np.float32); u/=Wd; v=v/H*2-1; av=np.abs(v); ph=(u*30-av*2.6); vein=np.abs(ph-np.round(ph)); vn=np.exp(-(vein/.055)**2)*np.clip(1.05-av,0,1)**.5*np.clip(av/.05,0,1); ph2=(u*96-av*7.5); vf=np.exp(-((np.abs(ph2-np.round(ph2)))/.16)**2)*.25*np.clip(1-av,0,1); mr=np.exp(-(av/.022)**2); ed=np.exp(-((av-.955)/.012)**2)*.5; nz=np.array(cv2.resize(pn(512,14,11,4),(Wd,H))); hh=-(vn*.55+vf*.5)-.9*np.exp(-(av/.05)**2)+1.2*mr-ed*.6+.10*nz; sh=.86+.10*vn+.05*vf+.10*mr+.035*nz-.05*np.clip((av-.9)/.1,0,1); gx=np.gradient(hh,axis=1)*4; gy=np.gradient(hh,axis=0)*4; e=lambda g:np.clip(127.5+127.5*g/np.sqrt(1+g*g),0,255); cv2.imwrite(W+'t_leaf.jpg',np.dstack([np.clip(sh*255,0,255),e(gy),e(gx)]).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,86])
# FOAM skin (cut craft foam): fine closed cells; and bark
h=pn(N,130,21,2)*.35+pn(N,40,22,2)*.25; pts=rg.uniform(0,N,(1500,2)); hh=h.copy()
for px,py in pts: r=rg.uniform(1.2,2.8); s=5; ys=np.arange(int(py)-s,int(py)+s+1); xs=np.arange(int(px)-s,int(px)+s+1); Y,X=np.meshgrid(ys,xs,indexing='ij'); iy,ix=np.ix_(ys%N,xs%N); hh[iy,ix]-=1.6*np.exp(-((X-px)**2+(Y-py)**2)/r**2)
save('t_foam',blur(hh,.7)*.55,np.clip(.93+.05*blur(hh,.8),0,1),1)
h=blur(np.abs(pn(N,7,31,4)),1)*.9; yy=np.arange(N)[:,None]; h=h+.5*pn(N,24,32,3)+.8*np.exp(-((yy%128-64)/5.)**2); save('t_bark',h*1.4,np.clip(.80+.10*h,0,1),1)
import glob; k=[cv2.imread(f) for f in sorted(glob.glob(W+'t_*.jpg'))]; cv2.imwrite(W+'a.jpg',np.hstack([cv2.resize(i,(330,330)) for i in k]))
