"""Great Oak assets in Blender (v1186): gray squirrel in parts (body+head, tail, four legs, eyes), acorn, the treehouse
(deck on beams into the trunk, plank cabin, shingle roof, lit window, door, rope ladder, plank swing), the lightning scar
ledge and the squirrels' drey. Units are tiles. Squirrel: x forward (nose +x), y up, z side; pivots at the origin of each
leg/tail part are written to oak_meta.json."""
import bpy, bmesh, numpy as np, math, json, sys, mathutils
sys.path.insert(0,'/home/claude/reef3')
from glw import write
TAU=2*math.pi
def ss(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
rng=np.random.default_rng(5)
PARTS=[]; META={}
def emit(name,V,F,C,double=False,subd=0,fluff=0.0):
    V=np.array(V,float)
    if name.startswith('th_'): V[:,2]*=-1          # the game's model space is (x, up, -depth)
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in V],[],[tuple(f) for f in F]); me.update()
    C=np.asarray(C,float)
    if subd:
        ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT')
        for i,c in enumerate(C): ca.data[i].color=(c[0],c[1],c[2],1)
        ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob)
        md=ob.modifiers.new('s','SUBSURF'); md.levels=subd; md.render_levels=subd
        dg=bpy.context.evaluated_depsgraph_get(); me2=bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); bpy.data.objects.remove(ob); me=me2
        C=np.array([d.color[:3] for d in me.color_attributes['Col'].data])
        if fluff:
            for v in me.vertices: v.co+=v.normal*fluff*(rng.random()**2)
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bmesh.ops.triangulate(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    me.update()
    P=np.array([v.co[:] for v in me.vertices]); N=np.array([v.normal[:] for v in me.vertices]); I=np.array([p.vertices[:] for p in me.polygons])
    PARTS.append(dict(name=name,mat=name,pos=P,nrm=N,col=np.c_[C[:len(P),:3],np.ones(len(P))],idx=I,double=double))
def loft(path,radf,n,colf,cap0=True,cap1=True,shape=None):
    """rings along a polyline; radf(t,a)->(ry,rz) half sizes; colf(p,t,a)->rgb"""
    path=np.asarray(path,float); V=[];F=[];C=[]; M=len(path)
    # rotation-minimising frames: the side axis starts at +z and is carried along, so a path that turns upright never flips
    s=np.array([0,0,1.0])
    for i,p in enumerate(path):
        t=i/(M-1); d=path[min(i+1,M-1)]-path[max(i-1,0)]; d/=np.linalg.norm(d)
        s=s-d*(s@d); s/=np.linalg.norm(s); u=np.cross(s,d)
        for j in range(n):
            a=TAU*j/n; ry,rz=radf(t,a)
            q=p+u*math.cos(a)*ry+s*math.sin(a)*rz; V.append(q); C.append(colf(q,t,a))
    for i in range(M-1):
        for j in range(n): a=i*n+j; b=i*n+(j+1)%n; F.append((a,b,b+n,a+n))
    if cap0: c=len(V); V.append(path[0]); C.append(colf(path[0],0,0)); F+=[((j+1)%n,j,c) for j in range(n)]
    if cap1: c=len(V); V.append(path[-1]); C.append(colf(path[-1],1,0)); F+=[((M-1)*n+j,(M-1)*n+(j+1)%n,c) for j in range(n)]
    return np.array(V),F,C
def join(*ps):
    V=[];F=[];C=[];o=0
    for v,f,c in ps: V+=list(v); F+=[tuple(i+o for i in ff) for ff in f]; C+=list(c); o+=len(v)
    return V,F,C
# ================= SQUIRREL (eastern gray) =================
GRAY=np.array([0.34,0.23,0.15]); RUST=np.array([0.60,0.31,0.13]); BELLY=np.array([0.78,0.58,0.36]); DARK=np.array([0.16,0.11,0.08])   # a fox squirrel: grizzled brown back, rusty flanks, orange-tan belly
def fur(q,t,a,base=None):
    up=math.cos(a)                       # +1 top (along u), -1 belly
    c=GRAY*(0.9+0.2*rng.random()) 
    c=c*(1-0.45*ss(0.0,-0.6,up))+RUST*0.45*ss(0.0,-0.6,up)*ss(-1,-0.55,up)*0 + c*0
    c=np.where(up<-0.35, BELLY*(0.95+0.05*rng.random()), c)
    side=abs(math.sin(a)); c=c*(1-0.25*side*ss(-0.2,0.2,up))+RUST*0.25*side*ss(-0.2,0.2,up)
    return c
# body: spine from rump (x -0.32) to neck (x 0.2), hunched; head from 0.18 to 0.46
spine=[(-0.30,0.19,0),(-0.25,0.25,0),(-0.16,0.29,0),(-0.05,0.30,0),(0.05,0.29,0),(0.13,0.28,0),(0.20,0.30,0),(0.27,0.33,0),(0.34,0.34,0),(0.40,0.33,0),(0.45,0.31,0),(0.48,0.295,0)]
def body_r(t,a):
    # radius along: rump round, waist, chest, neck pinch, head round, snout taper
    x=t
    ry=np.interp(x,[0,0.07,0.22,0.42,0.55,0.62,0.72,0.82,0.92,1],[0.03,0.14,0.16,0.14,0.12,0.12,0.13,0.11,0.065,0.02])
    rz=ry*np.interp(x,[0,0.25,0.5,0.62,0.75,1],[0.95,1.12,0.92,0.9,1.0,0.8])
    # haunches swell low on the sides at the rear
    hz=0.04*np.exp(-((x-0.2)/0.1)**2)*max(0,-math.cos(a)+0.2); ry=ry+hz*0.5; rz=rz+hz
    return ry,rz
bv,bf,bc=loft(spine,body_r,24,fur)
# ears: small pointed, on top of the head
def ear(s):
    # a rounded, upright ear: a flattened cone from inside the head, tufted tip
    base=np.array([0.355,0.43,s*0.06]); tip=base+np.array([-0.03,0.10,s*0.03])
    return loft([base, base+(tip-base)*0.5, tip], lambda t,a:(0.035*(1-t)+0.006, (0.035*(1-t)+0.006)*0.45), 10,
                lambda q,t,a: BELLY*0.85 if (math.sin(a)*s>0.3 and t<0.8) else GRAY*1.05)
# eye rings (pale)
ev=[];ef=[];ec=[]
def dome(c,n,r,col,rc=None):
    u=np.cross(n,[0,1.0,0]); u/=np.linalg.norm(u); v=np.cross(n,u); V=[];F=[];C=[]
    for ia in range(5):
        th=0.5*math.pi*ia/4
        for ib in range(10): ph=TAU*ib/10; V.append(c+(n*math.cos(th)*0.6+(u*math.cos(ph)+v*math.sin(ph))*math.sin(th))*r); C.append(col if (rc is None or ia<3) else rc)
    for ia in range(4):
        for ib in range(10): a=ia*10+ib; b=ia*10+(ib+1)%10; F.append((a,b,b+10,a+10))
    return np.array(V),F,C
eyes=[]
for s in (1,-1):
    c=np.array([0.42,0.37,s*0.085]); n=np.array([0.35,0.25,s*1.0]); n/=np.linalg.norm(n)
    eyes.append(dome(c,n,0.03,np.array([0.02,0.02,0.02]),np.array([0.88,0.86,0.80])))
emit('sq_body',*join((bv,bf,bc)),subd=2)
emit('sq_ears',*join(ear(1),ear(-1)))
emit('sq_eye',*join(*eyes))
# nose tip
# tail: a big bushy S, its base at the rump (pivot (-0.32,0.2,0)); a lighter fringe
tp=[]
for k in range(30):
    t=k/29; a=t*math.pi*1.15
    tp.append((-0.30+0.75*(-0.28*math.sin(a)+0.30*t*t), 0.17+0.75*(0.62*(1-math.cos(a))*0.5+0.18*t), 0))
def tail_r(t,a):
    r=np.interp(t,[0,0.08,0.35,0.75,0.95,1],[0.05,0.11,0.15,0.15,0.09,0.02]); return r*0.95, r*0.75
def tail_c(q,t,a):
    edge=abs(math.cos(a))           # the plume's rim: silver-tipped hair; its middle darker with a brown cast
    mid=GRAY*0.75+RUST*0.25
    return mid*(1-edge)+np.array([0.72,0.50,0.28])*edge
tv,tf,tc=loft(tp,tail_r,16,tail_c)
# fur tufts: jitter the tail surface outward a little
tv=tv+np.c_[np.zeros(len(tv)),np.zeros(len(tv)),np.zeros(len(tv))]
emit('sq_tail',tv-np.array([-0.32,0.20,0]),tf,tc,subd=2)
META['sq_tail_pivot']=[-0.32,0.20,0]
# legs: hind (big haunch + long foot) and fore (thin), each pivots at its top
def leg(top,pts,r0,r1,col):
    pts=[np.array(top)+np.array(p) for p in pts]
    v,f,c=loft(pts,lambda t,a:(r0+(r1-r0)*t, (r0+(r1-r0)*t)*0.8),10,lambda q,t,a:col*(0.95+0.05*rng.random()))
    return v-np.array(top),f,c
for s in (1,-1):
    top=[-0.21,0.21,s*0.085]; emit('sq_hind'+('L' if s>0 else 'R'),subd=1,*leg(top,[(0,0,0),(0.03,-0.08,s*0.01),(-0.03,-0.16,s*0.015),(0.03,-0.205,s*0.01),(0.11,-0.21,s*0.005)],0.07,0.022,GRAY*0.95)); META['sq_hind'+('L' if s>0 else 'R')]=top
    top=[0.19,0.22,s*0.07]; emit('sq_fore'+('L' if s>0 else 'R'),subd=1,*leg(top,[(0,0,0),(0.0,-0.08,0),(0.02,-0.15,0),(0.06,-0.165,0)],0.045,0.02,GRAY*1.05)); META['sq_fore'+('L' if s>0 else 'R')]=top
# ================= ACORN =================
av=[];af=[];ac=[]
nut=loft([(0,0,0),(0,0.06,0),(0,0.16,0),(0,0.26,0),(0,0.31,0)],lambda t,a:(np.interp(t,[0,0.3,0.75,1],[0.02,0.12,0.1,0.01]),)*2,14,lambda q,t,a:np.array([0.62,0.40,0.16])*(1+0.15*t))
cap=loft([(0,0.20,0),(0,0.25,0),(0,0.30,0),(0,0.33,0)],lambda t,a:(np.interp(t,[0,0.3,0.8,1],[0.115,0.135,0.10,0.02]),)*2,14,lambda q,t,a:np.array([0.36,0.27,0.16])*(0.8+0.4*rng.random()))
stem=loft([(0,0.33,0),(0.01,0.38,0)],lambda t,a:(0.012,0.012),6,lambda q,t,a:np.array([0.3,0.22,0.12]))
emit('acorn',*join(nut,cap,stem))
# ================= TREEHOUSE =================
WOOD=np.array([0.47,0.32,0.19]); WOOD2=np.array([0.38,0.25,0.15]); ROOF=np.array([0.30,0.20,0.15]); ROPE=np.array([0.66,0.55,0.38])
def box(c,s,col,rot=0,var=0.12):
    bm=bmesh.new(); r=bmesh.ops.create_cube(bm,size=1.0)
    M=mathutils.Matrix.Translation(c)@mathutils.Matrix.Rotation(rot,4,'Z')@mathutils.Matrix.Diagonal((*s,1))
    bmesh.ops.transform(bm,matrix=M,verts=bm.verts)
    V=[v.co[:] for v in bm.verts]; F=[[v.index for v in f.verts] for f in bm.faces]; bm.free()
    k=1+var*(rng.random()-0.5)*2; return np.array(V),F,[col*k]*len(V)
def cyl(a,b,r,col,n=8):
    a=np.array(a,float); b=np.array(b,float); return loft([a,b],lambda t,_a:(r,r),n,lambda q,t,_a:col*(0.9+0.2*rng.random()))
# deck: planks across, x from 4 to 19.8 (tiles), top at row 16 (u=-16), d from -0.9 to 3.2 (toward the trunk)
TH_X0,TH_X1=3.95,20.0
deck=[]
x=TH_X0
while x<TH_X1-0.01:
    w=min(0.46,TH_X1-x); deck.append(box((x+w/2,-0.06,1.85),(w-0.04,0.12,5.5),WOOD,var=0.18)); x+=w
# joists and beams into the trunk (the trunk's front face at the deck is about d 3.4)
for xx in (TH_X0+0.4,8.0,12.0,16.0,TH_X1-0.4): deck.append(box((xx,-0.26,5.8),(0.22,0.28,13.4),WOOD2))   # joists run back into the trunk (its face is d 8.6..12.4 up here)
for xx in (6.0,11.5,17.5): deck.append(cyl((xx,-0.3,-0.6),(xx,-4.6,10.8),0.16,WOOD2))   # diagonal braces down into the trunk
# railing on the right half (the swing side) and back
for xx in np.arange(11.2,TH_X1,0.9): deck.append(box((xx,0.45,4.45),(0.08,0.9,0.08),WOOD2))
deck.append(box(((11.2+TH_X1)/2,0.92,4.45),(TH_X1-11.2+0.1,0.08,0.10),WOOD))
emit('th_deck',*join(*deck))
# cabin on the left: x 4.3..10.6, back at d 3.0, front wall at d 0.9 (behind the walk), with a door gap and a window
cab=[]
def wall_planks(x0,x1,d,h,gaps):
    out=[]; y=0
    while y<h-0.01:
        hh=min(0.28,h-y)
        segs=[(x0,x1)]
        for g0,g1,gy0,gy1 in gaps:
            if gy0<y+hh/2<gy1:
                ns=[]
                for a,b in segs:
                    if b<=g0 or a>=g1: ns.append((a,b))
                    else:
                        if a<g0: ns.append((a,g0))
                        if b>g1: ns.append((g1,b))
                segs=ns
        for a,b in segs: out.append(box(((a+b)/2,y+hh/2,d),(b-a,hh-0.03,0.09),WOOD*(0.95+0.1*rng.random()),var=0.15))
        y+=hh
    return out
CX0,CX1,CH=4.3,10.6,2.6
cab+=wall_planks(CX0,CX1,0.95,CH,[(6.0,7.1,0.0,1.9),(8.3,9.6,0.9,1.85)])   # door, window
cab+=wall_planks(CX0,CX1,3.0,CH,[])
for xx in (CX0,CX1):
    yy=0
    while yy<CH-0.01: cab.append(box((xx,yy+0.14,1.98),(0.09,0.25,2.1),WOOD*(0.95+0.1*rng.random()))); yy+=0.28
for xx,d in ((CX0,0.95),(CX1,0.95),(CX0,3.0),(CX1,3.0)): cab.append(box((xx,CH/2,d),(0.18,CH,0.18),WOOD2))
cab.append(box((8.95,0.88,0.95),(1.5,0.08,0.2),WOOD2)); cab.append(box((8.95,1.88,0.95),(1.5,0.08,0.14),WOOD2))   # window frame
cab.append(box((6.55,1.95,0.95),(1.35,0.1,0.16),WOOD2))
emit('th_cabin',*join(*cab))
# roof: two slopes of shingles over the cabin, ridge along x
roof=[]
RIDGE=CH+1.0; DC=1.97; HALF=1.35
for side in (-1,1):
    ang=math.atan2(1.0,HALF)
    for row in range(7):
        t=row/7; d0=DC+side*HALF*(1-t); y0=CH+0.1+1.0*t
        for x0 in np.arange(CX0-0.45,CX1+0.45,0.40):
            off=0.2*(row%2); bm_=bmesh.new(); bmesh.ops.create_cube(bm_,size=1.0)
            M=mathutils.Matrix.Translation((x0+off,y0,d0))@mathutils.Matrix.Rotation(side*ang,4,'X')@mathutils.Matrix.Diagonal((0.39,0.045,0.30,1))
            bmesh.ops.transform(bm_,matrix=M,verts=bm_.verts)
            V_=[v.co[:] for v in bm_.verts]; F_=[[v.index for v in f.verts] for f in bm_.faces]; bm_.free()
            roof.append((np.array(V_),F_,[ROOF*(0.8+0.35*rng.random())]*8))
roof.append(box(((CX0+CX1)/2,RIDGE+0.1,DC),(CX1-CX0+0.9,0.12,0.2),WOOD2))
# gable ends: triangles of planks
for xx in (CX0,CX1):
    for k in range(4):
        hh=CH+0.12+k*0.24; w=HALF*2*(1-(k+0.5)/4.2)
        roof.append(box((xx,hh+0.12,DC),(0.09,0.23,w),WOOD*(0.9+0.2*rng.random())))
rv,rf,rc=join(*roof)
rv=np.array(rv)
emit('th_roof',rv,rf,rc)
# the window: warm light pane, set just inside
emit('th_glow',*join(box((8.95,1.38,1.02),(1.3,0.95,0.02),np.array([1.0,0.72,0.34]),var=0)))
# rope ladder: two ropes and rungs, from the deck edge (x 20.4) down 6 tiles (rows 17..22)
lad=[]
for zz in (-0.25,0.25): lad.append(cyl((21.5+zz,0.1,0.2),(21.5+zz,-6.8,0.2),0.035,ROPE,6))
for k in range(1,14): lad.append(box((21.5,-k*0.5,0.2),(0.56,0.06,0.10),WOOD*(0.9+0.2*rng.random())))
emit('th_ladder',*join(*lad))
# swing: hangs from a bough above the right of the deck; pivot at the top (written to meta)
SW_TOP=np.array([18.3,3.4,1.7]); sw=[]
for zz in (-0.35,0.35): sw.append(cyl(SW_TOP+np.array([zz,0,0]),SW_TOP+np.array([zz,-2.6,0]),0.03,ROPE,6))
sw.append(box(SW_TOP+np.array([0,-2.62,0]),(0.95,0.07,0.32),WOOD))
sv,sf,sc_=join(*sw); emit('th_swing',np.array(sv)-SW_TOP,sf,sc_); META['th_swing_pivot']=SW_TOP.tolist()
# lantern by the door
emit('th_lantern',*join(cyl((5.6,1.55,0.82),(5.6,1.85,0.82),0.09,np.array([0.25,0.2,0.15]),8),box((5.6,1.7,0.82),(0.14,0.22,0.14),np.array([1.0,0.78,0.4]),var=0)))
# ================= LIGHTNING SCAR: a long split down the bark, charred lips, pale wood inside; and the DREY =================
# scar ledge piece (unit: 1 tile wide along x, scaled per ledge in game): a charred lip
sc=[]
for k in range(10):
    t=k/9; sc.append(box((t-0.5,-0.18-0.04*math.sin(t*9),0),(0.13,0.36,0.9),np.array([0.14,0.10,0.08])*(0.8+0.5*rng.random()),var=0))
emit('scar_lip',*join(*sc))
# drey: a ball of twigs and dry leaves (a squirrel's nest), about 1.7 x 1.1 x 1.2: a dark lumpy core, dry leaf cards
# laid over it roughly flat to its surface, and twigs poking out along it (not straight out)
bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1.0)
for v in bm.verts:
    p=np.array(v.co[:]); n=p/np.linalg.norm(p); p=p*np.array([0.80,0.50,0.56])*(0.92+0.1*rng.random()); v.co=mathutils.Vector(p)
V=np.array([v.co[:] for v in bm.verts]); F=[[v.index for v in f.verts] for f in bm.faces]; bm.free()
core=(V,F,[np.array([0.24,0.17,0.10])*(0.8+0.4*rng.random()) for _ in V])
cards=[]
for k in range(260):
    a_=rng.random()*TAU; z_=rng.uniform(-0.75,1.0); r_=math.sqrt(max(0,1-z_*z_))
    n=np.array([r_*math.cos(a_), z_, r_*math.sin(a_)]); c=n*np.array([0.82,0.52,0.58])*1.0
    t1=np.cross(n,[0.3,0.2,1.0]); t1/=np.linalg.norm(t1); t2=np.cross(n,t1)
    ang=rng.random()*TAU; u=t1*math.cos(ang)+t2*math.sin(ang); w=np.cross(n,u)
    L_=rng.uniform(0.16,0.28); W_=L_*0.45; lift=n*rng.uniform(-0.02,0.08)
    q=[c+lift-u*L_*0.5, c+lift+w*W_*0.5+n*0.03, c+lift+u*L_*0.5+n*0.06, c+lift-w*W_*0.5+n*0.03]
    col=[np.array([0.55,0.38,0.20]),np.array([0.46,0.30,0.16]),np.array([0.62,0.45,0.24]),np.array([0.38,0.27,0.15])][k%4]*(0.8+0.4*rng.random())
    cards.append((np.array(q),[(0,1,2,3)],[col]*4))
twigs=[]
for k in range(34):
    a_=rng.random()*TAU; z_=rng.uniform(-0.6,0.9); r_=math.sqrt(max(0,1-z_*z_)); n=np.array([r_*math.cos(a_), z_, r_*math.sin(a_)])
    c=n*np.array([0.82,0.52,0.58]); t=np.cross(n,[0,1.0,0.2]); t/=np.linalg.norm(t)
    twigs.append(cyl(c-t*0.35+n*0.02, c+t*0.45+n*rng.uniform(0.08,0.22), 0.022, np.array([0.30,0.22,0.14]),5))
emit('drey',*join(core,*cards,*twigs),double=True)
print('bytes',write('/home/claude/super-fungo/models/rf3_oak.json',PARTS),'parts',[p['name'] for p in PARTS])
json.dump(META,open('/home/claude/oak/oak_meta.json','w'))
