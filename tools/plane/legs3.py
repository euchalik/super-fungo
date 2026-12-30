# legs3.py : (v1245, Eric: "Please check that all legs look correct and not like this… this is gross and not realistic")
# feet.npy (scanned shoes, simulated trousers) -> feet2.npy: new socks and ankles grown to fit INSIDE each shoe's own opening, cuffs whose hem rests on the shoe all the way round.
# Look at the result with prev_legs.py before it goes into the game.
import numpy as np,cv2,sys
from scipy.sparse import coo_matrix,diags
from scipy.ndimage import gaussian_filter1d as g1, gaussian_filter as gf, maximum_filter1d
L='/home/claude/work/legs/'; TAU=2*np.pi; NA=72
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
SOCK=dict(boot=(.20,.21,.23),chukka=(.085,.105,.20),combat=(.15,.15,.16),oxford=(.10,.115,.21),canvas=None)
HEM=dict(boot=2.75,chukka=2.0,canvas=4.5,combat=3.1,oxford=1.75); CX=dict(boot=.07,chukka=0,canvas=-.05,combat=.03,oxford=.1)
def pol(p,c): d=p[:,0]-c[0]; e=-p[:,2]-c[1]; return np.arctan2(d,-e)%TAU, np.hypot(d,e)      # 0 toward the toe
def dense(q,n=6):
    p=np.array(q['pos'],float); T=p[np.array(q['idx'])]; r=np.random.default_rng(1); w=r.dirichlet((1,1,1),n); return np.vstack([p]+[(T*a[None,:,None]).sum(1) for a in w])
def opening(k,sh):          # the shoe's mouth: how high its edge is and how much room there is inside, all round
    c=(CX[k],6.2); q=dense(sh,10); th,r=pol(q,c); top=np.zeros(NA); inn=np.zeros(NA)
    for i in range(NA):
        m=(np.abs((th-TAU*i/NA+np.pi)%TAU-np.pi)<.11)&(r<2.3); top[i]=np.percentile(q[m,1],98.5); m2=m&(q[:,1]>top[i]-.45)&(q[:,1]<top[i]-.05); inn[i]=np.percentile(r[m2],4)
    return c,g1(top,1.5,mode='wrap'),g1(np.minimum(inn,g1(inn,2,mode='wrap')),1.6,mode='wrap')
def sock(k,sh):
    c,top,inn=opening(k,sh); a=TAU*np.arange(NA)/NA; ctop=np.median(top); skin=SOCK[k] is None; inn=np.clip(inn-.05,.42,1.35); inn=np.minimum(inn,1.25)
    ys=np.r_[np.linspace(-1.0,0,9)[:-1],np.linspace(0,1.6,15)[:-1],np.linspace(1.6,HEM[k]+(1.9 if k!='canvas' else 1.3)-ctop+(.8 if k!='canvas' else 0),10)]; rows=[]; fem=k in('canvas','combat')
    for s in ys:
        y=ctop+s; lx,lf,lb=np.interp(s,[-1,0,.9,2.0,3.6,6.5],[.50,.56,.66,.74,.90,1.16])*(.94 if fem else 1.02),np.interp(s,[-1,0,.9,2,4,6.5],[.90,.86,.80,.80,.92,1.05]),np.interp(s,[-1,0,.9,2,3.6,6.5],[1.0,1.0,.92,.96,1.18,1.55])
        d=np.where(np.cos(a)>0,lf,lb); e=1/np.sqrt((np.sin(a)/lx)**2+(np.cos(a)/d)**2); w=ss(.05,1.25,s); r=np.minimum(e,inn)*(1-w)+e*w if s>-.02 else np.minimum(e,inn)*(1+.10*s)
        if not skin: r=r*(1+.012*np.sin(y*7.5+1.1*np.cos(a))*ss(-.2,.3,s)*ss(2.2,.6,s))
        yy=np.full(NA,y)+(top-ctop)*np.clip(1-abs(s),0,1)*.55; rows.append(np.c_[c[0]+np.sin(a)*r,yy,-(c[1]-np.cos(a)*r)])
    P=np.array(rows); R=len(ys); X=np.concatenate([P,P[:,:1]],1); u=np.stack(np.meshgrid(np.arange(NA+1)/NA,ys),-1); I=[]
    for i in range(R-1):
        for j in range(NA): p=i*(NA+1)+j; I+=[(p,p+1,p+NA+2),(p,p+NA+2,p+NA+1)]
    I=np.array(I); V=X.reshape(-1,3); gu=np.roll(P,-1,1)-np.roll(P,1,1); gv=np.gradient(P,axis=0); N=np.cross(gu,gv); N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-9; o=P-P.mean(1,keepdims=True); N*=np.sign((N*o).sum(2).mean()); N=np.concatenate([N,N[:,:1]],1).reshape(-1,3)
    f=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]); 
    if (f*N[I[:,0]]).sum()<0: I=I[:,::-1]
    s=u[:,:,1].ravel(); al=u[:,:,0].ravel()*TAU; ao=(.42+.58*ss(-.05,.55,s)); lit=.86+.20*np.cos(al)+.06*np.sin(al); base=np.array(SOCK[k] if not skin else (.60,.40,.31)); C=base[None]*(ao*lit)[:,None]
    if skin: C=C*np.array([1,1,1]); C+=np.array([.05,.012,.008])[None]*np.exp(-((s-.7)/.5)**2)[:,None]*(np.abs(np.sin(al))**6)[:,None]        # the ankle bones a little pinker
    return dict(name=k+'-leg',mat=k+'-leg',pos=V.astype(np.float32),nrm=N.astype(np.float32),col=np.c_[C,np.ones(len(C))].astype(np.float32),idx=I,uv=u.reshape(-1,2).astype(np.float32),double=False)
def cuff(k,q,sh,sk):
    p=np.array(q['pos'],float); F=np.array(q['idx']); K,w=np.unique(p.round(4),axis=0,return_inverse=True); w=w.ravel(); n=len(K); I=w[F]; E=np.sort(np.vstack([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]),1); U,cn=np.unique(E,axis=0,return_counts=True); be=U[cn==1]; lo=np.percentile(K[np.unique(be)][:,1],8); be=be[(K[be][:,:,1]<lo+4.5).all(1)]; bd=np.zeros(n,bool); bd[be.ravel()]=True
    A=coo_matrix((np.ones(len(U)*2),(np.r_[U[:,0],U[:,1]],np.r_[U[:,1],U[:,0]])),(n,n)).tocsr(); B=coo_matrix((np.ones(len(be)*2),(np.r_[be[:,0],be[:,1]],np.r_[be[:,1],be[:,0]])),(n,n)).tocsr(); M=diags((~bd).astype(float))@A+B; M=diags(1/np.maximum(np.asarray(M.sum(1)).ravel(),1))@M
    uv=np.array(q['uv'],float); vv=np.bincount(w,uv[:,1],n)/np.bincount(w,minlength=n); v0=vv.copy(); X=K.copy(); t=ss(lo+5.5,lo+2.5,K[:,1])
    for _ in range(60): X+=(M@X-X)*(.6*t)[:,None]; vv+=(M@vv-vv)*(.6*t)
    YT=lo+6.5; k_=X[:,1]<YT; c=X[(X[:,1]<lo+2.5)][:,[0,2]].mean(0); cc=(c[0],-c[1]); SC=(CX[k],6.05); a=TAU*np.arange(NA)/NA
    # middle line of the cloth: over the shoe at the hem, where the simulation had it higher up
    ys=np.arange(lo,YT+.01,.25); mid=np.array([[np.median(X[np.abs(X[:,1]-y)<.5][:,0]),-np.median(X[np.abs(X[:,1]-y)<.5][:,2])] for y in ys]); mid=g1(mid,3,axis=0,mode='nearest'); hw=ss(YT-.5,lo+1,ys)[:,None]; new=mid*(1-hw)+np.array(SC)*hw
    ci=lambda y,m:np.c_[np.interp(y,ys,m[:,0]),np.interp(y,ys,m[:,1])]; o=ci(X[:,1],mid); d=np.c_[X[:,0]-o[:,0],-X[:,2]-o[:,1]]; th=np.arctan2(d[:,0],-d[:,1])%TAU; r=np.hypot(d[:,0],d[:,1])
    # girth, ring by ring, without the pinches
    ny=len(ys); G=np.full((ny,NA),np.nan)
    for i,y in enumerate(ys):
        m=np.abs(X[:,1]-y)<.42; f=np.polynomial.polynomial
        if m.sum()>20: D=np.stack([np.ones(m.sum())]+[g(j*th[m]) for j in (1,2,3) for g in (np.cos,np.sin)],1); cf=np.linalg.lstsq(D.T@D+np.eye(7)*.6*np.r_[0,[1]*6][:,None]*np.eye(7),D.T@r[m],rcond=None)[0]; G[i]=np.stack([np.ones(NA)]+[g(j*a) for j in (1,2,3) for g in (np.cos,np.sin)],1)@cf
    for i in range(ny):
        if np.isnan(G[i]).any(): G[i]=G[i-1] if i else 1.7
    G=gf(G,(2,1),mode=('nearest','wrap')); hem0=np.interp(a,*(lambda b:(b[0],b[1]))(( (lambda tb,yb:(np.sort(np.r_[tb-TAU,tb,tb+TAU]),np.r_[yb,yb,yb][np.argsort(np.r_[tb-TAU,tb,tb+TAU])]))(th[bd&k_],X[bd&k_,1])))); hem0=g1(hem0,1.5,mode='wrap')
    # the shoe under it: how far out it reaches at each height and bearing
    Q=np.vstack([dense(sh,10),dense(sk,3)]); ts,rs=pol(Q,SC); yy=np.arange(1.0,YT,.2); S_=np.zeros((len(yy),NA)); bi=(ts/TAU*NA+.5).astype(int)%NA; yi=((Q[:,1]-1.0)/.2+.5).astype(int); ok=(yi>=0)&(yi<len(yy)); np.maximum.at(S_,(yi[ok],bi[ok]),rs[ok]); S_=np.maximum(S_,np.maximum(np.roll(S_,1,1),np.roll(S_,-1,1)))
    GO=G.copy(); hx=dict(boot=1.62,chukka=1.34,canvas=1.12,combat=1.36,oxford=1.42)[k]; base=hx/np.sqrt(np.sin(a)**2+(np.cos(a)/1.12)**2); iT=int(np.argmin(np.abs(ys-(YT-.6)))); h_=np.clip((YT-.6-ys)/(YT-.6-lo-.8),0,1)[:,None]; G=np.where(ys[:,None]<YT-.6,G[iT][None]*(1-h_)+base[None]*h_,G); G=gf(G,(2,1),mode=('nearest','wrap'))      # a straight, clean leg from the knee down to the hem
    hem=np.full(NA,HEM[k]); back=(np.cos(a)<0); hem-=.35*np.clip(-np.cos(a),0,1)
    if k!='canvas':
        for j in range(NA):
            over=np.where(S_[:,j]+.10>max(base[j],1.45))[0]
            if len(over): hem[j]=max(hem[j],min(yy[over.max()]+.28,HEM[k]+1.3))
        hem=g1(maximum_filter1d(hem,7,mode='wrap'),4,mode='wrap')
    need=np.zeros_like(S_)
    for j in range(NA):
        m=yy>hem[j]-.15; need[m,j]=S_[m,j]+.13
    need=gf(maximum_filter1d(maximum_filter1d(need,5,axis=1,mode='wrap'),3,axis=0),(1.6,1.6),mode=('nearest','wrap'))
    hv=np.interp(th,np.r_[a,TAU],np.r_[hem,hem[0]]); h0=np.interp(th,np.r_[a,TAU],np.r_[hem0,hem0[0]]); s=np.clip((X[:,1]-h0)/(YT-h0),0,1); y2=np.where(k_,hv+s*(YT-hv),X[:,1])
    from scipy.ndimage import map_coordinates as mc
    aj=th/TAU*NA; g=mc(np.c_[G,G[:,:2]],[np.clip((X[:,1]-ys[0])/.25,0,ny-1),aj],order=1); go=mc(np.c_[GO,GO[:,:2]],[np.clip((X[:,1]-ys[0])/.25,0,ny-1),aj],order=1); nd=mc(np.c_[need,need[:,:2]],[np.clip((y2-1.0)/.2,0,len(yy)-1),aj],order=1); wl=ss(.95,.25,s)*k_; fold=np.clip(r-go,-.35,.35); r2=r*(1-wl)+(g+fold*.8*ss(.02,.5,s))*wl; r2=np.where(k_,np.maximum(r2,nd*1.0),r2)
    r2*=1+k_*(.018*np.sin(3*th+1.3+s*5)+.012*np.sin(5*th-s*9))*ss(1,.6,s)*(1-.6*ss(.12,0,s))
    n2=ci(np.where(k_,X[:,1],YT),new); o2=np.where(k_[:,None],n2,o); Z=np.c_[o2[:,0]+np.sin(th)*r2,y2,-(o2[:,1]-np.cos(th)*r2)]; Z[~k_]=X[~k_]
    # a last light evening-out, held off the shoe
    for _ in range(6): Z+=(M@Z-Z)*(.35*ss(.75,.4,s)*k_)[:,None]
    pn=Z[w]; fn=np.cross(pn[F[:,1]]-pn[F[:,0]],pn[F[:,2]]-pn[F[:,0]]); N=np.zeros((n,3)); [np.add.at(N,I[:,j],fn) for j in range(3)]; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; nn=N[w]; nn*=np.sign((nn*np.array(q['nrm'])).sum()); 
    # the weave runs straight again: seams down the sides in one line, stitching level with the hem
    tw=th[w]; u0=np.array(q['uv'],float)[:,0]; dirs=[]
    m=(s[w]>.9)&(s[w]<1)&k_[w]
    for sg in (1,-1): ph=np.angle(np.exp(1j*(TAU*u0[m]-sg*tw[m])).mean()); e=np.abs(np.angle(np.exp(1j*(TAU*u0[m]-sg*tw[m]-ph)))).mean(); dirs.append((e,sg,ph))
    e,sg,ph=min(dirs); du=np.angle(np.exp(1j*(sg*tw+ph-TAU*u0)))/TAU; wu=ss(1,.8,s[w])*k_[w]; uv[:,0]=u0+du*wu; vT=np.median(vv[np.abs(X[:,1]-YT)<.3]); wv=ss(1,.7,s[w])*k_[w]; uv[:,1]=vv[w]*(1-wv)+(s[w]*vT)*wv; print('  weave turned by',round(float(np.abs(du*wu).max()),3),'spread',round(e,2))
    print(k,'hem',hem.min().round(2),hem.max().round(2),'girth',base.min().round(2),base.max().round(2)); return dict(q,pos=pn.astype(np.float32),nrm=nn.astype(np.float32),uv=uv.astype(np.float32))
def build():
    P=list(np.load(L+'feet.npy',allow_pickle=True)); D={q['name']:q for q in P}; out=[]
    for k in ('boot','chukka','canvas','combat','oxford'):
        sh=D[k+'-shoe']
        if k=='oxford':      # (v1247) the scan's collar stood open like ears round the trouser: drawn in to the ankle
            p=np.array(sh['pos'],float); dx,dz=p[:,0]-CX[k],-p[:,2]-6.2; t=ss(2.05,2.95,p[:,1])*ss(2.9,2.0,np.hypot(dx,dz)); p[:,0]-=dx*.24*t; p[:,2]+=dz*.20*t; p[:,1]-=.22*t; sh=dict(sh,pos=p.astype(np.float32))
        sk=sock(k,sh); out+=[sh,sk,np.load(L+f'pants_{k}.npy',allow_pickle=True)[0]]      # (v1253) pants.py makes the trousers now
    B2=list(np.load(L+'bare2.npy',allow_pickle=True)); B2[0]['col']=np.tile(np.array([.56,.55,.58,1.],np.float32),(len(B2[0]['pos']),1)); out+=B2; np.save(L+'feet2.npy',np.array(out,object),allow_pickle=True); return out
if __name__=='__main__': build()
