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
def field(S,lo,n,v):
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
                    o=D[i,j,k]; h=.5+.5*(q-o)/.42; h=min(1.,max(0.,h)); D[i,j,k]=o+(q-o)*h+.42*h*(1-h)*.62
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
                rho=min(1.,max(0.,q*(4.6-3.3*soft)))*(1-.45*soft); fb=(u-bot-1.2*f-.5*e)/5.; rho*=min(1.,max(0.,fb)); D[i,j,k]=rho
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
def front(blocks,sd,dips=()):
    r=np.random.default_rng(sd); S=[]
    for bi,(x0,x1,top,bot) in enumerate(blocks):
        wall=bi>0 and blocks[bi-1][1]<x0+1.2 and blocks[bi-1][2]<top; w=x1-x0; x=x0+.55
        tp=lambda X:top-sum(de*np.clip((X-a)/1.2,0,1)*np.clip((b-X)/1.2,0,1) for a,b,de in dips)
        while x<x1-.3: 
            for d0 in(-.95,-.1,.75): q=r.uniform(.6,1.05); q=min(q,x-x0+.18,x1-x+.18); q=max(q,.42); S.append([x+r.uniform(-.1,.1)*(q<.9),d0+r.uniform(-.2,.2),tp(x)-q+r.uniform(-.05,.09),q])
            x+=r.uniform(.45,.75)
        for _ in range(int(w*(top-bot)*.75)+6):
            u=top-.9-r.random()**.9*(top-bot-.5); q=r.uniform(.9,min(2.3,.9+.28*(top-u))); out=min(1.1,.30*(top-u-.9)); X=r.uniform((x0+q*.98+.05) if wall else x0-out+q*.75,x1+out-q*.75) if w+2*out>2*q else (x0+x1)/2; S.append([X,r.uniform(-1.2,.9)+.25*q-.2,min(u,tp(X)-q-.1),q])
    for x0,x1,top,bot in blocks:
        for u in np.arange(top-1.1,bot+1,-1.3): S+=[[X,.35,u-(sum(de for a,b_,de in dips if a<X<b_)),min(1.25,(x1-x0)/2)] for X in np.arange(x0+1.15,x1-1.1,1.1)]
    b=np.array(blocks); S0=S; S=bubbles(S,r,int(sum((x1-x0)*(t-o) for x0,x1,t,o in blocks)*1.7),None,(.30,.85)); S=np.array(S)
    for bi in range(1,len(blocks)):      # the face he climbs stays clear of the kite's tail
        x0=blocks[bi][0]
        if blocks[bi-1][2]<blocks[bi][2]-5: near=(S[:,2]>blocks[bi-1][2]-.2)&(S[:,0]-S[:,3]<x0); S[near,0]=np.maximum(S[near,0],x0+S[near,3]*.97)
    k=np.ones(len(S),bool); S[:,2]=np.minimum(S[:,2],np.max(b[:,2])+.12-S[:,3]); return S[k]
def back(blocks,sd,hi):
    r=np.random.default_rng(sd); S=[]
    for x0,x1,top,bot in blocks:
        n=max(1,int((x1-x0)/6.5)); pk=[(x0+(i+r.uniform(.25,.75))*(x1-x0)/n,hi*r.uniform(.45,1.),r.uniform(1.6,3.2)) for i in range(n)]; prof=lambda X:max(-1.1+.0*X,max(h*(1-((X-c)/w)**2)+.0 if abs(X-c)<w*1.4 else -1.1 for c,h,w in pk))
        for _ in range(int((x1-x0)*(5+hi*1.6))): X=r.uniform(x0+.3,x1-.3); h=prof(X); u=top+h-abs(r.normal(0,1.))*(1.6+h*.4); q=r.uniform(.55,1.5)*(1 if h>.4 else .8); S.append([X,3.+r.uniform(-1.1,1.1),max(u-q*.6,bot+2),q])
    return np.array(bubbles(S,r,len(S)*2,None,(.28,.7)))
def bake(S,top,bot,flat,amp=1.,px=PX):
    lo=np.array([S[:,0].min()-S[:,3].max()*.2-1.2,S[:,1].min()-1.9,bot-.2]); lo[0]=(S[:,0]-S[:,3]).min()-.5; lo[1]=(S[:,1]-S[:,3]).min()-.35; hi=np.array([(S[:,0]+S[:,3]).max()+.5,(S[:,1]+S[:,3]).max()+.35,(S[:,2]+S[:,3]).max()+.6]); n=tuple(int(q) for q in np.ceil((hi-lo)*V).astype(int)+1)
    D=field(S,lo,n,V); R=rough(D,lo,V,NZ,top,1 if flat else 0,bot,amp); T=lightg(R,V,L); T=np.stack([GF(T[...,0],1.1),GF(T[...,1],1.1)],-1).astype(np.float32); W,H=int((hi[0]-lo[0])*px),int((hi[2]-lo[2])*px); im=view(R,T,V,W,H,px); return dict(im=im,x0=lo[0],x1=lo[0]+W/px,u0=lo[2],u1=lo[2]+H/px)
#  name: blocks (x0,x1,top,bottom), heaps behind, dips, seed
BANK=dict(a=([(.9,13.1,-36.,-49.)],2.6,(),3), b=([(15.9,21.6,-36.,-49.),(20.9,45.1,-34.,-49.)],3.2,(),7), c=([(48.9,55.6,-34.,-49.),(54.95,62.1,-22.,-49.),(61.2,69.1,-22.,-27.5)],2.6,(),11),
 d=([(76.9,113.1,-22.,-39.)],3.4,[(88.8,100.2,.74)],17), e=([(119.9,135.1,-22.,-39.)],2.4,(),23), f=([(149.9,179.4,-22.,-39.)],3.6,(),29), g=([(123.9,153.1,-22.,-39.)],3.0,(),31))
if __name__=='__main__':
    import time,os; f=O+'banks.pkl'; A=pickle.load(open(f,'rb')) if os.path.exists(f) and sys.argv[1:] else {}
    for k,(bl,hi,dips,sd) in BANK.items():
        if sys.argv[1:] and k not in sys.argv[1:]: continue
        t=time.time(); A[k+'0']=bake(front(bl,sd,dips),max(b[2] for b in bl) if len({b[2] for b in bl})==1 else 99,min(b[3] for b in bl),len({b[2] for b in bl})==1); A[k+'1']=bake(back([b for b in bl if not(k=='c' and b[0]<50)],sd+100,hi),0,max(b[2] for b in bl)-6,False,1.15); print(k,A[k+'0']['im'].shape,A[k+'1']['im'].shape,round(time.time()-t,1),flush=True)
    pickle.dump(A,open(f,'wb'))
