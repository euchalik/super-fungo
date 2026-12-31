"""The Supermarket, rebuilt (v1270). Same map: every top he runs on is the row it was. x across, d into the store, u up (-row).
Fixtures are black steel and white oak; fruit slopes toward us; behind it the store goes back in the half light."""
import sys,os,json,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from collections import defaultdict
from meshlib import *; from meshlib import densify
import produce as PR, packs as K
P=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'params.json'))); S={s['kind']:s for s in P['sections']}; FL=-68.
GR_=defaultdict(list); R=rng(8080)
def U(a,b): return float(R.uniform(a,b))
def add(model,mat,p,walk=False):
    if len(p.F): GR_[(model,('w_' if walk else '')+mat)].append(p)
def put(model,d,t=(0,0,0),M=None,s=None,walk=False,tint=None):
    for m,p in d.items():
        q=p.xf(M=M,t=t,s=None if s is None else (s,s,s))
        if tint is not None: q=q.tint(tint) if max(np.atleast_1d(tint))<=1 else q; 
        if tint is not None and max(np.atleast_1d(tint))>1: q.C=q.C*np.asarray(tint)
        add(model,m,q,walk)
def ticks(h,r,seg): n=max(1,int(np.ceil((2*(h-r))/seg))); i=np.linspace(-(h-r),h-r,n+1); return np.r_[-h,i,h] if r>0 else np.linspace(-h,h,n+1)
def slab(x0,x1,d0,d1,u0,u1,r=.08,skin='black',seg=2.5,faces='xXdDuU'):
    """a soft-edged block; skin: a color name, or 'oak'/'kraft'/'terrazzo'/'mat' laid at its own scale"""
    H=np.array([x1-x0,d1-d0,u1-u0])/2; C=np.array([x0+x1,d0+d1,u0+u1])/2; r=min(r,H.min()*.9); T=[ticks(h,r,seg) for h in H]; ps=[]; lg=int(np.argmax(H)); tex=skin in('oak','kraft','terrazzo','mat'); ox,oy=U(0,1),U(0,1)
    for ax,sg,nm in ((0,-1,'x'),(0,1,'X'),(1,-1,'d'),(1,1,'D'),(2,-1,'u'),(2,1,'U')):
        if nm not in faces: continue
        a1,a2={0:(1,2),1:(0,2),2:(0,1)}[ax]; A,B=np.meshgrid(T[a1],T[a2],indexing='ij'); q=np.zeros(A.shape+(3,)); q[...,ax]=sg*H[ax]; q[...,a1]=A; q[...,a2]=B; q=q.reshape(-1,3)
        if r>0: inn=H-r; c=np.clip(q,-inn,inn); d=q-c; L=np.linalg.norm(d,axis=1,keepdims=True); q=c+np.where(L>1e-9,d/np.maximum(L,1e-9),0)*r
        F=grid_faces(len(T[a1]),len(T[a2]),False); N=np.cross(q[F[:,1]]-q[F[:,0]],q[F[:,2]]-q[F[:,0]])
        if N[:,ax].sum()*sg<0: F=F[:,::-1]
        p=Part(q,F)
        if tex:
            su,sv=dict(oak=(17,8.5),kraft=(16,16),terrazzo=(24,24),mat=(9,9))[skin]; la=a1 if (a1==lg or a2!=lg) and H[a1]>=H[a2] else a2; lb=a2 if la==a1 else a1
            uu=(q[:,la]+H[la])/su; vv=(q[:,lb]+H[lb])/sv; mu=max(1e-6,2*H[la]/su); mv=max(1e-6,2*H[lb]/sv); uu=uu/max(1,mu)+(ox*(1-min(1,mu))); vv=vv/max(1,mv)+(oy*(1-min(1,mv))); p.UV=PR.uvc(skin,uu,vv)
        else: p.UV=PR.uvc(skin,np.full(len(q),.5),np.full(len(q),.5))
        ps.append(p)
    o=join(ps).xf(t=C); 
    if tex: o.C[:]=U(.92,1.06)
    return o
def oaks(model,x0,x1,d0,d1,u0,u1,r=.10,L=16,mat='F_matte',walk=False):
    n=max(1,round((x1-x0)/L)); w=(x1-x0)/n
    for i in range(n): add(model,mat,slab(x0+i*w+.012,x0+(i+1)*w-.012,d0,d1,u0,u1,r,'oak'),walk)
def tubeP(pts,r,n=8,c='chrome',mat='F_metal',model='store',caps=True): add(model,mat,PR.flat(tube(pts,r,n,caps=caps),c))
def panel(model,w,h,r,at,M=None,mat=None,sub=None): add(model,mat or r[0]+'_paint',K.panel(w,h,r,at,M,sub))
# ---------------------------------------------------------------- fruit laid out
def place(model,d,x,dd,crest,walk=False,tilt=.3,s=1.,yaw=None,tint=None):
    """each its own turn and lean; its highest point at the crest"""
    M=euler(U(0,6.283) if yaw is None else yaw,U(-tilt,tilt),U(-tilt,tilt)); V=np.vstack([p.V for m,p in d.items() if not m.endswith(('leaf',)) or len(d)==1]); body=max(d.items(),key=lambda k:len(k[1].F))[1].V; c=(body.max(0)+body.min(0))/2; q=(body-c)*s@M.T; put(model,{k:p.xf(t=-c) for k,p in d.items()},(x,dd,crest-q[:,2].max()),M,s,walk,tint)
def lod_at(d,front): return 1 if front else 0
def shelf_tag_rail(model,x0,x1,d,u):
    """the black rail along a bin's lip, its price tickets"""
    n=max(1,round((x1-x0)/20)); w=(x1-x0)/n
    for i in range(n):
        a=x0+i*w; nt=max(1,min(12,round(w/2.75))); k=int(U(0,12)); k=k%(13-nt); add(model,'C_paint',Part(np.array([[a,d,u],[a+w,d,u],[a+w,d-.12,u+1.0],[a,d-.12,u+1.0]]),[[0,1,2],[0,2,3]],UV=K.uv(K.RAIL,(k+nt*np.array([0,1,1,0]))/12.,np.array([0,0,1,1]),0)))
def fixture(x0,x1,crest,model='produce',ends=True,back=True,backh=5.2,bd=11.6):
    """a produce island: an oak lip and price rail at the front, black steel sides that climb with the slope, a slatted base"""
    lip=crest-2.25; dl=-4.55
    oaks(model,x0-.25,x1+.25,dl-.55,dl+.25,lip-.42,lip+.10,.16)
    add(model,'F_matte',slab(x0-.1,x1+.1,dl-.30,dl+.15,lip-1.75,lip-.40,.05,'black')); shelf_tag_rail(model,x0+.2,x1-.2,dl-.33,lip-1.50)
    add(model,'F_matte',slab(x0,x1,dl+.1,dl+.6,-66.4,lip-1.7,.05,'char',6)); add(model,'F_matte',slab(x0+.6,x1-.6,dl+.9,dl+1.2,FL,-66.4,.04,'black',8,'d'))
    x=x0+.35
    while x<x1-.8: add(model,'F_matte',slab(x,x+.72,dl-.12,dl+.12,-66.2,lip-1.85,.07,'oak',6,'xXd')); x+=1.12
    if ends:
        for sx in (x0-.22,x1-.10):      # the end cheeks
            pts=[(dl,FL),(bd,FL),(bd,crest+backh),(3.6,crest-.2),(dl,lip)]; V=[];F=[]
            for q in (0,.32): V+=[[sx+q,a,b] for a,b in pts]
            n=5; F+=[[0,2,1],[0,3,2],[0,4,3]]+[[5,6,7],[5,7,8],[5,8,9]]; 
            for i in range(n): j=(i+1)%n; F+=[[i,j,n+j],[i,n+j,n+i]]
            p=Part(np.array(V,float),F); a,b,c=p.V[p.F].transpose(1,0,2); N=np.cross(b-a,c-a); ct=(a+b+c)/3-p.V.mean(0); bad=(N*ct).sum(1)<0; p.F[bad]=p.F[bad][:,::-1]; W=p.V[p.F].reshape(-1,3); p=Part(W,np.arange(len(W)).reshape(-1,3)); add(model,'F_matte',PR.flat(p,'char'))
            tubeP([[sx+.16,dl,lip+.05],[sx+.16,3.6,crest-.15],[sx+.16,bd,crest+backh+.05]],.17,6,'black','F_metal',model)
    if back: add(model,'F_matte',slab(x0,x1,bd,bd+.4,FL,crest+backh+.1,.05,'char',5)); oaks(model,x0-.2,x1+.2,bd-.25,bd+.65,crest+backh+.05,crest+backh+.42,.12)
def bed(model,x0,x1,crest,front=True,back=True,backh=5.2,bd=11.6):
    """black matting under the fruit, following the slope"""
    q=[(-4.4,crest-3.6),(-2.4,crest-2.7),(0,crest-1.9),(3.4,crest-1.9),(bd,crest+backh-1.7)]
    for (a,b),(c,d) in zip(q[:-1],q[1:]):
        nx=max(1,int((x1-x0)/4)); X=np.linspace(x0,x1,nx+1); V=np.r_[np.c_[X,X*0+a,X*0+b],np.c_[X,X*0+c,X*0+d]]; F=[f for i in range(nx) for f in ([i,i+1,nx+2+i],[i,nx+2+i,nx+1+i])]; add(model,'F_matte',PR.flat(Part(V,F),'black'))
def front_rows(model,fn,r,x0,x1,crest,sp=1.62,seed=0,lod=1,rows=((-1.72,.62),(-3.32,1.62))):
    for k,(dd,dr) in enumerate(rows):
        x=x0+r*(.95+(.8 if k%2==0 else 0))
        while x<x1-.75*r: place(model,fn(int(U(0,1e6)),lod),x+U(-.08,.08),dd*r+U(-.1,.1)-(0 if r<=1 else 0),crest-dr*r-U(0,.12),tilt=.8,s=U(.94,1.04)); x+=sp*r+U(0,.12)
def divider(model,x,crest,backh,bd=11.6):
    p=Part(np.array([[x-.07,3.2,crest-1.8],[x-.07,3.2,crest-.1],[x-.07,bd,crest+backh+.1],[x-.07,bd,crest-1.8],[x+.07,3.2,crest-1.8],[x+.07,3.2,crest-.1],[x+.07,bd,crest+backh+.1],[x+.07,bd,crest-1.8]]),[[0,1,2],[0,2,3],[4,6,5],[4,7,6],[1,5,6],[1,6,2],[0,5,1],[0,4,5]]); W=p.V[p.F].reshape(-1,3); add(model,'F_metal',PR.flat(Part(W,np.arange(len(W)).reshape(-1,3)),'black'))
def slope(model,cols,x0,x1,crest,backh=5.2,bd=11.6,lod=0,front_d=4.3):
    """the slope behind him, a kind to a column. cols: [(maker, radius, how close, tilt)]"""
    w=(x1-x0)/len(cols)
    for ci,(fn,r,sp,tilt,s) in enumerate(cols):
        a,b=x0+ci*w,x0+(ci+1)*w
        if ci: divider(model,a,crest,backh)
        L=math.hypot(bd-front_d,backh); st=1.5*r*sp; n=max(2,int(L/st)); k=0
        for i in range(n):
            t=(i+.15)/n; dd=front_d+(bd-front_d-.6*r)*t; u=crest-.45+(backh-.1)*t; x=a+r*(1.02+(.78*sp if i%2 else 0))
            while x<b-.70*r: place(model,fn(int(U(0,1e6)),lod if i else max(lod,1)),x+U(-.1,.1)*r,dd+U(-.12,.12)*r,u+.95*r*.55+U(-.12,.08)*r,tilt=tilt,s=s*U(.93,1.05)); x+=1.66*r*sp+U(0,.1)
def signholder(model,name,x,d,u,w=4.4,h=5.5,yaw=0,glowtop=False):
    """a painted sign in a slim black frame on a brass stem, a little lamp over it"""
    M=rot_z(yaw)@rot_x(-.07); add(model,'%s_paint'%K.SIGN[name][0],K.panel(w+.02,h,K.SIGN[name],(0,-.17,0)).xf(M=M,t=(x,d,u)))
    for (a,b,c,e) in ((-w/2-.16,w/2+.16,-.16,.02),(-w/2-.16,w/2+.16,h-.02,h+.16),(-w/2-.16,-w/2+.02,-.1,h+.1),(w/2-.02,w/2+.16,-.1,h+.1)): add(model,'F_metal',slab(a,b,-.14,.10,c,e,.04,'black').xf(M=M,t=(x,d,u)))
    add(model,'F_matte',slab(-w/2,w/2,-.02,.06,0,h,.0,'char',3,'D').xf(M=M,t=(x,d,u)))
    for sx in (-.3*w,.3*w): tubeP([[x+sx,d+.05,u-1.6],[x+sx,d+.05,u]],.08,6,'brass','F_metal',model)
def pendant(x,d,u,s=1.,top=20,c='black',model='store'):
    """a black dome lamp on its cord; the bulb's face glows"""
    p=revolve(densify([(1.75,0),(1.72,.25),(1.45,.95),(.8,1.5),(.35,1.7),(.30,2.2),(0,2.25)],.3),22); add(model,'F_paint',PR.flat(p,c).xf(s=(s,)*3,t=(x,d,u))); q=revolve([(0,.22),(1.60,.12)],22); q.F=q.F[:,::-1]; add(model,'F_glow',PR.flat(q,'warm').xf(s=(s,)*3,t=(x,d,u))); i=revolve([(1.60,.12),(1.73,0)],22); add(model,'F_paint',PR.flat(i,'cream').xf(s=(s,)*3,t=(x,d,u))); tubeP([[x,d,u+2.2*s],[x,d,top]],.06,4,'black','F_matte',model,False)
# ---------------------------------------------------------------- the path's own fruit
def pathrow(model,fn,r,c0,c1,row,sp=1.5,lod=2,tilt=.32):
    x=c0+.75*r
    while x<=c1+1-.55*r: place(model,fn(int(U(0,1e6)),lod),x,0,-row,True,tilt,U(.97,1.03)); x+=sp*r
A=lambda k:(lambda s,l:PR.apple(s,l,k)); O=lambda k:(lambda s,l:PR.orange(s,l,k))
def apples():
    s=S['apples']; a,b,cr=s['c0']-.6,s['c1']+1.6,-44.; bed('produce',a,b,cr); fixture(a,b,cr); pathrow('produce',A('red'),1.,s['c0'],s['c1'],44); front_rows('produce',A('red'),1.,a,b,cr)
    slope('produce',[(A('green'),1.,1.,.8,1.),(PR.pear,1.,.98,.9,1.),(A('pink'),1.,1.,.8,1.)],a+.2,b-.2,cr)
    signholder('produce','apples',a+5.6,12.6,cr+6.4); signholder('produce','fresh',a+18.6,12.8,cr+6.4,4.2,4.2)
def oranges():
    s=S['oranges']; a,b,cr=s['c0']-.6,s['c1']+1.6,-44.; bed('produce',a,b,cr,backh=0); fixture(a,b,cr,back=False,ends=False)
    def prof(x):
        for p,q,t in s['steps']:
            if p<=x<q+1: return t
        return 44
    # the pyramid: his row on the crest; courses under it; each row nearer us a course lower
    for p,q,t in s['steps']: pathrow('produce',O('orange'),1.,p,q,t,1.5,2,.8)
    for dd,dr in ((-1.65,.70),(-3.2,1.75)):
        x=a+.9+(.8 if dr<1 else 0)
        while x<b-.7:
            t=prof(x)
            for k in range(6):
                c=t+dr+1.72*k
                if c<=44+dr+.01 or k==0: place('produce',PR.orange(int(U(0,1e6)),1),x+U(-.07,.07)+(.8 if k%2 else 0),dd-.24*k*(1 if dr<1 else .55),-min(c,44+dr)-U(0,.1),tilt=1.2,s=U(.95,1.03))
                if c>44+dr: break
            x+=1.62
    for p,q,t in s['steps']:       # courses right under his feet, seen at the ends of the steps
        for k in (1,2,3,4):
            if t+1.75*k<=44.3:
                x=p+.75+(.75 if k%2 else 0)
                while x<=q+.9: place('produce',PR.orange(int(U(0,1e6)),0),x,.1,-t-1.75*k,tilt=1.2); x+=1.6
    for i,(x,dd,u,k,sd) in enumerate(((33.4,-3.1,-43.55,'orange',.2),(43.0,-3.0,-39.35,'orange',-.4),(55.6,-3.05,-41.4,'orange',.5),(62.2,-3.3,-45.35,'orange',-.2))): put('produce',PR.halfcut(k,i),(x,dd-.55,u),rot_z(sd)@rot_x(1.05),1.02)
    # behind: orange crates from Fungo Farms, stepped like the heap, each full of something sour or sweet
    kinds=['lemon','lime','orange']; x=a+.4; i=0; hs=[(3.4,0),(5.0,1),(6.6,2),(8.4,0),(8.4,1),(6.6,2),(5.0,0),(3.4,1)]; w=(b-a-.8)/len(hs)
    for (h,kd) in hs:
        top=cr+h-1.6; xa,xb=x+.12,x+w-.12; u=cr-3.2
        while u<top-.2:
            hh=min(4.1,top-u); crate('produce',xa,xb,4.4,9.6,u,u+hh,open_top=(u+hh>=top-.01),label='farms' if hh>3 else None); u+=hh+.02
        for r_,dd in enumerate((5.4,7.0,8.6)):
            xx=xa+1.15+(.6 if r_%2 else 0)
            while xx<xb-.8: place('produce',PR.orange(int(U(0,1e6)),0 if r_ else 1,kinds[kd]),xx,dd,top+.75+.32*r_,tilt=1.0,s=1.0 if kinds[kd]!='lime' else 1.15); xx+=1.62
        x+=w; i+=1
    signholder('produce','oranges',38.0,11.2,cr+7.4,5.0,6.2); signholder('produce','lemons',60.5,11.2,cr+5.6,4.4,5.4)
def crate(model,x0,x1,d0,d1,u0,u1,open_top=False,label=None,walk=False,cell='oak',n=None):
    """a slatted wooden crate, its label pasted across the front"""
    h=u1-u0; n=n or max(2,round(h/1.25)); sl=h/n
    for i in range(n):
        a,b=u0+i*sl+.07,u0+(i+1)*sl-.07; add(model,'F_matte',slab(x0+.1,x1-.1,d0,d0+.2,a,b,.05,'oak',4)); 
        for xa in (x0,x1-.2): add(model,'F_matte',slab(xa,xa+.2,d0+.15,d1,a,b,.05,'oak',4,'xXuU'))
    for xx in (x0+.25,x1-.25): add(model,'F_matte',slab(xx-.25,xx+.25,d0-.08,d0+.35,u0,u1-.02,.06,'oak',4))
    if label: q=min(h-.5,(x1-x0)*.72); r=K.SIGN[label] if isinstance(label,str) else label; add(model,r[0]+'_paint',K.panel(q,q,r,((x0+x1)/2,d0-.11,u0+(h-q)/2)))
    if not open_top:
        m=max(3,round((d1-d0)/1.15)); w=(d1-d0)/m
        for i in range(m): add(model,'F_matte',slab(x0-.03,x1+.03,d0+i*w+.05,d0+(i+1)*w-.05,u1-.26,u1,.06,'oak',4),walk)
    add(model,'F_matte',slab(x0+.3,x1-.3,d0+.3,d1-.2,u0,max(u0+.1,u1-(1.5 if open_top else .3)),0,'black',5,'dU'))
def bananas():
    s=S['bananas']; px,pd=s['pole'],5.2; H=s['hang']; ut=max(-h for _,h,_ in H)+2.6
    # the tree: a brass-footed black stand, a brass arm and hook to each bunch
    tubeP([[px,pd,FL],[px,pd,ut]],.36,16,'black','F_metal','produce'); add('produce','F_metal',PR.flat(revolve(densify([(0,0),(3.6,0),(3.7,.3),(3.3,.55),(.8,.9),(.5,1.6),(0,1.6)],.4),30),'brass').xf(t=(px,pd,FL))); add('produce','F_metal',PR.flat(revolve([(0,-.5),(.5,-.3),(.62,.1),(.45,.5),(0,.7)],18),'brass').xf(t=(px,pd,ut)))
    def arm(hx,hd,uh,model='produce'):
        ua=uh+1.8; tubeP([[px,pd,ua-.8],[px+(hx-px)*.25,pd-(pd-hd)*.2,ua+.55],[px+(hx-px)*.75,pd-(pd-hd)*.7,ua+.45],[hx,hd,uh+.9],[hx,hd,uh+.05],[hx+.22,hd,uh-.28],[hx+.46,hd,uh-.02]],[.17,.16,.14,.12,.10,.09,.07],10,'brass','F_metal',model); add(model,'F_metal',PR.flat(revolve([(.40,-.4),(.52,-.35),(.52,.35),(.40,.4)],16),'brass').xf(t=(px,pd,ua-.8)))
    for i,(hc,hk,hn) in enumerate(H):
        hx,hd,uh=hc+.5,2.0,-hk+.35; arm(hx,hd,uh); uA=uh-.75; m='bn%d'%i
        add('bananas',m+'__F_matte',PR.flat(tube([[hx+.22,hd,uh-.2],[hx+.05,hd+.05,uA+.8],[hx,hd+.3,uA-3.2]],.06,6),'cream'))
        for j,(uc,nf,yaw,dz) in enumerate(((uA,(6,5),U(-.2,.2),0),(uA-.2,(5,4),math.pi+U(-.3,.3),.1),(uA-3.9,(5,5),U(-.4,.4)+.3,.05),(uA-4.1,(4,4),math.pi+U(-.4,.4),.15))):
            for mm,p in PR.bunch(200+i*7+j,nf,4.7,1 if j in(0,2) else 0).items(): add('bananas',m+'__'+mm,p.xf(M=euler(yaw,U(-.05,.05),U(-.06,.06)),t=(hx,hd+dz,uc)))
    for i,(hx,uh,yaw) in enumerate(((72.6,-24.6,.4),(79.6,-20.6,-.3),(85.2,-23.4,.2),(89.6,-28.5,-.5),(75.4,-35.5,.1),(82.4,-34.0,-.2),(70.2,-31.5,.5))):
        hd=8.6; arm(hx,hd,uh)
        for j in range(3): put('produce',PR.bunch(300+i*7+j,(5,4),4.6,0),(hx+U(-.25,.25),hd+U(-.2,.2),uh-.9-j*2.9),euler(yaw+j*1.9,U(-.05,.05),U(-.06,.06)))
    signholder('produce','bananas',66.0,12.0,-39.0,5.0,6.2)
    a,b,row=s['pine']; u=FL; k=0
    while u<-row-.1: h=min(5.6,-row-u); h=h if -row-u-h>2 or -row-u-h<.1 else (-row-u)/2; crate('produce',a+.02+(.12 if k%2 else 0),b+.98-(.1 if k%2 else 0),-2.4,2.6,u,u+h,walk=(u+h>=-row-.01),label='pineapple' if u+h>=-row-.01 else 'farms'); u+=h; k+=1
    for i in range(4): put('produce',PR.pineapple(90+i,1 if i%2==0 else 1),(a+.9+i*1.5,3.2+.7*(i%2),-row-.2),euler(U(0,6.3),U(-.07,.07),U(-.07,.07)),.86)
    for i in range(5): put('produce',PR.pineapple(70+i,0),(a-.6+i*1.75,5.6+U(-.2,.2),-row-3.2+.2*(i%2)),euler(U(0,6.3),U(-.1,.1),U(-.1,.1)),.95)
    crate('produce',a-1.6,b+2.4,3.0,7.4,FL,-row-2.9,open_top=True,label=None,n=16)
def melons():
    s=S['melons']; a,b,cr=s['c0']-.6,s['c1']+1.6,-45.; md='produce'
    # the bin: printed corrugated board, its top edge raw; Eric's sign standing in it
    for (xa,xb,da,db,f) in ((a,b,-4.4,-3.9,'dUDxX'),(a,a+.5,-4.0,12,'xXU'),(b-.5,b,-4.0,12,'xXU'),(a,b,11.6,12.1,'dU')): add(md,'F_matte',slab(xa,xb,da,db,FL+2,cr-.9,.14,'kraft',4,f))
    add(md,'F_paint',slab(a+.15,b-.15,-4.45,-4.38,cr-3.6,cr-1.25,.02,'green',5,'d')); add(md,'F_paint',slab(a+.15,b-.15,-4.46,-4.385,cr-3.95,cr-3.7,.02,'pepr',5,'d')); 
    x=a+3
    while x<b-2: put(md,PR.halfcut('melon',int(x),1.0),(x,-4.52,cr-2.45),rot_x(1.571),1); x+=4.6
    for xx in np.arange(a-.3,b-1,2.): add(md,'F_matte',slab(xx,xx+1.5,-4.9,12.4,FL+1.5,FL+1.95,.05,'oak',8))
    for i,(p,q,row) in enumerate(s['melons']): ax=(q+1-p)/2; put(md,PR.watermelon(100+i,2,ax,ax*.76),((p+q+1)/2,0,-row-2*ax*.76),euler(U(-.05,.05),0,0),None,True)
    for x,ax in ((107.9,2.3),(118.4,2.2),(100.0,1.9),(128.0,2.0)): put(md,PR.watermelon(int(x),1,ax*1.25,ax*.95),(x,-2.0,cr-.2-ax*1.2),euler(U(-.6,.6),U(-.1,.1),U(-.1,.1)))
    k=0
    for dd,bs,lod in ((4.8,cr-3.4,1),(8.6,cr-1.6,0)):
        x=a+3+(k%2)*2.5
        while x<b-1.5: ax=U(3.1,3.9); put(md,PR.watermelon(110+k,lod,ax,ax*U(.74,.80)),(x,dd+U(-.3,.3),bs+U(-.2,.2)),euler(U(-.8,.8),U(-.1,.1),U(-.15,.15))); k+=1; x+=ax*2+U(.1,.7)
    # behind: a slanted ice table of cut halves in a row, cantaloupes over them
    add(md,'F_matte',slab(a,b,12.6,19.4,FL,cr+2.2,.1,'char',5)); oaks(md,a-.2,b+.2,12.2,12.9,cr+1.9,cr+2.5,.12)
    x=a+2.4; k=0
    while x<b-1.6: put(md,PR.halfcut('melon',k,2.15),(x+U(-.1,.1),14.0,cr+4.3),euler(U(-.12,.12),0,0)@rot_x(1.12)); x+=4.55; k+=1
    x=a+2.2; k=0
    while x<b-1.4: put(md,PR.cantaloupe(k,0,1.55),(x,17.0+U(-.2,.2),cr+6.4+U(-.1,.1)),euler(U(0,6),U(-.3,.3),U(-.3,.3))); x+=3.05; k+=1
    signholder(md,'melons',114.5,19.8,cr+8.0,6.2,7.4)
def veg():
    s=S['veg']; a,b,cr=s['c0']-.6,s['c1']+1.6,-44.; md='produce'; ca,cb,_=s['cabb']; mid=cb+1.
    bed(md,a,mid,cr); fixture(a,b,cr,back=False,ends=False)
    for i in range(5): put(md,PR.lettuceish(120+i,2),(ca+1.6+i*3.1,0,cr-1.95),euler(U(0,6.28),U(-.06,.06),U(-.06,.06)),None,True)
    for i in range(7): place(md,PR.lettuceish(130+i,1,1.25),a+1.2+i*2.35+U(-.1,.1),-2.95,cr-1.35-U(0,.15),tilt=.4)
    leaf=lambda c:(lambda s_,l:PR.leafy(s_,l,1.7,c)); pep=lambda s_,l:PR.pepper(s_,l,['pepr','pepy','pepo','pepg'][s_%4])
    head=lambda c:(lambda s_,l:(lambda d:[p.C.__imul__(np.array(c)) for p in d.values()] and d)(PR.lettuceish(s_,1,1.32)))
    slope(md,[(head((1.12,1.05,.70)),1.32,.82,.5,1.),(PR.carrot,.72,.95,.12,1.),(head((1.15,.34,.80)),1.32,.82,.5,1.)],a+.2,mid-.1,cr); add(md,'F_matte',slab(a,mid,11.6,12,FL,cr+5.3,.05,'char',5)); oaks(md,a-.2,mid+.2,11.35,12.25,cr+5.25,cr+5.62,.12)
    signholder(md,'cabbage',a+4.6,12.9,cr+6.4,4.4,5.4); signholder(md,'nothrow',a+12.4,12.9,cr+6.4,4.4,5.4)
    fnr={'tomato':(PR.tomato,1.),'potato':(PR.potato,1.45),'onion':(PR.onion,.8)}
    for (ta,tb,row,kind) in s['tiers']:
        fn,r=fnr[kind]; c=-float(row); pathrow(md,fn,r,ta,tb,row,1.5 if kind!='potato' else 1.9,2,.3 if kind!='onion' else .25)
        for dd,dr in ((-1.6,.62),(-3.05,1.55)) if r<=1 else ((-2.35,.9),):
            x=ta+r*(.7+(.8 if dr<1 else 0))
            while x<tb+1-.5*r: place(md,fn(int(U(0,1e6)),1),x+U(-.06,.06),dd,c-dr-U(0,.1),tilt=.8,s=U(.94,1.03)); x+=(1.55 if kind!='potato' else 1.75)*r
        if row<44:      # each step up is a crate of its own
            crate(md,ta-.05,tb+1.05,-4.2,3.6,cr-2.0,c-1.25,open_top=True,label=None)
        else: bed(md,ta-.4,tb+1,cr)
        # its own slope behind
        bk={'tomato':[(PR.tomato,1.,1.,.7,1.)],'potato':[(PR.potato,1.45,.70,.7,1.)],'onion':[(lambda s_,l:PR.onion(s_,l,'r'),.8,1.,.5,1.)] if ta<166 else [(pep,1.,1.08,.7,1.),(PR.eggplant,.95,1.05,.5,1.)]}[kind]
        slope(md,bk,ta,tb+1,c,4.4); add(md,'F_matte',slab(ta-.05,tb+1.05,11.4,11.8,FL,c+4.5,.05,'char',5)); add(md,'F_matte',slab(ta-.1,ta+.1,3.4,11.6,cr-2,c-.5,.03,'black',4,'xX')); oaks(md,ta-.15,tb+1.15,11.2,12.0,c+4.45,c+4.8,.12)
        divider(md,ta,c,4.4)
    for (nm,x,u) in (('tomatoes',151.,-44.),('potatoes',157.,-42.),('onions',164.6,-40.),('peppers',172.6,-38.)): signholder(md,nm,x,12.8,u+5.6,4.3,5.3)
    sx=(b-.1); add(md,'F_matte',slab(sx,sx+.35,-4.2,11.8,FL,-38.9,.06,'char',4,'xXU'))
# ---------------------------------------------------------------- hanging scale (its parts move: names as the game knows them)
def scale():
    DY=10.2; z='scale'
    pan=revolve(densify([(0,-.36),(1.,-.33),(1.55,-.17),(1.72,-.02),(1.80,.02),(1.72,.02),(1.5,-.10),(1.,-.25),(0,-.28)],.1),44); pp=[pan.xf(t=(0,0,-DY))]
    for k in range(3):
        a=k*2.094+.5; p0=np.array([1.7*math.cos(a),1.7*math.sin(a),-DY]); p1=np.array([0,0,-DY+6.2]); dv=(p1-p0)/np.linalg.norm(p1-p0); s1=np.cross(dv,[0,0,1.]); s1/=np.linalg.norm(s1); s2=np.cross(dv,s1)
        for i in range(22): c=lerp(p0,p1,(i+.5)/22); e=s1 if i%2 else s2; pp.append(tube([c+e*.085*math.cos(q)+dv*.185*math.sin(q) for q in np.linspace(0,2*np.pi,11)],.026,5,caps=False))
    pp.append(tube([[0,0,-DY+6.2],[0,0,-DY+6.9],[.25,0,-DY+7.15],[.1,0,-DY+7.45]],.09,8)); add(z,'sc_pan__F_metal',PR.flat(join(pp),'chrome')); add(z,'sc_shaft__F_metal',PR.flat(tube([[0,0,0],[0,0,1]],.075,10),'brass'))
    rx=rot_x(math.pi/2); body=revolve(densify([(0,-.55),(2.5,-.55),(2.78,-.32),(2.82,0),(2.78,.32),(2.5,.55),(0,.55)],.2),52).xf(M=rx,t=(0,.2,0)); add(z,'sc_fix__F_paint',PR.flat(join([body,tube([[0,.2,2.75],[0,.2,3.6]],.3,10),tube([[0,0,-2.6],[0,0,-2.95]],.24,10)]),'teal')); add(z,'sc_fix__F_metal',PR.flat(join([revolve([(2.3,-.06),(2.52,0),(2.58,.12),(2.44,.2),(2.3,.12)],52).xf(M=rx,t=(0,-.42,0)),tube([[0,.2,3.6],[0,.2,60]],.08,6,caps=False)]),'brass'))
    fc=revolve([(0,0),(1.2,0),(2.35,0)],52).xf(M=rx,t=(0,-.40,0)); tk=[]
    for k in range(60):
        big=k%5==0; L=.34 if big else .16; tk.append(box(.05 if big else .022,.012,L/2).xf(t=(0,0,2.18-L/2)).xf(M=rot_y(-k*math.pi/30),t=(0,-.42,0)))
    add(z,'sc_fix__F_matte',join([PR.flat(fc,'cream'),PR.flat(join(tk+[revolve([(0,0),(.2,0),(.2,.1),(0,.12)],14).xf(M=rx,t=(0,-.44,0))]),'black')])); add(z,'sc_fix__glass',PR.flat(revolve([(0,.18),(1.2,.14),(2.3,0)],40).xf(M=rx,t=(0,-.45,0)),'white'))
    add(z,'sc_needle__F_paint',PR.flat(join([Part(np.array([[-.09,-.49,-.35],[.09,-.49,-.35],[.02,-.49,1.95],[-.02,-.49,1.95]]),[[0,1,2],[0,2,3]])]),'pepr'))
# ---------------------------------------------------------------- the freezer: outside, glass, goods, the Dino battle's stage
def fpane(xa,xb,d,ua,ub): p=Part([[xa,d,ua],[xb,d,ua],[xb,d,ub],[xa,d,ub]],[[0,1,2],[0,2,3]],UV=np.array([[0,0],[1,0],[1,1],[0,1]],float)); p.C[:]=[min(1,(xb-xa)/100),min(1,(ub-ua)/40),.5]; return p
def icicles(model,x0,x1,d,u,n,seed,L=(.4,1.5)):
    r=rng(seed)
    for i in range(n): x=r.uniform(x0,x1); l=r.uniform(*L); w=r.uniform(.07,.17); p=revolve([(0,-l),(w*.35,-l*.7),(w*.75,-l*.3),(w,0),(0,.02)],7,lambda th,t,R_,z:1+.18*np.cos(3*th+z*9)); add(model,'F_ice',PR.flat(p,'cold').xf(t=(x,d+r.uniform(-.1,.1),u)))
def frostbank(model,x0,x1,d0,d1,u,seed,h=.5,back=True):
    """drifted frost along the back of the floor and over the goods"""
    nx=max(4,int((x1-x0)/.7)); p=sheet(lambda a,b:np.stack([x0+(x1-x0)*a,d0+(d1-d0)*b,u+0*a],-1),nx+1,7); q=p.V; e=np.sin(np.pi*np.clip(p.u,0,1))**.3; q[:,2]+=h*(p.v**1.5)*e*(1+.55*smooth_noise(q*[.5,.6,0],seed,1.))+.03*smooth_noise(q,seed+1,3); add(model,'F_frost',PR.flat(p,'cold'))
def freezer():
    s=S['freezer']; c0,c1=s['c0'],s['c1']; RAIL=-float(s['rail']); FLR=-float(s['floor']); LIP=FLR-1; x0,x1=c0-.4,c1+1.4; DF,DB=-4.3,9.5; md='freezer'; EL,ER=c0+1.,float(c1); GF,GB=DF+.35,DB-.35
    add(md,'F_paint',slab(x0,x1,DF,DB,FL+2,LIP,.7,'black',3)); add(md,'F_matte',slab(x0+.6,x1-.6,DF+.6,DB-.6,FL,FL+2.3,.2,'char',8)); add(md,'F_metal',slab(x0-.12,x1+.12,DF-.12,DB+.12,LIP-.35,LIP+.2,.2,'chrome',3))
    x=x0+1.
    while x<x1-1: add(md,'F_matte',slab(x,x+.72,DF-.1,DF+.1,FL+2.6,LIP-1.6,.07,'oak',5,'xXd')); x+=1.12
    add(md,'F_glow',slab(x0+.6,x1-.6,DF-.10,DF-.02,LIP-1.05,LIP-.80,.03,'ice',4,'d'))
    xs=[EL]+[float(v) for v in np.linspace(EL,ER,6)[1:-1]]+[ER]
    for xc in xs:
        for dd in (GF,GB): add(md,'F_metal',slab(xc-.10,xc+.10,dd-.10,dd+.10,LIP,RAIL-.1,.08,'black',1.5))
    for a,b in zip(xs[:-1],xs[1:]):
        for dd in (GF,GB): add(md,'fglass',fpane(a+.16,b-.16,dd,LIP+.2,RAIL-.3))
    for xc in (EL,ER):
        p=Part([[xc,GF+.2,LIP+.2],[xc,GB-.2,LIP+.2],[xc,GB-.2,RAIL-.3],[xc,GF+.2,RAIL-.3]],[[0,1,2],[0,2,3]],UV=np.array([[0,0],[1,0],[1,1],[0,1]],float)); p.C[:]=[min(1,(GB-GF)/100),min(1,(RAIL-LIP)/40),.5]; add(md,'fglass',p)
        add(md,'F_metal',slab(xc-1,xc+1,GF-.25,GB+.25,RAIL-.45,RAIL,.14,'chrome',1.5),True)
        for dd in (GF,GB): add(md,'F_metal',slab(xc-1,xc+1,dd-.25,dd+.25,LIP,RAIL-.3,.12,'black',2))
        icicles(md,xc-.9,xc+.9,GB-1.2,RAIL-.45,5,int(xc))
    for dd in (GF,GB): tubeP([[a,dd,RAIL-.15] for a in np.linspace(EL,ER,22)],.22,10,'chrome','F_metal',md); tubeP([[a,dd,LIP+.15] for a in np.linspace(EL,ER,22)],.14,8,'chrome','F_metal',md)
    # inside: packed frost underfoot, a frosted back wall with a cold tube of light, black wire bays
    p=slab(EL+.3,ER-.3,GF+.3,GB-.3,LIP,FLR,.12,'cold',1.0); t=p.V[:,2]>FLR-.05; ed=np.abs(p.V[:,1])>.9; p.V[t&ed,2]+=(.09*smooth_noise(p.V[t&ed]*[.6,.8,0],3,1.)); add(md,'F_frost',p,True)
    add(md,'F_frost',slab(EL+.3,ER-.3,GB-.9,GB-.6,FLR,RAIL-1,.05,'ice',1.6,'d')); add(md,'F_glow',slab(EL+.6,ER-.6,GB-1.2,GB-.95,RAIL-1.7,RAIL-1.35,.08,'cold',4)); frostbank(md,EL+.4,ER-.4,5.4,GB-.6,FLR,7,1.2); icicles(md,EL+1,ER-1,GB-1.1,RAIL-1.75,70,5)
    D_=s['dino']; hole=(D_['x']-D_['W']/2-1.2,D_['x']+D_['W']/2+1.2); bays=['pizza','pops','broc','tub','pizza','waffle','pops','broc']; bw=(ER-EL-1)/8
    def frost_top(d,k=.55):      # frost settles on what faces up
        o={}
        for m,p in d.items():
            N=normals(p); f=np.clip(sstep(.4,.95,N[:,2])*k*(.6+.8*smooth_noise(p.V*2,9,1.5)),0,.75); q=p.copy(); q.C=q.C*(1-f)[:,None]+np.array([1.5,1.65,1.85])*f[:,None]; o[m]=q
        return o
    def goods(kind,w,h,dp,lod=1):
        if kind=='pizza': return K.carton(w,h,dp,K.G(1,7),K.G(1,7),K.G(0,7),lod,fsub=(.02,.06,.98,.94),tsub=(0,0,1,1))
        if kind=='pops': return K.carton(w,h,dp,K.G(2,5),K.G(2,5),K.G(2,5),lod,fsub=(.06,.50,.94,.96),ssub=(.06,.5,.94,.96),tsub=(0,.2,1,.9))
        if kind=='broc': return K.carton(w,h,dp,K.G(2,7),K.G(3,6),K.G(3,5),lod,fsub=(.02,.02,.98,.98),ssub=(0,.3,1,.7),tsub=(0,0,1,1))
        if kind=='waffle': return K.carton(w,h,dp,K.NN(11),K.NN(11),K.NN(11),lod,fsub=(0,.52,1,.98),ssub=(0,.52,1,.98),tsub=(0,0,1,1))
        return K.tub(K.NB['tub'],1.25,2.5,lod,[(.93,.42,.10),(.16,.36,.72),(.75,.12,.30)][int(U(0,3))])
    for bi,kind in enumerate(bays):
        xa,xb=EL+.5+bi*bw,EL+.5+(bi+1)*bw
        if bi and not hole[0]-.5<xa<hole[1]+.5 and xa<224:
            for uu in np.arange(FLR+.9,RAIL-2.2,1.3): tubeP([[xa,3.4,uu],[xa,GB-.7,uu]],.045,5,'black','F_metal',md)
            for dd in np.arange(3.4,GB-.6,.75): tubeP([[xa,dd,FLR],[xa,dd,RAIL-2.4]],.04,4,'black','F_metal',md,False)
        if xb>hole[0] and xa<hole[1]:
            # stand-up packs peeking in beside the Dino box
            for (p,q) in ((xa+.4,min(xb-.3,hole[0])),(max(xa+.3,hole[1]),xb-.4)):
                if q-p>1.4:
                    n=max(1,int((q-p)/3.1)); w=(q-p)/n
                    for i in range(n): put(md,frost_top(K.carton(min(3.,w-.15),4.0,1.2,*K.ART['broc'])),(p+(i+.5)*w,5.4,FLR),euler(U(-.1,.1),0,0))
            continue
        top=RAIL-3.2-U(0,1.6)
        if kind=='tub':
            for dd in (4.4,7.1):
                for xx in np.arange(xa+1.45,xb-1.1,2.75):
                    uu=FLR
                    while uu+2.5<=top: g=goods('tub',0,0,0,1 if dd<5 else 0); put(md,frost_top(g) if uu+5>top else g,(xx,dd,uu),euler(U(-.5,.5),0,0)); uu+=2.5
        else:
            nx,w,dp,h=dict(pizza=(1,bw-.7,5.2,1.0),pops=(2,bw*.45,3.6,1.7),broc=(2,bw*.45,3.8,1.35),waffle=(2,bw*.45,3.6,2.0))[kind]
            for c in range(nx):
                uu=FLR; cx=(xa+xb)/2 if nx==1 else xa+(c+.5)*bw/2
                while uu+h<=top: g=goods(kind,w,h-.03,dp); put(md,frost_top(g) if uu+2*h>top else g,(cx+U(-.12,.12),3.2+dp/2+U(-.1,.1),uu),euler(U(-.05,.05),0,0)); uu+=h
            frostbank(md,xa+.5,xb-.5,3.6,GB-.8,uu-.02,bi,.35)
    for (a,b,t) in s['stairs']:
        kd=['pizza','pops','broc'][(a//4)%3]; w=b+1-a-.1; h={'pizza':1.0,'pops':1.5,'broc':1.25}[kd]; n=max(1,int(round((-t-FLR)/h))); hh=(-t-FLR)/n
        for dd in (0.,-2.15,2.15):
            for j in range(n): g=goods(kd,w,hh-.02,2.1); put(md,frost_top(g,.7) if j==n-1 else g,((a+b+1)/2,dd,FLR+j*hh+(.02 if j==n-1 else 0)),euler(U(-.02,.02),0,0) if dd else np.eye(3),None,dd==0. and j==n-1)
    signholder(md,'frigid',EL+7.6,DB+1.2,RAIL+1.2,5.2,6.4)
# ---------------------------------------------------------------- the checkout
def checkout():
    s=S['checkout']; c0,c1=s['c0'],s['c1']; u=-float(s['top']); x0,x1=c0-.5,c1+1.5; DF,DB=-4.,4.2; md='checkout'; ba,bb=s['belt']; sa,sb=s['scan']
    # the counter: oak slats over black, a white quartz top, the belt let in between steel edges
    add(md,'F_matte',slab(x0,x1,DF+.15,DB,FL+2,u-.6,.1,'char',3)); add(md,'F_matte',slab(x0+.5,x1-.5,DF+.7,DB-.5,FL,FL+2.1,.05,'black',8)); add(md,'F_glow',slab(x0+.3,x1-.3,DF-.02,DF+.10,u-.98,u-.80,.03,'warm',4,'d'))
    x=x0+.3
    while x<x1-.8: add(md,'F_matte',slab(x,x+.72,DF-.02,DF+.22,FL+2.4,u-1.18,.07,'oak',3,'xXdU')); x+=1.12
    def quartz(a,b,d0,d1,u0,u1,walk=False): p=slab(a,b,d0,d1,u0,u1,.14,'white',1.5); add(md,'F_gloss',p,walk)
    quartz(x0-.15,ba,DF-.35,DB+.1,u-.62,u,True); quartz(sa,sb+1,DF-.35,DB+.1,u-.62,u,True); quartz(sb+1,x1+.1,DF-.35,DB+.1,u-.62,u,True); quartz(ba,bb+1,DF-.35,-3.1,u-.62,u+.10); quartz(ba,bb+1,3.1,DB+.1,u-.62,u+.35)
    for dd in (-3.05,3.05): add(md,'F_metal',slab(ba,bb+1,dd-.07,dd+.07,u-.3,u+.05,.03,'steel',3))
    add(md,'F_rubber',slab(ba,bb+1,-3.0,3.0,u-.5,u,.0,'belt',1.5),True)
    for xx in (ba,bb+1): add(md,'F_metal',slab(xx-.12,xx+.12,-3.0,3.0,u-.4,u+.004,.05,'steel',2))
    # scanner bed and tower
    add(md,'F_metal',slab(sa+.7,sb+.3,-2.5,2.3,u-.05,u+.006,.0,'steel',2,'U')); add(md,'F_gloss',slab(sa+1.2,sb-.2,-1.9,1.9,u-.05,u+.014,.0,'black',2,'U'))
    add(md,'F_paint',slab(sa+.3,sb+.7,2.5,4.6,u,u+7.2,.45,'char',1.5)); add(md,'F_metal',slab(sa+.9,sb+.1,2.42,2.55,u+.7,u+6.3,.10,'steel',2)); add(md,'F_gloss',slab(sa+1.2,sb-.2,2.36,2.46,u+1.,u+6.,.05,'black',2))
    # the screen on its arm: the total
    tubeP([[sb+2.6,3.6,u],[sb+2.6,3.6,u+6.6],[sb+2.5,3.0,u+7.6]],.22,12,'black','F_metal',md); M=rot_z(-.10)@rot_x(.10); add(md,'F_paint',slab(-2.4,2.4,-.12,.28,-.15,3.85,.18,'black',2).xf(M=M,t=(sb+2.5,2.9,u+7.4))); add(md,'C_glow',K.panel(4.4,3.5,K.TOTAL,(0,-.15,.1)).xf(M=M,t=(sb+2.5,2.9,u+7.4)))
    tubeP([[sb+4.4,-1.8+4,u],[sb+4.4,2.2,u+2.4]],.16,10,'black','F_metal',md); M=rot_x(-.55); add(md,'F_paint',slab(-.95,.95,-.15,.25,-.1,3.0,.14,'black',2).xf(M=M,t=(sb+4.4,2.0,u+2.2))); add(md,'C_paint',K.panel(1.75,2.8,K.PIN,(0,-.17,.05)).xf(M=M,t=(sb+4.4,2.0,u+2.2)))
    # lane light: a lit 7
    tubeP([[x1-3,5.2,FL],[x1-3,5.2,u+13]],.3,12,'black','F_metal',md); add(md,'F_paint',slab(x1-4.7,x1-1.3,4.3,6.1,u+12.8,u+17.8,.35,'black',2)); add(md,'C_glow',K.panel(2.9,4.4,K.SEVEN,(x1-3,4.24,u+13.1)))
    a,b,row=s['stand']; add(md,'F_matte',slab(a-.2,b+1.4,DF,DB+2,u-1,-row-.4,.2,'char',2)); 
    x=a-.05
    while x<b+1.0: add(md,'F_matte',slab(x,x+.72,DF-.12,DF+.1,u-.6,-row-.6,.07,'oak',4,'xXd')); x+=1.12
    quartz(a-.35,b+1.55,DF-.2,DB+2.1,-row-.45,-row,True)
    M=rot_z(-.25)@rot_x(-.12); add(md,'F_paint',slab(-2.6,2.6,-.12,.28,-.15,3.3,.18,'black',2).xf(M=M,t=(a+1.8,3.4,-row+1.9))); add(md,'C_glow',K.panel(4.8,3.,K.UI,(0,-.15,.08)).xf(M=M,t=(a+1.8,3.4,-row+1.9))); tubeP([[a+1.8,3.7,-row],[a+1.8,3.7,-row+2.2]],.28,10,'black','F_metal',md)
    # the paper bag in the well, things over its edge
    g0,g1=s['bag']; bw,bd,bh=g1+1-g0,5.2,11.; xc,dc=(g0+g1+1)/2,6.8
    def bagf(uu,vv): a_=uu*2*np.pi; cx,sx=np.cos(a_),np.sin(a_); k=1/np.maximum(np.abs(cx),np.abs(sx)); x=cx*k*bw/2; d=sx*k*bd/2; cr=.10*np.sin(uu*31+vv*13)*np.sin(vv*17+uu*9)*np.sin(np.pi*vv); fl=1+.05*vv; pl=.35*np.sin(np.pi*np.clip(vv,0,1))*(np.abs(cx*k)>.98)*-np.sign(cx)*(1-np.abs(sx*k))**.5; return np.stack([x*fl+pl+cr*(np.abs(cx*k)>.98),d*fl+cr*(np.abs(sx*k)>.98),vv*bh+.10*np.abs(((uu*90)%2)-1)*(vv>.985)],-1)
    p=sheet(bagf,97,15,double=True); p.UV=PR.uvc('kraft',p.u,p.v); add(md,'F_matte',p.xf(M=rot_z(.08),t=(xc,dc,u))); add(md,'N_paint',K.panel(4.6,4.6,K.NN(6),(0,-bd/2-.16,2.6)).xf(M=rot_z(.08),t=(xc,dc,u)))
    put(md,K.bread(),(xc-2.0,dc-.4,u+bh-2.6),rot_y(-1.35)@rot_z(.3)); put(md,PR.leafy(5,2,2.3),(xc+1.6,dc+.4,u+bh+.4)); put(md,PR.carrot(3,1),(xc+.2,dc-1.2,u+bh+.3),rot_y(.25),1.1); put(md,K.carton(2.7,3.4,1.,*K.ART['cereal']),(xc+2.4,dc-1.2,u+bh-1.7),rot_y(-.12))
    # behind the belt: the last chance shelves. gum low, bars, bags, magazines on top
    cx0,cx1=ba+.5,bb-.5; rk=6.4
    add(md,'F_matte',slab(cx0,cx1,rk+5.6,rk+6.,FL,u+20.6,.05,'black',3,'dU'))
    lv=[(1.0,'gum',2.2),(3.4,'bar',1.9),(5.4,'gum',2.2),(7.8,'bag',6.3),(14.4,'mag',5.7)]
    for li,(h,kind,hh) in enumerate(lv):
        uu=u+h; dd=rk+li*.62; add(md,'F_metal',slab(cx0,cx1,dd-.1,rk+5.6,uu-.16,uu,.04,'black',2.5)); oaks(md,cx0,cx1,dd-.28,dd-.05,uu-.22,uu+.34,.06,20); add(md,'F_glow',slab(cx0+.2,cx1-.2,dd+.35,dd+.5,uu-.24,uu-.17,.0,'warm',5,'u'))
        x=cx0+.3; k=int(li*2)
        while x<cx1-1.2:
            if kind=='gum':
                w=2.14
                for j in range(2): put(md,K.gum(k%6),(x+w/2,dd+.35+j*.62,uu+.0),euler(U(-.03,.03),.14,0))
            elif kind=='bar': w=4.6; put(md,K.bar(k%8),(x+w/2,dd+.75,uu),rot_x(.20))
            elif kind=='bag': w=4.7; put(md,K.bag(K.BAG(k%8),4.55,5.8,1.7,1,k),(x+w/2,dd+1.1,uu),euler(U(-.05,.05),.06,U(-.02,.02)))
            else: w=4.0; put(md,K.mag(k%8),(x+w/2,dd+.5,uu),rot_x(.16))
            x+=w+.05; k+=1
    for xx in (cx0-.3,cx1): add(md,'F_matte',slab(xx,xx+.3,rk-.35,rk+6,FL,u+20.6,.06,'char',3))
    # over it, under the lamps
    panel(md,18,2.25,K.DP(5),(ba+12,rk+5.4,u+21.2),mat='N_glow'); add(md,'F_paint',slab(ba+2.6,ba+21.4,rk+5.5,rk+6,u+20.9,u+23.8,.1,'black',4)); panel(md,18,2.25,K.DP(7),(ba+37,rk+5.4,u+21.2),mat='N_glow'); add(md,'F_paint',slab(ba+27.6,ba+46.4,rk+5.5,rk+6,u+20.9,u+23.8,.1,'black',4))
# ---------------------------------------------------------------- the store behind
BOXES=list(range(24)); CANS=list(range(24,36)); BOTS=list(range(36,46)); BAGS=list(range(46,54)); JUGS=list(range(54,60))
JC=[(.42,.22,.10),(.08,.09,.11),(.12,.33,.72),(.93,.44,.08),(.05,.55,.53),(.95,.96,.97)]; BC=[(.30,.12,.05),(.62,.26,.04),(.93,.45,.05),(.80,.92,.96),(.22,.09,.03),(.35,.70,.20),(.95,.55,.08),(.42,.18,.05),(.70,.06,.05),(.95,.93,.85)]
def product(kind,i,lod=0,H=None):
    if kind=='box': return K.carton(3.7,5.0,1.2,K.PK(i),K.PK(i),K.PK(i),lod,ssub=(.0,.55,.35,1),tsub=(.1,.6,.9,.9)),3.9,5.0
    if kind=='can': return K.can(K.PK(24+i),1.05,2.9,lod),2.2,2.9
    if kind=='bottle': return K.bottle(K.PK(36+i),1.05,6.4,BC[i],[(.85,.7,.3),(.9,.9,.9)][i%2],lod,'glass' if i<8 else 'squat'),2.25,6.4
    if kind=='bag': return K.bag(K.PK(46+i),4.0,5.2,1.6,lod,i),4.2,5.2
    if kind=='jug': return K.jug(K.PK(54+i),3.0,5.4,1.9,JC[i],lod),3.3,5.4
    if kind=='cereal': return K.carton(4.7,6.0,1.4,*K.ART['cereal'],None,lod),4.9,6.0
    if kind=='junie': return K.bottle(K.G(0,2,2),1.35,7.6,lod=lod),2.85,7.6
    if kind=='juniecan': return K.can(K.G(0,2,2),.95,3.3,lod,True),2.0,3.3
    if kind=='beany': return K.can(K.G(2,2,2),1.15,3.3,lod),2.4,3.3
    if kind=='milk': return K.milk(lod),2.7,6.8
    if kind=='chd': return K.carton(4.2,5.4,1.4,K.NN(8+i%4),K.NN(8+i%4),K.NN(8+i%4),lod,ssub=(0,.55,.3,1)),4.4,5.4
def facings(model,kind,i,x0,x1,d,u,yaw=0,lod=0,deep=1,org=None,tint=None):
    dct,w,h=product(kind,i,lod); n=max(1,int((x1-x0)/w)); g=(x1-x0)/n; M=rot_z(yaw)
    for a in range(n):
        for b in range(deep): 
            if U(0,1)<.03 and lod==0: continue
            q=np.array([x0+(a+.5)*g+U(-.05,.05),d+b*2.4+U(-.06,.06),u]); q2=M@np.array([q[0],q[1],0]) if org is not None else q; put(model,dct,(org[0]+q2[0],org[1]+q2[1],u) if org is not None else q,M if org is not None else euler(U(-.05,.05),0,0),None,False,tint)
    return h
def endcap(xc,d,stock,sign=None,w=15.,top=-24.,md='store'):
    """the shelf end that faces us: black steel, oak shelves with a light under each lip, stocked with one thing a shelf"""
    x0,x1=xc-w/2,xc+w/2; add(md,'F_matte',slab(x0,x1,d+4.4,d+4.8,FL,top,.05,'char',4,'d'))
    for xx in (x0-.5,x1): add(md,'F_matte',slab(xx,xx+.5,d-.3,d+5,FL,top+.4,.1,'black',4))
    add(md,'F_matte',slab(x0-.5,x1+.5,d-.4,d+5,FL,FL+2,.1,'black',5)); u=FL+2.
    for (kind,i,lod) in stock:
        dct,wd,h=product(kind,i,0); oaks(md,x0,x1,d-.45,d-.15,u-.35,u+.28,.06,20); add(md,'F_matte',slab(x0,x1,d-.2,d+4.4,u-.2,u,.02,'black',4,'dUu')); n=int((x1-x0-.3)/wd); m=x0+.15; 
        facings(md,kind,i,x0+.2,x1-.2,d+1.2,u,0,lod,1); shelf_tag_rail(md,x0,x1,d-.47,u-1.25) if False else None
        add(md,'F_glow',slab(x0+.2,x1-.2,d+.1,d+.3,u+h+1.05,u+h+1.15,.0,'warm',5,'u')); u+=h+1.5
        if u>top-2: break
    add(md,'F_paint',slab(x0-.5,x1+.5,d-.5,d+5,top,top+3.4,.12,'black',5))
    if sign: panel(md,w-1.6,(w-1.6)/8*.98,K.DP(sign),(xc,d-.56,top+.8),mat='N_glow') if isinstance(sign,int) else None
def run(xc,d0,d1,md='store',seed=0,top=-26.,w=6.):
    """a double-sided shelf run going back from us, its two long faces stocked"""
    L=d1-d0; add(md,'F_matte',slab(xc-.2,xc+.2,d0,d1,FL,top,.0,'char',8,'xX')); add(md,'F_matte',slab(xc-w/2,xc+w/2,d0,d1,top,top+.5,.05,'black',9)); add(md,'F_matte',slab(xc-w/2,xc+w/2,d0,d1,FL,FL+2,.05,'black',9))
    r=rng(seed); 
    for sd in (-1,1):
        u=FL+2.
        for lv in range(5):
            kd=['box','can','bottle','bag','jug','cereal','box','box'][int(r.integers(8))] if lv else ['jug','bag','box'][int(r.integers(3))]; h=dict(box=5.,can=2.9,bottle=6.4,bag=5.2,jug=5.4,cereal=6.)[kd]
            xe=xc+sd*w/2; add(md,'F_matte',slab(min(xc,xe),max(xc,xe),d0,d1,u-.25,u,.02,'black',9,'xXU')); add(md,'F_matte',slab(xe-.06,xe+.06,d0,d1,u-.35,u+.3,.03,'oak',9,'xX'))
            d=d0+.3
            while d<d1-3:
                i=int(r.integers(dict(box=24,can=12,bottle=10,bag=8,jug=6,cereal=1)[kd])); wd=min(d1-d-.2,r.uniform(9,17)); dct,wp,hp=product(kd,i,0); n=max(1,int(wd/wp)); 
                far=d>70
                for a in range(n):
                    if r.random()<.05: continue
                    put(md,dct if not far else {k:v for k,v in dct.items()},(xe-sd*1.0,d+(a+.5)*wd/n,u),rot_z(sd*math.pi/2))
                d+=wd+.15
            u+=max(h+1.3,6.2)
            if u>top-4: break
def cart(x,d,yaw,md='store',s=1.):
    """a wire cart: tapered basket of rods, a red handle and child seat, tubular frame, real casters"""
    q=[]; L,W0,W1,H=9.,4.6,5.6,5.2; b=9.; T=lambda a,c,h:[(a-.5)*(L+.12*h*2),c*((W0+(W1-W0)*(1-a))/2)*(1+.05*h),b+h]
    def rod(p,r=.05,n=4,c='chrome',m='F_metal'): q.append((m,PR.flat(tube(p,r,n,caps=False),c)))
    for h in np.arange(0,H+.01,.65): rod([T(0,-1,h),T(1,-1,h),T(1,1,h),T(0,1,h),T(0,-1,h)],.05 if 0<h<H else .12,5)
    for a in np.linspace(0,1,22): rod([T(a,-1,H),T(a,-1,0),T(a,1,0),T(a,1,H)],.038,4)
    for c in np.linspace(-1,1,13): rod([T(1,c,H),T(1,c,0)],.038,4); rod([T(0,c,0),T(1,c,0)],.03,4)
    for c in (-1,1): rod([T(0,c,H+1.),T(0,c,0),[-L/2+.6,c*2.2,3.],[L/2-1,c*1.9,2.2]],.17,10); rod([[L/2-1,c*1.9,2.2],T(.94,c,0)],.15,8)
    rod([T(0,-1,H+1.1),T(0,1,H+1.1)],.30,14,'pepr','F_paint')
    for (a,c) in ((-L/2+.9,2.2),(-L/2+.9,-2.2),(L/2-1,1.9),(L/2-1,-1.9)):
        M=rot_x(math.pi/2); q.append(('F_matte',PR.flat(revolve(densify([(0,-.22),(.95,-.22),(1.1,-.14),(1.12,0),(1.1,.14),(.95,.22),(0,.22)],.2),24).xf(M=M,t=(a,c,1.12)),'char'))); q.append(('F_metal',PR.flat(revolve([(0,-.28),(.38,-.28),(.38,.28),(0,.28)],14).xf(M=M,t=(a,c,1.12)),'steel')))
        for e in (-.34,.34): q.append(('F_metal',PR.flat(slab(-.18,.18,-.04,.04,-.2,1.3,.02,'steel').xf(t=(a,c+e,1.12)),'steel')))
        q.append(('F_metal',PR.flat(revolve([(.3,0),(.45,.05),(.45,.4),(.2,.5)],14).xf(t=(a,c,2.35)),'steel')))
    put(md,D_(q),(x,d,FL),rot_z(yaw),s); return q
def D_(l): return PR.D(*l)
def coolers(x0,x1,d,top,header,goods,md='store',n=None,cold='ice'):
    """upright glass-door cases: black frames, cold light down each post, shelves of stock"""
    n=n or max(1,round((x1-x0)/8.4)); w=(x1-x0)/n; add(md,'F_matte',slab(x0-.6,x1+.6,d,d+8,top,top+5.,.12,'black',6)); add(md,'F_matte',slab(x0-.6,x1+.6,d-.1,d+8,FL,FL+2.4,.1,'black',8)); add(md,'F_paint',slab(x0,x1,d+5.4,d+5.7,FL+2.4,top,.0,cold,3,'d'))
    for i in range(n+1): xx=x0+i*w; add(md,'F_matte',slab(xx-.28,xx+.28,d-.15,d+.6,FL+2,top,.08,'black',6)); add(md,'F_glow',slab(xx-.12,xx+.12,d+.75,d+.95,FL+3,top-.5,.02,'cold',6,'xXd'))
    for i in range(n):
        a,b=x0+i*w+.4,x0+(i+1)*w-.4; u=FL+2.6; tubeP([[a+.35,d-.55,-50],[a+.35,d-.55,-40]],.10,8,'chrome','F_metal',md)
        k=i
        while u<top-3: kind,ix=goods[k%len(goods)]; add(md,'F_metal',slab(a-.1,b+.1,d+1.,d+5.4,u-.12,u,.0,'chrome',4,'dU')); h=facings(md,kind,ix if ix is not None else int(U(0,8)),a,b,d+2.0,u,lod=0); u+=h+1.1; k+=1
        add(md,'glassd',fpane(a-.1,b+.1,d+.1,FL+2.4,top))
    if header is not None: H=3.4; W=H*8; m=max(1,int((x1-x0)/70)); [panel(md,W,H,K.DP(header),((x0+(x1-x0)*(j+.5)/m),d-.08,top+.8),mat='N_glow') for j in range(m)]
def store():
    md='store'; W=P['W']; BW=112.
    # floor: polished stone, and the back wall
    p=sheet(lambda a,b:np.stack([-60+(W+120)*a,-34+(BW+34)*b**1.25,FL+0*a],-1),150,46); p.UV=np.c_[(p.V[:,0]/24)%1.0,(p.V[:,1]/24)%1.0]; add(md,'floor',PR.flat(p,'terrazzo'))
    p=sheet(lambda a,b:np.stack([-60+(W+120)*a,BW+0*a,FL+110*b],-1),90,18); add(md,'F_far',PR.flat(p,'brick'))
    for i in range(0,14): x=-40+i*30; add(md,'F_far',slab(x,x+1.6,BW-1.5,BW,FL,40,.1,'black',12))
    # the back wall's cases, their names over them
    for (a,b,h,g) in ((-30,24,3,[('milk',0),('jug',5)]),(40,92,2,[('bag',None),('box',None)]),(110,166,3,[('milk',0),('juniecan',0)]),(184,238,4,[('box',None),('bag',None)]),(256,330,6,[('junie',0),('juniecan',0),('bottle',None)])): coolers(a,b,BW-9,-30.,h,g)
    # aisles: runs going back, capped toward us
    caps={ -14:([('box',1,1),('box',16,1),('box',9,1),('can',2,1),('box',12,1)],None), 12:([('bag',0,1),('box',8,1),('cereal',0,1),('cereal',0,1),('beany',0,1),('box',0,1)],None), 48:([('box',2,1),('junie',0,1),('junie',0,1),('juniecan',0,1),('juniecan',0,1),('bottle',2,1)],None), 122:([('jug',2,1),('chd',0,1),('chd',1,1),('bag',5,1),('cereal',0,1),('box',12,1)],None), 158:([('bag',4,1),('bottle',5,1),('beany',0,1),('beany',0,1),('cereal',0,1),('box',4,1)],None) }
    for i,(x,(st,sg)) in enumerate(caps.items()): endcap(x,27.,st,sg); run(x,32.,96.,seed=40+i)
    run(-50,32,96,seed=77)
    for i,(x,c) in enumerate(((-1.,60),(30.,61),(103.,62),(140.,63))):      # aisle boards hung over the gaps
        d=29.; u=-32.; add(md,'F_paint',slab(x-6.1,x+6.1,d-.2,d+.2,u-.2,u+7.,.08,'black',4)); panel(md,12,6.8,K.PK(c),(x,d-.24,u)); [tubeP([[x+e,d,u+7],[x+e,d,30]],.07,4,'black','F_matte',md,False) for e in (-5,5)]
    # the wall of greens behind the bananas: open shelves, misted, lit
    a,b,d=64.,99.,15.; add(md,'F_matte',slab(a,b,d+7,d+7.5,FL,-17,.05,'char',5,'d')); [add(md,'F_matte',slab(x,x+.6,d-.6,d+7.5,FL,-16.4,.1,'black',5)) for x in (a-.6,b)]; add(md,'F_paint',slab(a-.6,b+.6,d-.8,d+7.5,-16.6,-12.,.12,'black',5)); panel(md,27,3.4,K.DP(0),((a+b)/2,d-.86,-16.),mat='N_glow')
    leaf=lambda c:(lambda s_,l:PR.leafy(s_,l,1.8,c)); pep=lambda col:(lambda s_,l:PR.pepper(s_,l,col)); u=-64.; rows=[[(PR.potato,1.45),(lambda s_,l:PR.onion(s_,l),.9),(PR.cantaloupe,2.6)],[(leaf((1,1,.8)),1.6),(PR.carrot,.75),(leaf((.5,.6,.5)),1.6),(pep('beet'),1.)],[(pep('pepr'),1.),(pep('pepy'),1.),(pep('pepo'),1.),(pep('pepg'),1.),(PR.eggplant,1.)],[(leaf((.6,.7,.5)),1.6),(PR.lettuceish,2.),(leaf((1.1,1.05,.8)),1.6)],[(PR.tomato,1.),(pep('radish'),.8),(O('lime'),.8),(PR.carrot,.75)],[(leaf((1,1,.8)),1.6),(pep('pepg'),1.),(leaf((.5,.45,.55)),1.6)],[(PR.lettuceish,2.),(leaf((.9,1.,.7)),1.6),(PR.eggplant,1.),(leaf((1,1,.8)),1.6)]]
    for ri,rw in enumerate(rows):
        w=(b-a)/len(rw); add(md,'F_metal',slab(a,b,d-.5,d+.1,u-.35,u+.5,.08,'black',5)); add(md,'F_matte',slab(a,b,d,d+7,u-.6,u-.3,.0,'black',5,'dU')); add(md,'F_glow',slab(a+.3,b-.3,d+.4,d+.7,u+5.9,u+6.05,.0,'warm',5,'u')); shelf_tag_rail(md,a,b,d-.55,u-.45)
        for ci,(fn,r_) in enumerate(rw):
            xa=a+ci*w; k=0
            for t in range(3):
                x=xa+r_*(1+.7*(t%2))
                while x<xa+w-.7*r_: place(md,fn(int(U(0,1e6)),0),x,d+1.2+t*1.7,u+1.35*max(.8,min(r_,1.5))+t*.75,tilt=.45 if fn is not PR.carrot else .1,s=U(.92,1.05)); x+=1.72*r_
        u+=6.75
    # upright freezers behind the freezer
    coolers(186.,244.,21.,-26.,1,[('chd',3),('chd',2),('box',None),('chd',1),('bag',None)])
    # behind the checkout: the next lanes, and the way out: glass doors and the evening
    for i,(x,) in enumerate(((262.,),(296.,))):
        add(md,'F_matte',slab(x-13,x+13,30,38,FL,-46,.3,'char',5)); add(md,'F_gloss',slab(x-13.4,x+13.4,29.6,38.4,-46,-45,.2,'white',5)); tubeP([[x+10,34,-46],[x+10,34,-31]],.3,10,'black','F_metal',md); add(md,'F_paint',slab(x+8.2,x+11.8,33,35,-31,-25.6,.3,'black',3)); add(md,'C_glow',K.panel(3,4.6,K.SEVEN,(x+10,32.9,-30.6)))
    endcap(322.,24.,[('bag',1,1),('juniecan',0,1),('cereal',0,1),('bag',7,1),('box',18,1),('box',2,1)],None)
    for (x,d_,y) in ((67.,22,-.5) if 0 else (97.5,24.5,.42),(180.5,15.5,-.35),(243.5,24.,2.7)): cart(x,d_,y)
    for x in (5.,16.,27.): pendant(x,10.5,-29.6,1.05)
    for x in (33.,45.,57.): pendant(x,9.,-21.4 if x==45. else -25.6,1.05)
    for x in (103.,114.5,126.): pendant(x,10.5,-28.4,1.2)
    for x in (136.,147.,158.,169.): pendant(x,9.5,-29.4 if x<150 else -25.4,1.05)
    for x in range(251,320,11): pendant(float(x),3.2,-27.5,1.0)
    for i in range(12): 
        for d in (46,66,86): x=-20+i*32; pendant(float(x),float(d),-22.,1.8)
# ---------------------------------------------------------------- what flies, rolls and rides
def items():
    def c0(kind,d,centre=False):
        V=np.vstack([p.V for p in d.values()]); t=-(V.max(0)+V.min(0))/2; t[2]=t[2] if centre else -V[:,2].min(); [add('items','it_%s__%s'%(kind,m),p.xf(t=t)) for m,p in d.items()]
    c0('orange',PR.orange(5,2),True); c0('onion',PR.onion(6,2),True); c0('cabbage',PR.lettuceish(8,2,1.55),True); c0('apple',PR.apple(9,2),True); c0('tomato',PR.tomato(4,2),True); c0('banana',PR.banana(3,2,3.6,1.1),True); c0('melon',PR.watermelon(7,2,1.55,1.2),True); c0('pop',K.carton(2.3,1.5,1.9,K.G(2,5),K.G(2,5),K.G(2,5),1,fsub=(.06,.5,.94,.96),ssub=(.06,.5,.94,.96),tsub=(0,.2,1,.9)),True); c0('scoop',K.tub(K.NB['tub'],1.1,1.9),True)
    c0('cancan',K.can(K.G(2,2,2),.85,1.9),True); c0('gumbox',K.gum(1,2.2,1.5,.7),True); c0('potato',PR.potato(3,2,1.1),True)
    c0('can',K.can(K.G(2,2,2),.9,2.7)); c0('soda',K.can(K.G(0,2,2),.9,3.2,soda=True)); c0('cereal',K.carton(7.9,1.4,5.6,K.G(0,5),K.G(0,5),K.G(0,5),1,fsub=(0,.0,1,.2),ssub=(.1,0,.9,.2),tsub=(0,0,1,1)))
    c0('milk',{m:p.xf(M=rot_y(math.pi/2)) for m,p in K.milk().items()}); c0('eggs',K.eggs()); c0('bread',K.bread()); c0('jar',K.jar()); c0('cheese',K.cheese())
def dinobox():
    import dinobox as DB; D_=S['freezer']['dino']
    for part,mats in DB.box(D_['W'],D_['H'],D_['D']).items():
        for m,p in mats.items(): add('dinobox','db%s__%s'%(part,m),p.xf(t=(D_['x'],D_['d'],-float(S['freezer']['floor']))))
ALL=dict(apples=apples,oranges=oranges,bananas=bananas,melons=melons,veg=veg,scale=scale,dinobox=dinobox,freezer=freezer,checkout=checkout,store=store,items=items)
def build(names=None):
    for n in names or ALL: ALL[n]()
    out={k:join(v) for k,v in GR_.items()}; return out
if __name__=='__main__':
    o=build(sys.argv[1:] or None); t=defaultdict(int)
    for (m,k),p in o.items(): t[m]+=len(p.F); print(m,k,len(p.V),len(p.F), 'NOUV' if p.UV is None or (np.abs(p.UV).sum(1)==0).any() else '')
    print(dict(t),sum(t.values()))
