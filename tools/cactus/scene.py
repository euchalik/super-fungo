"""the Cactus level laid out: everything in level tiles, u = 0 the ground (row 44), d away. python3.13 scene.py -> ct/scene.pkl, ct/marks.json; then light.py, pack.py"""
import sys,json,pickle,time; from flora import *; PR=json.load(open('/home/claude/work/ct/params.json')); GR=PR['GR']; W=PR['W']; t0=time.time(); R0=rnd(77)
S=Dish(); LEAF={}; MK=dict(flowers=[],perch=[],leaves=[]); CARD=[]
hg=lambda x,d:np.clip((np.abs(d)-1.5)/4.5,0,1)**2*(3-2*np.clip((np.abs(d)-1.5)/4.5,0,1))*(.34+.30*np.sin(x*.13+d*.21)+.20*np.sin(x*.31-d*.17)+.10*np.sin(x*.7+d*.5))*np.where(np.asarray(d)<0,.55,1)-.0
SP=[(k['x0'],k['x1'],GR-k['top']) for k in PR['spots'].values()]
def sight(x,d,lo,hi,w=0): return 1.2<d+w and d-w<14.5 and any(a-3<x+w and x-w<b+10 and hi>t-1.0 and lo<t+7 for a,b,t in SP)
def nst(x,w): return any(abs(k['c']+.5-x)<w for k in PR['stalks'])
def nro(x,d,w): return any(math.hypot(x-q['x'],(d-q['d'])*1.2)<w for q in PR['ros'])
def nrk(x,d,w): return any(q['x0']-w<x<q['x1']+w for q in PR['rocks']) and abs(d)<3+w
PL=[]
def free(x,d,w): return not any(math.hypot(x-a,(d-b))<w+c for a,b,c in PL)
def put(o,x,d,az=0.,k=1.,u=None): S.add(o,rot_z(az),(x,d,float(hg(x,d)) if u is None else u),k)
def cat(Q,per=8):
    Q=np.asarray(Q,float); o=[]
    for i in range(len(Q)-1):
        a,b,c,d=Q[max(0,i-1)],Q[i],Q[i+1],Q[min(len(Q)-1,i+2)]
        for t in np.arange(per)/per: o.append(.5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.array(o+[Q[-1]])
# ---- the great blades he walks on, each its own piece, hinged at its heart
for ri,q in enumerate(PR['ros']):
    C=np.array([q['x'],q['d'],GR-q['row']]); skip=[]
    for nm in q['leaves']:
        L=PR['leaves'][nm]; dr=L['dir']; U0=GR-L['row']; s0=L['c0'] if dr>0 else L['c1']+1; s1=L['c1']+1 if dr>0 else L['c0']
        Q=[[C[0]-dr*.1,C[1]+.1,C[2]+.1],[s0-dr*.15,1.45,U0-.20],[s0+dr*.95,.18,U0+.03],[(s0+s1)/2,0,U0+.04],[s1-dr*.05,-.05,U0+.02],[s1+dr*.9,.35,U0+.12],[s1+dr*2.0,.95,U0+.45]]; skip.append((math.atan2(Q[1][1]-C[1],Q[1][0]-C[0]),.55)); P=res(cat(Q),52); ta=np.abs(P[:,0]-(s0+dr*.5)).argmin()/51; tb=np.abs(P[:,0]-s1).argmin()/51; o=Dish()
        blade(o,P,lambda t:np.where(t<ta,1.25+.75*t/max(ta,.05),2.0-.18*np.clip((t-ta)/(tb-ta),0,1))*np.clip(1-np.clip((t-tb)/(1-tb),0,1)**1.35,0,1)**.8+.03,lambda t:.60-.16*t,None,1,True,50+ri*7+len(skip),(1.05,1.10,1.0),up=(0,0,1),dip=.28); LEAF[nm]=o; MK['leaves'].append(dict(nm=nm,c0=L['c0'],c1=L['c1'],row=L['row'],piv=[C[0],C[1],C[2]+.2]))
    # the plant it grows from: low ones sit on the ground; high ones are Mojave yuccas, held up on a shaggy trunk
    lim=lambda P,C=C:(P[:,1]+C[1]>=1.55).all() and (P[:,2]+C[2]>.25).all() and not any(sight(p[0]+C[0],p[1]+C[1],p[2]+C[2],p[2]+C[2]+.3) for p in P[::2]); g=agave(q['r']*.86,40,300+ri,1,skip,-.10,1.45,.7,lim); S.add(g,np.eye(3),C-[0,0,.55]); h=C[2]; gx,gd=C[0]+.4,C[1]+.5; r=rnd(400+ri)
    if h>1.5:
        T=spl([[gx,gd,-.4],[gx+U(r,-.3,.3),gd+.2,h*.5],[C[0],C[1],h-.1]],26); s=tube(T,np.linspace(.86,.70,26),16,lambda a:1+.05*np.sin(a*5+1)); S.put('bark',s.V,s.F,None,mix((.30,.23,.18),(.46,.37,.28),np.clip(.5+.7*nz(s.V,ri,1.3),0,1)))
        n=int(16+h*7); 
        for i in range(n):         # dead blades hanging down against the trunk
            z=h*(1-(i/n)**1.0*.93)-.3; a=i*GA; c=np.array([np.interp(z,T[:,2],T[:,k]) for k in(0,1)]); L=U(r,1.8,3.0)*(1 if z>3 else max(.35,z/3)); d=np.array([math.cos(a),math.sin(a),0]); e=U(r,.45,.95)
            if c[1]+d[1]*(.8+e)<1.45: continue
            P=np.array([[*(c+d[:2]*.65),z],[*(c+d[:2]*(.8+e*.7)),z-.1*L],[*(c+d[:2]*(.85+e)),z-.55*L],[*(c+d[:2]*(.8+e*.8)),z-L]]); blade(S,res(cat(P,4),7),lambda t:.50*(1-t*.92)+.03,lambda t:.08-.04*t,lambda t,q=U(r,-1.2,1.2):q*t,0,False,i,np.array([1.45,1.02,.62])*U(r,.50,.92),up=(d[0],d[1],.2),spine=False)
    PL.append((C[0],C[1],3.0 if h>4 else 4.2))
    if h>4:       # company at its foot
        for k in range(3): a=U(r,.2,2.9); x,d=gx+math.cos(a)*U(r,2.8,4.2),max(3.6,gd+math.sin(a)*2.6); s_=U(r,2.3,3.4); (not sight(x,d,0,s_*1.2,1)) and (put(agave(s_,26,440+ri*5+k,2),x,d),PL.append((x,d,s_*.75)))
# ---- the two flower stalks he climbs
for i,k in enumerate(PR['stalks']):
    x=k['c']+.5; top=GR-k['top']; H=top+9.; o,fe=stalk(H,.40,20+i,True,.35 if i==0 else -.35); off=lambda z:1.75*(1-sstep(0,2.7,z)); p_=Dish()
    for m,l in o.items():
        for q in l: q['P'][:,1]+=off(q['P'][:,2]); q['P'][:,0]-=(.35 if i==0 else -.35)*np.clip(q['P'][:,2]/H,0,1)**2*(q['P'][:,2]<top); 
    S.add(o,np.eye(3),(x,0,-.1)); lim=lambda P:(P[:,1]+1.9>1.5).all(); S.add(agave(4.2,32,60+i,1,(),.05,1.35,.8,lim),np.eye(3),(x,1.9,.15)); PL.append((x,1.9,3.4)); [MK['flowers'].append(dict(p=[x+e[0],e[1]-.0,e[2]-.1+.35],out=[d[0],min(d[1],-.25),-.4])) for e,d in fe if d[1]<.1]; MK['perch'].append([x+.2,0.,H+.9])
# ---- boulders on the path, and one behind each hollow
for q in PR['rocks']:
    xc=(q['x0']+q['x1'])/2; hw=(q['x1']-q['x0'])/2; h=GR-q['top']; S.add(rock(hw+.72+.04*h,hw+1.2,h*1.10,171+q['x0'],1.,5200,h,.10+.03*h),np.eye(3),(xc,.55,0)); PL.append((xc,.5,hw+1.2)); r=rnd(90+q['x0'])
    for k in range(7): a=U(r,0,TAU); x,d=xc+math.cos(a)*(hw+U(r,1.1,2.4)),.5+math.sin(a)*(hw+2.); z=U(r,.3,.95); abs(d)>1.5 and put(rock(z*1.3,z,z*1.2,700+k+q['x0'],tris=420),x,d,U(r,0,6),u=float(hg(x,d))-.12)
B=12.3; a,b,t=SP[0]; xc=(a+b)/2                    # the giant agave with a level stone in its heart
S.add(rock(3.6,2.3,t*1.1,501,1.,3600,t),np.eye(3),(xc,B,0)); lim=lambda P:not ((np.abs(P[:,0])<4.6)&(P[:,1]<-1.0)&(P[:,2]>.3)).any(); S.add(agave(9.5,30,502,1,(),.02,1.2,.7,lim),np.eye(3),(xc,B+2.6,.1)); PL.append((xc,B+1.5,6))
a,b,t=SP[1]; xc=(a+b)/2; R=3.35                  # an old stock tub, rusted through, gone to garden
tb=rv([(R*.93,-.4),(R*.95,.2),(R*.955,1.1),(R*.985,1.2),(R*.955,1.3),(R*.965,2.4),(R*.995,2.5),(R*.965,2.6),(R*.975,t-.25),(R*1.03,t-.12),(R*1.035,t+.10),(R*1.0,t+.16),(R*.95,t+.06),(R*.94,t-.35)],72,.10); C=mix((.52,.50,.46),(.42,.22,.12),np.clip(.35+.8*nz(tb.V*[1,1,.5],5,.55)+.25*np.clip(1-tb.V[:,2]/1.5,0,1),0,1)); C=mix(C,(.20,.12,.09),np.clip(nz(tb.V*[2.,2.,.35],6,1.6)-.4,0,1)); S.put('rust',tb.V+[xc,B+.2,0],tb.F,None,C)
so=sheet(lambda u,v:np.stack([v*R*.96*np.cos(u*TAU),v*R*.96*np.sin(u*TAU),t-.03+.10*np.sin(v*9+u*7)*v*.4],-1),40,10); so.F=so.F if np.cross(so.V[so.F[0,1]]-so.V[so.F[0,0]],so.V[so.F[0,2]]-so.V[so.F[0,0]])[2]>0 else so.F[:,::-1]; S.put('soil',so.V+[xc,B+.2,0],so.F,None,(.62,.52,.40)); S.add(brittle(2.5,31),rot_z(1),(xc-2.0,B+1.9,t)); S.add(pear(.62,32,3),rot_z(.3),(xc+1.9,B+2.0,t)); PL.append((xc,B,4.5))
a,b,t=SP[2]; xc=(a+b)/2; S.add(rock(4.1,2.4,t*1.1,505,1.,3600,t),np.eye(3),(xc,B,0)); S.add(skeleton(cat([[a-1.0,B+1.4,.2],[a-.5,B+1.2,t+2.4],[xc-.8,B+.9,t+4.9],[b-1.0,B+.7,t+4.3],[b+.6,B+.8,t+1.2],[b+1.2,B+.9,.2]],12),.52,506)); PL.append((xc,B,4.8))
print('path',round(time.time()-t0),flush=True)
# ---- the garden: big things first, by hand where he looks, the rest found room for
def tryput(mk,n,rx,rd,w,h,sd,k=1500,ks=(1,1),clear=0.,rec=.62,stw=1.6):
    r=rnd(sd); c=0
    for i in range(k):
        if c>=n: break
        x,d=U(r,*rx),U(r,*rd); z=U(r,*ks); ww=w*z
        if nro(x,d,2.0+ww*.55) or nst(x,stw+ww*.5) or nrk(x,d,ww*.5+.6) or not free(x,d,ww*rec) or sight(x,d,0,h*z,ww*.8) or (d-ww*.75<1.45 and d>0): continue
        o=mk(sd*100+i); o=o[0] if isinstance(o,tuple) else o; put(o,x,d,U(r,0,6.28) if mk not in FIX else 0,z); PL.append((x,d,ww*rec)); c+=1
    return c
FIX=set()
def oc(s):
    o,fe=ocotillo(12.5,s); return o
r=rnd(8); k=0                  # ocotillos near the path carry nectar
for x,d in ((2.5,5.2),(17.5,6.4),(47.5,6.0),(60.,6.2),(95.,6.2),(108.,5.6),(129.,5.2)):
    if sight(x,d,0,13,1.5) or nro(x,d,3): print('oco out',x); continue
    o,fe=ocotillo(U(r,9.,11.),800+k,9); put(o,x,d); PL.append((x,d,1.5)); u=float(hg(x,d)); [MK['flowers'].append(dict(p=[x+p[0],d+p[1],u+p[2]],out=[(.4 if x<W/2 else -.4)+e[0]*.4,-.8,.1])) for p,e in fe[:4]]; k+=1
print('cholla',tryput(lambda s:cholla(7.2,s),9,(-6,W+6),(4.6,13),2.4,8,11,ks=(.7,1.25)))
print('barrel',tryput(lambda s:barrel(3.3,1.25,s,1,.05),15,(-4,W+4),(2.7,9),1.5,4,12,ks=(.55,1.35)))
print('pear',tryput(lambda s:pear(1.,s,3),9,(-4,W+4),(3.8,10),2.8,5.5,13,ks=(.7,1.1)))
print('agave',tryput(lambda s:agave(4.2,30,s,2),12,(-6,W+6),(4.2,12),3.0,5,14,ks=(.6,1.15)))
print('creosote',tryput(lambda s:creosote(9,s),5,(-8,W+8),(7,14),2.6,9.5,15,ks=(.6,.95)))
print('dry',tryput(lambda s:drybrush(6.5,s),7,(-6,W+6),(4.5,12),3.2,7.5,16,ks=(.6,1.05)))
print('brittle',tryput(lambda s:brittle(3.0,s),17,(-4,W+4),(2.9,9),1.5,4.5,17,ks=(.7,1.3)))
print('rocks',tryput(lambda s:rock(2.2,1.7,1.9,s,tris=1700),15,(-6,W+6),(3.4,13),2.0,2.4,18,ks=(.5,1.5)))
print('front small',tryput(lambda s:barrel(.9,.42,s,2,.0,True),6,(0,W),(-6.5,-4.),.7,.5,19,ks=(.7,1.1))+tryput(lambda s:rock(.9,.7,.6,s,tris=700),16,(-4,W+4),(-7,-2.2),1.0,.4,20,ks=(.4,1.1))+tryput(lambda s:brittle(1.6,s,True,.6),7,(0,W),(-6,-3.0),1.0,.5,21,ks=(.7,1.)))
r=rnd(22); n=0
for i in range(2600):
    if n>=520: break
    x=U(r,-10,W+10); d=(U(r,1.6,14) if r.uniform()<.8 else U(r,-9,-1.7)); 
    if not free(x,d,.1): continue
    gr=r.uniform()<.22; h=U(r,.7,1.9) if d>0 else U(r,.35,.8); put(grass(h,3000+i,int(U(r,9,20)),((.30,.34,.13),(.55,.60,.26)) if gr else ((.50,.42,.24),(.84,.73,.47)),.65),x,d); n+=1
for i in range(900):
    x=U(r,-8,W+8); d=U(r,-10,13) if r.uniform()<.6 else U(r,-9,-1); z=abs(r.normal(0,.10))+.05
    if abs(d)<1.0 and z>.12: continue
    put(rock(z*1.3,z,z*.9,int(r.integers(40)),tris=44 if z<.15 else 90),x,d,U(r,0,6),u=float(hg(x,d))-z*.3)
# (v1279, Eric: "In desert, remove the barbed fence") no fence
print('garden',round(time.time()-t0),flush=True)
# ---- farther out: the same bushes as pictures standing in the field
r=rnd(33); CELL=[(14.5,14.5),(13.,13.),(15.,15.),(8.5,8.5),(7.,7.),(8.5,8.5),(14.,14.),(4.6,4.6)]; pts=[]
for i in range(6000):
    if len(pts)>=430: break
    d=17.5+132*U(r,0,1)**1.35; x=U(r,-60-d*.9,W+60+d*.9); c=int(r.choice(8,p=[.17,.17,.14,.16,.12,.10,.03,.11])); w=min(CELL[c][0],.11*(d+24))*(.5 if c!=6 else .25)
    if any(math.hypot(x-a,(d-b)*2.2)<(w+e)*.50 for a,b,e in pts): continue
    pts.append((x,d,w)); CARD.append((x,d,c,min(U(r,.72,1.12),U(r,.055,.115)*(d+24)/(CELL[c][0]*.80)),bool(r.integers(2))))
# ---- (v1276) the ants' sand: the heap he hides in, the hole he leaves, crumbs (each made at its own bare spot, moved about by the game)
def heap(R,rim,rw,h,floor,sd,dark):
    r=rnd(sd); K,M=44,17; ph=r.uniform(0,6.28,6); rr=np.linspace(0,1,M)**.85*R; V=[]; C=[]
    for q in rr:
        for k in range(K):
            a=k/K*TAU; w=1+.10*math.sin(2*a+ph[0])+.07*math.sin(3*a+ph[1])+.04*math.sin(7*a+ph[2]); g=q/w; z=h*(1+.28*math.sin(a+ph[3])+.14*math.sin(3*a+ph[4]))*math.exp(-(abs(g-rim)/rw)**2.2)+(floor*(1-min(1,g/rim)**2) if g<rim else 0)-.05*(q/R)**6; z+=.035*h/.3*math.sin(9*a+g*11+ph[5])*math.sin(g*17+a*4)*math.exp(-((g-rim)/(rw*1.3))**2); V.append([q*math.cos(a),q*math.sin(a),z-.015]); C.append(mix((.735,.655,.545),(.36,.30,.24),dark*max(0,1-(g/(rim*.80))**3) if g<rim*.8 else 0))
    F=[]
    for i in range(M-1):
        for k in range(K): a,b=i*K+k,i*K+(k+1)%K; F+=[[a,a+K,b+K],[a,b+K,b]]
    o=Dish(); o.put('soil',np.array(V),np.array(F),None,np.array(C))
    for i in range(26): a=U(r,0,TAU); q=rim*U(r,.75,1.75); z=U(r,.035,.095); zz=h*math.exp(-(abs(q-rim)/rw)**2.2); s=rock(z*1.25,z,z,int(r.integers(30)),tris=44)['rock'][0]; o.put('soil',s['P']@rot_z(U(r,0,6)).T+[q*math.cos(a),q*math.sin(a),max(-.02,zz-.03)],s['F'],s['N'],(.735,.655,.545))
    return o
HX=dict(mound=-30.,crater=-36.,crumb=-42.)
for nm,o in dict(mound=heap(1.42,.60,.36,.40,.10,601,.55),crater=heap(1.55,.86,.32,.25,-.0,602,1.)).items(): LEAF[nm]=Dish(); LEAF[nm].add(o,np.eye(3),(HX[nm],0,0))
LEAF['crumb']=Dish(); LEAF['crumb'].put('soil',*(lambda q:(q['P']+[HX['crumb'],0,.0],q['F'],q['N']))(rock(.125,.10,.10,611,tris=60)['rock'][0]),(.735,.655,.545))
pickle.dump(dict(S={m:l for m,l in S.items()},LEAF=LEAF,CARD=CARD,CELL=CELL),open('/home/claude/work/ct/scene.pkl','wb')); json.dump(MK,open('/home/claude/work/ct/marks.json','w')); tt=0
for m,l in S.items(): n=sum(len(q['F']) for q in l); tt+=n; print(m,n,end='; ')
print('\ntotal',tt,'leaf',sum(len(q['F']) for o in LEAF.values() for l in o.values() for q in l),'cards',len(CARD),'fl',len(MK['flowers']),round(time.time()-t0))
