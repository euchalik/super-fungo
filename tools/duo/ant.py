# ant.py : Eric's ant, the bad guy. His own armature in Blender (20 bones + the face), legs planted by IK, ten moves -> models/bd_ant.json, work/duo/ant_rig.blend
import bpy,numpy as np,math,cv2; from mathutils import Matrix,Vector as V; import bdout,sys
W='/home/claude/work/duo/'; Z=np.load(W+'ant_low.npz'); P=Z['P'].astype(float); N=Z['N']; UV=Z['UV']; T=Z['T']; x,y,z=P.T; ax=np.abs(x)
JT=dict(hips=(0,.035,.300),chest=(0,.035,.395),head=(0,.028,.570)); PAR=dict(hips=None,chest='hips',head='chest')
for s,S in ((1,'.L'),(-1,'.R')):
    JT.update({'ant1'+S:(.130*s,.045,.805),'ant2'+S:(.166*s,.062,.888),'mand'+S:(.066*s,-.128,.606),'uarm'+S:(.108*s,.038,.505),'farm'+S:(.270*s,.036,.503),'hand'+S:(.392*s,.012,.500),'thigh'+S:(.080*s,.042,.292),'shin'+S:(.080*s,.042,.195),'foot'+S:(.082*s,.038,.105)})
    PAR.update({'ant1'+S:'head','ant2'+S:'ant1'+S,'mand'+S:'head','uarm'+S:'chest','farm'+S:'uarm'+S,'hand'+S:'farm'+S,'thigh'+S:'hips','shin'+S:'thigh'+S,'foot'+S:'shin'+S})
B=list(JT); JT={k:np.array(v,float) for k,v in JT.items()}
# ---- weights by the model's own segments
ss=lambda a,b,q:(lambda t:t*t*(3-2*t))(np.clip((q-a)/(b-a),0,1)); w={b:np.zeros(len(P)) for b in B}
hd=np.where((z>.625)|((z>.525)&(y<-.050)),1.,ss(.555,.590,z)*(ax<.13)); NZ=N[:,2]; side=(ax>.095)&(z>.520)&(z<.640)&(y>-.075); hd=np.where(((ax>.095)|((ax>.055)&(y<-.02)))&(z>.535)&(z<.66)&(NZ<.05),1.,hd); hd=np.where(side&(NZ>=.05)&(z<.600)&(y>-.032),0.,hd); hd=np.where((y<=-.032)&(z>.535)&(ax<.18),1.,hd); hd=np.where((ax>.172)&(z<.60)&(y>-.032),0.,hd)      # where his cheek hangs over his shoulder: the underside is the head's, the top of the shoulder the arm's
hd=np.where((ax>.185)&(z<.60),0.,hd); arm=ss(.100,.150,ax)*(1-hd)*ss(.42,.455,z); arm=np.where((ax>.150)&(z>.36),1-hd,arm); lg=(1-ss(.262,.322,z)); bd=np.clip(1-hd-arm,0,1); leg=bd*lg*np.where(z<.262,1,ss(.02,.06,ax)); bd=bd-leg
ch=ss(.335,.425,z); w['chest']=bd*ch; w['hips']=bd*(1-ch)
for s,S in ((1,'.L'),(-1,'.R')):
    m=x*s>0; a=arm*m; f=ss(.252,.290,ax); h=ss(.375,.412,ax); w['uarm'+S]=a*(1-f); w['farm'+S]=a*f*(1-h); w['hand'+S]=a*f*h
    l=leg*m; sh=1-ss(.180,.212,z); ft=1-ss(.092,.128,z); ft=np.where((y<-.02)&(z<.13),1,ft); w['thigh'+S]=l*(1-sh); w['shin'+S]=l*sh*(1-ft); w['foot'+S]=l*sh*ft
    # up the antenna: distance along it from the head
    a1=ss(.790,.826,z)*m*(ax>.085); a1=np.where(z>.84,1.*m,a1); a2=ss(.872,.900,z)*a1; md=np.exp(-(((ax-.066)/.034)**4+((z-.568)/.052)**4))*(y<-.112)*m; md=np.clip(md*1.4,0,1)
    w['ant1'+S]=hd*a1*(1-a2); w['ant2'+S]=hd*a2; w['mand'+S]=hd*(1-a1)*md; w['head']+=hd*m*(1-a1)*(1-md)
w['head']+=hd*(x==0)
WM=np.array([w[b] for b in B]).T
import scipy.sparse as sp
_,f,iv=np.unique(np.round(P,5),axis=0,return_index=True,return_inverse=True); iv=iv.ravel(); t=iv[T]; e=np.r_[t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]; e=np.r_[e,e[:,::-1]]; A=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(f),)*2).tocsr(); A.data[:]=1; q=WM[f]; q0=q.copy(); lock=((ax[f]>.09)|(y[f]<-.03))&(z[f]>.535)&(z[f]<.60)&(y[f]>-.112)&(ax[f]<.180); D=1/np.asarray(A.sum(1)).ravel()
for _ in range(5): q=.5*q+.5*(D[:,None]*(A@q)); q[lock]=q0[lock]
WM=q[iv]; WM/=WM.sum(1,keepdims=True)
# ---- pose: turns (degrees, his own axes: +x his left, -y forward, z up) of each part on its parent; feet by IK
S_=math.sin; C_=math.cos; pi2=2*math.pi
def R(rx=0,ry=0,rz=0): return np.array(Matrix.Rotation(math.radians(rz),3,'Z')@Matrix.Rotation(math.radians(ry),3,'Y')@Matrix.Rotation(math.radians(rx),3,'X'))
FT={S:JT['foot'+S].copy() for S in ('.L','.R')}; L1=np.linalg.norm(JT['shin.L']-JT['thigh.L']); L2=np.linalg.norm(JT['foot.L']-JT['shin.L'])
def pose(p,feet=None,free=False):
    """p: {bone:(rx,ry,rz)}; 'body':(dx,dy,dz); feet {S:(dx,dy,dz,pitch,yaw)} from rest"""
    W_={}; M={}
    for b in B:
        r=R(*p.get(b,(0,0,0))); par=PAR[b]; 
        if par is None: Rw=r; o=JT[b]+np.array(p.get('body',(0,0,0)))
        else: Rw=W_[par]@r; o=M[par][:3,:3]@JT[b]+M[par][:3,3]
        W_[b]=Rw; m=np.eye(4); m[:3,:3]=Rw; m[:3,3]=o-Rw@JT[b]; M[b]=m
    if not free:
        for S in ('.L','.R'):
            q=(feet or {}).get(S,(0,0,0,0,0)); tg=FT[S]+np.array(q[:3]); hp=M['hips'][:3,:3]@JT['thigh'+S]+M['hips'][:3,3]; d=tg-hp; L=min(np.linalg.norm(d),(L1+L2)*.9995); d_=d/np.linalg.norm(d); tg=hp+d_*L
            ca=(L1*L1+L*L-L2*L2)/(2*L1*L); ca=max(-1,min(1,ca)); fw=np.array([(.25 if S=='.L' else -.25),-1,0]); fw=fw-d_*(fw@d_); fw/=np.linalg.norm(fw); kn=hp+d_*L1*ca+fw*L1*math.sqrt(max(0,1-ca*ca))
            for b,a0,a1,c0,c1 in (('thigh'+S,JT['thigh'+S],JT['shin'+S],hp,kn),('shin'+S,JT['shin'+S],JT['foot'+S],kn,tg)):
                r=np.array(V((a1-a0)).rotation_difference(V((c1-c0))).to_matrix()); m=np.eye(4); m[:3,:3]=r; m[:3,3]=c0-r@a0; M[b]=m
            r=R(q[3],0,q[4]); m=np.eye(4); m[:3,:3]=r; m[:3,3]=tg-r@JT['foot'+S]; M['foot'+S]=m
    return M
def kf(t,P_):      # eased between keys (t,value or tuple)
    for (a,u),(b,v) in zip(P_,P_[1:]):
        if t<=b: k=max(0,(t-a)/(b-a)); k=k*k*(3-2*k); return tuple(np.array(u)*(1-k)+np.array(v)*k) if hasattr(u,'__len__') else u*(1-k)+v*k
    return P_[-1][1]
def arms(p,dn=62,fw=0,el=30,hd=0,l=None,r=None):      # hanging: dn down from the T, fw forward swing, el elbow bend forward
    for s,S,o in ((1,'.L',l),(-1,'.R',r)): d,fo,e,h=o or (dn,fw,el,hd); q=R(0,s*d,0); p['uarm'+S]=None; p['_'+S]=(d,fo,e,h,s)
def fin(p):
    for S in ('.L','.R'):
        k=p.pop('_'+S,None)
        if k is None: continue
        d,fo,e,h,s=k; m=Matrix.Rotation(math.radians(-fo),3,'X')@Matrix.Rotation(math.radians(s*d),3,'Y'); p['uarm'+S]=tuple(math.degrees(v) for v in m.to_euler('XYZ')); m=Matrix.Rotation(math.radians(-s*e),3,'Z'); p['farm'+S]=tuple(math.degrees(v) for v in m.to_euler('XYZ')); p['hand'+S]=(0,s*h*.4,-s*h)
    return p
def ant(p,a=0,b=0,sp=0,wob=0):      # antennae: a back/forward, sp spread, b tip follow
    for s,S in ((1,'.L'),(-1,'.R')): p['ant1'+S]=(a+wob*s,s*sp,0); p['ant2'+S]=(b+wob*1.4*s,s*sp*.8,0)
def jaw(p,o): p['mand.L']=(0,0,o); p['mand.R']=(0,0,-o)
CL={}
def clip(nm,n,fps,fn): CL[nm]=(fps,[fn(i/n) for i in range(n)])
def c_idle(t):
    b=S_(t*pi2*2); g=S_(t*pi2); p={'body':(.010*g,0,-.006+.005*b),'hips':(0,1.5*g,2*g),'chest':(5+2*b,-1.5*g,-1*g),'head':(-6-2*b,3*g,9*S_(t*pi2+.6))}; arms(p,64+2*b,4+3*b,34+4*b,10+8*S_(t*pi2*2+1)); ant(p,4*S_(t*pi2*3),7*S_(t*pi2*3-.8),3*b,3*S_(t*pi2*5)); jaw(p,6+7*max(0,S_(t*pi2*4))**2); return pose(fin(p))
def stepf(t,ph,st,lift,ro=22):
    u=(t+ph)%1
    if u<.55: k=u/.55; return (0,-st+2*st*k,0 if k<.72 else .018*((k-.72)/.28)**2,0 if k<.72 else ro*((k-.72)/.28)**2,0)
    k=(u-.55)/.45; e=k*k*(3-2*k); return (0,st-2*st*e,lift*S_(k*math.pi)+.018*(1-k)**2,ro*(1-k)**2*1.0-ro*.9*S_(k*math.pi)*k,0)
def c_walk(t):      # a swagger: chest out, shoulders rolling over the foot he stands on
    a=t*pi2; f={'.L':stepf(t,0,.085,.052),'.R':stepf(t,.5,.085,.052)}; p={'body':(.018*S_(a+.4),0,-.012+.011*C_(2*a+.6)),'hips':(4,-5*S_(a+.4),-9*C_(a)),'chest':(-6,7*S_(a+.4),17*C_(a)),'head':(4+2*C_(2*a),-4*S_(a+.4),-9*C_(a))}
    arms(p,l=(58,-30*C_(a),40+14*C_(a),14),r=(58,30*C_(a),40-14*C_(a),14)); ant(p,6*C_(2*a-.7),11*C_(2*a-1.5),2,4*S_(a)); jaw(p,5+5*C_(2*a)); return pose(fin(p),f)
def c_run(t):       # the charge: head down, claws out in front
    a=t*pi2; f={'.L':stepf(t,0,.135,.085,38),'.R':stepf(t,.5,.135,.085,38)}; p={'body':(0,-.03,-.022+.024*abs(S_(a+.7))),'hips':(20,-4*S_(a),-11*C_(a)),'chest':(14,5*S_(a),18*C_(a)),'head':(-34+4*C_(2*a),0,-8*C_(a))}
    arms(p,l=(16,74+12*C_(a),38+12*S_(a),20),r=(16,74-12*C_(a),38-12*S_(a),20)); ant(p,34+5*C_(2*a),26+9*C_(2*a-.9),0,4*S_(2*a)); jaw(p,20+12*S_(2*a)); return pose(fin(p),f)
def c_spot(t):      # sees him: a start back, up on his toes with his claws high, down with a stamp
    up=kf(t,[(0,0),(.12,-.5),(.34,1),(.62,.85),(.76,-.35),(.88,.1),(1,0)]); sh=S_(t*pi2*9)*max(0,1-abs(t-.48)/.2); toe=max(0,up); fL=kf(t,[(0,0),(.56,0),(.68,1),(.76,0),(1,0)])
    p={'body':(0,.02*max(0,-up)+.012*toe,.040*toe-.045*max(0,-up)),'hips':(-6*toe+14*max(0,-up),0,0),'chest':(-14*toe+18*max(0,-up),3*sh,0),'head':(-6*toe+6*max(0,-up),4*sh,3*sh)}
    arms(p,kf(t,[(0,60),(.12,74),(.34,-46),(.62,-40),(.78,38),(1,56)]),kf(t,[(0,4),(.34,14),(.62,20),(.78,44),(1,14)]),kf(t,[(0,34),(.34,52),(.62,62),(1,40)]),12+20*sh); ant(p,-16*toe+18*max(0,-up),-14*toe+14*max(0,-up)+7*sh,-7*toe,4*sh); jaw(p,24*toe+8); return pose(fin(p),{'.L':(0,-.02*fL,.026*toe+.075*fL,24*toe-20*fL,0),'.R':(0,0,.026*toe,24*toe,0)})
def c_swipe(t):     # winds up, rakes across, hangs on it, comes back
    k=kf(t,[(0,0),(.30,-1),(.46,1),(.66,.9),(1,0)]); st=kf(t,[(0,0),(.30,0),(.46,1),(.68,1),(1,0)]); lf=S_(min(1,max(0,(t-.30)/.16))*math.pi)
    p={'body':(0,.012*max(0,-k)-.060*st,-.012-.030*st),'hips':(2+9*st,0,-10*k),'chest':(4+13*st,0,-34*k),'head':(-10*st,0,24*k)}
    arms(p,l=(kf(t,[(0,60),(1,60)]),-24*k,44,10),r=(kf(t,[(0,58),(.30,-22),(.46,22),(.66,30),(1,58)]),kf(t,[(0,4),(.30,-32),(.46,92),(.66,98),(1,4)]),kf(t,[(0,34),(.30,74),(.46,14),(.66,30),(1,34)]),kf(t,[(0,8),(.30,-22),(.46,30),(1,8)]))); ant(p,-16*k,-26*k,2,0); jaw(p,kf(t,[(0,6),(.30,30),(.46,-4),(1,6)])); return pose(fin(p),{'.R':(0,-.115*st,.050*lf,-16*lf,0),'.L':(0,.02*st,0,10*st,0)})
def c_laugh(t):     # hands on his belly, head back, shoulders jumping
    h=abs(S_(t*pi2*3)); g=S_(t*pi2); p={'body':(0,.012,-.014+.016*h),'hips':(-5,0,0),'chest':(-9-5*h,3*g,0),'head':(-20+13*h,5*g,8*g)}
    arms(p,54-7*h,48+4*h,96,26); ant(p,-9+13*h,-12+20*h,0,3*g); jaw(p,9+17*h); return pose(fin(p))
def c_pant(t):      # out of breath after a charge that missed
    b=S_(t*pi2*2); p={'body':(0,.022,-.040+.005*b),'hips':(18,0,0),'chest':(20+5*b,0,0),'head':(-10+8*b,2*S_(t*pi2),0)}; arms(p,50,56,22+3*b,-6); ant(p,24+3*b,30+6*b,4,0); jaw(p,14+9*b); return pose(fin(p))
def c_fall(t):      # knocked: a tumble, everything flailing
    a=t*pi2; p={'body':(0,0,.02),'hips':(-14+6*S_(a),0,0),'chest':(-14,8*S_(a),0),'head':(-16+10*S_(a+1),0,10*S_(a)),'thigh.L':(-58+32*S_(a),0,14),'thigh.R':(-58-32*S_(a),0,-14),'shin.L':(58+24*C_(a),0,0),'shin.R':(58-24*C_(a),0,0),'foot.L':(16,0,0),'foot.R':(16,0,0)}
    arms(p,l=(-24+40*S_(a),20*C_(a),26,14),r=(-24-40*S_(a),-20*C_(a),26,14)); ant(p,20*S_(a+.5),30*S_(a-.4),10,0); jaw(p,28); return pose(fin(p),free=True)
def c_flee(t):      # runs off with his arms in the air
    a=t*pi2; f={'.L':stepf(t,0,.110,.080,32),'.R':stepf(t,.5,.110,.080,32)}; p={'body':(0,-.012,-.018+.022*abs(S_(a+.7))),'hips':(9,-4*S_(a),-9*C_(a)),'chest':(3,5*S_(a),10*C_(a)),'head':(-7,4*S_(a),12*S_(a))}
    arms(p,l=(-50+15*S_(2*a),12,34+22*S_(2*a+1),14*S_(2*a)),r=(-50-15*S_(2*a),12,34-22*S_(2*a+1),-14*S_(2*a))); ant(p,16+8*C_(2*a),22+12*C_(2*a-.8),4,5*S_(2*a)); jaw(p,24+6*S_(2*a)); return pose(fin(p),f)
def low(D,bs):      # the lowest point of the skin those bones hold
    ix=[B.index(b) for b in bs]; k=WM[:,ix].sum(1)>.6; q=P[k]; h=np.c_[q,np.ones(len(q))]; return min(1e9,(sum((h@D[b].T)[:,2]*WM[k,n] for n,b in enumerate(B) if WM[k,n].max()>0)/WM[k].sum(1)).min())
SIT=dict(z=-.15,th=-88.,dn=52.,ft=-12.)
def c_dazed(t):     # sat down seeing stars, head going round (v1269: really sat: seat, heels and hands on the ground)
    a=t*pi2; p={'body':(0,.030,SIT['z']),'hips':(-10,0,0),'chest':(8,4*S_(a),0),'head':(6+9*C_(a),9*S_(a),0),'thigh.L':(SIT['th'],0,16),'thigh.R':(SIT['th'],0,-16),'shin.L':(6,0,0),'shin.R':(6,0,0),'foot.L':(SIT['ft'],0,0),'foot.R':(SIT['ft'],0,0)}
    arms(p,SIT['dn'],-14,14,0); ant(p,16*C_(a-.6),24*C_(a-1.2),6*S_(a),6*S_(a)); jaw(p,12); return pose(fin(p),free=True)
for _ in range(14):
    D=c_dazed(0); SIT['z']-=low(D,['hips','thigh.L','thigh.R'])+.004; D=c_dazed(0); h=low(D,['foot.L','foot.R']); SIT['th']+=float(np.clip(h*160,-8,8)); D=c_dazed(0); h=low(D,['hand.L','hand.R','farm.L','farm.R']); SIT['dn']+=float(np.clip(h*170,-9,9))
D=c_dazed(0); print('sits',{k:round(v,3) for k,v in SIT.items()},'seat',low(D,['hips','thigh.L','thigh.R']).round(3),'heels',low(D,['foot.L','foot.R']).round(3),'hands',low(D,['hand.L','hand.R','farm.L','farm.R']).round(3))
# ---- (v1270, Eric: "I want the ant to be detailed in how its tossing the foods") three ways to throw, each told in full: he fetches it, shows he has it, winds up, lets go, and pays for it with his balance
def c_heave(t):     # something as big as he is: squats to it, hugs it, hoists it over his head on shaking legs, rocks back, hurls it, stumbles after it
    sq=kf(t,[(0,0),(.10,1),(.20,1),(.34,.15),(.40,.45),(.50,.05),(.66,.30),(.76,0),(.84,.5),(1,0)]); up=kf(t,[(0,0),(.20,0),(.36,1),(.76,1),(.80,.35),(.88,0),(1,0)]); bk=kf(t,[(0,0),(.36,0),(.50,.15),(.68,1),(.77,-1),(.88,-1.05),(1,0)]); sh=S_(t*pi2*17)*kf(t,[(0,0),(.22,.7),(.40,1),(.60,1),(.70,.2),(.74,0),(1,0)]); st=kf(t,[(0,0),(.68,0),(.77,1),(.88,1),(1,0)]); lk=kf(t,[(0,0),(.40,0),(.48,1),(.58,1),(.66,0),(1,0)])
    p={'body':(.008*sh,.040*max(0,bk)-.055*st,-.105*sq-.004*abs(sh)),'hips':(26*sq*(1-up)-10*max(0,bk)+20*max(0,-bk),2*sh,0),'chest':(22*sq*(1-up)-16*max(0,bk)+30*max(0,-bk),2.5*sh,0),'head':(-26*sq*(1-up)+16*max(0,bk)-28*max(0,-bk)+8*lk,0,20*lk)}
    d=kf(t,[(0,60),(.10,58),(.20,52),(.36,-58),(.70,-64),(.77,-30),(.86,48),(1,60)]); f=kf(t,[(0,4),(.10,58),(.20,60),(.30,70),(.36,10),(.68,-16),(.77,72),(.86,66),(1,4)]); e=kf(t,[(0,34),(.10,20),(.20,14),(.30,50),(.40,30),(.68,48),(.77,6),(.88,24),(1,34)]); arms(p,d+2*sh,f,e,-10*up)
    ant(p,26*up*(1-st)+20*st,30*up*(1-st)-10*st+4*sh,8*up,3*sh); jaw(p,8+16*kf(t,[(0,0),(.2,.4),(.68,.6),(.77,1),(1,0)])); w=S_(min(1,max(0,(t-.68)/.09))*math.pi)
    return pose(fin(p),{'.L':(.012,-.125*st,.045*w,-14*w,8),'.R':(-.012,.045*st,0,18*st,-8)})
def c_shot(t):      # one hand: scoops it up behind him, bounces it on his palm, sizes him up, a leg up like a pitcher, over the top
    g=kf(t,[(0,0),(.12,1),(.20,1),(.30,0),(1,0)]); b=abs(S_((t-.32)/.10*math.pi)) if .32<t<.52 else 0; wd=kf(t,[(0,0),(.52,0),(.68,1),(.73,.95),(.80,-1),(.90,-1),(1,0)]); kn=kf(t,[(0,0),(.54,0),(.66,1),(.71,.9),(.78,0),(1,0)]); st=kf(t,[(0,0),(.70,0),(.79,1),(.90,1),(1,0)])
    p={'body':(-.018*g+.015*kn,.030*max(0,wd)-.065*st,-.060*g-.012*b-.040*st),'hips':(14*g-6*max(0,wd)+14*max(0,-wd),0,26*g+30*max(0,wd)-22*max(0,-wd)),'chest':(16*g-10*max(0,wd)+24*max(0,-wd),-10*max(0,wd),30*g+34*max(0,wd)-34*max(0,-wd)),'head':(-8*g+4*b-12*max(0,-wd),0,-44*g-58*max(0,wd)+42*max(0,-wd))}
    l=(kf(t,[(0,60),(.12,46),(.20,48),(.30,10),(.52,6),(.68,-22),(.74,-34),(.79,-34),(.88,40),(1,60)]),kf(t,[(0,4),(.12,-46),(.20,-40),(.30,24),(.52,24),(.68,-34),(.73,-40),(.79,64),(.88,104),(1,4)]),kf(t,[(0,34),(.12,10),(.20,12),(.30,88),(.52,88),(.68,96),(.74,100),(.79,10),(.88,30),(1,34)])-10*b,kf(t,[(0,8),(.30,-30),(.52,-30),(.72,-34),(.80,30),(1,8)]))
    r=(kf(t,[(0,60),(.52,58),(.68,4),(.79,40),(1,60)]),kf(t,[(0,4),(.52,8),(.68,62),(.79,-28),(1,4)]),kf(t,[(0,34),(.30,60),(.68,16),(.79,70),(1,34)]),10); arms(p,l=l,r=r); ant(p,-10*g-14*max(0,wd)+24*max(0,-wd),-14*g-22*max(0,wd)+34*max(0,-wd)+8*b,3,4*S_(t*pi2*4)); jaw(p,6+12*b+20*max(0,-wd))
    return pose(fin(p),{'.R':(0,-.075*kn-.130*st,.125*kn,-26*kn,0),'.L':(0,.045*st,.020*st,30*st,0)})
def c_side(t):      # flat things and long things: pulls it out, twirls it, coils right round, whips it out sidearm
    g=kf(t,[(0,0),(.12,1),(.20,1),(.30,0),(1,0)]); tw=kf(t,[(0,0),(.30,0),(.40,1),(.48,1),(.54,0),(1,0)]); co=kf(t,[(0,0),(.50,0),(.68,1),(.72,1),(.80,-1),(.90,-1.1),(1,0)]); st=kf(t,[(0,0),(.70,0),(.80,1),(.90,1),(1,0)])
    p={'body':(0,.020*max(0,co)-.050*st,-.055*g-.038*abs(co)),'hips':(12*g+8*abs(co),0,24*g+36*max(0,co)-34*max(0,-co)),'chest':(14*g+8*abs(co),0,28*g+48*max(0,co)-52*max(0,-co)),'head':(-6*g-8*abs(co),6*tw,-40*g-74*max(0,co)+66*max(0,-co)-8*tw)}
    l=(kf(t,[(0,60),(.12,44),(.20,46),(.32,20),(.48,14),(.68,20),(.80,8),(.90,14),(1,60)]),kf(t,[(0,4),(.12,-44),(.20,-40),(.32,50),(.48,54),(.68,-30),(.80,46),(.90,84),(1,4)]),kf(t,[(0,34),(.12,10),(.32,70),(.48,74),(.68,30),(.80,4),(.90,34),(1,34)]),kf(t,[(0,8),(.32,10),(.70,-36),(.80,34),(1,8)]))
    r=(kf(t,[(0,60),(.48,58),(.68,34),(.80,18),(1,60)]),kf(t,[(0,4),(.68,56),(.80,-46),(1,4)]),kf(t,[(0,34),(.68,60),(.80,20),(1,34)]),8); arms(p,l=l,r=r); ant(p,-8*g-12*max(0,co)+20*max(0,-co),-10*g-20*max(0,co)+30*max(0,-co),2,5*S_(t*pi2*3)+10*max(0,co)); jaw(p,6+8*tw+16*max(0,-co))
    return pose(fin(p),{'.R':(0,-.110*st,.03*S_(min(1,max(0,(t-.70)/.1))*math.pi),0,0),'.L':(0,.03*st,.015*st,24*st,0)})
def c_miss(t):      # it went by: both fists down, stamps one foot, then the other, turns his face up and howls
    a=t*pi2; k=kf(t,[(0,0),(.12,1),(.78,1),(1,0)]); q=S_(a*4); fl=max(0,q)*k; fr=max(0,-q)*k; h=kf(t,[(0,0),(.50,0),(.62,1),(.86,1),(1,0)])
    p={'body':(.012*q*k,0,-.022*k+.010*abs(q)*k),'hips':(8*k,4*q*k,0),'chest':(12*k-24*h,-5*q*k,7*q*k),'head':(10*k-46*h,0,10*q*k*(1-h))}; arms(p,l=(kf(t,[(0,60),(.12,44),(1,60)])-22*fl,18*k+34*fl,74*k+30*(1-k),16),r=(kf(t,[(0,60),(.12,44),(1,60)])-22*fr,18*k+34*fr,74*k+30*(1-k),16)); ant(p,16*k-20*h,20*k-24*h+6*q,4*k,6*q*k); jaw(p,8+26*h); return pose(fin(p),{'.L':(0,0,.070*fl,-14*fl,0),'.R':(0,0,.070*fr,-14*fr,0)})
# ---- (v1272, Eric: "Add ant guys. Both in flower and out. They don't have to just throw stuff they can have other interactions we can reuse")
def c_carry(t):     # marches with his dinner held up over his head: knees up, arms braced, the load rocking
    a=t*pi2; f={'.L':stepf(t,0,.080,.075,20),'.R':stepf(t,.5,.080,.075,20)}; b=C_(2*a+.6); p={'body':(.020*S_(a+.4),0,-.030+.014*b),'hips':(2,-6*S_(a+.4),-7*C_(a)),'chest':(-7,5*S_(a+.4),9*C_(a)),'head':(-4+3*C_(2*a),4*S_(a+.4),-3*C_(a))}
    arms(p,l=(-60+3*b,-6,34-5*b,-14),r=(-60-3*b,-6,34+5*b,-14)); ant(p,30+5*C_(2*a-.7),36+9*C_(2*a-1.5),14,3*S_(a)); jaw(p,9+6*b); return pose(fin(p),f)
def c_hold(t):      # stands under it, legs shaking a little, blowing
    b=S_(t*pi2*2); q=S_(t*pi2*11)*.5; p={'body':(.006*q,0,-.040+.010*b),'hips':(3,1.5*q,0),'chest':(-6,-1.5*q,0),'head':(-8+4*b,0,8*S_(t*pi2))}; arms(p,-60+2*q,-6,34-6*b,-14); ant(p,30+3*b,38+6*b,14,2*q); jaw(p,8+9*max(0,b)); return pose(fin(p))
def c_stomp(t):     # bounces his flower: crouch, both feet up, slam down with his fists, shake it off
    cr=kf(t,[(0,0),(.16,1),(.26,.1),(.50,0),(.56,1.15),(.70,.7),(1,0)]); up=max(0,S_(min(1,max(0,(t-.24)/.31))*math.pi)); ar=kf(t,[(0,58),(.16,70),(.34,-52),(.48,-46),(.57,66),(.72,60),(1,58)]); fw=kf(t,[(0,4),(.16,-34),(.34,10),(.48,14),(.57,48),(.72,40),(1,4)])
    p={'body':(0,.015*cr,-.085*cr+.200*up),'hips':(20*cr-8*up,0,0),'chest':(20*cr-12*up,0,0),'head':(-22*cr+8*up,0,0)}; arms(p,ar,fw,34+20*up,14); ant(p,22*cr-26*up,30*cr-34*up,6*up,0); jaw(p,6+22*up+10*cr); k=.200*up; return pose(fin(p),{'.L':(.020*up,-.030*up,k+.030*up,-26*up,0),'.R':(-.020*up,.010*up,k+.012*up,20*up,0)})
def c_kick(t):      # sets it down, steps back, looks at you, a run-up and a big swing of the leg
    bk=kf(t,[(0,0),(.22,1),(.44,1),(.56,.2),(.70,0),(1,0)]); sw=kf(t,[(0,0),(.40,0),(.55,-1),(.64,1),(.76,.8),(1,0)]); hop=max(0,S_(min(1,max(0,(t-.60)/.16))*math.pi))
    p={'body':(0,.075*bk-.030*max(0,sw),-.020*abs(sw)+.022*hop),'hips':(8*max(0,-sw)-14*max(0,sw),0,-10*sw),'chest':(10*max(0,-sw)-14*max(0,sw),0,24*sw),'head':(-6+10*max(0,sw),0,-14*sw)}; arms(p,l=(kf(t,[(0,60),(.4,40),(.55,16),(.64,30),(1,60)]),-46*sw,30,10),r=(kf(t,[(0,60),(.4,40),(.55,16),(.64,30),(1,60)]),46*sw,30,10)); ant(p,-16*sw,-26*sw,3,0); jaw(p,6+16*max(0,sw))
    s1=S_(min(1,max(0,t/.12))*math.pi)*.030; return pose(fin(p),{'.L':(0,.075*bk,s1,0,0),'.R':(0,.075*bk+.125*max(0,-sw)-.170*max(0,sw),.050*max(0,-sw)+.120*max(0,sw)+s1*.6,40*max(0,-sw)-34*max(0,sw),0)})
def c_nap(t):       # asleep sitting up: the head sinks, he snores it back up
    a=t*pi2; b=S_(a); p={'body':(0,.030,SIT['z']),'hips':(-6,0,0),'chest':(14+4*b,0,3),'head':(26-9*b,8,6),'thigh.L':(SIT['th'],0,20),'thigh.R':(SIT['th'],0,-20),'shin.L':(6,0,0),'shin.R':(6,0,0),'foot.L':(SIT['ft'],0,8),'foot.R':(SIT['ft'],0,-8)}
    arms(p,SIT['dn']+2,10,30,0); ant(p,34-6*b,44-9*b,4,0); jaw(p,4+12*max(0,b)); return pose(fin(p),free=True)
clip('carry',24,24,c_carry); clip('hold',40,20,c_hold); clip('stomp',34,25,c_stomp); clip('kick',40,25,c_kick); clip('nap',56,16,c_nap)
# ---- (v1276, Eric: "Add ants to it, and have them be like hiding in the sand and they jump out")
def c_lurk(t):      # buried to the eyes: only his face turns, slowly, then quickly back; the antennae feel the air one after the other
    a=t*pi2; lo=kf(t,[(0,-.2),(.22,1),(.44,.9),(.52,-1),(.80,-.85),(1,-.2)]); f1=max(0,S_(a*3))**3; f2=max(0,S_(a*3+2.2))**3
    p={'body':(0,.01,-.03),'hips':(4,0,0),'chest':(-4,0,4*lo),'head':(-13+2*S_(a*2),3*lo,24*lo)}; arms(p,58,30,60,10); ant(p,-6+5*S_(a*2),-8+8*S_(a*2-.8),5,0)
    p['ant1.L']=tuple(np.array(p['ant1.L'])+(20*f1,4*f1,0)); p['ant2.L']=tuple(np.array(p['ant2.L'])+(30*f1,0,0)); p['ant1.R']=tuple(np.array(p['ant1.R'])+(20*f2,-4*f2,0)); p['ant2.R']=tuple(np.array(p['ant2.R'])+(30*f2,0,0)); jaw(p,4+5*f1); return pose(fin(p))
def c_burst(t):     # coiled in the dark, then up through the sand like a cork, claws first; hangs there spread wide; comes down on both feet, deep, and is up at once
    co=kf(t,[(0,1),(.08,1.1),(.20,0),(1,0)]); ri=kf(t,[(0,0),(.08,0),(.22,1),(.36,.9),(.50,0),(1,0)]); op=kf(t,[(0,0),(.28,0),(.46,1),(.60,.9),(.70,.15),(1,0)]); la=kf(t,[(0,0),(.68,0),(.75,1),(.82,.80),(1,0)]); w=S_(t*pi2*3.5)*op
    p={'body':(0,0,-.105*la),'hips':(24*co-10*ri-8*op+24*la,0,10*w),'chest':(26*co-12*ri-16*op+24*la,4*w,0),'head':(-14*co-20*ri+6*op-34*la,0,6*w)}
    dn=kf(t,[(0,66),(.08,72),(.22,-44),(.36,-40),(.48,-30),(.60,-26),(.74,30),(.84,22),(1,58)]); fw=kf(t,[(0,60),(.08,66),(.22,-6),(.36,-2),(.48,12),(.62,40),(.75,58),(.84,46),(1,10)]); el=kf(t,[(0,110),(.08,116),(.22,8),(.36,14),(.50,58),(.64,40),(.75,24),(1,36)])
    arms(p,l=(dn+6*w,fw,el,-16*ri+22*op+8*la),r=(dn-6*w,fw,el,-16*ri+22*op+8*la)); ant(p,34*co+44*ri-20*op+22*la,40*co+52*ri-30*op+34*la,8*op,5*w); jaw(p,4+30*op+10*la)
    if t<.70:       # off the ground: legs trail straight with the toes down, tuck, then reach for the floor
        tk=kf(t,[(0,1.1),(.08,1.2),(.22,0),(.34,.1),(.48,1),(.60,.75),(.70,0)]); tr=kf(t,[(0,0),(.10,0),(.22,1),(.36,.8),(.50,.2),(.62,0),(1,0)]); q=kf(t,[(0,0),(.60,1),(.70,0)])
        p.update({'thigh.L':(-62*tk+10*tr-9*q,0,10*tk),'thigh.R':(-44*tk+16*tr+3*q,0,-10*tk),'shin.L':(74*tk+6*tr,0,0),'shin.R':(82*tk+12*tr,0,0),'foot.L':(28*tr+18*tk-10*q,0,0),'foot.R':(34*tr+20*tk-6*q,0,0)}); return pose(fin(p),free=True)
    return pose(fin(p),{'.L':(.030*la,-.030*la,0,0,6*la),'.R':(-.030*la,.025*la,0,0,-6*la)})
def c_dig(t):       # bent over double, both hands going like a dog's, sand between his legs, his head already under
    a=t*pi2; k=C_(a); b=abs(S_(a)); p={'body':(.010*S_(a),.050,-.070+.012*b),'hips':(46,3*S_(a),5*k),'chest':(34+5*b,4*S_(a),9*k),'head':(-26-6*b,0,-7*k)}
    arms(p,l=(40+10*S_(a),62+40*k,26-18*S_(a),18*k),r=(40-10*S_(a),62-40*k,26+18*S_(a),-18*k)); ant(p,-22+10*C_(2*a),-26+16*C_(2*a-.9),6,4*S_(a)); jaw(p,3); return pose(fin(p),{'.L':(.022,.030,0,0,8),'.R':(-.022,.030,0,0,-8)})
clip('lurk',64,16,c_lurk); clip('burst',30,30,c_burst); clip('dig',10,26,c_dig)
clip('heave',66,25,c_heave); clip('shot',62,25,c_shot); clip('side',58,25,c_side); clip('miss',38,25,c_miss)
clip('idle',48,20,c_idle); clip('walk',24,26,c_walk); clip('run',14,26,c_run); clip('spot',26,24,c_spot); clip('swipe',20,24,c_swipe); clip('laugh',30,24,c_laugh); clip('pant',30,20,c_pant); clip('fall',12,24,c_fall); clip('flee',12,26,c_flee); clip('dazed',30,20,c_dazed)
# ---- into Blender
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; ar=bpy.data.armatures.new('ant_rig'); ao=bpy.data.objects.new('ant_rig',ar); sc.collection.objects.link(ao); bpy.context.view_layer.objects.active=ao; ao.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
for b in B:
    eb=ar.edit_bones.new(b); eb.head=JT[b]; ch=[c for c in B if PAR[c]==b]; eb.tail=JT[ch[0]] if ch and b not in ('head','hips') else JT[b]+(np.array([0,-.09,-.02]) if b[:4] in('foot','mand') else [.09*np.sign(JT[b][0]),0,0] if b[:4]=='hand' else [0,0,.09])
    if PAR[b]: eb.parent=ar.edit_bones[PAR[b]]
bpy.ops.object.mode_set(mode='OBJECT'); RM={b:ar.bones[b].matrix_local.copy() for b in B}
def ob(nm,p,q,t,uv=None,col=None,ro=.42,w=None):
    me=bpy.data.meshes.new(nm); me.from_pydata(p.tolist(),[],t.tolist()); o=bpy.data.objects.new(nm,me); sc.collection.objects.link(o); me.polygons.foreach_set('use_smooth',[True]*len(t)); me.normals_split_custom_set_from_vertices(q.tolist()); m=bpy.data.materials.new(nm); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=ro
    if col: b.inputs[0].default_value=(*[((c/255+.055)/1.055)**2.4 for c in col],1)
    else: ul=me.uv_layers.new(name='uv'); lv=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',lv); ul.data.foreach_set('uv',uv[lv].ravel()); ti=m.node_tree.nodes.new('ShaderNodeTexImage'); ti.image=bpy.data.images.load(W+'ant_tex.png'); m.node_tree.links.new(ti.outputs[0],b.inputs[0])
    me.materials.append(m); o.parent=ao; md=o.modifiers.new('a','ARMATURE'); md.object=ao
    for i,bn in enumerate(B if w is not None else ['head']):
        g=o.vertex_groups.new(name=bn); ww=w[:,i] if w is not None else np.ones(len(p))
        for v in np.flatnonzero(ww>.003): g.add([int(v)],float(ww[v]),'REPLACE')
    return o
ob('body',P,N,T,uv=UV,w=WM); ey=lambda k:(np.r_[Z[k+'L_P'],Z[k+'R_P']],np.r_[Z[k+'L_N'],Z[k+'R_N']],np.r_[Z[k+'L_T'],Z[k+'R_T']+len(Z[k+'L_P'])]); ob('eyes',*ey('ball'),col=(14,14,17),ro=.06); ob('rims',*ey('ring'),col=(80,190,190)); ob('gA',*ey('glA'),col=(250,250,250)); ob('gB',*ey('glB'),col=(250,250,250)); AC={}
for nm,(fps,fr) in CL.items():
    a=bpy.data.actions.new(nm); ao.animation_data_create(); ao.animation_data.action=a; AC[nm]=a; a.use_fake_user=True
    for i,D in enumerate(fr):
        for b in B:
            pb=ao.pose.bones[b]; pb.rotation_mode='QUATERNION'; M=Matrix(D[b].tolist())@RM[b]
            if PAR[b]: pm=Matrix(D[PAR[b]].tolist())@RM[PAR[b]]; bas=(RM[PAR[b]].inverted()@RM[b]).inverted()@pm.inverted()@M
            else: bas=RM[b].inverted()@M
            pb.matrix_basis=bas; pb.keyframe_insert('location',frame=i); pb.keyframe_insert('rotation_quaternion',frame=i)
def setf(k,f):
    ao.animation_data.action=AC[k]
    if AC[k].slots: ao.animation_data.action_slot=AC[k].slots[0]
    sc.frame_set(f); bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=W+'ant_rig.blend')
out={}      # read back off the rig
for nm,(fps,fr) in CL.items():
    F=[]
    for i in range(len(fr)): setf(nm,i); F.append({b:np.array(ao.pose.bones[b].matrix@RM[b].inverted()) for b in B})
    out[nm]=(fps,F)
bdout.write('ant',1.86,P,N,UV,T,WM,B,out,Z,[0,0,0],dict(lid=(128,68,46),ring=(80,190,190)))
sc.render.engine='CYCLES'; sc.cycles.samples=10; sc.render.resolution_x=sc.render.resolution_y=300; sc.view_settings.view_transform='Standard'; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.78,.82,.88,1); l=bpy.data.lights.new('l','SUN'); l.energy=2.6; lo=bpy.data.objects.new('l',l); lo.rotation_euler=(.8,.25,-.5); sc.collection.objects.link(lo); bpy.ops.mesh.primitive_plane_add(size=8); cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=1.35; co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; im=[]
import os
if os.environ.get('THROW'):
    bl=bpy.data.meshes.new('b'); import bmesh; bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=14,radius=1); bm.to_mesh(bl); bl.polygons.foreach_set('use_smooth',[True]*len(bl.polygons)); bo=bpy.data.objects.new('b',bl); sc.collection.objects.link(bo); bmt=bpy.data.materials.new('b'); bmt.use_nodes=True; bmt.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.9,.3,.03,1); bl.materials.append(bmt); im=[]; co.data.ortho_scale=2.1 if co.data.type=='ORTHO' else 1; exec(open('/home/claude/super-fungo/tools/duo/hold.py').read())
    for k in ('heave','shot','side','miss'):
        n=len(CL[k][1])
        for j in range(12):
            f=int((j+.3)/12*n); setf(k,f); c=V((0,-.15,.78)); a=math.radians(-78); co.location=c+V((S_(a)*4,-C_(a)*4,.35)); co.rotation_euler=(c-co.location).to_track_quat('-Z','Y').to_euler(); co.data.type='ORTHO'; co.data.ortho_scale=2.3
            pl=[np.array((ao.pose.bones['hand'+S].matrix@RM['hand'+S].inverted())@V(PALM[S])) for S in ('.L','.R')]; h=hold(k,f/n,pl,dict(heave=.54,shot=.43,side=.24,miss=.1)[k]); bo.hide_render=h is None
            if h is not None: bo.location=h; r_=dict(heave=.54,shot=.43,side=.24,miss=.1)[k]; bo.scale=(r_,)*3
            sc.render.filepath='/tmp/tp2.png'; bpy.ops.render.render(write_still=True); q=cv2.imread('/tmp/tp2.png'); cv2.putText(q,'%s %.2f'%(k,f/n),(6,20),0,.55,(0,0,0),1,cv2.LINE_AA); im.append(q)
    cv2.imwrite('/tmp/ant_throw.jpg',np.vstack([np.hstack(im[i:i+12]) for i in range(0,len(im),12)])); raise SystemExit
if os.environ.get('DIG'):
    for k,fs in (('burst',(0,3,5,7,10,13,15,18,21,23,25,28)),('lurk',(0,14,30,36,48,58)),('dig',(0,2,4,5,7,9))):
        for f in fs:
            setf(k,f); c=V((0,0,.5)); r_=math.radians(-55); co.location=c+V((S_(r_)*4,-C_(r_)*4,.7)); co.rotation_euler=(c-co.location).to_track_quat('-Z','Y').to_euler(); co.data.ortho_scale=1.6; sc.render.filepath='/tmp/tp2.png'; bpy.ops.render.render(write_still=True); q=cv2.imread('/tmp/tp2.png'); cv2.putText(q,'%s %d'%(k,f),(6,20),0,.55,(0,0,0),1,cv2.LINE_AA); im.append(q)
    cv2.imwrite('/tmp/ant_dig.jpg',np.vstack([np.hstack(im[i:i+6]) for i in range(0,len(im),6)])); raise SystemExit
for k,f,a in (('carry',0,-70),('carry',6,-70),('carry',12,-40),('hold',5,-35),('stomp',5,-60),('stomp',10,-60),('stomp',19,-60),('kick',10,-80),('kick',21,-80),('kick',25,-80),('kick',30,-80),('nap',10,-40),('nap',40,-80),('walk',3,-40),('idle',5,-35),('idle',5,140),('walk',0,-70),('walk',6,-70),('walk',12,-70),('walk',18,-25),('run',0,-70),('run',4,-70),('spot',9,-45),('spot',17,-60),('swipe',6,-55),('swipe',9,-55),('swipe',12,-75),('laugh',2,-35),('laugh',5,-70),('pant',4,-70),('fall',3,-60),('flee',3,-70),('flee',8,-40),('dazed',6,-45),('dazed',20,-90)):
    setf(k,f); a=math.radians(a); c=V((0,0,.48)); co.location=c+V((S_(a)*4,-C_(a)*4,.9)); co.rotation_euler=(c-co.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath='/tmp/tp2.png'; bpy.ops.render.render(write_still=True); q=cv2.imread('/tmp/tp2.png'); cv2.putText(q,k,(6,20),0,.55,(0,0,0),1,cv2.LINE_AA); im.append(q)
cv2.imwrite('/tmp/ant_poses.jpg',np.vstack([np.hstack(im[i:i+7]) for i in range(0,len(im),7)]))
