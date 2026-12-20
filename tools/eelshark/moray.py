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
spots=np.c_[rng.uniform(-0.5,0.5,520), rng.uniform(0,TAU,520), rng.uniform(0.012,0.02,520)]
def skin(P, ca_list):
    x=P[:,0]; th=np.arctan2(P[:,2],P[:,1])
    if SP=='gmoray':
        base=np.array([0.34,0.26,0.13]); belly=np.array([0.47,0.40,0.25])
        C=base+(belly-base)*ss(0.2,-0.9,np.cos(th))[:,None]
        # dark spots, finer and denser on the head
        dmin=np.full(len(P),9.0)
        from scipy.spatial import cKDTree
        S2=np.c_[spots[:,0], np.cos(spots[:,1])*0.045, np.sin(spots[:,1])*0.045]
        Q=np.c_[x, np.cos(th)*0.045, np.sin(th)*0.045]
        d,k=cKDTree(S2).query(Q); r=spots[k,2]*(1-0.45*ss(0.25,0.42,x))
        sp=ss(1.0,0.2,d/r)
        C=C*(1-0.55*sp)[:,None]
        C=C*(1-0.25*ss(0.3,0.5,x)*ss(0.0,0.9,np.cos(th)))[:,None]   # the top of the head darker
    else:   # green moray: an even green
        base=np.array([0.30,0.42,0.14]); C=np.tile(base,(len(P),1))*(0.85+0.15*ss(-0.9,0.4,np.cos(th)))[:,None]
    return C
# ---- body and jaw: ONE surface. Each ring runs over the top from the left lip to the right lip (head) and under the bottom
# back to the left lip (jaw). Behind the corner of the mouth the lips are one vertex; in the gape they are two (same place
# when shut), the strip between them left out: that is the mouth. The palate closes the head, the floor of the mouth the jaw,
# a throat wall joins them at the back. The jaw's vertices carry a weight (uv.x) the game turns them by about the hinge.
NU=29; NL=29
def arcs(x):
    t=interp(TOP,x); b=interp(BOT,x); w=interp(WID,x); mz=mouthz(min(x,0.5)); e=2.4
    ca=-(min(0.95,abs(mz)/b))**(e/2) if mz<0 else (min(0.95,mz/t))**(e/2)
    al=math.acos(ca)
    def pts(angs):
        c=np.cos(angs); s_=np.sin(angs)
        return np.c_[np.full(len(angs),x), np.where(c>=0,t,b)*np.sign(c)*np.abs(c)**(2/e), w*np.sign(s_)*np.abs(s_)**(2/e)]
    U=pts(np.linspace(-al,al,NU)); L=pts(np.linspace(al,TAU-al,NL)); return U,L,mz
V=[];W=[];F=[]; rings=[]
GAPE0=XH
def jw(x): return float(ss(XH-0.03, XH+0.012, x))
for i,x in enumerate(xs):
    U,L,mz=arcs(x); g = x>=GAPE0; r={}
    r['U']=list(range(len(V),len(V)+NU)); V+=U.tolist(); W+=[0.0]*NU
    if g:
        r['L']=list(range(len(V),len(V)+NL)); V+=L.tolist(); W+=[jw(x)]*NL
    else:
        mid=list(range(len(V),len(V)+NL-2)); V+=L[1:-1].tolist(); W+=[jw(x)]*(NL-2)
        r['L']=[r['U'][-1]]+mid+[r['U'][0]]
    r['g']=g; r['x']=x; r['mz']=mz; rings.append(r)
def quad(a,b,c,d): F.append((a,b,c,d))
for i in range(len(rings)-1):
    A,B=rings[i],rings[i+1]
    for j in range(NU-1): quad(A['U'][j],A['U'][j+1],B['U'][j+1],B['U'][j])
    for j in range(NL-1): quad(A['L'][j],A['L'][j+1],B['L'][j+1],B['L'][j])
gi=[i for i,r in enumerate(rings) if r['g']]; NP=9
PAL=[];FLO=[]
for i in gi:
    r=rings[i]; Ur=np.array(V[r['U'][-1]]); Ul=np.array(V[r['U'][0]]); mz=r['mz']; x=r['x']
    pr=[];fr=[]
    for k in range(1,NP):
        f=k/NP; z=Ur[2]+(Ul[2]-Ur[2])*f; arch=math.sin(math.pi*f)
        pr.append(len(V)); V.append((x, mz+0.002+0.010*arch*ss(XH,XH+0.03,x), z)); W.append(0.0)
        fr.append(len(V)); V.append((x, mz-0.002-0.008*arch*ss(XH,XH+0.03,x), z)); W.append(jw(x))
    PAL.append([r['U'][-1]]+pr+[r['U'][0]]); FLO.append([r['L'][0]]+fr+[r['L'][-1]])
for k in range(len(gi)-1):
    P0,P1=PAL[k],PAL[k+1]; F0,F1=FLO[k],FLO[k+1]
    for j in range(NP): quad(P0[j],P1[j],P1[j+1],P0[j+1]); quad(F0[j],F0[j+1],F1[j+1],F1[j])
P0,F0=PAL[0],FLO[0]
for j in range(1,NP-1): quad(P0[j],P0[j+1],F0[j+1],F0[j])
F.append((P0[0],P0[1],F0[1])); F.append((P0[NP-1],P0[NP],F0[NP-1]))
last=rings[-1]; x=last['x']
tipU=len(V); V.append((x+0.003, last['mz']+0.006, 0)); W.append(0.0)
loopU=last['U']+PAL[-1][-2:0:-1]
for j in range(len(loopU)): F.append((loopU[j],loopU[(j+1)%len(loopU)],tipU))
tipL=len(V); V.append((x+0.003, last['mz']-0.007, 0)); W.append(1.0)
loopL=last['L']+FLO[-1][-2:0:-1]
for j in range(len(loopL)): F.append((loopL[(j+1)%len(loopL)],loopL[j],tipL))
r0=rings[0]; loop0=r0['U']+r0['L'][1:-1]; tl=len(V); V.append((xs[0]-0.002,0,0)); W.append(0.0)
for j in range(len(loop0)): F.append((loop0[(j+1)%len(loop0)],loop0[j],tl))
V=np.array(V,float); W=np.array(W,float)
C=skin(V,None)
inside=np.zeros(len(V),bool)
for row in PAL+FLO: inside[row[1:-1]]=True
C[inside]=[0.32,0.08,0.09]
lip=np.array([r['U'][k] for r in rings if r['g'] for k in (0,NU-1)]+[r['L'][k] for r in rings if r['g'] for k in (0,NL-1)])
C[lip]=C[lip]*0.5+np.array([0.62,0.55,0.38])*0.5
gx,gy=0.30,-0.004
for sgn in (1,-1):
    d=np.hypot((V[:,0]-gx)/0.012,(V[:,1]-gy)/0.008); C[(d<1)&(V[:,2]*sgn>0)]=[0.05,0.04,0.04]
BODY=(V,F,C,W)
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
        UT.append((np.array([x,mz+0.004,s*w*0.9]),[0.15,-1,0],0.0018,L*0.85))
        JT.append((np.array([x+0.004,mz-0.004,s*w*0.86]),[0.15,1,0],0.0016,L*0.85))
for b,d_,r,h in UT: cone(b,d_,r,h)
NUT=len(TV)
for b,d_,r,h in JT: cone(b,d_,r,h)
TV=np.array(TV)
UTE=(TV[:NUT],[f for f in TF if f[0]<NUT],np.array(TC[:NUT]),np.zeros(NUT))
JTE=(TV[NUT:],[tuple(i-NUT for i in f) for f in TF if f[0]>=NUT],np.array(TC[NUT:]),np.ones(len(TV)-NUT))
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
NOS=(np.array(NV),NF,np.array(NC),np.zeros(len(NV)))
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
            EC.append([0.02,0.02,0.03] if ang<0.46 else [0.36,0.44,0.50] if ang<0.68 else [0.12,0.10,0.08])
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
def mk(name,V,F,C,W=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V],[],[tuple(f) for f in F]); me.update()
    ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT')
    for i,c in enumerate(C): ca.data[i].color=(c[0],c[1],c[2],1)
    if W is not None:
        uvl=me.uv_layers.new(name='UVMap')
        for poly in me.polygons:
            for li in poly.loop_indices: uvl.data[li].uv=(W[me.loops[li].vertex_index],0)
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob)
    for p in me.polygons: p.use_smooth=True
    return ob
def join(parts):
    V=[];F=[];C=[];Wt=[];o=0
    for p in parts:
        v,f,c=p[:3]; w=p[3] if len(p)>3 else np.zeros(len(v))
        V.append(np.asarray(v)); F+=[tuple(i+o for i in ff) for ff in f]; C.append(np.asarray(c)); Wt.append(np.asarray(w)); o+=len(v)
    return np.vstack(V),F,np.vstack(C),np.concatenate(Wt)
E1=eye(1); E2=eye(-1)
obs={'body':mk(SP+'_body',*join([BODY,UTE,JTE,NOS])),
     'fins':mk(SP+'_fins',*join([(D1[0],D1[1],fincol(D1[0])),(A1[0],A1[1],fincol(A1[0]))])),'eye':mk(SP+'_eye',*join([E1,E2]))}
# export: triangulated, with Blender's smooth normals
out={}
for k,ob in obs.items():
    me=ob.data; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    me.update()
    P=np.array([v.co[:] for v in me.vertices]); N=np.array([v.normal[:] for v in me.vertices])
    I=np.array([p.vertices[:] for p in me.polygons]); ca=me.color_attributes['Col']; C=np.array([d.color[:] for d in ca.data])
    W_=np.zeros(len(P))
    if me.uv_layers:
        for l in me.loops: W_[l.vertex_index]=me.uv_layers[0].data[l.index].uv[0]
    out[k]=dict(pos=P.tolist(),nrm=N.tolist(),col=C.tolist(),idx=I.tolist(),w=W_.tolist())
json.dump(dict(hinge=[XH,float(mouthz(XH))],parts=out),open('/home/claude/eelshark/%s.json'%SP,'w'))
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/eelshark/%s.blend'%SP)
print('ok',{k:len(v['idx']) for k,v in out.items()})
