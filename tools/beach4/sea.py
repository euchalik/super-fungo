"""THE BEACH'S SEA ANIMALS (v1285, Eric: "improve ... the animals in the ocean the secret whale tail"): a whole humpback and a bottlenose dolphin, each one skin from one solid, modeled lying straight (head +x, y side, z up; tiles), bent along a spine in the game.
python3.13 sea.py -> work/bc/sea.pkl, sk_whale.png. Whale skin picture: top half = body (along, back to belly), bottom half = the flukes seen from above | from below"""
import sys; sys.path.insert(0,'/home/claude/super-fungo/tools/reef4'); from beast import *; from beast import smin,smax; B.clear(); O='/home/claude/work/bc/'
S_=9.4; LD=PI([0,.9,2.8,5.2,7.5,8.8,9.4],[-19.0,-19.8,-20.5,-21.7,-23.5,-24.9,-25.9]); TR=PI([0,.35,1.2,2.8,4.8,7.1,8.6,9.4],[-22.6,-23.3,-24.5,-25.0,-24.8,-25.0,-25.6,-26.2]); TK=PI([0,1,3,6,9.4],[.66,.50,.32,.22,.15])
lead=lambda a:LD(np.clip(a,0,S_)); ser=lambda a:.20*np.sin(a*5.9+1)*np.sin(a*2.3)+.05*np.sin(a*11.); trail=lambda a:TR(np.clip(a,0,S_))-ser(a)*ss(.5,1.4,a)*ss(9.3,8.3,a)
X_=[-22.6,-21,-18,-14,-9,-3,3,9,14,18,21,22.6,23.3]; T_=[.35,.62,1.02,1.62,2.5,3.45,3.95,3.75,3.05,2.15,1.40,.85,.35]; Bo=[.35,.62,1.05,1.65,2.45,3.3,4.15,4.75,4.55,3.7,2.5,1.5,.6]; Wd=[.22,.36,.60,1.05,1.95,3.2,4.1,4.45,4.05,3.3,2.4,1.5,.6]
rn=rnd(5); KN=[(x,0.,1) for x in np.arange(11.5,22.2,1.35)]+[(x,s*w,0) for s in(-1,1) for x,w in zip(np.arange(12.3,21.8,1.5),np.linspace(1.9,1.0,7))]
def whale():
    def fluke(p):
        x,y,z=p[...,0],np.abs(p[...,1]),p[...,2]; l,t=lead(y),trail(y); c=(l+t)/2; h=np.maximum((l-t)/2,.05); u=(x-c)/h; z=z-.030*y*y*.35+.0*x; w=TK(np.clip(y,0,S_))*np.sqrt(np.clip(1-u*u,0,1))**.9*(1+.35*u); w=np.maximum(w,.10); q=np.stack([np.maximum(np.abs(x-c)-h+.12,0),np.maximum(y-S_+.12,0)*1.,np.maximum(np.abs(z)-w+.10,0)],-1); return (np.linalg.norm(q,axis=-1)-.12+np.minimum(np.maximum(np.abs(z)-w+.10,np.maximum(np.abs(x-c)-h+.12,y-S_+.12)),0))*.8
    def pec(p,s):      # the long arms: a third of his length, lumpy along the front
        a=np.array([10.2,s*3.9,-2.2]); e=np.array([4.2,s*15.6,-5.2]); ax=e-a; L=np.linalg.norm(ax); ax=ax/L; q=p-a; k=q@ax; t=np.clip(k/L,0,1); ch=np.cross(ax,[0,0,1.]); ch=nrm(ch); ch=ch if ch[0]>0 else -ch; up=np.cross(ax,ch); c=1.55-.55*t-.55*t**6+.16*np.sin(t*26)*(t>.1); h=(q@ch)+1.3*np.sin(t*math.pi)*-.5; c=np.where(h>0,c,c-.16*np.sin(t*26)*(t>.1)); z=q@up; w=(.50-.34*t)*np.sqrt(np.clip(1-(h/c)**2,0,1)); return np.maximum(np.maximum(np.abs(z)-w,np.abs(h)-c),np.maximum(-k-1,k-L))*.6
    def f(p):
        x,y,z=p[...,0],p[...,1],p[...,2]; d=body(p,X_,T_,Bo,Wd,2.2); a=np.arccos(np.clip(z/np.maximum(np.hypot(y,z),1e-6),-1,1))/math.pi
        d=d+.085*np.cos(a*78)*ss(.60,.72,a)*ss(-2,5,x)*ss(23,21,x)      # the throat's long pleats
        ml=-.35-.045*(x-12)-.0*y; d=d+.16*np.exp(-((z-ml)/.16)**2)*ss(11.5,13.5,x)*(np.abs(y)>.3)*1.      # the line of his mouth
        top=PI(X_,T_)(np.clip(x,X_[0],X_[-1])); q=p.copy(); q[...,0]=x+5.2+.75*np.clip(z-top,0,3); d=smin(d,np.maximum(np.maximum(np.abs(q[...,0])-1.9+.72*np.clip(z-top,0,3),np.abs(y)-.30+.08*np.clip(z-top,0,3)),np.maximum(z-top-1.5,-z)),.9)      # the little hooked fin on its hump
        d=d-.20*np.exp(-(y/.35)**2)*(.5+.5*np.cos(x*3.3))*ss(-20,-17,x)*ss(-6.5,-9,x)*(z>0)      # knuckles down his tail
        for kx,ky,_ in KN: zz=float(PI(X_,T_)(kx))*math.sqrt(max(.05,1-(ky/float(PI(X_,Wd)(kx)))**2)); d=smin(d,np.linalg.norm(p-np.array([kx,ky,zz]),axis=-1)-.26,.22)      # the bumps on his head
        for s in(-1,1): d=smin(d,np.linalg.norm(p-np.array([11.9,s*3.95,-.75]),axis=-1)-.50,.5); d=smin(d,pec(p,s),.7)
        d=smin(d,ell(p,(9.8,0,3.75),(1.1,.7,.45)),.5); d=smax(d,-ell(p,(10.0,.22,4.3),(.55,.13,.3)),.1); d=smax(d,-ell(p,(10.0,-.22,4.3),(.55,.13,.3)),.1)      # blowholes
        return smin(d,fluke(p),.55)
    P,N,F=SOL(f,(-26.6,-16.6,-7.6),(23.8,16.6,5.6),.145,28000); x=P[:,0]; fl=(P[F][:,:,0].mean(1)<-20.2)&((np.abs(P[F][:,:,1]).mean(1)>.5)|(P[F][:,:,0].mean(1)<-22.3)); fb=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])[:,2]<0; zone=np.where(fl,np.where(fb,2,1),0); n=len(P); K=F+n*zone[:,None]; u_,iv=np.unique(K,return_inverse=True); z_=u_//n; P=P[u_%n]; N=N[u_%n]; F=iv.reshape(-1,3)
    arm=ss(4.4,5.3,np.abs(P[:,1]))*(z_==0); a=ang(P,-.3); a=a*(1-arm)+arm*np.where(N[:,2]<0,.93,.30); uv=np.c_[np.clip((P[:,0]+26.6)/50.4,0,1),np.clip(a,.004,.996)*.5]; w=z_>0; uv[w,0]=np.clip((P[w,1]+9.7)/19.4,.004,.996)*.5+np.where(z_[w]==2,.5,0); uv[w,1]=.5+np.clip((P[w,0]+26.6)/7.4,.004,.996)*.5
    part('whale','skin',P,F,N,(1,1,1),uv,np.where(arm>.5,1.,0)); B['whale'][0]['L']=(-26.6,23.8)
    for s in(-1,1): V,Fq=ball((11.95,s*4.33,-.72),.26,14); part('whale','eye',V,Fq,smooth_normals(V,Fq),(.02,.02,.025),np.zeros((len(V),2)),0.); B['whale'][-1]['c']=(0,0,0,1)
    print('whale',len(F))
def dolphin():
    X=[-4.25,-3.6,-2.6,-1.5,-.3,.9,1.9,2.65,3.15,3.45,3.75,4.25,4.62]; T=[.13,.20,.38,.62,.84,.92,.86,.76,.60,.36,.215,.165,.07]; Bq=[.13,.20,.38,.62,.82,.90,.82,.66,.52,.43,.36,.27,.12]; W=[.07,.11,.22,.42,.64,.76,.73,.62,.48,.34,.24,.17,.08]
    S=1.42; ld=PI([0,.3,.8,1.2,1.42],[-3.85,-4.0,-4.28,-4.62,-4.95]); tr=PI([0,.12,.35,.9,1.25,1.42],[-4.55,-4.70,-4.86,-4.88,-4.96,-5.03])
    def f(p):
        x,y,z=p[...,0],p[...,1],p[...,2]; d=body(p,X,T,Bq,W,2.15); top=PI(X,T)(np.clip(x,X[0],X[-1]))
        d=d+.045*np.exp(-((z+.06-.05*(x-3.4))/.035)**2)*ss(2.62,2.85,x)      # the smile
        c=-.25-.62*np.clip((z-.7)/1.05,0,1.2)**1.35; h=.62*(1-np.clip((z-.7)/1.1,0,1))**.62; d=smin(d,np.maximum(np.maximum(np.abs(x-c+.10)-h,np.abs(y)-.085+.05*np.clip(z-.8,0,1)),np.maximum(z-1.80,.3-z))*.8,.16)      # the swept fin
        for s in(-1,1):
            a=np.array([1.75,s*.55,-.48]); e=np.array([.95,s*1.22,-1.28]); ax=e-a; L=np.linalg.norm(ax); ax/=L; q=p-a; k=q@ax; t=np.clip(k/L,0,1); ch=nrm(np.cross(ax,[0,-s*.6,.8])); ch=ch if ch[0]>0 else -ch; up=np.cross(ax,ch); g=q@ch+.20*t*t; w=(.085-.045*t)*np.sqrt(np.clip(1-(g/(.34-.20*t**1.6))**2,0,1)); d=smin(d,np.maximum(np.maximum(np.abs(q@up)-w,np.abs(g)-(.34-.20*t**1.6)),np.maximum(-k-.2,k-L))*.7,.10)
            d=smin(d,np.linalg.norm(p-np.array([2.62,s*.56,.02]),axis=-1)-.095,.10)
        a=np.abs(y); l,t=ld(np.clip(a,0,S)),tr(np.clip(a,0,S)); c=(l+t)/2; h=np.maximum((l-t)/2,.02); u=(x-c)/h; w=(.10-.062*np.clip(a/S,0,1))*np.sqrt(np.clip(1-u*u,0,1)); return smin(d,np.maximum(np.abs(z)-w,np.maximum(np.abs(x-c)-h,a-S))*.7,.10)
    P,N,F=SOL(f,(-5.1,-1.55,-1.5),(4.75,1.55,1.95),.034,10000); x,z=P[:,0],P[:,2]; n=smooth_noise(P,3,1.1)
    cape=ss(.10,.42,z-.22*np.sin((x+.6)*.9)-.10*ss(1.5,3,x)+.07*n); belly=ss(-.22,-.50,z+.10*np.sin(x*1.2)+.05*n); belly=np.where((x<-3.3)|(np.abs(P[:,1])>.95),0,belly); cape=np.where((x<-3.6)|(z>1.0),1,cape); c=np.array([.50,.57,.65])*(1-cape[:,None])+np.array([.24,.30,.38])*cape[:,None]; c=c*(1-belly[:,None])+np.array([.93,.90,.90])*belly[:,None]; arm=np.linalg.norm((P-np.array([1.4,0,-.9]))*[1,0,1],axis=1)<.75; arm&=(np.abs(P[:,1])>PI(X,W)(np.clip(x,X[0],X[-1]))*.80)&(z<-.52); c[arm&(np.abs(P[:,1])>1.0)]=[.27,.33,.41]
    e=np.hypot(x-2.68,(z-.03)*1.2); st=np.where(np.abs(P[:,1])>.35,np.maximum(ss(.24,.10,e),ss(.05,.02,np.abs(z-.03-.05*(x-2.7)))*ss(2.7,2.9,x)*ss(3.5,3.2,x)),0); c=c*(1-.6*st[:,None]); part('dolphin','skin',P,F,N,c,np.zeros((len(P),2)),0.); B['dolphin'][0]['L']=(-5.1,4.75)
    for s in(-1,1): V,Fq=ball((2.64,s*.625,.03),.062,12); part('dolphin','eye',V,Fq,smooth_normals(V,Fq),(.02,.02,.025),np.zeros((len(V),2)),0.)
    print('dolphin',len(F))
def skin():
    W,H=2048,2048; im=np.zeros((H,W,3)); r=rnd(3); hh=H//2; y,x=np.mgrid[0:hh,0:W]; v=y/hh; u=x/W; g=smooth2(W,hh,1,40); g2=smooth2(W,hh,7,7); X=u*50.4-26.6
    c=np.array([.085,.105,.135])*(1+.22*g[0][...,None]+.08*g2[0][...,None]); be=ss(.70,.80,v+.030*g[1]+.012*g2[1]-.10*ss(2,10,X)+.06*ss(-4,-12,X)-.45*ss(-13.5,-18.5,X)); pale=np.array([.90,.92,.92])*(1+.03*g2[0][...,None]); c=c*(1-be[...,None])+pale*be[...,None]
    c*=1-(.30*(.5+.5*np.cos(v*78*1.0))*ss(.60,.72,v)*ss(-2,5,X))[...,None]
    def rings(im_,n,x0,x1,y0,y1,s0,s1,cw=1.):      # barnacle scars and the barnacles themselves
        for i in range(n): cx,cy=int(r.uniform(x0,x1)),int(r.uniform(y0,y1)); q=r.uniform(s0,s1); o=.45+.5*r.random(); [cv2.circle(im_,(cx,cy),max(1,int(q*k)),(o*cw,)*3,1+int(q*.25),cv2.LINE_AA) for k in((1.,) if r.random()<.6 else (1.,.45))]
    def lines(im_,n,x0,x1,y0,y1,l,w=(.5,.9)):
        for i in range(n): a=r.uniform(0,TAU); cx,cy=r.uniform(x0,x1),r.uniform(y0,y1); L=r.uniform(.3,1)*l; b=r.uniform(-.4,.4); q=np.array([[cx+math.cos(a+b*t)*L*t,cy+math.sin(a+b*t)*L*t] for t in np.linspace(0,1,9)],np.int32); cv2.polylines(im_,[q],False,(r.uniform(*w),)*3,1,cv2.LINE_AA)
    c=np.ascontiguousarray(c); rings(c,150,1500,2040,120,700,3,9); rings(c,80,300,1500,60,620,2,6,.6); lines(c,90,200,2000,20,700,120,(.22,.42)); im[:hh]=c
    yy,xx=np.mgrid[0:hh,0:W//2]; Y=xx/(W//2)*19.4-9.7; Xf=yy/hh*7.4-26.6; a=np.abs(Y); e=Xf-trail(a); el=lead(a)-Xf; g=smooth2(W//2,hh,11,26); g2=smooth2(W//2,hh,12,5); t_=np.array([.075,.092,.12])*(1+.25*g[0][...,None]+.10*g2[0][...,None]); t_=np.ascontiguousarray(t_); rings(t_,60,60,960,300,900,3,7,.6); lines(t_,60,60,960,200,950,160,(.2,.45)); im[hh:,:W//2]=t_
    wh=ss(.15,.85,e+.28*g[1]+.10*g2[1])*ss(.05,.50,el+.16*g[0]+.06*g2[0])*ss(9.3,8.1,a+.3*g[1])*1.*ss(.75,1.7,a+.30*g[1]); wh*=1-.85*ss(.9,1.5,g[0]+.5*g2[1])      # his own pattern: white wings, black edges and middle, blots
    u_=np.array([.07,.085,.11])*(1-wh[...,None])+np.array([.93,.95,.95])*(1+.03*g2[0][...,None])*wh[...,None]; u_=np.ascontiguousarray(u_); lines(u_,80,60,960,150,960,200,(.10,.30)); lines(u_,24,60,960,150,960,160,(.7,.95)); rings(u_,46,60,960,250,930,4,11,.5); im[hh:,W//2:]=u_
    cv2.imwrite(O+'sk_whale.png',(np.clip(im,0,1)[...,::-1]*255).astype(np.uint8))
if __name__=='__main__': whale(); dolphin(); skin(); pickle.dump(B,open(O+'sea.pkl','wb'))
