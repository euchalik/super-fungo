"""fair-weather clouds over the sea, real volumes lit by a sun: density on a grid, light marched through it. -> work/bc/clouds.webp: 2 x 4 sheet; R direct sun, G sky light, B unused, A how solid"""
import numpy as np, cv2, math; from scipy.ndimage import gaussian_filter as GF, zoom
def fbm(sh,base,oc,sd):
    r=np.random.default_rng(sd); o=np.zeros(sh,np.float32); a=1.; t=0
    for k in range(oc): c=[max(2,int(math.ceil(q/(base/2**k)))+2) for q in sh]; g=r.normal(0,1,c).astype(np.float32); z=zoom(g,[(q+2)/ (d-1) if d>1 else 1 for q,d in zip(sh,c)],order=2)[:sh[0],:sh[1],:sh[2]]; z=np.pad(z,[(0,q-d) for q,d in zip(sh,z.shape)],mode='edge'); o+=a*z; t+=a*a; a*=.58
    return o/math.sqrt(t)
def cloud(sd,wide,tall):
    Z,X,Y=176,372,120; r=np.random.default_rng(sd); z,x,y=np.meshgrid(np.arange(Z),np.arange(X),np.arange(Y),indexing='ij'); D=np.full((Z,X,Y),-9.,np.float32); base=30
    n=int(7+wide*5)
    for i in range(n*7):      # heaps on heaps: big ones low, small ones boiling off the tops
        if i<n: u=r.uniform(-1,1); w=(1-u*u)**.6; rr=r.uniform(20,36)*(.5+.5*w); c0=(X/2+u*wide*112,Y/2+r.uniform(-1,1)*16*w,base+rr*.55)
        else: j=r.integers(0,len(BL)); q_,R0=BL[j]; w=max(.0,1-((q_[0]-X/2)/(wide*120))**2); a_=r.uniform(-1.3,1.3); rr=min(R0*.85,r.uniform(9,22)*(.5+.5*w)); up=(.35+.75*tall*w); c0=(q_[0]+math.sin(a_)*R0*.8,q_[1]+r.uniform(-.7,.5)*R0*.6,max(base+rr*.5,q_[2]+math.cos(a_)*R0*.95*up))
        if i==0: BL=[]
        cx,cy,cz=c0; cz=min(cz,Z-8-rr); cx=min(max(cx,rr+22),X-rr-22); BL.append(((cx,cy,cz),rr))
        d=1-np.sqrt(((x-cx))**2+((y-cy))**2+((z-cz)*1.08)**2)/rr; D=np.maximum(D,d)
    f=fbm((Z,X,Y),34,5,sd+50); f2=fbm((Z,X,Y),9,3,sd+70); q=D+.22*f+.10*f2-.07*np.clip((base+6-z)/10,0,3)*3; q=np.where(z<base-4+2*f[base],-1,q); rho=np.clip(q*4.2,0,1)**1.1*.16
    # sun from up on the right, a little toward us (y=0 is nearest)
    sx,sy,sz=.46,-.30,.84; T=np.zeros_like(rho); acc=np.zeros_like(rho); m=70
    for k in range(1,m,2): 
        a=int(round(sx/sz*k)); b=int(round(sy/sz*k)); sh=np.zeros_like(rho); zs=slice(0,Z-k); x0,x1=max(0,-a),min(X,X-a); y0,y1=max(0,-b),min(Y,Y-b); sh[zs,x0:x1,y0:y1]=rho[k:Z,x0+a:x1+a,y0+b:y1+b]; acc+=sh*2/sz
    S=.72*np.exp(-acc*.55)+.28*np.exp(-acc*.10); up=np.cumsum(rho[::-1],0)[::-1]; sky=np.exp(-up*.07)*.75+.25
    al=np.zeros((Z,X)); cs=np.zeros((Z,X)); cg=np.zeros((Z,X)); tr=np.ones((Z,X))
    for j in range(Y): a=1-np.exp(-rho[:,:,j]*1.2); cs+=tr*a*S[:,:,j]; cg+=tr*a*sky[:,:,j]; tr*=1-a
    al=1-tr; return np.dstack([cs/np.maximum(al,1e-3),cg/np.maximum(al,1e-3),al])[::-1]
if __name__=='__main__':
    out=np.zeros((4*352,2*640,4),np.float32)
    for i,(w,t) in enumerate([(1.,1.),(.85,.75),(1.05,.55),(.6,.95),(.95,.35),(.55,.5),(1.05,.85),(.4,.30)]): c=cv2.resize(cloud(11+i,w,t).astype(np.float32),(640,352),interpolation=cv2.INTER_CUBIC); e=np.minimum(np.minimum(np.arange(640),np.arange(640)[::-1])/14,1)[None,:,None]; c[...,2:]*=e; r_,q=i//2,i%2; out[r_*352:(r_+1)*352,q*640:(q+1)*640]=np.dstack([0*c[...,0],c[...,1],c[...,0],c[...,2]])      # bgr a
    out=np.clip(out,0,1); m=out[...,3:]<.02; bl=cv2.GaussianBlur(out[...,:3]*out[...,3:],(0,0),9)/np.maximum(cv2.GaussianBlur(out[...,3],(0,0),9)[...,None],1e-3); out[...,:3]=np.where(m,np.clip(bl,0,1),out[...,:3]); cv2.imwrite('/home/claude/work/bc/clouds.png',(out*255).astype(np.uint8)); print('ok')
    v=np.array([.90,.62,.32])*(1-out[...,3:])+out[...,3:]*(out[...,2:3]*np.array([.86,.96,1.])*.85+out[...,1:2]*np.array([.42,.32,.24])); cv2.imwrite('/tmp/cl.png',(np.clip(v,0,1)*255).astype(np.uint8))
