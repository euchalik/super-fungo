# the duck, sponges, soap, foam and letters -> b2/toys.npy. The boats and their bear are Eric's as they are: not here.
exec(open('/home/claude/super-fungo/tools/bath2/lib.py').read()); import base64,time
from scipy.spatial import cKDTree
OLD=json.load(open(W+'toys_old.json')); PARTS=[]; sc=fresh(); ONLY=sys.argv[-1] if sys.argv[-1] in('duck','sponge','soap','foam','letters') else None
def oldg(p):
    f=lambda k,t:np.frombuffer(base64.b64decode(p[k]),t); q=f('pos',np.int16).reshape(-1,3).astype(float); return (q+32768)*np.array(p['sc'])+np.array(p['mn']),f('idx',np.uint16 if p['n']<65536 else np.uint32).reshape(-1,3).astype(int)
def ell(c,r,rot=(0,0,0),sub=4):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1); me=bpy.data.meshes.new('e'); bm.to_mesh(me); bm.free(); from mathutils import Euler; me.transform(Matrix.Translation(c)@Euler(rot).to_matrix().to_4x4()@Matrix.Diagonal((*r,1))); return smooth(link(me,'e'))
def fuse(os,vx,it,f=.5): o=join(os,'f'); mod(o,'REMESH',mode='VOXEL',voxel_size=vx); mod(o,'SMOOTH',factor=f,iterations=it); return smooth(o)
def vao(o,dist,n=48,k=.8):
    P=[v.co.copy() for v in o.data.vertices]; N=[v.normal.copy() for v in o.data.vertices]; bv=BVHTree.FromPolygons(P,[tuple(p.vertices) for p in o.data.polygons]); rg=np.random.default_rng(2); D=rg.normal(size=(n,3)); D/=np.linalg.norm(D,axis=1,keepdims=True); D=[V(d) for d in D]; A=np.ones(len(P))
    for i,(p,m) in enumerate(zip(P,N)):
        h=c=0
        for d in D:
            w=d.dot(m)
            if w<.12: continue
            c+=w; r=bv.ray_cast(p+m*.012,d,dist)
            if r[0] is not None: h+=w*(1-r[3]/dist)**.6
        A[i]=1-k*h/max(c,1e-6)
    return A
def out(o,name,col=None,ao=None,uv=None):
    o.data.calc_loop_triangles(); N=len(o.data.vertices); P=np.zeros(N*3); o.data.vertices.foreach_get('co',P); P=P.reshape(-1,3); Q=np.zeros(N*3); o.data.vertices.foreach_get('normal',Q); Q=Q.reshape(-1,3); T=np.zeros(len(o.data.loop_triangles)*3,int); o.data.loop_triangles.foreach_get('vertices',T); f=lambda A:np.c_[A[:,0],A[:,2],-A[:,1]]
    PARTS.append(dict(name=name,mat=name,pos=f(P),nrm=f(Q),col=np.c_[np.ones((N,3)) if col is None else col,np.ones(N) if ao is None else ao],idx=T.reshape(-1,3),uv=uv,double=False)); print(name,N,len(T)//3,'z',P[:,2].min().round(2),P[:,2].max().round(2),flush=True)
def dec(o,n): mod(o,'DECIMATE',ratio=min(1,n/ (len(o.data.polygons)*2))); return smooth(o)
if ONLY in(None,'duck'):
  for hw in(2.0,2.1,2.4,2.8):
    D=OLD[f'duck_{hw:.2f}']; rh=D['rh']; P,T=oldg(D['body']); B=mesh('d',P,T.tolist()); hd=np.array([e['p'] for e in D['eyes']]).mean(0); xm,xM=P[:,0].min(),P[:,0].max(); hb=P[P[:,2]<-.55]; ymid=(hb[:,1].min()+hb[:,1].max())/2; bw=(hb[:,1].max()-hb[:,1].min())/2; zmin=P[:,2].min(); q=P[P[:,2]>.35]; hc=V(((q[:,0].min()+q[:,0].max())/2,(q[:,1].min()+q[:,1].max())/2,q[:,2].max()-rh)); fw=V((np.array([e['p'] for e in D['eyes']]).mean(0)-np.array(hc))*np.array([1,1,0])).normalized()
    ex=[B]; s=hw/2.1
    for sg in(-1,1):   # folded wings, three feathers stepping back to a point that lifts clear of the side
        for j,(dx,dz,L,h) in enumerate(((.10,-.78,1.15,.50),(-.32,-.70,1.02,.40),(-.72,-.60,.86,.31))): ex.append(ell((dx*s,ymid+sg*(bw*.90-.02*j),dz-.06*j*0),(L*s,.21+.025*j,h*s**.5),(0,.20+.09*j,sg*(.10+.05*j))))
    for j in range(3): ex.append(ell((xm+(.42-.10*abs(j-1))*s,ymid+(j-1)*.26*s,-.36+.06*(j==1)),(.62*s,.17*s,.15*s),(0,.62+.12*(j==1),(j-1)*-.30)))   # tail feathers
    for sg in(-1,1): ex.append(ell(hc+fw*rh*.62+fw.cross(V((0,0,1)))*sg*rh*.44+V((0,0,-rh*.26)),(rh*.34,rh*.34,rh*.29)))   # cheeks
    for j,(a,l) in enumerate(((.0,.34),(.5,.24),(-.45,.22))): ex.append(tube('h',spline([hc+V((0,0,rh*.93)),hc+V((0,0,rh*(1.0+l*.5)))-fw*rh*.04,hc+V((0,0,rh*(1.0+l)))-fw*rh*(.20+l*.4)+V((0,a*rh*.4,0))],10),lambda t:rh*(.105*(1-t)**.6+.025),12))   # a tuft on its head
    o=fuse(ex,.055*s,5); 
    for v in o.data.vertices:   # his path along its back stays the game's own line
        x,y,z=v.co
        if abs(x)<=hw+.05 and abs(y)<.62 and -.75<z<.10: w=min(1,max(0,(.62-abs(y))/.20)); t=-.30*(x/hw)**2-.005; v.co.z=z+(t-z)*w if v.normal.z>.35 else z
        elif abs(x)<=hw+.05 and y<-.55 and -.30*(x/hw)**2-.005<z<.1: v.co.z=-.30*(x/hw)**2-.005
        if z>.06 and y<.60: v.co.y=.60-(.60-y)*.45
    mod(o,'SMOOTH',factor=.25,iterations=1); dec(o,15000); A=vao(o,1.1*s); P=np.array([v.co[:] for v in o.data.vertices]); C=np.ones((len(P),3))
    for sg in(-1,1):   # a breath of orange on its cheeks
        c=np.array(hc+fw*rh*.80+fw.cross(V((0,0,1)))*sg*rh*.64+V((0,0,-rh*.30))); d=np.linalg.norm(P-c,axis=1)/(rh*.36); C-=np.clip(1-d*d,0,1)[:,None]*np.array([0,.34,.42])
    out(o,f'duck_{hw:.2f}',C,A)
    # the bill: two lips, the upper one broad and turned up at its end, nostrils pressed in, a dark seam of a smile
    u=V((0,0,1)); sdv=fw.cross(u); c0=hc+fw*rh*.80+u*(-rh*.16); 
    def lip(up):
        rows=[]; n=22; K=28
        for i in range(n+1):
            t=i/n; w=rh*(.40+.20*math.sin(min(1,t*1.15)*math.pi*.62))*(1 if t<.72 else math.sqrt(max(0,1-((t-.72)/.28)**2))); h=rh*(.25 if up else .14)*(1-.62*t)*(1 if t<.80 else math.sqrt(max(0,1-((t-.80)/.20)**2)))+.004; cz=(u*rh*((.05*(1-t)+.22*max(0,t-.45)**1.6) if up else (-.17-.02*t+.05*t*t))); p=c0+fw*rh*(.98 if up else .80)*t+cz
            rows.append([p+sdv*w*math.copysign(abs(math.cos(a))**.8,math.cos(a))+u*h*(math.sin(a) if (math.sin(a)>0)==up else .22*math.sin(a))-u*(.10*rh*(abs(math.cos(a))**3)*(1-t)*(1 if up else .4)) for a in [k/K*2*math.pi for k in range(K)]])
        return grid('lip',rows,True,None,True)
    b=join([lip(True),lip(False)],'bill'); mod(b,'SUBSURF',levels=1); bm=bmesh.new(); bm.from_mesh(b.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(b.data); bm.free()
    for v in b.data.vertices:
        for sg in(-1,1):
            q=c0+fw*rh*.30+sdv*sg*rh*.17+u*rh*.27; d=((v.co-q).dot(fw)/(rh*.10))**2+((v.co-q).dot(sdv)/(rh*.055))**2
            if d<1 and v.normal.z>.3: v.co-=u*rh*.07*(1-d)
    smooth(b); out(b,f'bill_{hw:.2f}',None,vao(b,.5*rh))
if ONLY in(None,'sponge'):
  for hw,sd in((2.6,1),(1.6,2),(1.5,3),(.75,4)):
    H=.80; r=random.Random(sd); st=.052 if hw>2 else .048; o=box('s',(0,0,-H),(hw,1.15,H),.0,1,0); mod(o,'REMESH',mode='VOXEL',voxel_size=st); mod(o,'SMOOTH',factor=.5,iterations=34); smooth(o); pits=[]
    P=np.array([v.co[:] for v in o.data.vertices]); N=np.array([v.normal[:] for v in o.data.vertices]); area=2*(2*hw*2.3+2*hw*1.6+2.3*1.6)
    for i in range(int(area*15.0)):
        k=r.randrange(len(P)); R=.045+.105*r.random()**2.6; pits.append((P[k],R,r.uniform(.6,1.25),r.uniform(0,3.14)))
    tr=cKDTree(P); dp=np.zeros(len(P))
    for c,R,e,a in pits:
        ix=tr.query_ball_point(c,R*1.3); 
        if not ix: continue
        q=P[ix]-c; n=N[tr.query(c)[1]]; q-=np.outer(q@n,n); ax=np.cross(n,[.3,.5,.8]); ax/=np.linalg.norm(ax); ay=np.cross(n,ax); u=q@ax*math.cos(a)+q@ay*math.sin(a); w=-q@ax*math.sin(a)+q@ay*math.cos(a); d=np.sqrt((u/e)**2+(w*e)**2)/R; dp[ix]=np.maximum(dp[ix],np.where(d<1,R*1.15*np.sqrt(np.clip(1-d*d,0,1)),0))
    top=(N[:,2]>.6)&(np.abs(P[:,1])<.42)&(np.abs(P[:,0])<hw); W_=np.array([.055*fb((x*1.1+sd,y*1.1,z*1.1),2)+.012*fb((x*5,y*5,z*5),2) for x,y,z in P]); W_[top]=np.minimum(W_[top],0)
    Q=P+N*(W_-dp)[:,None]; Q[:,2]=np.minimum(Q[:,2],0); o.data.vertices.foreach_set('co',Q.ravel()); o.data.update(); A=np.clip(1-dp/.17*.85,.18,1)*np.clip(.55+.45*(P[:,2]+1.6)/1.0,.6,1); smooth(o); out(o,f'sponge_{hw:.2f}',None,A)
if ONLY in(None,'soap'):
    hw=1.4; o=box('so',(0,0,-.45),(hw,.84,.45),0); mod(o,'SUBSURF',levels=5); 
    for v in o.data.vertices:
        x,y,z=v.co; 
    # a pebble of soap: pillowed, worn, its top level where he stands
    P=np.array([v.co[:] for v in o.data.vertices]); bpy.data.objects.remove(o); rows=[]; NV,NK=46,112; ex_=2.7
    for i in range(NV+1):
        f=-math.pi/2+math.pi*i/NV; cz=math.copysign(abs(math.sin(f))**(.62),math.sin(f)); rr=abs(math.cos(f))**.42
        rows.append([V((hw*rr*math.copysign(abs(math.cos(a))**(2/ex_),math.cos(a)),.84*rr*math.copysign(abs(math.sin(a))**(2/ex_),math.sin(a)),-.45+.45*cz)) for a in [k/NK*2*math.pi for k in range(NK)]])
    o=grid('so',rows,True); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-3); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); mod(o,'REMESH',mode='VOXEL',voxel_size=.028); mod(o,'SMOOTH',factor=.5,iterations=6)
    t=bpy.data.curves.new('t','FONT'); t.body='FUNGO'; t.size=.86; t.extrude=.06; t.bevel_depth=.02; t.align_x='CENTER'; t.align_y='CENTER'; to=link(t,'t'); act(to); bpy.ops.object.convert(target='MESH'); to=bpy.context.object; tv=[v.co.copy() for v in to.data.vertices]; tb=BVHTree.FromPolygons(tv,[tuple(p.vertices) for p in to.data.polygons]); tt=cKDTree(np.array(tv)[:,:2]); A=np.ones(len(o.data.vertices))
    for i,v in enumerate(o.data.vertices):
        x,y,z=v.co; m=((abs(x)/hw)**2.7+(abs(y)/.84)**2.7)**(1/2.7)
        if v.normal.z>.8:
            g=math.exp(-((m-.80)/.030)**2); hit=tb.ray_cast(V((x,y,1)),V((0,0,-1)))[0] is not None; dd=.045*g+(.050 if hit else 0); v.co.z=min(z,-.0)-dd; A[i]=1-.42*g-(.34 if hit else 0)
        if v.normal.z<.6 : v.co+=v.normal*.012*fb((x*2,y*2,z*2),2)
    mod(o,'SMOOTH',factor=.5,iterations=2); smooth(o); bpy.data.objects.remove(to); n0=len(A); out(o,'soap',None,A)
def heap(sd,hw,wd,n,flat):
    r=random.Random(sd); os_=[]
    for j in range(n):
        x=(r.random()*2-1)*hw*.92; tp=(-.32*(x/hw)**2) if flat else .10*(1-(x/hw)**2); R=r.uniform(.20,.40); y=(r.random()*2-1)*wd*(1-.4*(x/hw)**2); low=j%3==0; z=(-.55-r.random()*.35) if low else tp-R*r.uniform(.9,1.25)-.10*(abs(y)/wd)**2; os_.append(ell((x,y,z),(R*r.uniform(1,1.25),R,R*r.uniform(.8,1)),(0,0,0),3))
    o=fuse(os_,.055,4); 
    for v in o.data.vertices:
        d=v.normal*(.030*noise.voronoi(v.co*3.6)[0][0]-.012+.020*fb(v.co*2.2,2)); v.co+=d
        if flat: v.co.z=min(v.co.z,-.32*(v.co.x/hw)**2+.02)
    return smooth(o)
if ONLY in(None,'foam'):
    o=heap(3,1.5,.85,70,True); dec(o,13000); out(o,'foam',None,vao(o,.5))
    for i in range(4): o=heap(20+i,[1.0,.7,1.3,.5][i],[.7,.5,.6,.45][i],[24,16,30,11][i],False); dec(o,2600); out(o,f'suds{i}',None,vao(o,.4))
if ONLY in(None,'letters'):
    for k,p in OLD.items():
        if not k.startswith('foam_'): continue
        P,T=oldg(p); o=mesh('g',P,T.tolist()); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); bm.to_mesh(o.data); bm.free(); t0=o.data.vertices; S=BVHTree.FromPolygons([v.co.copy() for v in t0],[tuple(q.vertices) for q in o.data.polygons]); mod(o,'REMESH',mode='VOXEL',voxel_size=.045); mod(o,'SMOOTH',factor=.5,iterations=9)
        for v in o.data.vertices:   # back out to the old outline, so what he walks on is where it was
            h=S.find_nearest(v.co); d=(h[0]-v.co).length
            if d<.12: v.co+=(h[0]-v.co)*.72
        mod(o,'SMOOTH',factor=.4,iterations=3); dec(o,5200); out(o,k,None,vao(o,.6,32))
f=W+'toys.npy'; prev={} if ONLY is None or not os.path.exists(f) else {p['name']:p for p in np.load(f,allow_pickle=True)}; prev.update({p['name']:p for p in PARTS}); np.save(f,np.array(list(prev.values()),dtype=object),allow_pickle=True); print('saved',len(prev))
