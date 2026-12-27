# THE BATHROOM: built whole, lit by a real window, its light baked into every surface. -> models/bth2_set.json, b2/wall_lm.png, b2/env.png
import sys; exec(open('/home/claude/super-fungo/tools/bath2/lib.py').read()); T='/home/claude/super-fungo/tools/bath2/'
sc=fresh(); OBJ=[]; exec(open(T+'plant.py').read()); exec(open(T+'props.py').read())
QUICK='quick' in sys.argv
XL,XR,DF,DB,RC,RB,GY,FLOOR,RIMTOP,WALLD,ROOMU=24,146,-6,22,3.5,5.5,-24,-30,-15,30,-32
# ---- the tub, on the game's own inside line
def side(kind):
    L=kind=='L'; ends=kind in'LR'; r=.45 if ends else .85; dw=4.3 if L else 6.4 if kind=='R' else 0; top=RIMTOP-r; u0=FLOOR+RB; out=[]
    for j in range(15): a=j/14*math.pi/2; out.append((FLOOR+RB-RB*math.cos(a),-(RB-RB*math.sin(a))))
    for j in range(1,27):
        q=j/26
        if L: out.append((u0+(top-u0)*(1-math.cos(q*math.pi/2)),7*q))
        else: u=u0+(top-u0)*q; out.append((u,.07*(u-u0)))
    off=7 if L else .07*(top-u0)
    for j in range(1,8): f=j/7*math.pi/2; out.append((top+r*math.sin(f),off+r*(1-math.cos(f))))
    for j in range(1,5): out.append((RIMTOP,off+r+dw*j/4))
    for j in range(1,8): f=math.pi/2+j/7*math.pi/2; out.append((top+r*math.sin(f),off+r+dw-r*math.cos(f)))
    for j in range(1,13): u=top+(ROOMU-top)*j/12; out.append((u,off+2*r+dw+.08*(top-u)))
    return out
def outer(u):   # how far in from the rim's edge, at height u
    t=(-15.45-u)/16.55; t=max(0,min(1,t)); lean=4.7*(.55*t+.45*t**1.8); f=max(0,(t-.86)/.14); return lean+1.75*(1-math.sqrt(max(0,1-f*f)))
SL,SR,SB=side('L'),side('R'),side('B'); NI=len(SL)-12
def OUT(kind): o0=(SL if kind=='L' else SR)[NI-1][1]; return [(u,o0-outer(u)) for u in list(np.linspace(-15.45,-29.6,40))+list(np.linspace(-29.7,-32,16))]
OL,OR=OUT('L'),OUT('R'); rows=[]; NE,NF,NA=44,260,12
for (uL,oL),(uR,oR),(uB,oB) in zip(SL[:NI],SR[:NI],SB[:NI]):
    x0,x1,d1,rc=XL-oL,XR+oR,DB+oB,max(.35,RC+oB); p=[]
    def arc(cx,cd,a0,ua,ub):
        for j in range(NA): f=j/NA; a=a0-math.pi/2*f; p.append((cx+math.cos(a)*rc,cd+math.sin(a)*rc,ua+(ub-ua)*f))
    for j in range(NE): p.append((x0,DF+(d1-rc-DF)*j/NE,uL))
    arc(x0+rc,d1-rc,math.pi,uL,uB)
    for j in range(NF): p.append((x0+rc+(x1-x0-2*rc)*j/NF,d1,uB))
    arc(x1-rc,d1-rc,math.pi/2,uB,uR)
    for j in range(NE+1): p.append((x1,d1-rc-(d1-rc-DF)*j/NE,uR))
    rows.append(p)
r0=rows[0]; M_=len(r0); fr=[]
for i in range(26):   # the floor is the same skin, run on to the front edge
    t=1-i/26; q=t**1.0; fr.append([(x+(29.5+111*k/(M_-1)-x)*q,y+(DF-y)*q,FLOOR) for k,(x,y,z) in enumerate(r0)])
rows=fr+rows; tub=grid('tub',rows); bm=bmesh.new(); bm.from_mesh(tub.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); f=min(bm.faces,key=lambda f:(f.calc_center_median()-V((85,22.1,-20))).length)
if f.normal.y>0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
bm.to_mesh(tub.data); bm.free(); smooth(tub); setm(tub,'b2_tub',(.82,.83,.82),.12); OBJ.append(tub)
# the cut front: the tub's thickness in section, its edge rolled over like poured, polished stone
import shapely.geometry as sg
from shapely.ops import triangulate
polyL=[(XL-o,u) for u,o in SL[:NI]+OL[1:]]; polyR=[(XR+o,u) for u,o in SR[:NI]+OR[1:]]; outl=polyL+polyR[::-1]; S=sg.Polygon(outl).buffer(0)
from scipy.spatial import Delaunay
rr=.75; ZP=[]; RW=[]; bound=np.array(S.exterior.coords); pts=[]
for o in(0,.06,.18,.34,.52,.75):
    q=S.buffer(-o); 
    for g in ([q] if q.geom_type=='Polygon' else q.geoms):
        L=g.exterior.length; pts+=[(*g.exterior.interpolate(t).coords[0],o) for t in np.arange(0,L,.07 if o==0 else .16 if o<.6 else .30)]
inn=S.buffer(-1.15); b=inn.bounds
for X in np.arange(b[0],b[2],.55):
    for Y in np.arange(b[1],b[3],.55):
        if inn.contains(sg.Point(X,Y)): pts.append((X,Y,9))
LO=[sg.LineString([(XL-o,u) for u,o in OL]),sg.LineString([(XR+o,u) for u,o in OR])]; far=lambda x,y:min(l.distance(sg.Point(x,y)) for l in LO)
cc=[tuple(c) for c in S.exterior.coords]; oc={(round(XL-o,4),round(u,4)) for u,o in OL}|{(round(XR+o,4),round(u,4)) for u,o in OR}; REST=sg.MultiLineString([[a,b] for a,b in zip(cc,cc[1:]) if not((round(a[0],4),round(a[1],4)) in oc and (round(b[0],4),round(b[1],4)) in oc and abs(a[0]-b[0])<3)])   # the edge that is not the tub's outside: the rim's top and the water's side
pts=[p for p in pts if not(far(p[0],p[1])<(.02 if p[2]==0 else 3.3) and (p[2]==0 or REST.distance(sg.Point(p[0],p[1]))>.8))]
for Oq,x_,sg_ in((OL,XL,-1),(OR,XR,1)):   # rows that follow the outside, close together where it turns
    Pq=[V((x_+sg_*o,u,0)) for u,o in Oq]
    for k,p in enumerate(Pq):
        t=(Pq[min(k+1,len(Pq)-1)]-Pq[max(k-1,0)]).normalized(); nn=V((-t.y,t.x,0)); nn=nn if nn.x*sg_<0 else -nn
        for d in(0,.03,.09,.19,.33,.52,.78,1.1,1.5,2.0,2.6,3.2):
            q=p+nn*d
            if d==0 or (S.contains(sg.Point(q.x,q.y)) and REST.distance(sg.Point(q.x,q.y))>(.10 if d<.8 else .85)): pts.append((q.x,q.y,0 if d==0 else 5))
A=np.array(pts); D=Delaunay(A[:,:2]); tri=[t for t in D.simplices if S.buffer(.004).contains(sg.Point(*A[t,:2].mean(0)))]
eo=np.array([far(x,y) for x,y,_ in A]); di=np.array([REST.distance(sg.Point(x,y)) for x,y,_ in A]); arc=lambda x:np.sqrt(np.clip(1-(1-np.clip(x,0,1))**2,0,1)); sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
h=arc(eo/3.2)*(.75*arc(di/.75)+1.25*sm(di/3.2)*sm((11-eo)/8)); vs=[(x,DF-hh+.06,y) for (x,y,_),hh in zip(A,h)]
cut=mesh('cut',vs,[tuple(int(i) for i in t) for t in tri]); bm=bmesh.new(); bm.from_mesh(cut.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
if sum(f.normal.y*f.calc_area() for f in bm.faces)>0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
bm.to_mesh(cut.data); bm.free(); SHELL=[cut]
# the sides behind the front: the same curve run back to the wall end, turning round the back corner
for kind,O,sg_ in(('L',OL,-1),('R',OR,1)):
    rw=[]
    for u,o in O:
        x0=(XL-o) if kind=='L' else (XR+o); rc=4.0; d1=25.2-outer(u)*.55; p=[(x0,y,u) for y in [DF+.06]+list(DF+.06+(d1-rc-DF-.06)*np.linspace(0,1,40)[1:]**1.35)]+[(x0-sg_*(rc-rc*math.cos(a)),d1-rc+rc*math.sin(a),u) for a in np.linspace(.12,math.pi/2,12)]+[(x0-sg_*(rc+k),d1,u) for k in(1.5,4,8,14,20)]; rw.append(p)
    q=grid('out'+kind,rw); bm=bmesh.new(); bm.from_mesh(q.data); f=bm.faces[:][len(bm.faces)//3]; 
    if f.normal.x*sg_<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
    bm.to_mesh(q.data); bm.free(); SHELL.append(q)
o=join(SHELL,'shell'); bm=bmesh.new(); bm.from_mesh(o.data); n0=len(bm.verts); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.004); print('welded',n0-len(bm.verts)); bm.to_mesh(o.data); bm.free(); o.data.materials.clear(); smooth(o); setm(o,'b2_out',(.80,.79,.77),.12); OBJ.append(o)
# ---- the room
wall=grid('wall',[[V((x,WALLD,z)) for x in np.linspace(-44,212,60)] for z in np.linspace(-32,32,16)],uv=[(i/59,j/15) for j in range(16) for i in range(60)]); setm(wall,'b2_wall',(.82,.80,.735),.6)
if wall.data.polygons[0].normal.y>0: wall.data.flip_normals()
flo=grid('floor',[[V((x,y,ROOMU)) for x in np.arange(-44,212,1.6)] for y in np.arange(-30,30.5,1.5)]); setm(flo,'b2_floor',(.075,.066,.056),.4); OBJ.append(flo)
if flo.data.polygons[0].normal.z<0: flo.data.flip_normals()
for z_,h_,t_ in((ROOMU+2.0,2.0,.42),(ROOMU+4.12,.13,.30)): bb=box('base',(84,WALLD-t_,z_),(128,t_,h_),.07,3); mod(bb,'SUBSURF',levels=0) if False else None; setm(bb,'b2_plaster',(.82,.81,.78),.4); OBJ.append(bb)
ox,ou=132,GY+4.3; od=wallD(ou)
for prof,m,c,r_,me in(([(0,.30,0),(.9,.30,.1),(1.28,.20,.12),(1.42,.0,0)],'b2_chrome',(.8,.8,.82),.1,1),([(0,.42,0),(.45,.42,.12),(.62,.30,0)],'b2_chrome',(.8,.8,.82),.1,1)):
    o=lathe('ov',(0,0,0),rprof(prof,6),56); o.data.transform(Matrix.Translation((ox,od,ou))@Matrix.Rotation(math.pi/2,4,'X')); setm(o,m,c,r_,me); OBJ.append(o)
# pots
def potsoil(px,py,R0,H,soil,seed):
    p=lathe('pot',(px,py,ROOMU),rprof([(0,.10,0),(R0-.62,.10,.05),(R0-.34,0,.05),(R0-.02,.50,.42),(R0,H-.05,0),(R0-.03,H,.04),(R0-.20,H,.04),(R0-.23,H-.08,.04),(R0-.25,.8,0)],9),96,wob=.004); setm(p,'b2_pot',(.80,.775,.74),.6); OBJ.append(p)
    r=random.Random(seed); z0=ROOMU+soil; Rs=R0-.22; rows=[]; NR,NK=34,96
    hf=lambda x,y:z0-.02+.10*fb((x*.9+seed,y*.9,0),3)+.055*fb((x*3.1,y*3.1,seed),3)-.03*abs(fb((x*7,y*7,seed+3),2))
    rows=[[V((px+Rs*t*math.cos(a),py+Rs*t*math.sin(a),min(z0+.16,.13*max(0,1-t*t)+hf(Rs*t*math.cos(a),Rs*t*math.sin(a))) if t<.999 else z0-.12)) for a in [k/NK*2*math.pi for k in range(NK)]] for t in [(i/NR)**.8 for i in range(NR+1)]]
    q=grid('soil',rows,True); bm=bmesh.new(); bm.from_mesh(q.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-3)
    if sum(f.normal.z for f in bm.faces)<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
    bm.to_mesh(q.data); bm.free(); smooth(q); setm(q,'b2_soil',(.05,.034,.022),.95); paint(q,lambda c,n:tuple(np.array((.060,.038,.023))*max(.25,1+.7*fb((c.x*2.2,c.y*2.2,c.z*2.2),4)))); OBJ.append(q)
    bits=[]; pal=[(.085,.048,.026),(.045,.026,.015),(.13,.080,.045),(.030,.019,.012)]
    for i in range(420):   # bark crumbs, splinters and clods; a little perlite
        a=r.uniform(0,6.283); t=math.sqrt(r.random())*.97; x,y=Rs*t*math.cos(a),Rs*t*math.sin(a); z=min(z0+.16,hf(x,y)+.13*(1-(x*x+y*y)/Rs**2)); k=r.random()
        if k<.50: c=ell_((px+x,py+y,z+.01),(r.uniform(.05,.13),r.uniform(.03,.07),r.uniform(.02,.05)),(r.uniform(-.6,.6),r.uniform(-.6,.6),r.uniform(0,6.3)),1,.35,r)
        elif k<.93: L=r.uniform(.12,.34); d=V((math.cos(a*7),math.sin(a*7),r.uniform(-.1,.5))).normalized(); c=tube('st',[V((px+x,py+y,z+.02))-d*L/2,V((px+x,py+y,z+.045+r.uniform(0,.03))),V((px+x,py+y,z+.02))+d*L/2+V((0,0,r.uniform(-.03,.05)))],lambda t:r.uniform(.012,.024),5)
        else: c=ell_((px+x,py+y,z+.02),(r.uniform(.03,.055),)*3,(0,0,0),1,.3,r)
        col=(.62,.60,.55) if k>=.93 else pal[r.randrange(4)]; setm(c,'b2_chips',col,.95); bits.append(c)
    # a mound round each stem's foot
    b=join(bits,'chips'); OBJ.append(b)
def ell_(c,rr_,rot,sub,jit,r):
    from mathutils import Euler; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1)
    for v in bm.verts: v.co*=1+r.uniform(-jit,jit)
    me=bpy.data.meshes.new('c'); bm.to_mesh(me); bm.free(); me.transform(Matrix.Translation(c)@Euler(rot).to_matrix().to_4x4()@Matrix.Diagonal((*rr_,1))); return link(me,'c')
potsoil(6.5,.75,2.42,3.22,3.0,1); potsoil(153,26.6,2.42,3.6,3.4,2)
G1=colors(build()); OBJ+=list(G1.values()); G2=colors(build(153,26.6,False,9)); OBJ+=list(G2.values())
# ---- on the rim
bottle(46.4,.98,4.5,'b2_ceramicG',(.19,.34,.27),'b2_ink',(.05,.05,.05),1); bottle(49.3,.80,3.3,'b2_ceramicW',(.74,.66,.54),'b2_brass',(.62,.42,.17),2)
for x,y,z,c,s in((57.0,RD,RU,(.62,.30,.23),3),(59.3,RD+.05,RU,(.70,.60,.46),4),(58.15,RD,RU+1.92,(.36,.46,.44),5)): rolled(x,y,z,1.12,2.0,c,s,.12*(s-4))
brush(66.5,75.5,RU); candle(86,1.02,2.35); seasponge(80.5,RD,RU,1.25,3)
seasponge(114.6,RD,RU,1.05,8); jar(121.4,1.08,3.0,1); bottle(124.6,.62,2.7,'b2_amber',(.34,.11,.022),'b2_ink',(.05,.05,.05),.3); bottle(138.0,.95,4.1,'b2_ceramicB',(.16,.27,.40),'b2_chrome2',(.7,.7,.72),1.6)
caddy(26,32,-21); dish(95,100,-18); shelf(117,123,-18); drain(106,7,FLOOR+.02)
# towels: the cloth-simulated drapes, rebuilt finer, with loops standing up in their light
def old(nm):
    j=json.load(open(MOD+nm+'.json')); import base64; raw=base64.b64decode(j['buffers'][0]['uri'].split(',')[1]); 
    if 'zlib' in j['buffers'][0]['uri'][:40]: import zlib; raw=zlib.decompress(raw)
    out={}
    def acc(i):
        a=j['accessors'][i]; bv=j['bufferViews'][a['bufferView']]; n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; dt={5126:np.float32,5125:np.uint32,5123:np.uint16,5121:np.uint8,5122:np.int16,5120:np.int8}[a['componentType']]; o=bv.get('byteOffset',0)+a.get('byteOffset',0); st=bv.get('byteStride') or n*dt().itemsize
        x=np.stack([np.frombuffer(raw,dt,n,o+k*st) for k in range(a['count'])]) if st!=n*dt().itemsize else np.frombuffer(raw,dt,a['count']*n,o).reshape(-1,n); return x/{5123:65535,5121:255,5122:32767,5120:127}[a['componentType']] if a.get('normalized') else x
    for nd in j['nodes']:
        p=j['meshes'][nd['mesh']]['primitives'][0]; q=acc(p['attributes']['POSITION'])*np.array(nd.get('scale',[1,1,1]))+np.array(nd.get('translation',[0,0,0])); uv=acc(p['attributes']['TEXCOORD_0']) if 'TEXCOORD_0' in p['attributes'] else None
        out[nd['name']]=(np.c_[q[:,0],-q[:,2],q[:,1]],acc(p['indices']).reshape(-1,3).astype(int),uv)
    return out
q,t,uv=old('bth_towel')['towel_bar']; o=mesh('towel_bar',q,t.tolist(),uv); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.002); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); mod(o,'SMOOTH',factor=.5,iterations=4); smooth(o); setm(o,'b2_terry',(.58,.27,.20),.95); OBJ.append(o)
# the towel he climbs: hung over the steep end, hem in the water, deep soft folds, a flat woven band at each end
pt=[(XR+.07*(z-(FLOOR+RB))-.34,z) for z in np.linspace(-25.6,-15.95,60)]+[(XR+.07*8.6-.34+.75*(1-math.cos(a))+.02,-15.95+1.28*math.sin(a)) for a in np.linspace(.08,1.5,14)]+[(XR+.6+.45+x,-14.66) for x in np.linspace(.1,5.4,34)]; L_=[0]
for a,b in zip(pt,pt[1:]): L_.append(L_[-1]+math.dist(a,b))
rows=[]; uvs=[]
for side_ in(0,1):
    seq=range(len(pt)) if side_==0 else range(len(pt)-1,-1,-1)
    for i in seq:
        a=pt[max(0,i-1)]; b=pt[min(len(pt)-1,i+1)]; tx,tz=b[0]-a[0],b[1]-a[1]; q=math.hypot(tx,tz); nx,nz=-tz/q,tx/q; row=[]; s_=L_[i]/L_[-1]
        for k in range(61):
            u=-1+2*k/60; Wd=2.05*(1-.05*math.sin(s_*9)); fold=(.20*math.sin(u*7.5+s_*2.2+.6)+.10*math.sin(u*15+1.3-s_*3))*(1-.65*min(1,max(0,(s_-.62)/.1)))*(.55+.8*max(0,1-s_*2.2)); th=.20*(1-abs(u)**14)*(1 if .012<s_<.988 else .35)
            o_=.16+fold+(th if side_==0 else -th*.2); row.append(V((pt[i][0]+nx*o_, 2.75+u*Wd+.10*math.sin(s_*7),pt[i][1]+nz*o_+.05*fb((u*2,s_*6,0),2)))); uvs.append((k/60,s_))
        rows.append(row)
o=grid('towel_drape',rows+[rows[0]],False,uvs+uvs[:61]); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); smooth(o); setm(o,'b2_terry',(.74,.62,.46),.95)
paint(o,lambda c,n:(.60,.47,.32) if (-25.0<c.z<-24.2) else (.74,.62,.46)); OBJ.append(o)
for k in('bth_faucet',):
    for q,t,uv in old(k).values(): o=mesh(k,q,t.tolist()); smooth(o,40); setm(o,'b2_chrome',(.8,.8,.82),.1,1); OBJ.append(o)
tu=-15.85+6.5
for x in(118,130): o=lathe('tb',(0,0,0),rprof([(0,.0,0),(.62,.0,.04),(.55,.18,.05),(.24,.24,.04),(.22,1.1,.05),(0,1.12,0)],5),32); o.data.transform(Matrix.Translation((x,WALLD,tu))@Matrix.Rotation(math.pi/2,4,'X')); setm(o,'b2_chrome',(.8,.8,.82),.1,1); OBJ.append(o)
wire([(117.6,WALLD-.9,tu),(130.4,WALLD-.9,tu)],.18,K=16)
# the prints' frames only shade the wall here: the prints themselves are the game's, untouched
FR=[box('f1',(103,WALLD-.12,-.45),(8.36,.14,6.76),.05),box('f2',(49,WALLD-.12,-7.35),(4.26,.14,3.76),.05)]
for f in FR: setm(f,'b2_ink',(.03,.03,.03),.5)
BOATS=[]
# ---- light: morning sun through tall windows up and to the left, sky, the white room's own glow
def lamp(t,loc,rot,E,col,size=None,sy=None,ang=None):
    L=bpy.data.lights.new('L',t); L.energy=E; L.color=col
    if size: L.shape='RECTANGLE'; L.size=size; L.size_y=sy
    if ang: L.angle=ang
    o=link(L,'L'); o.location=loc; o.rotation_euler=rot; return o
sd=V((.46,.74,-.52)).normalized(); lamp('SUN',(0,-60,40),sd.to_track_quat('-Z','Y').to_euler(),5.4,(1.0,.74,.44),ang=.011)
lamp('AREA',(84,-34,14),V((0,.93,-.36)).to_track_quat('-Z','Y').to_euler(),36000,(.93,.95,.98),250,34); lamp('AREA',(84,6,40),(0,0,0),26000,(1.0,.95,.87),250,40)
# the window wall that shapes the sun: open panes, glazing bars, leaves outside. It blocks only the sun (it stands behind the sky lights)
yw=-46; panes=[]; bl=[]
def back(x,z,y=30): k=(y-yw)/sd.y; return x-sd.x*k, z-sd.z*k      # where the ray that lands at (x,z) on the wall comes through
holes=[]
for cx,cz,w,h in((3,-15,15,26),(26,-9,15,27),(70,-9,20,27),(118,-11,20,29),(158,-8,16,24)):
    a,b_=back(cx,cz); holes.append((a-w/2,a+w/2,b_-h/2,b_+h/2))
xs=sorted({-400,400,*[q for h in holes for q in h[:2]]}); zs=sorted({-200,300,*[q for h in holes for q in h[2:]]}); vs=[];fs=[]
for i in range(len(xs)-1):
    for j in range(len(zs)-1):
        mx,mz=(xs[i]+xs[i+1])/2,(zs[j]+zs[j+1])/2
        if any(h[0]<mx<h[1] and h[2]<mz<h[3] for h in holes): continue
        k=len(vs); vs+=[(xs[i],yw,zs[j]),(xs[i+1],yw,zs[j]),(xs[i+1],yw,zs[j+1]),(xs[i],yw,zs[j+1])]; fs.append((k,k+1,k+2,k+3))
mk=[mesh('mask',vs,fs,smooth=False)]
for a,b_,c,d in holes:
    for q in(1/3,2/3): mk.append(box('m',(a+(b_-a)*q,yw,(c+d)/2),(.55,.1,(d-c)/2),0))
    for q in(.25,.5,.75): mk.append(box('m',((a+b_)/2,yw,c+(d-c)*q),((b_-a)/2,.1,.55),0))
r=random.Random(4)
for a,b_,c,d in holes[1:]:
    for i in range(16):
        x,z=r.uniform(a,b_),d-abs(r.gauss(0,.32))*(d-c); an=r.uniform(0,6.3); L=r.uniform(1.6,3.2); q=[V((x,yw-1,z))+V((math.cos(an+s)*L*m,0,math.sin(an+s)*L*m)) for s,m in((0,0),(.35,.5),(0,1),(-.35,.5))]; mk.append(mesh('lf',q,[(0,1,2,3)],smooth=False))
MASK=join(mk,'mask'); setm(MASK,'mask',(.5,.5,.5)); MASK.visible_camera=False; MASK.visible_glossy=False; MASK.visible_diffuse=False
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.80,.88,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.18
sc.render.engine='CYCLES'; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'; sc.cycles.max_bounces=5; sc.cycles.sample_clamp_indirect=6
print('verts',sum(len(o.data.vertices) for o in OBJ)); bpy.ops.wm.save_as_mainfile(filepath=W+'scene.blend')
if 'corner' in sys.argv:   # the pot and the tub's outside, and the far end
    cam=bpy.data.cameras.new('c'); cam.lens_unit='FOV'; cam.angle=math.radians(44); co=link(cam,'c'); sc.camera=co; sc.render.resolution_x=390; sc.render.resolution_y=700; sc.cycles.samples=28
    for i,(x,z,dz,R_) in enumerate(((6.5,-28,4.2,13),(12.5,-29,2.5,22),(13.5,-22,1.5,24),(152.5,-20,1.5,24))):
        co.location=(x,-R_,z+dz); co.rotation_euler=(V((x,0,z))-V(co.location)).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=W+f'c{i}.png'; bpy.ops.render.render(write_still=True)
    sys.exit()
if QUICK:
    cd=bpy.data.cameras.new('c'); cd.lens=50; co=link(cd,'c'); sc.camera=co; sc.cycles.samples=20; sc.render.resolution_x=390; sc.render.resolution_y=700
    for i,(x,z) in enumerate(((6,-9),(9,-22),(13,-27),(20,-22),(66,-22),(149,-20))):
        p=V((x,-34,z+5.5)); q=V((x,0,z+2.2)); co.location=p; co.rotation_euler=(q-p).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=W+f'q{i}.png'; bpy.ops.render.render(write_still=True)
