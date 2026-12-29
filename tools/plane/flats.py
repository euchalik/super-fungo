# flats.py : (v1252, Eric's boss: "Jump on each foot 3 times and then she put her shoes back on") Monica's red leather ballet flats, grown round her own bare foot so they fit it:
# a smooth last over the foot, a wall from the sole to a low top line, open over the instep, lined, piped, with a stitched sole and a flat bow. -> work/legs/flat.npy
exec(open('/home/claude/super-fungo/tools/plane/plib.py').read()); fresh()
from skimage.measure import marching_cubes
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf
from mathutils.bvhtree import BVHTree
B=np.load('/home/claude/work/legs/bare2.npy',allow_pickle=True)[0]; q=B['pos']; Pv=np.c_[q[:,0],-q[:,2],q[:,1]]; F=B['idx']      # x, y back from the toe, z up
T=BVHTree.FromPolygons([V(p) for p in Pv],[tuple(map(int,f)) for f in F]); h=.05; lo=np.array([-2.6,-2.0,-1.6]); n=(np.array([6.4,11.0,5.8])/h).astype(int)
ins=np.zeros(n,bool)      # inside the foot: crossings along x
for j in range(n[1]):
    for k in range(n[2]):
        y,z=lo[1]+j*h,lo[2]+k*h
        if not(-.02<y<7.9 and -.02<z<3.6): continue
        o=V((-6,y+1e-4,z+1e-4)); X=[]
        while len(X)<24:
            r=T.ray_cast(o,V((1,0,0)))
            if r[0] is None: break
            X.append(r[0].x); o=r[0]+V((1e-4,0,0))
        X=sorted(X)
        for a,b in zip(X[::2],X[1::2]): ins[max(0,int((a-lo[0])/h)):int((b-lo[0])/h)+1,j,k]=True
print('inside',ins.sum()*h**3)
d=(edt(~ins)-edt(ins))*h; c=d<.42; d2=(edt(c)-edt(~c))*h-.42      # closed over the gaps between the toes; d2>0 inside
c=d<1.05; dt_=(edt(c)-edt(~c))*h-1.05; wy=np.clip((3.4-(lo[1]+np.arange(n[1])*h))/1.8,0,1)[None,:,None]; d2=np.maximum(d2,dt_*wy+d2*(1-wy)); last=gf(d2,(4,4,3)); y=lo[1]+np.arange(n[1])*h; z=lo[2]+np.arange(n[2])*h; Y=y[None,:,None]; Z=z[None,None,:]; X=(lo[0]+np.arange(n[0])*h)[:,None,None]
top=np.interp(y,[-.5,1.55,1.9,2.3,3.0,4.2,5.6,6.6,7.4,8.4],[9,9,2.0,1.28,1.08,.98,1.12,1.5,1.92,2.02])[None,:,None]      # the top line: a round throat over the toes, low at the arch, high at the heel
xm=np.interp(y,[0,2,4,7],[.45,.56,.6,.35])[None,:,None]; thr=(X-xm)**2/.95**2+np.clip(Y-2.95,-9,0)**2/1.25**2
outer=last+.17; inner=last+.055; wall=np.minimum(outer,-inner); keep=top-Z; ton=np.minimum(np.maximum(-.35*(1-thr),0),1) # inside the throat's ellipse: open above .9
opn=np.where((thr<1)|(Y>2.95),(1.0 if 0 else top-Z),9.0); wall=np.minimum(wall,gf(np.minimum(opn,.6),1.2)); wall=np.minimum(wall,Z+.02)
def mc(f): v,fc,nn,_=marching_cubes(np.pad(f,1,constant_values=-1),0,spacing=(h,h,h)); return v+lo-h,fc[:,::-1]
parts=[]
def obj(nm,f,col,tris):
    v,fc=mc(f); o=mesh(nm,[tuple(p) for p in v],[tuple(map(int,t)) for t in fc]); mod(o,'SMOOTH',factor=.5,iterations=6); mod(o,'DECIMATE',ratio=min(1,tris/len(o.data.polygons))); smooth(o); o['c']=col; parts.append(o); print(nm,len(o.data.polygons)); return o
RED=(196,22,38); obj('upper',wall,RED,5200)
foot2=gf(np.where((outer>-.03).any(2)[:,:,None],1.,-1.)[:,:,0],1.6)      # the plan of the sole
pl=foot2[:,:,None]*.35; sole=np.minimum(np.minimum(pl,.16-Z),Z+.0); obj('sole',sole,(52,34,28),1300); heel=np.minimum(np.minimum(pl-.04,.24-Z),np.minimum(Z,Y-5.6)); obj('heel',heel,(38,25,22),500)
# piping along the top line, a flat bow at the throat
up=parts[0]; BU=BVHTree.FromObject(up,bpy.context.evaluated_depsgraph_get())
e=[]; 
for a in np.linspace(0,2*np.pi,120,endpoint=False):      # the rim: from outside inward, the highest point of the wall in each direction round the opening
    cx,cy=.52,4.9; best=None
    for r in np.linspace(.3,3.8,120):
        x_,y_=cx+math.sin(a)*r*.62,cy-math.cos(a)*r; hit=BU.ray_cast(V((x_,y_,4)),V((0,0,-1)))[0]
        if hit and hit.z>.55: best=hit; break
    if best: e.append(best)
e=[(e[i-1]+e[i]+e[(i+1)%len(e)])/3 for i in range(len(e))]; e=[(e[i-2]+e[i-1]+e[i]+e[(i+1)%len(e)]+e[(i+2)%len(e)])/5 for i in range(len(e))]
o=tube('pipe',[p+V((0,0,.02)) for p in e+[e[0]]],lambda t:.075,6); smooth(o); o['c']=(120,10,24); parts.append(o)
i0=min(range(len(e)),key=lambda i:e[i].y); b=e[i0]+V((0,-.16,.05)); print('bow at',b)
for sg in (-1,1):
    lp_=[b,b+V((sg*.34,-.10,.14)),b+V((sg*.62,-.06,.06)),b+V((sg*.60,.06,-.02)),b+V((sg*.30,.04,.0)),b]; cv=[]
    for i in range(len(lp_)-1):
        for t in np.linspace(0,1,6,endpoint=False): p0,p1,p2,p3=lp_[max(0,i-1)],lp_[i],lp_[i+1],lp_[min(len(lp_)-1,i+2)]; cv.append(.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    o=tube('bow',cv,lambda t:.085,8); smooth(o); o['c']=(150,14,28); parts.append(o)
    o=tube('tail',[b,b+V((sg*.18,-.22,-.03)),b+V((sg*.30,-.46,-.12))],lambda t:.07*(1-.2*t),6); smooth(o); o['c']=(150,14,28); parts.append(o)
o=box('knot',tuple(b+V((0,0,.05))),(.13,.10,.09),.05,2); smooth(o); o['c']=(130,12,26); parts.append(o)
# light from above and the front, taken into the points; the lining is cream
dg=bpy.context.evaluated_depsgraph_get(); allv=[];allf=[]; out=[]
for o in parts:
    m=o.evaluated_get(dg).to_mesh(); base=len(allv); allv+=[o.matrix_world@v.co for v in m.vertices]; allf+=[[base+i for i in p.vertices] for p in m.polygons]
TA=BVHTree.FromPolygons(allv,allf); rg=np.random.default_rng(1); D=rg.normal(size=(72,3)); D/=np.linalg.norm(D,axis=1)[:,None]; TF=T
PP=[];NN=[];CC=[];II=[]; nb=0
lastd=lambda p: last[tuple(np.clip(((np.array(p)-lo)/h).astype(int),0,n-1))]
for o in parts:
    m=o.evaluated_get(dg).to_mesh(); m.calc_loop_triangles(); col=np.array(lin(o['c'])); cr=np.array(lin((226,196,160)))
    for v in m.vertices:
        p=o.matrix_world@v.co; nn=(o.matrix_world.to_3x3()@v.normal).normalized(); s=0; w=0
        for q_ in D:
            q_=V(q_); q_=q_ if q_.dot(nn)>0 else -q_; k=q_.dot(nn)*(.35+.65*max(0,q_.z*.75-q_.y*.35+.25)); w+=q_.dot(nn)
            if q_.z<-.02 and p.z+q_.z*3<0: s+=k*.12; continue
            if TA.ray_cast(p+nn*.02,q_,4)[0] is None: s+=k
        L=min(1,.10+1.35*s/max(w,1e-6)); c=col
        if o.name.startswith('upper') and lastd(p)>-.11 and p.z>.1: c=cr
        PP.append((p.x,p.z,-p.y)); NN.append((nn.x,nn.z,-nn.y)); CC.append((*[min(1,c[i]*L*.80)**(1/2.2) for i in range(3)],1))
    II+=[[nb+i for i in t.vertices] for t in m.loop_triangles]; nb+=len(m.vertices)
np.save('/home/claude/work/legs/flat.npy',np.array([dict(name='flat-shoe',mat='flat-shoe',pos=np.array(PP,np.float32),nrm=np.array(NN,np.float32),col=np.array(CC,np.float32),idx=np.array(II,int),uv=None,double=False)],object),allow_pickle=True); print('tris',len(II),'box',np.array(PP).min(0),np.array(PP).max(0))
if 'look' in sys.argv:
    for o in parts: sm(o,o.name,tuple(o['c']),.35)
    ft=mesh('foot',[tuple(p) for p in Pv],[tuple(map(int,f)) for f in F]); smooth(ft); sm(ft,'skin',(226,178,150),.5); g=box('g',(0,4,-.25),(30,30,.25),0); sm(g,'g',(60,70,130),.9)
    a=bpy.data.lights.new('s','AREA'); a.energy=2600; a.size=9; ao=bpy.data.objects.new('s',a); bpy.context.scene.collection.objects.link(ao); ao.location=(-7,-9,12); ao.rotation_euler=(V((0,3,0))-ao.location).to_track_quat('-Z','Y').to_euler()
    preview('/tmp/fl1.jpg',(-1,-13,5),(.3,3,1.2),(620,560),32,50,0); ft.hide_render=True; preview('/tmp/fl2.jpg',(-9,-6,8),(.3,3.5,.8),(620,560),32,50,0)
    import cv2; cv2.imwrite('/tmp/fl.jpg',np.hstack([cv2.imread('/tmp/fl1.jpg'),cv2.imread('/tmp/fl2.jpg')]))
