"""THE PRACTICE PATH in the clouds (Eric: "Let's go with making the level sky and cloud themed"; his evening photos: gray-peach cumulus with burning gold edges, the sun low behind them to the right).
Each platform is one bank of cumulus, heaped ball on ball, flat where he walks, going down into the cloud sea: a real volume, light marched through it, seen from the front. Two pictures each: what stands before and under him, what heaps up behind.
Tiles x, d away, u up. Channels R light come through, G open sky, B burning edge, A how solid. python3.13 banks.py [names] -> work/sky/banks.pkl"""
import sys,math,pickle,numpy as np,numba as nb; from scipy.ndimage import zoom,gaussian_filter as GF
PX=36; V=18; O='/home/claude/work/sky/'; L=np.array([.66,.42,.62]); L/=np.linalg.norm(L)
def tile_noise(n,sd,oc=4,base=4):
    f=np.fft.rfftn(np.random.default_rng(sd).normal(0,1,(n,)*3)); k=[np.fft.fftfreq(n)*n]*2+[np.fft.rfftfreq(n)*n]; K=np.sqrt(k[0][:,None,None]**2+k[1][None,:,None]**2+k[2][None,None]**2); w=np.where(K<1,0,np.maximum(K,base)**-2.7)*(K<base*2**oc); g=np.fft.irfftn(f*w,(n,)*3); return (g/g.std()).astype(np.float32)
NZ=tile_noise(128,1); 
@nb.njit(fastmath=True)
def smp(G,x,y,z):
    a,b,c=G.shape
    if x<0 or y<0 or z<0 or x>=a-1 or y>=b-1 or z>=c-1: return -3.
    i=int(x);j=int(y);k=int(z); x-=i;y-=j;z-=k
    return ((G[i,j,k]*(1-z)+G[i,j,k+1]*z)*(1-y)+(G[i,j+1,k]*(1-z)+G[i,j+1,k+1]*z)*y)*(1-x)+((G[i+1,j,k]*(1-z)+G[i+1,j,k+1]*z)*(1-y)+(G[i+1,j+1,k]*(1-z)+G[i+1,j+1,k+1]*z)*y)*x
@nb.njit(fastmath=True)
def wr(G,x,y,z):
    n=G.shape[0]; fx=math.floor(x);fy=math.floor(y);fz=math.floor(z); i=int(fx)%n;j=int(fy)%n;k=int(fz)%n; x-=fx;y-=fy;z-=fz; a=(i+1)%n;b=(j+1)%n;c=(k+1)%n
    return ((G[i,j,k]*(1-z)+G[i,j,c]*z)*(1-y)+(G[i,b,k]*(1-z)+G[i,b,c]*z)*y)*(1-x)+((G[a,j,k]*(1-z)+G[a,j,c]*z)*(1-y)+(G[a,b,k]*(1-z)+G[a,b,c]*z)*y)*x
@nb.njit(parallel=True,fastmath=True)
def field(S,lo,n,v,kk=0.):
    """how far inside the heap (tiles): the union of the balls"""
    D=np.full(n,-3.,np.float32)
    for i in nb.prange(n[0]):
        X=lo[0]+i/v
        for s in range(len(S)):
            r=S[s,3]; dx=X-S[s,0]
            if abs(dx)>r+.9: continue
            for j in range(max(0,int((S[s,1]-r-.9-lo[1])*v)),min(n[1],int((S[s,1]+r+.9-lo[1])*v)+1)):
                dy=lo[1]+j/v-S[s,1]
                for k in range(max(0,int((S[s,2]-r-.9-lo[2])*v)),min(n[2],int((S[s,2]+r+.9-lo[2])*v)+1)):
                    dz=lo[2]+k/v-S[s,2]; q=r-math.sqrt(dx*dx+dy*dy+dz*dz)
                    o=D[i,j,k]; K=.42 if kk<=0 else min(.30,r*kk); h=.5+.5*(q-o)/K; h=min(1.,max(0.,h)); D[i,j,k]=o+(q-o)*h+K*h*(1-h)*.62
    return D
@nb.njit(parallel=True,fastmath=True)
def rough(D,lo,v,NZ,top,flat,bot,amp):
    a,b,c=D.shape
    for i in nb.prange(a):
        for j in range(b):
            for k in range(c):
                x=lo[0]+i/v;y=lo[1]+j/v;u=lo[2]+k/v; q=D[i,j,k]
                if q<-1.2: D[i,j,k]=0; continue
                dp=max(0.,top-u) if flat>0 else 0.; f=wr(NZ,x*3.1,y*3.1,u*3.1); e=wr(NZ,x*7.3+9,y*7.3,u*7.3+4); g=wr(NZ,x*16.+5,y*16.,u*16.); bl=.55-abs(f+.35*e)        # billows: rounded out, creased in
                near=1. if flat==0 else min(1.,dp/.9); q=q+amp*((.05+.25*near)*bl+(.05+.07*near)*e+(.03+.045*near)*g); soft=min(1.,dp/9.)
                if flat>0: q=min(q,(top+.10+.05*f)-u)
                rho=min(1.,max(0.,q*(4.8-1.6*soft)))*(1-.15*soft); fb=(u-bot-1.2*f-.5*e)/5.; rho*=min(1.,max(0.,fb)); D[i,j,k]=rho
    return D
@nb.njit(parallel=True,fastmath=True)
def lightg(R,v,L):
    a,b,c=R.shape; h=2; T=np.zeros((a//h+1,b//h+1,c//h+1,2),np.float32)
    for i in nb.prange(a//h+1):
        for j in range(b//h+1):
            for k in range(c//h+1):
                x=float(min(i*h,a-2));y=float(min(j*h,b-2));z=float(min(k*h,c-2)); t=0.;s=.10;tt=.05
                for m in range(18): 
                    q=smp(R,x+L[0]*tt*v,y+L[1]*tt*v,z+L[2]*tt*v); t+=max(0.,q)*s; tt+=s; s*=1.20
                g=0.;s=.14;tt=.07
                for m in range(11): q=smp(R,x-.25*tt*v,y-.5*tt*v,z+.83*tt*v); g+=max(0.,q)*s; tt+=s; s*=1.25
                T[i,j,k,0]=t;T[i,j,k,1]=g
    return T
@nb.njit(parallel=True,fastmath=True)
def view(R,T,v,W,H,px):
    out=np.zeros((H,W,4),np.float32); b=R.shape[1]
    for r in nb.prange(H):
        for q in range(W):
            x=(q+.5)/px*v; z=(H-r-.5)/px*v; tr=1.;A=0.;B=0.;C=0.; y=0.
            while y<b-1 and tr>.01:
                d=smp(R,x,y,z)
                if d>.002:
                    a=1-math.exp(-d*5.2*(.9/v)); X=x/2;Y=y/2;Z=z/2; i=int(X);j=int(Y);k=int(Z); i=min(i,T.shape[0]-2);j=min(j,T.shape[1]-2);k=min(k,T.shape[2]-2); X-=i;Y-=j;Z-=k; t=0.;g=0.
                    for m in range(8): w=(X if m&1 else 1-X)*(Y if m&2 else 1-Y)*(Z if m&4 else 1-Z); t+=w*T[i+(m&1),j+((m>>1)&1),k+((m>>2)&1),0]; g+=w*T[i+(m&1),j+((m>>1)&1),k+((m>>2)&1),1]
                    A+=tr*a*(.50*math.exp(-t*1.5)+.32*math.exp(-t*.42)+.18*math.exp(-t*.10)); B+=tr*a*(.18+.82*math.exp(-g*.75)); C+=tr*a*math.exp(-t*3.6); tr*=1-a
                    y+=.9
                else: y+=1.3
            al=1-tr
            if al>1e-4: out[r,q,0]=A/al;out[r,q,1]=B/al;out[r,q,2]=C/al;out[r,q,3]=al
    return out
def bubbles(S,r,n,box,sm=(.28,.62)):
    """small heaps boiling off the big ones"""
    S=list(S); big=len(S)
    for _ in range(n):
        s=S[r.integers(big)]; a=r.normal(0,1,3); a[1]=-abs(a[1])*.9 if r.random()<.7 else a[1]; a[2]=a[2]*.9+.25; a/=np.linalg.norm(a); q=r.uniform(*sm)*min(1,s[3]/.9); c=np.array(s[:3])+a*(s[3]-q*.25); S.append([*c,q])
    return S
def bake(S,top,bot,flat,amp=1.,px=PX):
    lo=np.array([S[:,0].min()-S[:,3].max()*.2-1.2,S[:,1].min()-1.9,bot-.2]); lo[0]=(S[:,0]-S[:,3]).min()-.5; lo[1]=(S[:,1]-S[:,3]).min()-.35; hi=np.array([(S[:,0]+S[:,3]).max()+.5,(S[:,1]+S[:,3]).max()+.35,(S[:,2]+S[:,3]).max()+.6]); n=tuple(int(q) for q in np.ceil((hi-lo)*V).astype(int)+1)
    D=field(S,lo,n,V); R=rough(D,lo,V,NZ,top,1 if flat else 0,bot,amp); T=lightg(R,V,L); T=np.stack([GF(T[...,0],1.1),GF(T[...,1],1.1)],-1).astype(np.float32); W,H=int((hi[0]-lo[0])*px),int((hi[2]-lo[2])*px); im=view(R,T,V,W,H,px); return dict(im=im,x0=lo[0],x1=lo[0]+W/px,u0=lo[2],u1=lo[2]+H/px)
@nb.njit(parallel=True,fastmath=True)
def over(R,T,v,W,H,px,k1):
    """the same bank from straight above: light, and how high it stands (voxels)"""
    out=np.zeros((H,W,4),np.float32); Z=np.zeros((H,W),np.float32)
    for r in nb.prange(H):
        for q in range(W):
            x=(q+.5)/px*v; y=(r+.5)/px*v; tr=1.;A=0.;B=0.;C=0.; z=float(k1); hz=-1.
            while z>1 and tr>.01:
                d=smp(R,x,y,z)
                if d>.002:
                    a=1-math.exp(-d*6.5*(.9/v)); i=min(int(x/2),T.shape[0]-2);j=min(int(y/2),T.shape[1]-2);k=min(int(z/2),T.shape[2]-2); X=x/2-i;Y=y/2-j;Q=z/2-k; t=0.;g=0.
                    for m in range(8): w=(X if m&1 else 1-X)*(Y if m&2 else 1-Y)*(Q if m&4 else 1-Q); t+=w*T[i+(m&1),j+((m>>1)&1),k+((m>>2)&1),0]; g+=w*T[i+(m&1),j+((m>>1)&1),k+((m>>2)&1),1]
                    A+=tr*a*(.50*math.exp(-t*1.5)+.32*math.exp(-t*.42)+.18*math.exp(-t*.10)); B+=tr*a*(.18+.82*math.exp(-g*.75)); C+=tr*a*math.exp(-t*3.6); tr*=1-a
                    if hz<0 and tr<.5: hz=z
                    z-=.9
                else: z-=1.2
            al=1-tr; Z[r,q]=hz
            if al>1e-4: out[r,q,0]=A/al;out[r,q,1]=B/al;out[r,q,2]=C/al;out[r,q,3]=al
    return out,Z
def bank(x0,x1,top,bot,sd,dips=(),wall=False):
    """one platform: a slab of cumulus with a level top five deep, rounded at its ends, its belly hanging in heaps"""
    r=np.random.default_rng(sd); S=[]; w=x1-x0; tp=lambda X:top-sum(de*np.clip((X-a)/1.2,0,1)*np.clip((b-X)/1.2,0,1) for a,b,de in dips); x=x0+.5
    while x<x1-.3:
        for d0 in(-1.15,-.45,.35,1.15,1.95,2.75): q=np.clip(min(r.uniform(.62,1.0),x-x0+.10,x1-x+.10),.45,1.); X=min(max(x+r.uniform(-.12,.12),x0+q*.93),x1-q*.93); dip=tp(X) if d0<1.6 else top; S.append([X,d0+r.uniform(-.15,.15),dip-q+r.uniform(-.04,.05)+(.10 if d0>2 else 0),q])
        x+=r.uniform(.42,.68)
    th=top-bot
    for _ in range(int(w*th*1.25)+10):
        u=top-.8-r.random()**.85*(th-1.); k=(top-u)/th; q=r.uniform(.75,1.0+.9*min(1,th/6)*(1-.45*k)); ins=.9*max(0,k-.45)*(1. if th<9 else 0); out=.28*min(1,(top-u)/2); a=(x0+q*.97) if wall else x0-out+q*.9+ins; b=x1+out-q*.9-ins; X=r.uniform(a,b) if b>a else (x0+x1)/2; S.append([X,r.uniform(-1.15,2.3),min(u,tp(X)-q-.12),q])
    for u in np.arange(top-1.1,bot+1.2,-1.2): S+=[[X,d0,min(u,tp(X)-1.35),min(1.2,w/2)] for X in np.arange(x0+1.15,x1-1.1,1.05) for d0 in(.1,1.6)]
    S0=S; S=np.array(bubbles(S,r,int(w*th*3.2),None,(.26,.72)))
    S[:,2]=np.minimum(S[:,2],top+.07-S[:,3])
    if wall: S[:,0]=np.maximum(S[:,0],x0+S[:,3]*.96)
    return S
def bakeP(x0,x1,top,bot,sd,dips=(),wall=False,px=46,pt=26):
    S=bank(x0,x1,top,bot,sd,dips,wall); lo=np.array([(S[:,0]-S[:,3]).min()-.4,(S[:,1]-S[:,3]).min()-.35,(S[:,2]-S[:,3]).min()-.5]); hi=np.array([(S[:,0]+S[:,3]).max()+.4,(S[:,1]+S[:,3]).max()+.35,top+.55]); n=tuple(int(q) for q in np.ceil((hi-lo)*V).astype(int)+1)
    D=field(S,lo,n,V); R=rough(D,lo,V,NZ,top,1,-999.,.95); T=lightg(R,V,L); T=np.stack([GF(T[...,0],1.1),GF(T[...,1],1.1)],-1).astype(np.float32); W,H=int((hi[0]-lo[0])*px),int((hi[2]-lo[2])*px); im=view(R,T,V,W,H,px)
    W2,H2=int((hi[0]-lo[0])*pt),int((hi[1]-lo[1])*pt); tm,Z=over(R,T,V,W2,H2,pt,n[2]-2); h=np.where(Z>0,lo[2]+Z/V-top,-3.)
    return dict(im=im,x0=lo[0],x1=lo[0]+W/px,u0=lo[2],u1=lo[2]+H/px),dict(im=tm,h=h.astype(np.float32),x0=lo[0],x1=lo[0]+W2/pt,d0=lo[1],d1=lo[1]+H2/pt,top=top)
#  the platforms, each its own: x0,x1, top, belly, seed, dips, a wall on its left that he climbs
BANK=dict(a=(.95,13.05,-36.,-41.5,3),b=(15.95,21.4,-36.,-41.3,5),c=(20.95,45.05,-34.,-40.,7),d=(48.95,55.5,-34.,-39.6,11),e=(54.98,62.3,-22.,-46.,13,(),True),f=(59.4,69.05,-22.,-26.6,15),
 g=(76.95,113.05,-22.,-28.2,17,[(88.8,100.2,.74)]),h=(119.95,135.05,-22.,-27.6,23),i=(149.95,179.3,-22.,-28.,29),j=(123.95,153.05,-22.,-26.4,31))
LF=np.array([.64,.04,.77]); LF/=np.linalg.norm(LF); VF=24
def boil(S,r,per,sm,up=.25):
    """cauliflower: each ball sprouts smaller ones over the side we see and its crown"""
    o=list(S)
    for s in S:
        for _ in range(per):
            a=r.normal(0,1,3); a[1]=-abs(a[1])*1.05-.15; a[2]=a[2]+up; a/=np.linalg.norm(a); q=s[3]*r.uniform(*sm); c=np.array(s[:3])+a*(s[3]-q*.22); o.append([*c,q])
    return o
def shoot(S,top,px,amp,cap=None,bot=-999.,v=VF):
    S=np.array(S); 
    if cap is not None: S[:,2]=np.minimum(S[:,2],cap-S[:,3])
    lo=np.array([(S[:,0]-S[:,3]).min()-.3,(S[:,1]-S[:,3]).min()-.25,(S[:,2]-S[:,3]).min()-.3]); hi=np.array([(S[:,0]+S[:,3]).max()+.3,(S[:,1]+S[:,3]).max()+.2,(S[:,2]+S[:,3]).max()+.3]); n=tuple(int(q) for q in np.ceil((hi-lo)*v).astype(int)+1)
    D=field(S,lo,n,v,.62); R=rough(D,lo,v,NZ,0,0,bot,amp); T=lightg(R,v,LF); T=np.stack([GF(T[...,0],.8),GF(T[...,1],.8)],-1).astype(np.float32); W,H=int((hi[0]-lo[0])*px),int((hi[2]-lo[2])*px); return dict(im=view(R,T,v,W,H,px),x0=lo[0],x1=lo[0]+W/px,u0=lo[2],u1=lo[2]+H/px)
def front(x0,x1,top,bot,sd,dips=(),wall=False):
    """the face of a bank: mounds heaped down from a scalloped lip, every one boiling"""
    r=np.random.default_rng(sd+100); S=[]; tp=lambda X:top-sum(de*np.clip((X-a)/1.2,0,1)*np.clip((b-X)/1.2,0,1) for a,b,de in dips); th=top-bot
    x=x0+.35
    while x<x1-.2: q=r.uniform(.42,.80); X=min(max(x,x0+q*.9),x1-q*.9); S.append([X,-1.25+r.uniform(-.12,.12),tp(X)-q-r.uniform(-.06,.15),q]); x+=q*r.uniform(.6,.9)
    u=top-1.25
    while u>bot+.5:
        k=(top-u)/th; x=x0+.3+r.uniform(0,.8); ins=(0 if wall or th>9 else 1.1*max(0,k-.5))
        while x<x1-.2: q=r.uniform(.85,1.45)*(1-.25*k); X=min(max(x,x0+q*.92+ins),x1-q*.92-ins); S.append([X,-1.25-r.uniform(-.1,.45),min(u+r.uniform(-.4,.4),tp(X)-q-.45),q]); x+=q*r.uniform(1.0,1.5)
        u-=r.uniform(.95,1.25)
    core=[[X,-.55,min(U,tp(X)-1.12),.95] for U in np.arange(top-1.3,bot+1.2,-.9) for X in np.arange(x0+1.2,x1-1.1,.8)]
    S2=boil(S,r,6,(.40,.66)); S3=[q for q in boil(S2[len(S):],r,1,(.5,.68)) if q[3]>.24]; S=np.array(core+S2+S3); S[:,2]=np.minimum(S[:,2],top+.06-S[:,3])
    if wall: S[:,0]=np.maximum(S[:,0],x0+S[:,3]*.96)
    return shoot(S,top,46,.35)
def back(x0,x1,top,sd,hi=.5):
    """low puffs along the far edge"""
    r=np.random.default_rng(sd+200); S=[]; x=x0+.25
    while x<x1-.2: q=r.uniform(.40,.85); X=min(max(x,x0+q*.8),x1-q*.8); S.append([X,r.uniform(-.2,.2),top-q+r.uniform(.05,hi),q]); x+=q*r.uniform(.8,1.35)
    return shoot(boil(S,r,5,(.42,.66),.5),top,40,.35)
if __name__=='__main__':
    import time,os; f=O+'banks.pkl'; A=pickle.load(open(f,'rb')) if os.path.exists(f) and sys.argv[1:] else {}
    for k,a in BANK.items():
        if sys.argv[1:] and k not in sys.argv[1:]: continue
        t=time.time(); (A.__setitem__(k+'T',bakeP(*a)[1]) if k+'T' not in A or 'tops' in sys.argv else 0); A[k+'F']=front(*a); A[k+'B']=back(a[0],a[1],a[2],a[4],.42 if k in 'ghi' else .55); print(k,A[k+'F']['im'].shape,A[k+'T']['im'].shape,round(time.time()-t,1),flush=True)
    pickle.dump(A,open(f,'wb'))
