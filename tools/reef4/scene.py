"""THE REEF laid out (python3.13 scene.py -> work/rf/scene.pkl): one reef rock solid for the whole level, corals grown on it where there is room, and the things that move each round its own origin"""
import pickle,time,json; from kit import *; from plan import *; import plan as PL; from scipy.spatial import cKDTree; t0=time.time(); S=Dish(); D={}; O='/home/claude/work/rf/'; rr=rnd(11); T=tops()
top=lambda x:float(T[int(np.clip(math.floor(x),1,W-2))])
# ---------------------------------------------------------------- the rock: what he stands on, the hills behind, the arch, the octopus's seat
BLK=[(a+.0,b+1.,u) for a,b,u in ROCK]
# merge neighbors into towers standing on each other
HILL=[(8, 9, 0, 6, 4, 3.5), (19, 7.5, 1.5, 6, 3.6, 6), (30, 10.5, 1, 7, 4.5, 8.5), (41, 7.5, 3, 7, 4.2, 9), (55, 13, 2, 10, 5, 9), (75, 12.0, 2, 8, 4.6, 10), (91, 10, 1, 9, 4.6, 7.5), (108, 8.0, 6, 8.5, 5.0, 15), (101, 13, 3, 6, 5, 13), (148, 15, -3, 8, 6, 12), (187, 16.5, -3, 8, 6, 11), (196, 8.5, 3, 7, 4.6, 10), (207, 11.5, 1, 7, 5, 6.5), (218, 8.4, 0, 9.0, 5.7, 3.1), (236, 9, 5, 8, 5, 13), (247, 19.5, 0, 8, 5, 7), (263, 20.5, 0, 9, 5, 8.5), (277, 18, -1, 9, 5, 8), (287, 13, 0, 8, 5, 8), (-4, 10, 0, 8, 6, 9), (298, 10, 0, 9, 6, 11), (-3, 0, -2, 3.0, 7, 13), (138, 25, -6, 15, 8, 12), (163, 26, -6, 16, 8, 15)]
ARCH=[[(41.5, 8.5, 4), (45, 9.0, 14), (51, 8.5, 20), (59, 8.0, 22.5), (67, 8.0, 21), (73, 8.5, 15), (76.5, 9, 5)], [(211, 13.5, 1), (212.5, 14, 11), (217, 14.5, 17.5), (224, 14.5, 19.5), (230.5, 14, 16.5), (234, 12.5, 9)], [(274, 13, 0), (276, 13, 9), (281, 12.5, 13.5), (287, 12, 12), (291, 11.5, 4)]]
AR=[2.9,2.6,2.2]
SEG=[]
for A,r0 in zip(ARCH,AR): P=res(np.array(A,float),15); SEG+=[(P[i],P[i+1],r0*(1+.18*math.sin(i*1.7)),r0*(1+.18*math.sin(i*1.7+1.7))) for i in range(14)]
def rockf(p):
    q=p.reshape(-1,3); x,d_,z=q[:,0],q[:,1],q[:,2]; x0,x1=x.min(),x.max(); d=np.full(len(q),9.)
    for a,b,u in BLK:
        if b<x0-3 or a>x1+3: continue
        cx,hx=(a+b)/2,(b-a)/2; lo=-11.; front=-2.0-.22*np.clip(u-z,0,9)-.55*np.sin(x*.8+u)*np.clip((u-z)*.5,0,1); back=5.5; dd=np.maximum(front-d_,d_-back); e=np.maximum(np.maximum(np.abs(x-cx)-hx,dd),np.maximum(z-(u-.02),lo-z)); r=.28; k=np.stack([np.abs(x-cx)-hx+r,dd+r,z-(u-.02)+r],-1); e=np.linalg.norm(np.maximum(k,0),axis=1)+np.minimum(k.max(1),0)-r; d=np.minimum(d,e)
    for cx,cd,cu,rx,rd,ru in HILL:
        if cx+rx<x0-3 or cx-rx>x1+3: continue
        d=smin(d,ell(q,(cx,cd,cu-3),(rx,rd,ru+3)),1.1)
    for a,b,ra,rb in SEG:
        if max(a[0],b[0])+4<x0 or min(a[0],b[0])-4>x1: continue
        d=smin(d,cone(q,a,b,ra,rb),.9)
    n=.75*smooth_noise(q,1,.20)+.42*smooth_noise(q,2,.52)+.17*smooth_noise(q,3,1.3); w=ss(1.2,3.6,np.abs(d_)); T_=T[np.clip(np.floor(x).astype(int),0,W-1)]; w=np.maximum(w,ss(.35,2.2,T_-z)*ss(.5,2.0,np.abs(d_+2)+.6)*.55); d=d+n*w*.95
    # nothing may reach into his way: his lane over whatever he stands on stays open
    lane=np.maximum(np.abs(d_)-1.35,np.maximum((T_-.02)-z,z-(T_+9)))
    return smax(d,-lane,.10).reshape(p.shape[:-1])
def drop(P,F,N,keep): f=F[keep]; u,i=np.unique(f,return_inverse=True); return P[u],i.reshape(-1,3),N[u]
P,N,F=SOL(rockf,(-16,-6.5,-12),(308,26,26.),.34,150000); c=P[F].mean(1); g=sand(c[:,0],c[:,1]); k=(c[:,2]>g-.35)&(c[:,1]<24.5); P,F,N=drop(P,F,N,k); S.put('rock',P,F,N,(1,1,1)); print('rock',len(F),round(time.time()-t0),flush=True)
# far reefs, paler with the water between
def farf(p): 
    q=p.reshape(-1,3); d=np.full(len(q),9.); x0,x1=q[:,0].min(),q[:,0].max()
    for cx,cd,cu,rx,rd,ru in FAR:
        if cx+rx<x0-3 or cx-rx>x1+3: continue
        d=smin(d,ell(q,(cx,cd,cu),(rx,rd,ru)),2.)
    return (d+1.5*smooth_noise(q,7,.11)+.8*smooth_noise(q,8,.28)+.3*smooth_noise(q,9,.7)).reshape(p.shape[:-1])
r=rnd(3); FAR=[(-40+i*15+U(r,-4,4),U(r,33,58),-3,U(r,7,14),U(r,6,10),U(r,10,25)) for i in range(28)]
P,N,F=SOL(farf,(-60,24,-12),(385,70,26),.95,26000); c=P[F].mean(1); P,F,N=drop(P,F,N,c[:,2]>sand(c[:,0],c[:,1])-1); S.put('far',P,F,N,(1,1,1))
# the sand
def ground(xs,ds,m):
    X,Q=np.meshgrid(xs,ds,indexing='ij'); Z=sand(X,Q); n=len(ds); i,j=np.meshgrid(np.arange(len(xs)-1),np.arange(n-1),indexing='ij'); a=(i*n+j).ravel(); F=np.vstack([np.c_[a,a+n,a+n+1],np.c_[a,a+n+1,a+1]]); P=np.stack([X,Q,Z],-1).reshape(-1,3); N=smooth_normals(P,F); S.put(m,P,F,np.where(N[:,2:]<0,-N,N),(1,1,1))
ground(np.arange(-90,385,1.),np.unique(np.r_[np.arange(-26,-6,1.8),np.arange(-6,7,.8),np.arange(7,24,1.6),np.arange(24,100,4.)]),'sand')
# ---------------------------------------------------------------- where things may stand
EP=np.array(json.load(open(O+'eel.json')) if __import__('os').path.exists(O+'eel.json') else [[0,-99,0]],float)
BOX=[(SHARK['a']-22,SHARK['b']+25,-10,13,.5,14.5),*[(MANTA['a'][0]-8+i*6,MANTA['a'][0]-2+i*6,-9.5,9.5,max(1.2,9.0-i*1.55),30) for i in range(9)],(OCTO['x']-9,OCTO['x']+9,3.,16,3.,18),(LIFT['x']-4.5,LIFT['x']+4.5,-3,8,1.,16),(GATE[0]-3,GATE[0]+4,-3,3,0,7)]
for j in JELLY: BOX.append((j['x']-3,j['x']+3,-3,3,j['u']-6,j['u']+5))
for x,u,_ in VENT: BOX.append((x-1.2,x+1.2,-1.6,1.6,u,u+20))
[BOX.append((x-.8,x+1.8,-1.4,1.4,-1,2.5)) for x in URCH]
BOX.append((CLAM['x']-2.6,CLAM['x']+2.6,-2.2,2.4,CLAM['u'],CLAM['u']+9))
TB=[(a-.4,b+1.4,u) for a,b,u in TAB]
def clear(p,h,r,n):      # would a coral of height h, width r standing at p along n be in anybody's way?
    for t in(0.,.35,.7,1.):
        q=p+n*h*t; w=r*(.6 if t==0 else 1.); x,d,u=q
        if abs(d)<1.25+w and T[int(np.clip(math.floor(x-w),0,W-1)):int(np.clip(math.floor(x+w),0,W-1))+1].min()-.4<u+.1 and 0<x<W:
            if u>min(T[int(np.clip(math.floor(x-w),1,W-2))],T[int(np.clip(math.floor(x+w),1,W-2))])-.25: return False
        if d<-1.0 and u>min(top(x-1.5),top(x),top(x+1.5))-.12+max(0,min(.45,(-d-4.)*.4)) and 0<x<W and d>-16: return False      # nothing tall between him and us
        for a,b,c,e,f,g in BOX:
            if a-w<x<b+w and c-w<d<e+w and f-w*.3<u<g: return False
        for a,b,v in TB:
            if a-w<x<b+w and -2.4-w<d<4.+w and v-1.2-(.0)<u<v+4: return False
        if len(EP)>1 and np.linalg.norm(EP-q,axis=1).min()<2.3+w: return False
    return True
PAL=dict(staghorn=[((.98,.50,.14),(1.,.93,.74)),((.50,.34,.95),(.86,.84,1.)),((.96,.34,.56),(1.,.86,.90)),((.24,.66,.86),(.86,1.,1.)),((.90,.76,.20),(1.,1.,.80)),((.36,.74,.36),(.92,1.,.70))],
  tubes=[((.58,.28,.90),(.94,.72,1.)),((.96,.72,.14),(1.,.95,.55)),((.92,.30,.34),(1.,.70,.60)),((.20,.60,.80),(.70,1.,1.))],soft=[(1.,.26,.48),(1.,.48,.12),(.80,.26,.92),(1.,.72,.16),(.98,.20,.24),(.96,.50,.72)],fan=[(.82,.22,.86),(1.,.34,.22),(1.,.70,.12),(.96,.26,.52),(.50,.26,.90)],
  brain=[((.94,.76,.20),(.40,.30,.10)),((.52,.80,.36),(.14,.30,.20)),((.92,.52,.36),(.40,.16,.16)),((.60,.56,.94),(.20,.16,.42)),((.30,.80,.70),(.08,.26,.34))],feather=[(1.,.72,.08),(.95,.22,.20),(.20,.20,.26),(.30,.80,.44),(1.,.95,.85)])
def pick(l): return l[int(rr.integers(len(l)))]
LIB={}
def lib(k,i,f):
    if (k,i) not in LIB: LIB[(k,i)]=f()
    return LIB[(k,i)]
def tint(o,M,t,c,k): 
    for m,l in o.items():
        for q in l: S.setdefault(m,[]).append(dict(P=(q['P']*k)@M.T+t,F=q['F'],N=nrm(q['N']@M.T),C=q['C']*c,UV=q['UV']))
SP=[]; PT=np.zeros((0,4))
def room(p,r):
    global PT
    if len(PT) and (np.linalg.norm(PT[:,:3]-p,axis=1)<(PT[:,3]+r)*.86).any(): return False
    PT=np.vstack([PT,[*p,r]]); return True
def up_to(n,az):      # stand it along n, turned az
    n=nrm(n); a=np.array([math.cos(az),math.sin(az),0]); x=nrm(a-n*(a@n)); y=np.cross(n,x); return np.stack([x,y,n],1)
ONE={'staghorn':lambda s,i:lib('st',i%6+6*(s>1.3),lambda:staghorn(1.,i%6,*PAL['staghorn'][i%6],tris=1150 if s>1.3 else 560,lv=4 if s>1.3 else 3)),
 'brain':lambda s,i:lib('br',i%5,lambda:dome(1.,.92,i,*PAL['brain'][i%5],'brain',9,.07)),'star':lambda s,i:lib('sr',i%5,lambda:dome(1.,.80,i+9,*PAL['brain'][(i+2)%5],'star',8,.16)),
 'fingers':lambda s,i:lib('fi',i%4,lambda:fingers(1.,1.7,i,9,[(.88,.72,.36),(.72,.44,.80),(.40,.76,.62),(.95,.56,.44)][i%4],[(1.,.95,.7),(.95,.8,1.),(.85,1.,.9),(1.,.85,.7)][i%4],tris=480)),
 'tubes':lambda s,i:lib('tu',i%8,lambda:tubes(2.4,i,5+i%3,*PAL['tubes'][i%4],tris=620)),'barrel':lambda s,i:lib('ba',i%3,lambda:barrel_(1.,1.75,i,*[((.80,.30,.24),(1.,.62,.44)),((.56,.34,.62),(.9,.7,.95)),((.86,.52,.20),(1.,.84,.5))][i%3])),
 'fan':lambda s,i:lib('fa',i%10,lambda:fan(1.,i,PAL['fan'][i%5])),'soft':lambda s,i:lib('so',i%12,lambda:soft(1.,i,PAL['soft'][i%6],k=90)),
 'plates':lambda s,i:lib('pl',i%5,lambda:plates(1.,i,*[((.94,.50,.28),(1.,.92,.74)),((.46,.66,.34),(.95,1.,.70)),((.62,.40,.82),(1.,.84,1.)),((.90,.72,.26),(1.,1.,.8)),((.28,.66,.72),(.85,1.,1.))][i%5])),
 'leather':lambda s,i:lib('le',i%4,lambda:leather(1.,1.05,i,*[((.90,.80,.46),(1.,.97,.75)),((.66,.80,.48),(.95,1.,.7)),((.86,.58,.62),(1.,.88,.86)),((.62,.66,.86),(.9,.94,1.))][i%4])),
 'feather':lambda s,i:lib('fe',i%5,lambda:feather(1.,i,PAL['feather'][i%5])),'weed':lambda s,i:lib('we',i%4,lambda:weed(1.,i,[(.42,.80,.22),(.80,.34,.30),(.66,.62,.20),(.24,.70,.48)][i%4])),
 'blades':lambda s,i:lib('bl',i%4,lambda:blades(1.,i,15)),'sstar':lambda s,i:lib('ss',i%3,lambda:star(1.,i,[(.98,.40,.14),(.30,.40,.95),(.90,.20,.34)][i%3])),
 'anem':lambda s,i:lib('an',i%4,lambda:anemone(1.,i,84,*[((.50,.86,.46),(1.,.42,.74),(.86,.34,.52)),((.95,.72,.42),(.96,.30,.80),(.52,.22,.62)),((.40,.72,.95),(.95,.95,.55),(.30,.30,.70)),((.96,.56,.66),(1.,.95,.90),(.80,.24,.30))][i%4]))}
HT=dict(staghorn=1.1,brain=.9,star=.8,fingers=1.7,tubes=2.4,barrel=1.75,fan=1.,soft=1.,plates=1.3,leather=1.25,feather=1.,weed=1.,blades=1.,sstar=.2,anem=1.7); WD=dict(staghorn=.9,brain=1.,star=1.,fingers=.9,tubes=.8,barrel=1.,fan=.35,soft=.45,plates=1.,leather=1.,feather=.5,weed=.4,blades=.4,sstar=.7,anem=1.15)
CNT={}; CL=[]
def grow(k,p,n,s,az=None,i=None,force=False,up=False):
    i=int(rr.integers(1000)) if i is None else i; n=nrm(n); 
    if up: n=np.array([0,0,1.])
    elif k in('fan','soft','tubes','staghorn','fingers','weed','blades','leather','anem','barrel'): n=nrm(n*(.55 if k in('fan','soft','tubes') else .35)+np.array([0,0,1.])*(.9 if n[2]>-.2 else 0.)+np.array([0,-.12,0]))
    h,w=HT[k]*s,WD[k]*s
    if p[1]<-1. and k in('fan','soft','tubes') and p[2]+h>top(p[0])-.6: return False
    if not force and not clear(p,h,w,n): return False
    if not room(p+n*h*.3,w*.9): return False
    az=(U(rr,-.5,.5) if k=='fan' else U(rr,0,6.28)) if az is None else az
    if k=='fan': M=np.stack([np.array([math.cos(az),math.sin(az)*.6,0]),np.cross(n,[math.cos(az),math.sin(az)*.6,0]),n],1); M=np.stack([nrm(M[:,0]-n*(M[:,0]@n)),0*n,n],1); M[:,1]=np.cross(n,M[:,0])
    else: M=up_to(n,az)
    tint(ONE[k](s,i),M,p-n*.06*s,U(rr,.86,1.08),s); CNT[k]=CNT.get(k,0)+1
    if k=='anem': CL.append([round(float(v),2) for v in (p+n*1.5*s)]+[round(float(s),2)])
    return True
# what grows where: sheltered faces take fans, soft corals and sponges; sunny tops take staghorn, brains and plates; feet of the rocks take domes
Q=S['rock'][0]; A=Q['P'][Q['F']]; fn=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]); ar=np.linalg.norm(fn,axis=1)/2; fn/=ar[:,None]*2+1e-9; cen=A.mean(1); vis=(fn[:,1]<.35)&(cen[:,2]>sand(cen[:,0],cen[:,1])-.1)&(cen[:,0]>-12)&(cen[:,0]<304); pr=ar*vis*np.where(cen[:,1]<9,1.6,1.); pr/=pr.sum()
# the showpieces first, by hand: (kind, x, d, size, color)
def hitrock(x,d,u0=40.):
    from trimesh.ray.ray_pyembree import RayMeshIntersector as RMI; global RM
    if 'RM' not in globals():
        import trimesh; G=S['sand'][0]; RM=RMI(trimesh.Trimesh(np.vstack([Q['P'],G['P']]),np.vstack([Q['F'],G['F']+len(Q['P'])]),process=False))
    l,i,f=RM.intersects_location([[x,d,u0]],[[0,0,-1.]],multiple_hits=False); return l[0] if len(l) else np.array([x,d,float(sand(x,d))])
for k,x,d,s,i in(('anem', 7.5, 3.4, 1.5, 0), ('fan', 2.5, 3.2, 4.6, 0), ('tubes', 13.5, 3.6, 1.5, 1), ('brain', 11.5, -4.2, 1.5, 0), ('soft', 18.0, 3.0, 3.6, 0), ('barrel', 22.5, 4.0, 1.7, 0), ('fan', 27.0, 4.2, 5.6, 2), ('staghorn', 31.5, -3.9, 1.7, 0), ('anem', 34.5, 3.2, 1.35, 1), ('soft', 38.5, 4.6, 3.8, 1), ('fan', 46.5, 3.6, 4.6, 4), ('plates', 52.5, 5.2, 2.2, 0), ('brain', 58.5, -4.6, 2.0, 2), ('anem', 56.0, 4.6, 1.7, 2), ('staghorn', 62.0, 5.2, 2.3, 2), ('tubes', 66.5, 5.4, 1.6, 4), ('soft', 79.0, 3.4, 3.8, 2), ('fan', 83.0, 3.8, 5.0, 6), ('barrel', 86.5, 4.6, 1.9, 2), ('anem', 94.0, 4.4, 1.8, 3), ('staghorn', 98.0, 4.2, 2.1, 1), ('brain', 90.0, -4.0, 1.6, 3), ('soft', 104.5, 3.0, 3.6, 3), ('fan', 110.5, 3.2, 4.8, 8), ('fan', 193.5, 3.2, 5.2, 2), ('soft', 198.0, 3.4, 3.8, 4), ('tubes', 202.0, 3.6, 1.6, 0), ('anem', 206.0, 3.4, 1.5, 0), ('staghorn', 211.0, -4.2, 1.7, 4), ('brain', 216.0, -4.6, 1.7, 1), ('fan', 232.5, 3.3, 5.0, 0), ('soft', 238.0, 3.2, 3.8, 5), ('plates', 243.5, 5.0, 2.3, 2), ('anem', 251.0, 4.4, 1.8, 1), ('staghorn', 256.0, 5.4, 2.4, 0), ('brain', 261.0, -4.4, 1.9, 0), ('tubes', 265.5, 5.6, 1.8, 1), ('fan', 270.5, 5.6, 5.6, 4), ('anem', 274.0, 4.2, 1.6, 2), ('soft', 279.5, 5.0, 4.0, 0), ('barrel', 287.5, 4.2, 1.9, 1), ('staghorn', 288.0, -3.8, 1.5, 3)):
    for d_ in((d,d+.6,d+1.2,d+1.9) if d>0 else (d,d-.7,d-1.5)):
        p=hitrock(x,d_); ok=any(grow(k,p,np.array([0,0,1.]),s*q,None,i,up=True) for q in(1.,.85,.7)); 
        if ok: break
    if not ok: print('no room',k,x,end='; ')
n=0
for t in rr.choice(len(pr),26000,p=pr):
    c,nn=cen[t],fn[t]; u=nn[2]; far=c[1]>10; z=U(rr,0,1)
    if u>.55: k=('staghorn' if z<.26 else 'brain' if z<.38 else 'star' if z<.50 else 'plates' if z<.62 else 'leather' if z<.70 else 'fingers' if z<.78 else 'soft' if z<.86 else 'feather' if z<.91 else 'weed')
    elif u>-.25: k=('fan' if z<.20 else 'soft' if z<.42 else 'tubes' if z<.52 else 'plates' if z<.66 else 'star' if z<.80 else 'feather' if z<.88 else 'brain' if z<.95 else 'weed')
    else: k='soft' if z<.5 else 'star' if z<.8 else 'feather'
    s={'staghorn':U(rr,.8,1.9),'brain':U(rr,.5,1.6),'star':U(rr,.5,1.5),'plates':U(rr,.7,1.7),'leather':U(rr,.6,1.1),'fingers':U(rr,.6,1.3),'soft':U(rr,1.4,3.2),'feather':U(rr,.7,1.1),'weed':U(rr,.7,1.3),'fan':U(rr,1.8,4.4),'tubes':U(rr,.6,1.25)}[k]*(1.25 if far else 1.)
    if grow(k,c,nn,s): n+=1
    if n>=1250: break
print('on rock',n,CNT,round(time.time()-t0),flush=True)
m=0      # on the sand: small heads, grass, weed, sea stars
for _ in range(5200):
    x=U(rr,-10,302); d=U(rr,-11,15); z=U(rr,0,1); k='blades' if z<.42 else 'weed' if z<.60 else 'brain' if z<.68 else 'staghorn' if z<.78 else 'star' if z<.84 else 'sstar' if z<.92 else 'fingers'; s={'blades':U(rr,.7,1.5),'weed':U(rr,.6,1.2),'brain':U(rr,.4,.9),'staghorn':U(rr,.6,1.1),'star':U(rr,.4,.9),'sstar':U(rr,.45,.8),'fingers':U(rr,.45,.8)}[k]; p=np.array([x,d,float(sand(x,d))]); 
    if rockf(p[None]+[0,0,.3])[0]<.5*s: continue
    if grow(k,p,np.array([0,0,1.]),s): m+=1
    if m>=580: break
for i,(a,b,u) in enumerate(TAB):      # the table corals he lands on
    hw=(b-a+1)/2; x=(a+b+1)/2; g=min(float(sand(x+.14*hw,3.4)),u-1.5); H_=u-g+.2
    if i==1: H_=u-4+.3 if 20<=x<=27 else u-g+.2
    o=table(hw+.15,2.1,H_,i,*[((.26,.70,.62),(.86,1.,.88)),((.70,.46,.88),(1.,.90,1.)),((.96,.62,.30),(1.,.96,.78)),((.44,.72,.34),(.95,1.,.72)),((.92,.42,.52),(1.,.88,.88))][i%5]); M=rot_z(U(rr,-.06,.06)); tint(o,M,np.array([x,0,u+.02]),1.,1.)
for i,x in enumerate(URCH): tint(urchin(.72,i),rot_z(i*1.3),np.array([x+.5,0,float(sand(x+.5,0))]),1.,1.)
print('sand',m,'tris',{k:sum(len(q['F']) for q in l) for k,l in S.items()},round(time.time()-t0),flush=True)
# ---------------------------------------------------------------- what moves
B=pickle.load(open(O+'beast.pkl','rb'))
for k,l in B.items(): D[k]={}; [D[k].setdefault(q['m'],[]).append(dict(P=q['P'],F=q['F'],N=q['N'],C=q['C'],UV=q['UV'],W=q['W'],c=q.get('c'),L=q.get('L'))) for q in l]
c=clam(); D['clamF'],D['clamB']=dict(c['front']),dict(c['back']); D['jelly']=dict(jelly(1.)); json.dump(CL,open(O+'clown.json','w'))
pickle.dump(dict(S=dict(S),D=D),open(O+'scene.pkl','wb')); print(CNT,len(CL),round(time.time()-t0))
