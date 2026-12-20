"""Giant moray (Gymnothorax javanicus) in Blender, from real photos (ref/moray_*.jpg): heavy body, tall neck hump behind
the head, long gape with a hinged lower jaw and needle teeth, high pale eye, nostril tubes, dark gill hole, leopard spots.
Model space: x forward (snout +0.5), y up, z side; length 1. Parts: body (head+upper jaw, one surface), jaw, fins, eye."""
import bpy, bmesh, numpy as np, math, sys, json
sys.path.insert(0,'/home/claude/reef3')
TAU=2*math.pi
def ss(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def interp(pts,x): P=np.array(pts,float); return np.interp(x,P[:,0],P[:,1])
SP=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'gmoray'
# half-height above/below the midline, half-width, along x (tail -0.5 .. snout +0.5)
TOP=[(-0.5,0.004),(-0.44,0.022),(-0.3,0.036),(-0.1,0.042),(0.15,0.047),(0.28,0.056),(0.35,0.062),(0.40,0.056),(0.44,0.045),(0.475,0.032),(0.5,0.014)]
BOT=[(-0.5,0.004),(-0.44,0.020),(-0.3,0.034),(-0.1,0.040),(0.15,0.044),(0.28,0.050),(0.35,0.052),(0.40,0.046),(0.44,0.038),(0.475,0.028),(0.5,0.013)]
WID=[(-0.5,0.002),(-0.44,0.006),(-0.3,0.015),(-0.1,0.024),(0.15,0.030),(0.28,0.034),(0.34,0.035),(0.40,0.032),(0.45,0.026),(0.49,0.016),(0.5,0.006)]
XH=0.395   # the jaw's hinge (corner of the mouth)
def mouthz(x): return -0.006+0.004*ss(0.40,0.5,x)       # the gape line, a little up toward the snout
def ring(x, n=48):
    t=interp(TOP,x); b=interp(BOT,x); w=interp(WID,x)
    a=np.arange(n)*TAU/n; ca=np.cos(a); sa=np.sin(a)
    e=2.4   # superellipse: full, slightly squared flanks like a moray's
    y=np.where(ca>=0, t, b)*np.sign(ca)*np.abs(ca)**(2/e)
    z=w*np.sign(sa)*np.abs(sa)**(2/e)
    return y,z,ca
NX=210; xs=-0.5+np.linspace(0,1,NX)**0.85*1.0
NJ=56
# ---- spots (leopard pattern): a fixed field of dark blotches on the skin ----
rng=np.random.default_rng(3)
spots=np.c_[rng.uniform(-0.5,0.5,900), rng.uniform(0,TAU,900), rng.uniform(0.007,0.014,900)]
def skin(P, ca_list):
    x=P[:,0]; th=np.arctan2(P[:,2],P[:,1])
    if SP=='gmoray':
        base=np.array([0.42,0.33,0.17]); belly=np.array([0.55,0.47,0.30])
        C=base+(belly-base)*ss(0.2,-0.9,np.cos(th))[:,None]
        # dark spots, finer and denser on the head
        dmin=np.full(len(P),9.0)
        from scipy.spatial import cKDTree
        S2=np.c_[spots[:,0], np.cos(spots[:,1])*0.045, np.sin(spots[:,1])*0.045]
        Q=np.c_[x, np.cos(th)*0.045, np.sin(th)*0.045]
        d,k=cKDTree(S2).query(Q); r=spots[k,2]*(1-0.45*ss(0.25,0.42,x))
        sp=ss(1.0,0.45,d/r)
        C=C*(1-0.62*sp)[:,None]
        C=C*(1-0.25*ss(0.3,0.5,x)*ss(0.0,0.9,np.cos(th)))[:,None]   # the top of the head darker
    else:   # green moray: an even green
        base=np.array([0.30,0.42,0.14]); C=np.tile(base,(len(P),1))*(0.85+0.15*ss(-0.9,0.4,np.cos(th)))[:,None]
    return C
# ---- body: rings; in the gape (x>XH) the lower part is cut away at the mouth line (that is the jaw's) ----
V=[]; F=[]
for i,x in enumerate(xs):
    y,z,ca=ring(x,NJ)
    k=ss(XH+0.004,XH+0.022,x)
    mz=mouthz(x)
    y=np.where(y<mz, y+(mz-y)*k, y)           # palate: the cut, flat at the gape line
    # the neck hump behind the gill: a soft swell on top
    for j in range(NJ): V.append((x,y[j],z[j]))
for i in range(NX-1):
    for j in range(NJ):
        a=i*NJ+j; b=i*NJ+(j+1)%NJ; F.append((a,b,b+NJ,a+NJ))
V=np.array(V)
tip=len(V); V=np.vstack([V,[[xs[-1]+0.003,0.004,0]]]); F+= [((NX-1)*NJ+(j+1)%NJ,(NX-1)*NJ+j,tip) for j in range(NJ)]
tl=len(V); V=np.vstack([V,[[xs[0]-0.002,0,0]]]); F+= [(j,(j+1)%NJ,tl) for j in range(NJ)]
C=skin(V,None)
# the palate and the inside of the mouth: dark red
pal=(V[:,0]>XH+0.012)&(np.abs(V[:,1]-mouthz(V[:,0]))<0.0015)
C[pal]=[0.30,0.07,0.08]
# the lips: a paler band along the gape
lip=(V[:,0]>XH-0.02)&(np.abs(V[:,1]-mouthz(V[:,0])-0.004)<0.004)&~pal
C[lip]=C[lip]*0.6+np.array([0.62,0.55,0.38])*0.4
# the gill opening: a dark oval on the flank
gx,gy=0.30,-0.004
for s in (1,-1):
    d=np.hypot((V[:,0]-gx)/0.012,(V[:,1]-gy)/0.008); C[(d<1)&(V[:,2]*s>0)]=[0.05,0.04,0.04]
BODY=(V,F,C)
# ---- jaw: the lower part of the head in the gape, closed on top by the floor of the mouth ----
JX=np.linspace(XH-0.012,0.505,40); JV=[]; JF=[]; NJJ=25
for x in JX:
    y,z,ca=ring(min(x,0.5),NJ); mz=mouthz(x)
    a=np.linspace(math.pi/2,3*math.pi/2,NJJ)   # around the bottom, side to side
    sh=0.55+0.45*ss(XH-0.012,XH+0.02,x)   # tucked inside the head behind the corner of the mouth
    t=interp(TOP,min(x,0.5)); b=interp(BOT,min(x,0.5))*sh; w=interp(WID,min(x,0.5))*(0.80+0.22*ss(XH-0.012,XH+0.02,x))
    e=2.4; cb=np.cos(a); sb=np.sin(a)
    yy=np.where(cb>=0,t,b)*np.sign(cb)*np.abs(cb)**(2/e); zz=w*np.sign(sb)*np.abs(sb)**(2/e)
    yy=np.minimum(yy, mz); 
    if x>0.5: yy=mz+(yy-mz)*max(0.2,1-(x-0.5)/0.006); zz=zz*max(0.2,1-(x-0.5)/0.006)
    ring_pts=[(x,yy[j],zz[j]) for j in range(NJJ)]
    # the floor of the mouth: from one lip across to the other, just under the gape line
    fl=[(x, mz-0.002-0.003*math.sin(math.pi*(k+1)/8), zz[-1]+(zz[0]-zz[-1])*(k+1)/8) for k in range(7)]
    JV+=ring_pts+fl
NR=NJJ+7
for i in range(len(JX)-1):
    for j in range(NR):
        a=i*NR+j; b=i*NR+(j+1)%NR; JF.append((a,b,b+NR,a+NR))
JV=np.array(JV)
c0=len(JV); JV=np.vstack([JV,[[JX[0]-0.002, mouthz(JX[0])-0.02,0]]]); JF+=[((j+1)%NR,j,c0) for j in range(NR)]
c1=len(JV); JV=np.vstack([JV,[[JX[-1]+0.002, mouthz(0.5)-0.004,0]]]); JF+=[((len(JX)-1)*NR+j,(len(JX)-1)*NR+(j+1)%NR,c1) for j in range(NR)]
JC=skin(JV,None); JC=JC*1.08
inner=(np.arange(len(JV))%NR>=NJJ)&(np.arange(len(JV))<c0); JC[inner]=[0.36,0.10,0.11]
JAW=(JV,JF,JC)
# ---- teeth: fangs along the upper lip and the jaw's rim, longest in front ----
TV=[];TF=[];TC=[]
def cone(base,dirv,r,h,n=6):
    o=len(TV); dirv=np.array(dirv)/np.linalg.norm(dirv); u=np.cross(dirv,[0,0,1.0]) if abs(dirv[2])<0.9 else np.cross(dirv,[1.0,0,0]); u/=np.linalg.norm(u); v=np.cross(dirv,u)
    for k in range(n): TV.append(base+(u*math.cos(TAU*k/n)+v*math.sin(TAU*k/n))*r)
    TV.append(base+dirv*h); 
    for k in range(n): TF.append((o+k,o+(k+1)%n,o+n))
    TC.extend([[0.93,0.92,0.86]]*(n+1))
UT=[];JT=[]
for s in (1,-1):
    for x in np.linspace(0.41,0.495,7):
        w=interp(WID,x)*0.82; mz=mouthz(x); L=0.007+0.006*ss(0.44,0.5,x)
        UT.append((np.array([x,mz+0.003,s*w]),[0.15,-1,0],0.0018,L))
        JT.append((np.array([x+0.004,mz-0.002,s*w*0.95]),[0.15,1,0],0.0016,L*0.9))
for b,d_,r,h in UT: cone(b,d_,r,h)
NUT=len(TV)
for b,d_,r,h in JT: cone(b,d_,r,h)
TV=np.array(TV)
UTE=(TV[:NUT],[f for f in TF if f[0]<NUT],np.array(TC[:NUT]))
JTE=(TV[NUT:]-0,[tuple(i-NUT for i in f) for f in TF if f[0]>=NUT],np.array(TC[NUT:]))
# ---- nostril tubes on the snout ----
NV=[];NF=[];NC=[]
for s in (1,-1):
    o=len(NV); base=np.array([0.492,0.011,s*0.008]); d=np.array([0.6,0.5,s*0.3]); d/=np.linalg.norm(d)
    u=np.cross(d,[0,0,1.0]); u/=np.linalg.norm(u); v=np.cross(d,u)
    for k2 in range(3):
        for k in range(8): NV.append(base-d*0.004+d*0.0032*k2+(u*math.cos(TAU*k/8)+v*math.sin(TAU*k/8))*0.0026*(1-0.25*k2))
    for k2 in range(2):
        for k in range(8): NF.append((o+k2*8+k,o+k2*8+(k+1)%8,o+(k2+1)*8+(k+1)%8,o+(k2+1)*8+k))
    NC+=[[0.30,0.24,0.14]]*24
NOS=(np.array(NV),NF,np.array(NC))
# ---- eye: a low dome set into the skin, pale ring and dark pupil (ref: pale blue-grey) ----
def eye(s):
    ex,ey=0.452,0.024; w=interp(WID,ex)
    # surface point: on the ring at height ey
    y,z,ca=ring(ex,200); j=np.argmin(np.abs(y-ey)+(z*s<0)*9); p=np.array([ex,y[j],z[j]])
    nrm=np.array([0.15,0.25,s*1.0]); nrm/=np.linalg.norm(nrm)
    r=0.0075; EV=[];EF=[];EC=[]
    u=np.cross(nrm,[0,1.0,0]); u/=np.linalg.norm(u); v=np.cross(nrm,u)
    NA,NB=12,16
    for ia in range(NA+1):
        th=0.45*math.pi*ia/NA
        for ib in range(NB):
            ph=TAU*ib/NB
            q=p-nrm*r*0.35+(nrm*math.cos(th)*0.55+(u*math.cos(ph)+v*math.sin(ph))*math.sin(th))*r
            EV.append(q); ang=th/(0.45*math.pi)
            EC.append([0.02,0.02,0.03] if ang<0.36 else [0.46,0.56,0.64] if ang<0.70 else [0.20,0.18,0.14])
    o=0
    for ia in range(NA):
        for ib in range(NB): a=ia*NB+ib; b=ia*NB+(ib+1)%NB; EF.append((a,b,b+NB,a+NB))
    c=len(EV); EV.append(p-nrm*r*0.35+nrm*r*0.55); EC.append([0.03,0.03,0.04]); EF+=[(c,(ib+1)%NB,ib) for ib in range(NB)]
    return np.array(EV),EF,np.array(EC)
# ---- dorsal and anal fins: thick skin folds, joined into the body ----
def finsheet(x0,x1,top=True):
    xs_=np.linspace(x0,x1,60); FV=[];FF=[]
    for x in xs_:
        h=(0.010+0.016*ss(x0,-0.45,x))*ss(x0,x0+0.06,x)*(ss(0.5,-0.49,x) if top else 1)
        base=(interp(TOP,x) if top else -interp(BOT,x))-np.sign(1 if top else -1)*0.004
        sgn=1 if top else -1
        FV+=[(x,base,0.0035*ss(-0.5,-0.3,x)+0.0015),(x,base+sgn*h,0.0006),(x,base,-(0.0035*ss(-0.5,-0.3,x)+0.0015))]
    for i in range(len(xs_)-1):
        a=i*3; FF+=[(a,a+1,a+4,a+3),(a+1,a+2,a+5,a+4),(a+2,a,a+3,a+5)]
    return np.array(FV),FF
D1=finsheet(0.33,-0.5,True); A1=finsheet(0.0,-0.5,False)
def fincol(FV):
    C=skin(FV,None)*0.8; edge=np.arange(len(FV))%3==1
    if SP=='gmoray': C[edge]=C[edge]*0.6+np.array([0.75,0.72,0.55])*0.4   # a pale edge, as in the photos
    return C
# ---- into Blender ----
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def mk(name,V,F,C):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V],[],[tuple(f) for f in F]); me.update()
    ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT')
    for i,c in enumerate(C): ca.data[i].color=(c[0],c[1],c[2],1)
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob)
    for p in me.polygons: p.use_smooth=True
    return ob
def join(parts):
    V=[];F=[];C=[];o=0
    for v,f,c in parts: V.append(np.asarray(v)); F+=[tuple(i+o for i in ff) for ff in f]; C.append(np.asarray(c)); o+=len(v)
    return np.vstack(V),F,np.vstack(C)
E1=eye(1); E2=eye(-1)
obs={'body':mk(SP+'_body',*join([BODY,UTE,NOS])),'jaw':mk(SP+'_jaw',*join([JAW,JTE])),
     'fins':mk(SP+'_fins',*join([(D1[0],D1[1],fincol(D1[0])),(A1[0],A1[1],fincol(A1[0]))])),'eye':mk(SP+'_eye',*join([E1,E2]))}
# export: triangulated, with Blender's smooth normals
out={}
for k,ob in obs.items():
    me=ob.data; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    me.update()
    P=np.array([v.co[:] for v in me.vertices]); N=np.array([v.normal[:] for v in me.vertices])
    I=np.array([p.vertices[:] for p in me.polygons]); ca=me.color_attributes['Col']; C=np.array([d.color[:] for d in ca.data])
    out[k]=dict(pos=P.tolist(),nrm=N.tolist(),col=C.tolist(),idx=I.tolist())
json.dump(dict(hinge=[XH,float(mouthz(XH))],parts=out),open('/home/claude/eelshark/%s.json'%SP,'w'))
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/eelshark/%s.blend'%SP)
print('ok',{k:len(v['idx']) for k,v in out.items()})
