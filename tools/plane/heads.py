# heads.py [names] [draft] : twelve sleeping / phone-gazing passengers from the chest up, heads bowed so no faces show
exec(open('/home/claude/super-fungo/tools/plane/hlib.py').read())
NAMES=['long','bun','crop','curls','granny','cap','hoodie','beanie','bald','pigtails','phones','bob']
def rot(b,r,y): return Matrix.Translation((0,.8,-3))@Matrix.Rotation(y,4,'Z')@Matrix.Rotation(r,4,'Y')@Matrix.Rotation(b,4,'X')@Matrix.Translation((0,-.8,3))
def app(M,P): A=np.array(M); return P@A[:3,:3].T+A[:3,3]
def cut(o,fn):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if fn(v.co)],context='VERTS'); bm.to_mesh(o.data); bm.free()
def bust(col,kind='sweater',w=1.):
    zs=[-9.6,-8.6,-7.6,-6.9,-6.3,-5.8,-5.35,-4.95,-4.6,-4.25,-3.9]; hw=[4.6,4.95,5.15,5.2,5.05,4.7,4.0,3.0,2.15,1.7,1.5]; hd=[2.7,2.75,2.65,2.45,2.25,2.05,1.9,1.75,1.6,1.5,1.45]
    if kind=='hood': zs=zs+[-3.6]; hw=hw[:-2]+[2.2,2.35,2.3]; hd=hd[:-2]+[2.0,2.15,2.1]
    if kind=='tee': zs=zs[:-1]; hw=hw[:-1]; hd=hd[:-1]
    Zs=np.linspace(zs[0],zs[-1],60); L=[]
    for z in Zs:
        a_,b_=np.interp(z,zs,hw)*w,np.interp(z,zs,hd); row=[]
        for j in range(96):
            t=2*math.pi*j/96; e=2/2.4; x=math.copysign(abs(math.cos(t))**e,math.cos(t))*a_; y=math.copysign(abs(math.sin(t))**e,math.sin(t))*b_; f=.11*fb((x*.5,y*.6+3,z*.9),3)+.05*math.sin(x*1.1+z*2.3+2*fb((x*.3,z*.3,1),2))*max(0,min(1,(-5-z))); r=math.hypot(x,y); row.append(V((x*(1+f/r*2),y*(1+f/r*2)+.8,z)))
        L.append(row)
    o=grid('bust',L,True); smooth(o); setmat(o,clothmat('top',col,14 if kind!='tee' else 30,bump=.5 if kind!='tee' else .2)); O=[o]
    top=L[-1]; col_=tube('collar',[p+V((0,0,.02)) for p in top]+[top[0]+V((0,0,.02))],lambda t:.20 if kind!='tee' else .12,10,caps=False); setmat(col_,clothmat('col',tuple(c*.92 for c in col),20)); O.append(col_); return O
def shell(off,zmin,fn=None,nu=96,nv=48,sk=None,name='hat'):   # a cap of cloth: the skull pushed out by off, down to zmin(angle)
    L=[]
    for i in range(nv+1):
        row=[]
        for j in range(nu):
            a=2*math.pi*j/nu; zm=zmin(a); ph=i/nv*math.acos(max(-1,min(1,(zm-.1)/3.0))); d=V((math.sin(ph)*math.cos(a)*2.02,math.sin(ph)*math.sin(a)*2.62,math.cos(ph)*2.72+.0)); row.append(d)
        L.append(row)
    P=np.array([[p[:] for p in r] for r in L]).reshape(-1,3)
    for _ in range(3): s_,n=sk.sd(P); P=P+n*(off-s_)[:,None]*np.where(s_[:,None]<off,1,.35)
    if fn: P=np.array([fn(V(p),i//nu,i%nu) for i,p in enumerate(P)])
    o=grid(name,[[V(P[i*nu+j]) for j in range(nu)] for i in range(nv+1)],True); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-3); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); smooth(o); return o,P.reshape(nv+1,nu,3)
def make(k,draft):
    global GV
    sc=fresh(); rg=np.random.default_rng(NAMES.index(k)*17+3); q=.45 if draft else 1; H=lambda n:int(n*q); M=None; ex=[]; hs=[]
    POSE=dict(long=(33,4,4),bun=(26,-6,-8),crop=(30,7,6),curls=(24,-5,5),granny=(34,9,0),cap=(27,-5,-6),hoodie=(30,-8,5),beanie=(28,6,-5),bald=(38,-6,0),pigtails=(24,8,8),phones=(26,-9,-6),bob=(30,5,-4))[k]; M=rot(*[math.radians(a) for a in (POSE[0]+6,POSE[1],POSE[2])]); Mi=np.array(M.inverted()); gl=Mi[:3,:3]@np.array([0,0,-1.])
    TOP=dict(long=(206,156,48),bun=(44,120,122),crop=(86,92,106),curls=(232,102,78),granny=(176,150,204),cap=(62,74,98),hoodie=(96,118,96),beanie=(214,196,166),bald=(120,58,52),pigtails=(246,196,72),phones=(42,44,52),bob=(226,222,214))[k]
    if k in('crop','cap'): h=norm(lps(),*LPSZ); tex=W+'three/examples/models/gltf/LeePerrySmith/Map-COL.jpg'; skinmat(h,(1.25,1.02,.86),tex=tex)
    else:
        a={'long':('caucasian','female','young'),'bun':('caucasian','female','young'),'curls':('african','female','young'),'granny':('caucasian','female','old'),'hoodie':('caucasian','female','young'),'beanie':('caucasian','female','young'),'bald':('caucasian','male','old'),'pigtails':('caucasian','female','child'),'phones':('african','male','young'),'bob':('asian','female','young')}[k]; h=mh(*a)
        skinmat(h,{'curls':(128,80,54),'phones':(96,60,42),'granny':(232,190,168),'bald':(226,172,146),'bob':(236,196,164),'pigtails':(222,170,138)}.get(k,(232,186,160)),(150,74,56) if k in('curls','phones') else (214,120,100),old={'bald':.45,'granny':.25}.get(k,0),shine=.34 if k=='bald' else .45)
    B=bust(TOP,{'hoodie':'hood','crop':'tee','cap':'tee','phones':'hood'}.get(k,'sweater'),{'pigtails':.72,'granny':.9,'long':.9,'bun':.9,'curls':.92,'bob':.88,'hoodie':.95,'beanie':.9}.get(k,1.02))
    if k=='pigtails': 
        for o in B: o.data.transform(Matrix.Translation((0,0,-.5)))
    for o in B: o.data.transform(M.inverted()); o.data.update()       # everything is worked in the head's frame, then bowed together at the end
    if k in('crop','cap'): cut(h,lambda c:c.z<-3.2 and (abs(c.x)>1.7 or abs(c.y-.6)>1.9))
    else:
        (cut(h,lambda c:c.z<-2.9 and (abs(c.x)>1.25 or abs(c.y-.6)>1.5)) if k=='pigtails' else 0)
        for e in LIDS: e.data.materials.append(h.data.materials[0]); ex.append(e)
    sk=Skull([h]); skb=Skull([h]+B[:1]); grow0=grow
    def G(R,N,flow,L,st,lay=(.03,.35),grav=.5,stiff=.55,lift=0.,s=skb):
        n=len(R); Lg=L if isinstance(L,np.ndarray) else np.full(n,L); ds=(Lg/st)[:,None]; h_=lay[0]+(lay[1]-lay[0])*rg.random(n)**1.3; p=R+N*np.minimum(.10,h_)[:,None]; pts=[R.copy(),p.copy()]; d=unit(flow(p,N,R,0)+N*(.6+lift))
        for i in range(st):
            t=i/st; s_,nn=s.sd(p); f=flow(p,nn,R,t); near=np.clip(1-(s_-h_)/.6,0,1)[:,None]; f=f-nn*(f*nn).sum(1,keepdims=True)*near; w=unit(f)+gl*grav*(1-.55*near)*(1 if grav<.9 else (.4+t)); d=unit(d*stiff+unit(w)*(1-stiff)); q_=p+d*ds; s_,nn=s.sd(q_); push=np.clip(h_*min(1,.35+t*3)-s_,0,.5)[:,None]; q_=q_+nn*push; d=unit(q_-p); p=q_; pts.append(p.copy())
        return np.stack(pts,1)
    R=lambda n,mask,s=1:roots(h,mask,H(n),rg)
    def partflow(px,back=.35,down=.25):
        def f(p,n,r,t): s=np.where(r[:,0]>px,1.,-1.); o_=max(0,1-t/.24)**1.2; return np.c_[s*(1.0*o_),np.full(len(p),back*o_),np.full(len(p),-down)]+(1-o_)*gl
        return f
    if k=='long':
        a,n=R(42000,scalp(1.75,.6)); S=G(a,n,partflow(.25,.30),8.6+1.2*rg.random(len(a)),34,(.03,.42),1.15,.62); S=clump(S,rg,H(900),.50); S=clump(S,rg,H(150),.28); S=frizz(S,rg,.10,2.2); hs.append(strands('h',S,hairmat('m',.78,.42,.28),.021,.007))
        a,n=R(1400,scalp(1.7,.6)); S=frizz(G(a,n,partflow(.25,.2),6.,24,(.3,.75),.8,.7,.4),rg,.35,2); hs.append(strands('fly',S,hairmat('m2',.70,.42,.3),.011,.003))
    elif k=='bun':
        C=np.array([0,1.25,3.15]); flow=lambda p,n,r,t: C-p
        a,n=R(36000,scalp(1.7,.55,-1.7)); L=np.linalg.norm(C-a,axis=1)*1.22; S=G(a,n,flow,L,24,(.03,.26),.05,.55); S=clump(S,rg,H(1100),.45); S=frizz(S,rg,.035,2.5); mt=hairmat('m',.52,.88,.30); hs.append(strands('h',S,mt,.021,.012))
        nb=H(15000); A=unit(rg.normal(size=(nb,3))*np.array([.55,.55,1.])); U=unit(np.cross(A,rg.normal(size=(nb,3)))); Vv=np.cross(A,U); g_=rg.integers(0,26,nb); GA=unit(rg.normal(size=(26,3))*np.array([.8,.8,1.])); GU=unit(np.cross(GA,rg.normal(size=(26,3)))); GV_=np.cross(GA,GU); off=rg.normal(0,.10,(nb,1)); t=np.linspace(0,1,26)[None]; an=(rg.random(26)*6.28)[g_][:,None]+t*6.28*(.7+.8*rg.random(nb)[:,None]); rr=(.78+.28*rg.random(26))[g_][:,None]*(1+.10*np.sin(an*2))+rg.normal(0,.05,(nb,1)); S=C+(GU[g_][:,None]*np.cos(an)[...,None]+GV_[g_][:,None]*np.sin(an)[...,None])*rr[...,None]*np.array([1.05,1.,.86])+(GA[g_]*(off+(rg.random(26)[g_][:,None]-.5)*.7))[:,None]; hs.append(strands('b',frizz(S,rg,.05,2),mt,.021,.012))
        nb=H(420); d=unit(rg.normal(size=(nb,3))+np.array([0,.2,.6])); t=np.linspace(0,1,16)[None,:,None]; S=C+d[:,None]*(.8+t*(.5+.9*rg.random((nb,1,1))))+np.array([0,0,-1])*t**2*.5; hs.append(strands('f',frizz(S,rg,.25,2),mt,.011,.003))
        a,n=R(380,lambda p,n_:scalp(1.65,.55,-1.7)(p,n_)*((p[:,2]<1.9)&(np.abs(p[:,0])>.9))); hs.append(strands('w',frizz(G(a,n,partflow(0,.0,.8),2.6,20,(.1,.5),.9,.7),rg,.28,2),mt,.013,.004))
        to=tube('tie',[V(C)+V((.62*math.cos(a),.62*math.sin(a)*.95-.1,-.72)) for a in [2*math.pi*j/40 for j in range(41)]],lambda t:.09,8); setmat(to,clothmat('tie',(222,86,120),24)); ex.append(to)
    elif k=='crop':
        m=scalp(1.62,.62,-1.5,-.35); cr=np.array([.35,1.7,2.4]); flow=lambda p,n,r,t: unit(r-cr)*np.array([1,1,.6])+np.array([.28,-.45,.05])
        a,n=R(52000,m); L=np.interp(a[:,2],[-1.6,.4,1.6,2.6],[.16,.35,1.0,1.35])*(.75+.5*rg.random(len(a))); S=G(a,n,flow,L,12,(.03,.40),.10,.6,.9); S=clump(S,rg,H(1500),.55,start=.2); S=frizz(S,rg,.05,2); hs.append(strands('h',S,hairmat('m',.74,.45,.34,gray=.93),.020,.007))
    elif k=='curls':
        a,n=R(30000,scalp(1.65,.5,-1.7)); c0=np.array([0,.3,.4]); flow=lambda p,n_,r,t: unit(p-c0); S=G(a,n,flow,1.5+1.0*rg.random(len(a)),30,(.03,.1),.12,.8,2.); S=clump(S,rg,H(1500),.72,start=.0); S=curl(S,rg,.13,6.5,H(1500)); S=frizz(S,rg,.07,3); hs.append(strands('h',S,hairmat('m',.93,.45,.36),.019,.010))
        a,n=R(4000,scalp(1.65,.5,-1.7)); S=curl(G(a,n,flow,2.7,30,(.03,.1),.1,.85,2.),rg,.10,7); hs.append(strands('h2',frizz(S,rg,.15,3),hairmat('m2',.88,.45,.36),.012,.004))
    elif k=='granny':
        a,n=R(30000,scalp(1.75,.62,-1.4,.25)); cr=np.array([0,.9,2.6]); flow=lambda p,n_,r,t: unit(r-cr)*.8+n_*.55; S=G(a,n,flow,1.45+.7*rg.random(len(a)),28,(.03,.22),.12,.7,1.4); S=clump(S,rg,H(420),.80,start=.05); S=curl(S,rg,.21,2.3,H(420)); S=frizz(S,rg,.045,3); hs.append(strands('h',S,hairmat('m',.035,.25,.40),.019,.008))
        a,n=R(1500,scalp(1.75,.62,-1.4,.25)); hs.append(strands('f',frizz(G(a,n,flow,2.0,20,(.2,.6),.1,.8,1.4),rg,.3,2),hairmat('m2',.02,.2,.4),.010,.003))
        pn=tube('pearls',[V((1.55*math.cos(a),.8+1.5*math.sin(a),-4.35-.35*max(0,-math.sin(a)))) for a in [2*math.pi*j/60 for j in range(61)]],lambda t:.02,6); bs=[]
        for j in range(34): a_=2*math.pi*j/34; bs.append(sphere('p',(1.72*math.cos(a_),.8+1.72*math.sin(a_),-4.15-.45*max(0,-math.sin(a_))),.155,seg=14))
        b_=join(bs+[pn],'pearls'); b_.data.transform(M.inverted()); setmat(b_,plainmat('pearl',(240,232,220),.18,0,.8)); ex.append(b_)
    elif k=='cap':
        a,n=R(26000,lambda p,n_:scalp(1.62,.55,-1.7)(p,n_)*(p[:,2]<1.25)); flow=lambda p,n_,r,t: np.c_[np.sign(r[:,0])*.1,np.full(len(p),.6),np.full(len(p),-.7)]; S=frizz(clump(G(a,n,flow,.55+.5*rg.random(len(a)),12,(.03,.20),.2,.6,.3),rg,H(900),.5),rg,.04,2); hs.append(strands('h',S,hairmat('m',.40,.55,.34),.020,.007))
        zm=lambda a:.95-.10*math.sin(a)*(-1 if math.sin(a)>0 else -.2); col=(34,52,104)
        o,P=shell(.24,zm,sk=sk); setmat(o,clothmat('cap',col,40,bump=.25)); ex.append(o); nu=96
        for g_ in range(6):
            j=int(round((g_/6+1/12)*nu))%nu
            for dx in (-1,1): ex.append(setmat(tube('st',[V(P[i,(j)%nu])+(V(P[i,(j)%nu])-V((0,.2,.5))).normalized()*.02+V((0,0,0))+ (V(P[i,(j+1)%nu])-V(P[i,(j-1)%nu])).normalized()*.075*dx for i in range(3,49,1)],lambda t:.017,5),plainmat('th',(120,140,190),.8)))
        bt=sphere('btn',tuple(V(P[0,0])+V((0,0,.05))),.17,(1,1,.55)); setmat(bt,clothmat('b',col,40)); ex.append(bt)
        L=[]                                              # the brim: a curved plate, stitched in rings
        for u in np.linspace(0,1,14):
            row=[]
            for v in np.linspace(-1,1,41): a_=-math.pi/2+v*1.08; b0=V(P[-1,int(round((a_%(2*math.pi))/(2*math.pi)*nu))%nu]); reach=2.55*(1-.42*abs(v)**2.6); d=V((math.sin(v*1.08)*.55,-1,0)).normalized(); row.append(b0+d*reach*u+V((0,0,-.10-.18*u-.42*(abs(v)**2)*u*1.4+.02)))
            L.append(row)
        br=grid('brim',L); mod(br,'SOLIDIFY',thickness=.12,offset=0); mod(br,'SUBSURF',levels=1); smooth(br); setmat(br,clothmat('brim',col,40,bump=.25)); ex.append(br)
        for u in (.12,.26,.40,.54,.68,.82,.94):
            i=u*13; ex.append(setmat(tube('st',[L[int(i)][j].lerp(L[min(13,int(i)+1)][j],i%1)+V((0,0,.075)) for j in range(1,40)],lambda t:.014,5),plainmat('th',(120,140,190),.8)))
    elif k=='hoodie':
        col=TOP
        def fold(p,i,j): a=2*math.pi*j/96; f=.16*fb((p.x*.6,p.y*.6,p.z*.7),3)+.09*math.sin(p.z*3.1+a*2+1.5*fb((p.x*.4,p.y*.4,0),2)); d=(p-V((0,.2,.2))).normalized(); return p+d*f+V((0,.35*max(0,p.y)/2.6,0.12*max(0,p.z-1.5)))
        L=[]; nu=80; nv=60                                  # from the opening's edge back round the head
        for i in range(nv+1):
            t=i/nv; row=[]
            for j in range(nu):
                a=2*math.pi*j/nu; th=.74+t*(math.pi-.74); r=V((math.sin(th)*math.cos(a)*2.05,-math.cos(th)*2.75,math.sin(th)*math.sin(a)*2.75)); row.append(r)
            L.append(row)
        P=np.array([[p[:] for p in r] for r in L]).reshape(-1,3)
        for _ in range(3): s_,n_=sk.sd(P); P=P+n_*((.55+.35*np.clip(-P[:,2]/2,0,1))-s_)[:,None]*np.where(s_[:,None]<.55,1,.4)
        P=np.array([fold(V(p),i//nu,i%nu) for i,p in enumerate(P)]).reshape(nv+1,nu,3)
        o=grid('hood',[[V(p) for p in r] for r in P],True); mod(o,'SOLIDIFY',thickness=.16,offset=1); mod(o,'SUBSURF',levels=1); smooth(o); setmat(o,clothmat('hood',col,16,bump=.45)); ex.append(o); setmat(B[0],o.data.materials[0])
        ed=tube('hem',[V(P[1,j%nu])+ (V(P[1,j%nu])-V((0,-1,.2))).normalized()*.05 for j in range(nu+1)],lambda t:.17,10,caps=False); setmat(ed,clothmat('hem',tuple(c*.9 for c in col),22)); ex.append(ed)
        ex.append(setmat(tube('seam',[V(P[i,nu//4])+V((0,0,.05)) for i in range(6,nv-26)],lambda t:.03,6),clothmat('sm',tuple(c*.72 for c in col),30)))
        for sx in (-1,1): st=tube('cord',spline([(sx*1.0,-1.35,-3.7),(sx*1.15,-1.75,-4.6),(sx*1.05,-1.95,-6.2),(sx*1.1,-1.95,-7.6)],30),lambda t:.085,8); st.data.transform(M.inverted()); setmat(st,clothmat('cord',(232,230,220),30)); ex.append(st)
        a,n=R(9000,lambda p,n_:scalp(1.6,.6)(p,n_)*(p[:,1]<-.8)); hs.append(strands('h',frizz(G(a,n,partflow(.4,-.5,.9),4.2,24,(.05,.35),.9,.6),rg,.15,2),hairmat('m',.86,.4),.020,.006))
    elif k=='beanie':
        a,n=R(34000,lambda p,n_:scalp(1.55,.5)(p,n_)*(p[:,2]<1.6)); S=G(a,n,partflow(.05,.25,.7),8.2+1.4*rg.random(len(a)),34,(.04,.55),1.15,.62); S=clump(S,rg,H(500),.62); S=curl(S,rg,.17,2.4,H(500)); S=frizz(S,rg,.10,2); hs.append(strands('h',S,hairmat('m',.17,.42,.30),.021,.007))
        col=(196,92,56); rib=52
        def kn(p,i,j):
            a=2*math.pi*j/312; d=(p-V((0,.2,.6))); d.normalize(); t=i/90; r=.075*abs(math.sin(a*rib/2))**.7+.03*math.sin(t*150+(math.pi if int(a*rib/math.pi)%2 else 0))*1.0; return p+d*(r+.10*fb((p.x*.5,p.y*.5,p.z*.6),2))+V((0,.25*max(0,p.z-1.6),.18*max(0,p.z-1.5)))
        zm=lambda a:1.12-.55*max(0,math.sin(a)); o,P=shell(.36,zm,kn,312,90,sk); setmat(o,clothmat('bn',col,22,bump=.5)); ex.append(o)
        L=[]
        for i in range(26):
            u=i/25; row=[]
            for j in range(312): a=2*math.pi*j/312; b0=V(P[int(90-26*u),j]); d=(b0-V((0,.2,b0.z))).normalized(); row.append(b0+d*(.20*math.sin(math.pi*min(1,u*1.0))**.5+.05*abs(math.sin(a*rib/2))))
            L.append(row)
        cf=grid('cuff',L,True); smooth(cf); setmat(cf,clothmat('bn2',tuple(c*1.04 for c in col),22,bump=.5)); ex.append(cf)
        c=V(P[0,0])+V((0,0,.62)); nb=H(15000); d=unit(rg.normal(size=(nb,3))); t=np.linspace(0,1,8)[None,:,None]; S=np.array(c)+d[:,None]*t*(.78+.16*rg.random((nb,1,1))); hs.append(strands('pom',frizz(S,rg,.05,2),hairmat('pm',.06,.4,.6,tint=(244,226,196)),.020,.012))
    elif k=='bald':
        m=lambda p,n_: scalp(1.6,.55,-1.7)(p,n_)*(1/(1+np.exp((p[:,2]-1.05-.35*np.clip(p[:,1],0,2))*9)))*(p[:,1]>-1.45); flow=lambda p,n_,r,t: np.c_[np.sign(r[:,0])*.15,np.full(len(p),.75),np.full(len(p),-.35)]
        a,n=R(17000,m); S=frizz(clump(G(a,n,flow,.7+.7*rg.random(len(a)),14,(.03,.28),.2,.6,.5),rg,H(700),.45),rg,.07,2); hs.append(strands('h',S,hairmat('m',.10,.2,.42),.019,.006))
        a,n=R(260,lambda p,n_:scalp(1.5)(p,n_)*(p[:,2]>1.3)); hs.append(strands('few',frizz(G(a,n,flow,1.6,16,(.03,.15),.1,.6,.3),rg,.12,2),hairmat('m2',.08,.2,.4),.011,.004))
        for sx in (-1,1): ex.append(setmat(tube('arm',spline([(sx*2.0,-2.4,.35),(sx*2.12,-1.0,.42),(sx*2.12,.35,.42),(sx*2.0,.95,-.15)],24),lambda t:.055,8),plainmat('gl',(48,34,28),.25)))
        0 and ex.append(setmat(tube('fr',spline([(-2.0,-2.4,.35),(-1.5,-2.75,.55),(-.6,-2.95,.5),(0,-2.98,.4),(.6,-2.95,.5),(1.5,-2.75,.55),(2.0,-2.4,.35)],40),lambda t:.075,8),bpy.data.materials['gl']))
    elif k=='pigtails':
        An={1:np.array([2.05,.75,1.15]),-1:np.array([-2.05,.75,1.15])}; sd=lambda r:np.where(r[:,0]>.05,1,-1); tgt=lambda r:np.where((sd(r)>0)[:,None],An[1],An[-1]); flow=lambda p,n_,r,t: tgt(r)-p
        a,n=R(32000,scalp(1.75,.6,-1.6)); L=np.linalg.norm(tgt(a)-a,axis=1)*1.15; S=clump(G(a,n,flow,L,22,(.03,.20),.05,.55),rg,H(1100),.4); mt=hairmat('m',.68,.62,.28); hs.append(strands('h',frizz(S,rg,.03,2),mt,.020,.012))
        for s_ in (1,-1):
            nb=H(6000); c=An[s_]+np.array([s_*.12,.05,0]); R0=c+rg.normal(0,.11,(nb,3)); N0=np.tile([s_*1.,.25,.25],(nb,1))+rg.normal(0,.35,(nb,3)); S=G(R0,unit(N0),lambda p,n_,r,t: np.tile(np.array([s_*.8,.1,.1])*max(0,1-t/.22),(len(p),1))+min(1,t/.22)*gl,3.4+.9*rg.random(nb),24,(.0,.02),.85,.80); S=clump(S,rg,H(60),.55); S=curl(S,rg,.24,1.8,H(60)); hs.append(strands('t',frizz(S,rg,.06,2),mt,.020,.007))
            tb=tube('tie',[V(c)+V((0,.24*math.cos(a),.24*math.sin(a))) for a in [2*math.pi*j/30 for j in range(31)]],lambda t:.10,8); setmat(tb,plainmat('tie',(224,48,64),.5)); ex.append(tb)
            for w_ in (-1,1): ex.append(setmat(sphere('bob',tuple(V(c)+V((s_*.12,w_*.30,.24))),.24,seg=20),plainmat('bb',(236,60,84),.12,0,.9)))
    elif k=='phones':
        a,n=R(90000,scalp(1.55,.62,-1.5,-.25)); S=G(a,n,lambda p,n_,r,t:n_*2+np.array([0,-.3,0]),.10+.05*rg.random(len(a)),3,(.0,.02),0,.6,2.); hs.append(strands('h',S,hairmat('m',.95,.4,.45),.016,.010))
        pts=[]
        for t in np.linspace(-1,1,41): a_=t*1.52; pts.append(V((math.sin(a_)*2.45,.15,math.cos(a_)*2.72+.25)))
        L=[[p+V((0,.42*math.cos(b),0))+(p-V((0,.15,.2))).normalized()*.12*math.sin(b) for b in [2*math.pi*j/16 for j in range(16)]] for p in pts]; o=loft('band',L); setmat(o,plainmat('blk',(26,27,31),.42)); ex.append(o)
        L=[[p+V((0,.36*math.cos(b),0))-(p-V((0,.15,.2))).normalized()*(.10+.12*math.sin(b)) for b in [2*math.pi*j/12 for j in range(12)]] for p in pts[8:33]]; o=loft('pad',L); setmat(o,clothmat('pd',(60,60,66),24)); ex.append(o)
        for s_ in (-1,1):
            for (pr,mt) in (([(0,.62),(.70,.62),(1.02,.50),(1.10,.28),(1.10,.05),(0,.05)],plainmat('sil',(196,198,204),.28,.6)),([(0,.08),(1.05,.08),(1.16,-.10),(1.02,-.36),(.6,-.36)],plainmat('cush',(24,24,27),.65))): o=lathe('cup',(0,0,0),rprof([(a_,b_,.12) for a_,b_ in pr],5),40); o.data.transform(Matrix.Translation((s_*2.42,.25,-.15))@Matrix.Rotation(s_*math.pi/2,4,'Y')@Matrix.Diagonal((1.18,.95,1,1))); o.data.update(); setmat(o,mt); ex.append(o)
            ex.append(setmat(tube('yoke',[V((s_*2.60,.25,.8)),V((s_*2.60,.22,1.15)),V((s_*2.52,.2,1.5))],lambda t:.12,10),bpy.data.materials['sil']))
    elif k=='bob':
        cr=np.array([.0,.55,2.75]); flow=lambda p,n_,r,t: unit((r-cr)*np.array([1,1,.15]))*np.array([1,1,.5])*max(0,1-t/.30)+np.array([0,0,-.15])+min(1,t/.30)*np.array([0,0,-1.])
        a,n=R(46000,scalp(1.8,.6)); S=G(a,n,flow,6.6,34,(.03,.40),1.2,.60); S=clump(S,rg,H(1300),.35); S=clump(S,rg,H(260),.18); S=frizz(S,rg,.03,2)
        zl=np.where(a[:,1]<-1.75,.35,-1.95)[:,None]+rg.normal(0,.05,(len(a),1)); zc=S[...,2]; below=zc<zl; idx=np.where(below.any(1),below.argmax(1),S.shape[1]-1); 
        for i in range(len(S)):
            j=idx[i]
            if j<S.shape[1]-1: S[i,j:]=S[i,max(1,j-1)]+(S[i,j]-S[i,max(1,j-1)])*np.linspace(0,.9,S.shape[1]-j)[:,None]
        hs.append(strands('h',S,hairmat('m',.985,.3,.20),.021,.012))
    for o in [h]+B+ex: o.data.transform(M); o.data.update()
    for o in hs:
        a=o.data.attributes['position']; q_=np.zeros(len(a.data)*3,np.float32); a.data.foreach_get('vector',q_); a.data.foreach_set('vector',app(M,q_.reshape(-1,3)).astype(np.float32).ravel()); o.data.update_tag()
    light(); t0=time.time(); shoot(W+f'h_{k}.png',420 if draft else 800,28 if draft else 48); print(k,round(time.time()-t0,1),flush=True)
    # its shape, for a little depth in the game: how near each part is
    bpy.context.view_layer.update(); PT=[]
    for o in [h]+B+ex: v=np.zeros(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',v); PT.append(v.reshape(-1,3))
    for o in hs: a=o.data.attributes['position']; q_=np.zeros(len(a.data)*3,np.float32); a.data.foreach_get('vector',q_); PT.append(q_.reshape(-1,3)[::3])
    P=np.concatenate(PT); D=np.full((25,25),9.); ix=np.clip(((P[:,0]/CELL+.5)*24).round().astype(int),0,24); iz=np.clip((((P[:,2]+1.0)/CELL+.5)*24).round().astype(int),0,24); np.minimum.at(D,(iz,ix),P[:,1]); np.save(W+f'd_{k}.npy',D)
import time
fresh(); o=lps(); LP=np.array([v.co[:] for v in o.data.vertices]); LPSZ=None
if __name__=='__main__':
    top=LP[:,2].max(); q=LP[np.abs(LP[:,0])<.12*np.ptp(LP[:,0])]; # chin: lowest front point before the neck runs back
    h_=np.ptp(LP[:,2]); zz=np.linspace(top-h_*.95,top-h_*.35,60); fy=[q[np.abs(q[:,2]-z)<h_*.012][:,1].min() if (np.abs(q[:,2]-z)<h_*.012).any() else 9 for z in zz]; d=np.diff(fy); LPSZ=(zz[int(np.argmin(d))+1],top); print('chin',LPSZ,'height',h_)
    A=[a for a in sys.argv[1:] if a in NAMES] or NAMES
    for k in A: make(k,'draft' in sys.argv)
