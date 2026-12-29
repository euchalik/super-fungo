# end.py : (v1244, Eric: "This being the end of the level should look higher res" / "Add a trampoline cup if you're on the cushion up to the portal")
# the right-hand wall where the level ends (three molded window panels, blinds, joints, the air grille), the last armrest, and the cup; group 'end', a picture of its own.
import cv2
from numpy.random import default_rng
EY=(-15.,24.); EX=S.WR+.2; ED=84        # how far the new wall runs in depth; texels per tile of its paint
def own2(L,grp,wt,r=1.):
    for o in L: o['hi']='end'; o['grp']=grp; o['wt']=wt; o['thin']=r; o['thin2']=0; o['far']=0; o['ref']=1
    return L
def ovd(y,z,c,hx,hz,r):                 # distance outside a rounded oval round window c
    dx=np.abs(y-c)-(hx-r); dz=np.abs(z-WZC)-(hz-r); return np.hypot(np.maximum(dx,0),np.maximum(dz,0))+np.minimum(np.maximum(dx,dz),0)-r
ss_=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def shape(y,z,c):                       # how far the molded panel stands into the cabin: a dished oval round the window, a soft roll to the joints, a swept lower edge
    d=ovd(y,z,c,4.6,6.1,2.7); h=.34*np.exp(-(np.maximum(d,0)/.55)**2)+.0*d
    low=ovd(y,z+5.2*ss_(0,1,(WZC-z)/16),c,5.9,11.4,5.2); h+=-.30*(1-ss_(-.5,.35,low))+.10*np.exp(-(low/.40)**2)                     # the big soft oval below the window in the photo
    e=6.5-np.abs(y-c); h+=-.42*np.exp(-(e/.16)**2)-.10*np.exp(-e/.5); h+=.55*ss_(9.6,8.7,z)-.16*np.exp(-((z-9.7)/.10)**2)
    return h
def panel(c,wt):
    w,hh=int(13*ED),int(33.5*ED); Z0=8.0; vv,uu=np.mgrid[:hh,:w].astype(np.float32); y=c-6.5+(uu+.5)/ED; z=Z0+(vv+.5)/ED; sd=int(c*2)+90
    h=shape(y,z,c).astype(np.float32); d=ovd(y,z,c,4.6,6.1,2.7); e=6.5-np.abs(y-c); C=np.ones((hh,w,3),np.float32)*np.array((232,231,228),np.float32)
    C*=(1+.010*rn(hh,w,260,260,sd)+.006*rn(hh,w,40,40,sd+1))[:,:,None]; sp=cv2.GaussianBlur(default_rng(sd).normal(size=(hh,w)).astype(np.float32),(0,0),1.0); sp/=sp.std(); C*=(1+.009*sp)[:,:,None]       # speckled molded plastic
    k=np.clip((.075-e)/.02,0,1)[:,:,None]; C=C*(1-k)+np.array((66,70,82),np.float32)*k                                    # the dark gasket in the joint
    k=np.exp(-((z-9.7)/.07)**2)[:,:,None]*.75; C=C*(1-k)+np.array((92,96,106),np.float32)*k
    C*=(1-.10*np.exp(-np.maximum(d,0)/.10)-.10*np.exp(-e/.28)-.07*ss_(13.5,9.6,z))[:,:,None]                               # a little grime where hands do not reach
    lo=ss_(9.72,9.62,z)[:,:,None]; C=C*(1-lo)+np.array((150,156,170),np.float32)*(1+.03*sp)[:,:,None]*lo
    for (yy,zz) in ((c-5.7,38.6),(c+5.7,38.6),(c-5.7,11.2),(c+5.7,11.2)):                                                  # screw caps
        q=np.hypot(y-yy,z-zz); h+=.05*ss_(.27,.21,q)-.05*np.exp(-((q-.27)/.03)**2); C*=(1-.30*np.exp(-((q-.27)/.025)**2))[:,:,None]
    bump=.0016*sp+h-cv2.GaussianBlur(h,(0,0),6); m=pmat('pan%d'%sd,C,bump,.46,bump=1.,coat=.10)
    st=.16; ya=np.unique(np.r_[np.arange(c-6.5,c+6.5,st),c-6.5+.08,c+6.5-.08,c+6.5]); za=np.arange(Z0,Z0+33.5+.01,st); Y,Z=np.meshgrid(ya,za); D_=shape(Y,Z,c); X=EX+np.vectorize(yw)(Z)-D_-.02; r,k=Y.shape
    P=np.stack([X,Y,Z],-1).reshape(-1,3); uv=np.stack([(Y-c+6.5)/13,(Z-Z0)/33.5],-1).reshape(-1,2); q=ovd(Y,Z,c,4.55,6.05,2.65); F=[]
    # the rim of the hole: pull the ring of points onto the oval so its edge is clean
    qf=q.ravel(); gy=(ovd(Y+.01,Z,c,4.55,6.05,2.65)-q).ravel()/.01; gz=(ovd(Y,Z+.01,c,4.55,6.05,2.65)-q).ravel()/.01; nr=(qf<0)&(qf>-st*1.0); P[nr,1]-=gy[nr]*qf[nr]; P[nr,2]-=gz[nr]*qf[nr]; uv[nr,0]=(P[nr,1]-c+6.5)/13; uv[nr,1]=(P[nr,2]-Z0)/33.5
    for i in range(r-1):
        for j in range(k-1):
            a=i*k+j; f=(a,a+1,a+k+1,a+k)
            if all(qf[t]>-st*1.0 for t in f): F.append(f)
    o=mesh('panel',P,F,uv.tolist()); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(o.data); bm.free(); flat(o,(-1,0,0)); smooth(o,60); giv(o,m); o['sheet']=1; o['sw']=13.; o['sh']=33.5; own2([o],'end',wt,.16)
    # the reveal: rolled lip, a step, the deep soft funnel to the outer pane, a rubber seal
    pl=metal('rev',(238,237,234),.40,0,.0012,60); L=[]
    def ring(n,prof,mt,wt_=wt):
        R=[]; pr=[]
        for i in range(len(prof)-1):
            for t in np.linspace(0,1,5)[:-1 if i<len(prof)-2 else None]: pr.append([a+(b-a)*t for a,b in zip(prof[i],prof[i+1])])
        for (hx,hz,rr,dd) in pr: R.append([V((EX+yw(zz)+dd,c+a,zz)) for (a,zz) in rrect(0,WZC,hx,hz,rr,16)])
        ar=[0.]
        for a_,b_ in zip(R[:-1],R[1:]): ar.append(ar[-1]+max((p-q).length for p,q in zip(a_,b_)))
        per=sum((R[0][k]-R[0][k-1]).length for k in range(len(R[0]))); N_=len(R[0]); q_=grid(n,R,True,[(k/N_,v_/ar[-1]) for v_ in ar for k in range(N_)],False); flat(q_,(-1,0,0)); smooth(q_,50); tubeuv(giv(q_,mt),per,ar[-1]*1.6); L.extend(own2([q_],'end',wt_*.8,.8)); return q_
    ring('rev1',((5.00,6.50,3.02,-.05),(4.66,6.16,2.74,-.30),(4.60,6.10,2.70,-.44),(4.45,5.95,2.62,-.50),(4.25,5.75,2.52,-.46),(4.10,5.60,2.45,-.34)),pl); ring('rev2',((4.10,5.60,2.45,-.34),(4.02,5.52,2.42,-.10),(3.96,5.46,2.40,-.06),(3.90,5.40,2.38,-.10)),pl)
    ring('rev3',((3.90,5.40,2.38,-.10),(3.72,5.20,2.34,.18),(3.45,4.92,2.28,.70),(3.22,4.70,2.22,1.20),(3.12,4.60,2.18,1.50)),pl); ring('seal',((3.12,4.60,2.18,1.50),(3.02,4.50,2.12,1.42),(2.94,4.42,2.08,1.52),(2.90,4.38,2.05,1.75)),metal('rub',(70,74,86),.6,0,.004))
    # the blind, a third of the way down, with its molded grip
    B_=[]; g=slab(3.3,.62,.10,.07,.02); 
    sh=pr_('blind',[(c-3.35,WZC+3.05),(c+3.35,WZC+3.05),(c+3.35,WZC+4.75),(c-3.35,WZC+4.75)],0,.10,.03,'shell',2); gr=pr_('grip',[(c-1.5,WZC+3.12),(c+1.5,WZC+3.12),(c+1.35,WZC+3.50),(c-1.35,WZC+3.50)],-.22,.02,.10,'shell',4); bar=pr_('bbar',[(c-3.3,WZC+2.98),(c+3.3,WZC+2.98),(c+3.3,WZC+3.16),(c-3.3,WZC+3.16)],-.08,.12,.05,'shell',3); rib=[pr_('brib',[(c-3.2,WZC+z_),(c+3.2,WZC+z_),(c+3.2,WZC+z_+.07),(c-3.2,WZC+z_+.07)],-.035,.02,.02,'shell',1) for z_ in (3.75,4.05,4.35)]
    for o in [sh,gr,bar]+rib: o.data.transform(Matrix(((0,1,0,EX+yw(WZC)+1.0),(1,0,0,0),(0,0,1,0),(0,0,0,1)))); o.data.update(); flat(o,(-1,0,0)); own2([o],'end',wt,.8)
    return L
WY_E=[c for c in WY if EY[0]<=c<=EY[1]]
for c in WY_E: panel(c,1.0 if abs(c-S.WINY)<.1 else .52)
# the air grille along the floor
o=suv(giv(box('kick',(EX-.10,(EY[0]+EY[1])/2,4.0),(.26,(EY[1]-EY[0])/2,4.05),.10,3),metal('kick',(104,110,124),.55,0,.006,18))); own2([o],'end',.35,.9)
for c in WY_E:
    for k in range(6): o=suv(giv(box('slat',(EX-.46,c,1.4+.95*k),(.16,5.2,.24),.09,3),metal('slat',(170,175,186),.38,.4,.004))); xf(o); own2([o],'end',.35,.6)
# ---- the last armrest again, close up: a grained soft pad with its parting line, a cast silver arm
def arm_end(x):
    O=arm(0); pad=metal('padE',(40,42,52),.52,0,.003,34)
    for o in O:
        if o.name.startswith('arm') and o.data.materials[0].name.startswith('pad'): giv(o,pad)
        o.data.transform(Matrix.Translation((x,0,0))); o.data.update()
    own2(O,'endarm',1.0,.85)
    for o in O: o['hi']='cup'
    return O
arm_end(S.B[2]+S.BW-1.0)
# ---- the cup: a big paper cup with a skin stretched tight over it. Standing on the last cushion between the backpack and the arm
CUPX,CUPY,CUPH=158.5,-.35,4.0
def cup_():
    H=CUPH; R0,R1=1.02,1.40; N=96; zz=np.linspace(0,H-.12,40); rr=R0+(R1-R0)*(zz/H); loops=[[V((r*math.cos(a),r*math.sin(a),z)) for a in np.linspace(0,2*math.pi,N,endpoint=False)] for r,z in zip(rr,zz)]; uv=[(i/N,z/(H-.12)) for z in zz for i in range(N)]
    o=grid('cup',loops,True,uv,False); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
    w,h=1200,1200; vv,uu=np.mgrid[:h,:w].astype(np.float32); u=uu/w; v=vv/h; C=np.ones((h,w,3),np.float32)*np.array((246,245,240),np.float32); wv=.09*np.sin(u*2*math.pi*3)
    for (b,t,col) in ((.20,.30,(30,86,190)),(.31,.345,(120,190,236)),(.355,.43,(240,146,44))): k=(ss_(b-.004,b+.004,v-wv)*ss_(t+.004,t-.004,v-wv))[:,:,None]; C=C*(1-k)+np.array(col,np.float32)*k
    for i in range(6):                   # arrows up, so it says what it does
        for j in range(2):
            x=((u-(i+.5)/6+.5)%1-.5)*w; y_=(v-(.70+.10*j))*h; q=np.abs(y_+np.abs(x)*.75); k=(ss_(15,11,q)*(np.abs(x)<40))[:,:,None]; C=C*(1-k)+np.array((240,146,44),np.float32)*k
    C*=(1+.012*rn(h,w,5,5,3)+.012*rn(h,w,90,90,4))[:,:,None]; tubeuv(giv(smooth(o),pmat('cupE',C,.004*rn(h,w,4,4,5),.55,coat=.15)),2*math.pi*1.25,H)
    P=[(R1+.10*math.cos(a)-.0,H-.10+.10*math.sin(a)) for a in np.linspace(-math.pi*.5,math.pi*.75,14)]; rim=suv(giv(lathe('crim',(0,0,0),P,N),metal('rimE',(250,249,245),.35,0,.002))); base=suv(giv(lathe('cbase',(0,0,0),[(0,.02),(R0,.02),(R0+.02,.10)],64),M_('shell')))
    # the skin: a disc with rings and a star of stretch lines; laced on by a cord round the rim
    rs=np.r_[0.001,np.linspace(.10,R1-.02,18)]; loops=[[V((r*math.cos(a),r*math.sin(a),H-.03)) for a in np.linspace(0,2*math.pi,64,endpoint=False)] for r in rs]; uv=[(.5+.5*r/R1*math.cos(a),.5+.5*r/R1*math.sin(a)) for r in rs for a in np.linspace(0,2*math.pi,64,endpoint=False)]
    s_=grid('skin',loops,True,uv,False); flat(s_); n=700; b_,a_=np.mgrid[:n,:n].astype(np.float32); X=(a_/n-.5)*2; Y=(b_/n-.5)*2; r=np.hypot(X,Y); t=np.arctan2(Y,X); C=np.ones((n,n,3),np.float32)*np.array((44,104,206),np.float32)
    for (a,b,col) in ((.80,.87,(255,255,255)),(.0,.30,(250,176,50)),(.30,.345,(255,255,255))): k=(ss_(a-.006,a+.006,r)*ss_(b+.006,b-.006,r) if a else ss_(b+.006,b-.006,r))[:,:,None]; C=C*(1-k)+np.array(col,np.float32)*k
    C*=(1+.03*np.sin(t*36)*ss_(.5,1,r)+.01*rn(n,n,3,3,8))[:,:,None]; giv(smooth(s_),pmat('skin',C,.012*np.sin(t*36)*ss_(.45,1,r),.38,coat=.25)); s_['sheet']=1; s_['sw']=2*R1; s_['sh']=2*R1; s_['ends']=[0.]
    O=[o,rim,base]
    for i in range(20): a=2*math.pi*i/20; O.append(suv(giv(tube('lace',[V(((R1+q)*math.cos(a+da),(R1+q)*math.sin(a+da),H+z)) for q,z,da in ((-.16,.01,-.03),(.02,.05,0),(.13,-.08,.03),(.10,-.30,.06))],lambda t:.035,6),metal('laceE',(250,176,50),.5,0,.001))))
    for q in O+[s_]: q.data.transform(Matrix.Translation((CUPX,CUPY,S.CUSH))); q.data.update()
    own2(O,'cup',1.7,1.); own2([s_],'skin',2.0,1.)
    for q in O+[s_]: q['hi']='cup'      # a small picture of its own
cup_(); GOFF['cup']=GOFF['skin']=[CUPX,CUPY,S.CUSH]
