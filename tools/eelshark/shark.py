"""Great white shark in Blender, from real photos (ref/white_side.jpg, ref/white_teeth.jpg): stocky torpedo, conical snout,
black eye, five gill slits, underslung mouth a little open with rows of triangular teeth, tall dorsal, long sickle pectorals,
crescent tail with a keel; slate grey above, white below with a ragged line between. x forward (snout +0.5), y up, z side."""
import bpy, bmesh, numpy as np, math, json
TAU=2*math.pi
def ss(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def interp(pts,x): P=np.array(pts,float); return np.interp(x,P[:,0],P[:,1])
X0=-0.38
TOP=[(X0,0.020),(-0.3,0.036),(-0.15,0.072),(0.0,0.098),(0.12,0.104),(0.25,0.092),(0.35,0.072),(0.42,0.050),(0.47,0.028),(0.495,0.010),(0.5,0.002)]
BOT=[(X0,0.018),(-0.3,0.032),(-0.15,0.064),(0.0,0.090),(0.12,0.092),(0.25,0.080),(0.35,0.060),(0.42,0.040),(0.47,0.022),(0.495,0.008),(0.5,0.002)]
WID=[(X0,0.020),(-0.33,0.022),(-0.3,0.028),(-0.15,0.060),(0.0,0.084),(0.12,0.088),(0.25,0.076),(0.35,0.058),(0.42,0.040),(0.47,0.022),(0.495,0.008),(0.5,0.002)]
YC=[(X0,0.0),(0.3,0.0),(0.45,0.008),(0.5,0.016)]   # the snout tips up a little
NX=170; NJ=64
xs=X0+(0.5-X0)*(0.5-0.5*np.cos(np.linspace(0,math.pi,NX)))
rng=np.random.default_rng(11)
def col_body(P):
    y=P[:,1]-interp(YC,P[:,0]); th=np.arctan2(P[:,2],y)
    t=interp(TOP,P[:,0]); b=interp(BOT,P[:,0])
    yn=np.where(y>=0,y/np.maximum(t,1e-6),y/np.maximum(b,1e-6))
    ragged=0.06*np.sin(P[:,0]*70+1.3)+0.03*np.sin(P[:,0]*160)+0.05*np.sin(P[:,0]*23)
    k=ss(-0.06,0.06,yn+0.10-ragged)               # 1 = grey back
    grey=np.array([0.29,0.33,0.37])*(0.92+0.08*np.sin(P[:,0]*55)[:,None]); white=np.array([0.90,0.90,0.88])
    C=white*(1-k)[:,None]+grey*k[:,None]
    C=C*(0.85+0.15*ss(-1,1,yn))[:,None]
    return C
V=[];F=[]
for x in xs:
    t=interp(TOP,x); b=interp(BOT,x); w=interp(WID,x); yc=interp(YC,x)
    a=np.arange(NJ)*TAU/NJ; c=np.cos(a); s=np.sin(a); e=2.15
    # keels on the tail stock: a ridge at the side
    keel=0.010*ss(-0.30,-0.34,x)*ss(X0-0.01,-0.36,x)*np.exp(-(c/0.18)**2)
    y=yc+np.where(c>=0,t,b)*np.sign(c)*np.abs(c)**(2/e); z=(w+keel)*np.sign(s)*np.abs(s)**(2/e)
    V+=list(zip(np.full(NJ,x),y,z))
for i in range(NX-1):
    for j in range(NJ): a=i*NJ+j; b2=i*NJ+(j+1)%NJ; F.append((a,b2,b2+NJ,a+NJ))
V=np.array(V)
tip=len(V); V=np.vstack([V,[[0.5005,interp(YC,0.5),0]]]); F+=[((NX-1)*NJ+(j+1)%NJ,(NX-1)*NJ+j,tip) for j in range(NJ)]
tl=len(V); V=np.vstack([V,[[X0-0.003,0,0]]]); F+=[(j,(j+1)%NJ,tl) for j in range(NJ)]
C=col_body(V)
# the mouth: a long gape on each side, from under the snout back and up to the corner under the eye (ref: white_teeth), a
# little open: a dark band pressed into the skin, teeth along its upper and lower edges
E_=2.15
def side_pt(x,yrel,sgn):   # a point on the skin at height yrel (fraction of the half height, <0 below) on side sgn
    b=interp(BOT,x) if yrel<0 else interp(TOP,x); w=interp(WID,x); c=np.sign(yrel)*abs(yrel)**(E_/2); sn=math.sqrt(max(0,1-c*c))
    return np.array([x, interp(YC,x)+np.sign(c)*abs(c)**(2/E_)*b, sgn*w*sn**(2/E_)])
def gape(x): return -0.92+0.62*ss(0.455,0.355,x)    # height of the gape line along x (fraction of the lower half)
x_=V[:,0]; yrel=np.where(V[:,1]<interp(YC,x_), (V[:,1]-interp(YC,x_))/interp(BOT,x_), 1)
band=(x_>0.352)&(x_<0.462)&(np.abs(yrel-gape(x_))<0.11)&(np.abs(V[:,2])>0.002)
depth=ss(0.11,0.0,np.abs(yrel-gape(x_)))*band*ss(0.352,0.37,x_)
nrmv=np.c_[np.zeros(len(V)), -(V[:,1]-interp(YC,x_)), -V[:,2]]; nrmv/=np.linalg.norm(nrmv,axis=1,keepdims=True)+1e-9
V=V+nrmv*(0.007*depth)[:,None]
C[band]=C[band]*(1-depth[band,None])+np.array([0.16,0.04,0.05])*depth[band,None]
# gill slits: five dark lines down the flank
for k in range(5):
    gx=0.31-k*0.024
    m=(np.abs(V[:,0]-gx-0.06*(V[:,1]))<0.0022)&(np.abs(V[:,1]+0.005)<0.042)&(np.abs(V[:,2])>0.03)
    C[m]=C[m]*0.45
BODY=(V,F,C)
# teeth: triangles along the upper and lower gum, longest in front (ref: white_teeth)
TV=[];TF=[];TC=[]
def tooth(base,down,side,L,W_):
    o=len(TV); down=np.array(down); side=np.array(side)
    nrm=np.cross(down,side); nrm/=np.linalg.norm(nrm)
    TV.extend([base-side*W_, base+side*W_, base+down*L, base+nrm*0.0015]); TF.extend([(o,o+1,o+2),(o,o+2,o+3),(o+1,o+3,o+2),(o,o+3,o+1)]); TC.extend([[0.96,0.95,0.90]]*4)
for sgn in (1,-1):
    for k in range(11):
        x=0.452-k*0.0088
        g=gape(x); up=side_pt(x,g+0.07,sgn); lo=side_pt(x,g-0.07,sgn)
        L=0.0085*(1-0.45*k/11); Wd=0.0030*(1-0.3*k/11)
        dn=lo-up; dn/=np.linalg.norm(dn)
        tooth(up+(lo-up)*0.05, dn, [1,0,0], L, Wd)            # upper row, down
        tooth(lo-(lo-up)*0.05, -dn, [1,0,0], L*0.7, Wd*0.85)   # lower row, up
TEETH=(np.array(TV),TF,np.array(TC))
# eye: black dome
def eye(s):
    ex=0.425; ey=interp(YC,ex)+interp(TOP,ex)*0.35; w=interp(WID,ex)*math.sqrt(1-0.35**2)*0.98
    p=np.array([ex,ey,s*w]); n=np.array([0.2,0.15,s*1.0]); n/=np.linalg.norm(n); u=np.cross(n,[0,1.0,0]); u/=np.linalg.norm(u); v=np.cross(n,u)
    EV=[];EF=[];EC=[]; NA,NB=8,14; r=0.0075
    for ia in range(NA+1):
        th=0.5*math.pi*ia/NA
        for ib in range(NB):
            ph=TAU*ib/NB; EV.append(p-n*r*0.3+(n*math.cos(th)*0.5+(u*math.cos(ph)+v*math.sin(ph))*math.sin(th))*r); EC.append([0.02,0.02,0.03])
    for ia in range(NA):
        for ib in range(NB): a=ia*NB+ib; b=ia*NB+(ib+1)%NB; EF.append((a,b,b+NB,a+NB))
    c=len(EV); EV.append(p-n*r*0.3+n*r*0.5); EC.append([0.0,0.0,0.0]); EF+=[(c,(ib+1)%NB,ib) for ib in range(NB)]
    return np.array(EV),EF,np.array(EC)
# fins: B(u) the base (sunk into the body), T(u) the outer edge; a lofted sheet, thick at the root
def fin(B,T,th0,nrm,colf,NU=24,NV=14):
    FV=[];FF=[];FC=[]
    B=np.asarray(B,float); T=np.asarray(T,float); nrm=np.asarray(nrm,float); nrm/=np.linalg.norm(nrm)
    for side in (1,-1):
        for i in range(NU):
            for j in range(NV):
                u=i/(NU-1); v=j/(NV-1)
                p=B[i]+(T[i]-B[i])*v; th=th0*(1-v)**0.8*math.sin(math.pi*u)**0.6
                FV.append(p+nrm*th*side); FC.append(colf(u,v))
    o=NU*NV
    for i in range(NU-1):
        for j in range(NV-1):
            a=i*NV+j; FF.append((a,a+NV,a+NV+1,a+1)); FF.append((o+a,o+a+1,o+a+NV+1,o+a+NV))
    return np.array(FV),FF,np.array(FC)
def curve(pts,n): P=np.array(pts,float); t=np.linspace(0,1,len(P)); tt=np.linspace(0,1,n); return np.c_[[np.interp(tt,t,P[:,k]) for k in range(3)]].T
grey=np.array([0.34,0.38,0.42]); dark=np.array([0.18,0.20,0.23]); wht=np.array([0.88,0.88,0.86])
def gcol(u,v): return grey*(1-0.3*v)
def top_y(x): return interp(YC,x)+interp(TOP,x)
NUu=24
# dorsal: tall, swept back
bx=np.linspace(0.13,-0.07,NUu); Bd=np.c_[bx,[top_y(x)-0.012 for x in bx],np.zeros(NUu)]
Td=curve([(0.13,top_y(0.13)-0.005,0),(0.06,top_y(0.06)+0.08,0),(-0.005,top_y(0.0)+0.14,0),(-0.03,top_y(-0.03)+0.10,0),(-0.05,top_y(-0.05)+0.04,0),(-0.07,top_y(-0.07)-0.005,0)],NUu)
DOR=fin(Bd,Td,0.012,[0,0,1],gcol)
# second dorsal and anal: small
bx=np.linspace(-0.27,-0.31,12); D2=fin(np.c_[bx,[top_y(x)-0.004 for x in bx],np.zeros(12)], curve([(-0.27,top_y(-0.27),0),(-0.30,top_y(-0.29)+0.022,0),(-0.31,top_y(-0.31),0)],12),0.003,[0,0,1],gcol,NU=12,NV=6)
bot_y=lambda x: interp(YC,x)-interp(BOT,x)
A2=fin(np.c_[bx,[bot_y(x)+0.004 for x in bx],np.zeros(12)], curve([(-0.27,bot_y(-0.27),0),(-0.30,bot_y(-0.29)-0.02,0),(-0.31,bot_y(-0.31),0)],12),0.003,[0,0,1],gcol,NU=12,NV=6)
# caudal: crescent, upper lobe a little longer
yb0=0.0
U1=fin(curve([(X0+0.01,0.006,0),(X0-0.005,0.012,0),(X0-0.02,0.016,0)],NUu), curve([(X0+0.01,0.02,0),(X0-0.05,0.09,0),(X0-0.115,0.185,0),(X0-0.10,0.12,0),(X0-0.06,0.05,0),(X0-0.02,0.016,0)],NUu),0.010,[0,0,1],gcol)
L1=fin(curve([(X0+0.01,-0.006,0),(X0-0.005,-0.012,0),(X0-0.02,-0.016,0)],NUu), curve([(X0+0.01,-0.018,0),(X0-0.05,-0.08,0),(X0-0.10,-0.165,0),(X0-0.09,-0.10,0),(X0-0.05,-0.04,0),(X0-0.02,-0.016,0)],NUu),0.009,[0,0,1],gcol)
# pectorals: long sickles down and back; white below with dark tips, grey above
def pec(s):
    bx=np.linspace(0.28,0.14,NUu)
    By=[interp(YC,x)-interp(BOT,x)*0.55 for x in bx]; Bz=[s*interp(WID,x)*0.80 for x in bx]
    B=np.c_[bx,By,Bz]
    T=curve([(0.28,By[0],s*interp(WID,0.28)*0.82),(0.22,By[0]-0.045,s*0.14),(0.12,By[0]-0.09,s*0.24),(0.06,By[0]-0.11,s*0.27),(0.07,By[0]-0.085,s*0.22),(0.10,By[0]-0.045,s*0.15),(0.14,By[-1],s*interp(WID,0.14)*0.82)],NUu)
    def pc(u,v): return grey*(1-0.35*ss(0.7,1.0,v))
    return fin(B,T,0.012,[0,1,0.25*s],pc)
def pelvic(s):
    bx=np.linspace(-0.12,-0.17,12); B=np.c_[bx,[bot_y(x)*0.9 for x in bx],[s*interp(WID,x)*0.4 for x in bx]]
    T=curve([(-0.12,bot_y(-0.12)*0.9,s*0.03),(-0.17,bot_y(-0.14)-0.03,s*0.06),(-0.17,bot_y(-0.17)*0.9,s*0.025)],12)
    return fin(B,T,0.004,[0,1,0.3*s],gcol,NU=12,NV=6)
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
obs={'body':mk('white_body',*join([BODY,TEETH])),'fins':mk('white_fins',*join([DOR,D2,A2,U1,L1,pec(1),pec(-1),pelvic(1),pelvic(-1)])),'eye':mk('white_eye',*join([eye(1),eye(-1)]))}
out={}
for k,ob in obs.items():
    me=ob.data; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); me.update()
    P=np.array([v.co[:] for v in me.vertices]); N=np.array([v.normal[:] for v in me.vertices]); I=np.array([p.vertices[:] for p in me.polygons])
    C=np.array([d.color[:] for d in me.color_attributes['Col'].data])
    out[k]=dict(pos=P.tolist(),nrm=N.tolist(),col=C.tolist(),idx=I.tolist(),w=[0.0]*len(P))
json.dump(dict(hinge=[0,0],parts=out),open('/home/claude/eelshark/white.json','w'))
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/eelshark/white.blend')
print('ok',{k:len(v['idx']) for k,v in out.items()})
