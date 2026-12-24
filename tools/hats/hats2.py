"""(v1202) Holiday hats, v2 (Eric: "Not just Santa hats multiple types of colorful etc"). Five styles built in Blender in a shared hat
space (base centred at the origin, y up, brim radius ~0.14 model units): santa, elf, beanie, antlers, bow. Each piece set is fused
(voxel remesh + smooth + decimate, no tube joints). Per vertex: a region (0 main, 1 fur/cuff, 2 pompom/bell, 3 accent, 4 stripe B)
and a fold shade, so the game colours each critter's hat from a palette: many colours from five shapes."""
import bpy, bmesh, numpy as np, math, json
exec(open('/home/claude/hats/hats.py').read().split("OUT={}")[0])
rng=np.random.default_rng(3); OUT={}
def save(name,o,regfn):
    V,N,F=grab(o); reg,sh=regfn(V)
    OUT[name]=dict(n=len(V), pos=[round(float(x),4) for x in V.ravel()], nrm=[round(float(x),3) for x in N.ravel()], idx=[int(x) for x in F.ravel()],
                   reg=[int(x) for x in reg], sh=[round(float(x),2) for x in sh])
def tor(V,R,y,): return np.hypot(np.hypot(V[:,0],V[:,2])-R, V[:,1]-y)
def pieces(name,parts):
    """parts: list of (object, region, shadefn). Pieces stay separate (a fur trim sits on a brim, a pompom on a tip, as real ones do)."""
    Vs=[];Ns=[];Fs=[];Rs=[];Ss=[]; o0=0
    for ob,rg,shf in parts:
        V,N,F=grab(ob); Vs.append(V); Ns.append(N); Fs.append(F+o0); Rs.append(rg(V) if callable(rg) else np.full(len(V),rg)); Ss.append(shf(V)); o0+=len(V)
    V=np.vstack(Vs); N=np.vstack(Ns); F=np.vstack(Fs); reg=np.concatenate(Rs); sh=np.concatenate(Ss)
    OUT[name]=dict(n=len(V), pos=[round(float(x),4) for x in V.ravel()], nrm=[round(float(x),3) for x in N.ravel()], idx=[int(x) for x in F.ravel()], reg=[int(x) for x in reg], sh=[round(float(x),2) for x in sh])
def smooth_obj(V,F,name,it=2):
    o=mesh_obj(V,F,name); m=o.modifiers.new('s','SUBSURF'); m.levels=1; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='s'); return o
def furry(o,amt=0.006,sc=55):
    fluff(o,amt,sc); return o
one=lambda V: np.ones(len(V))
# SANTA: felt cone flopping over, a fur trim on the brim, a fur pompom on the tip
clear(); sp=[]; rr=[]
for t in np.linspace(0,1,30):
    x=-0.10*math.sin(min(1,t*1.4)*math.pi/2)**2-0.13*max(0,t-0.55)/0.45; y=0.30*math.sin(min(t,0.75)/0.75*math.pi/2)-0.10*max(0,t-0.7)/0.3
    sp.append((x,y,0)); rr.append(0.142*(1-t)**0.85+0.012)
V,F=loft(sp,rr,24,wob=0.04); tip=np.array(sp[-1])+np.array([-0.01,-0.02,0])
body=smooth_obj(V,F,'b'); trim=furry(torus((0,0.012,0),0.148,0.042,'t')); pom=furry(sphere(tip,0.056,'p',seg=24),0.008)
pieces('santa',[(body,0,lambda V:0.88+0.12*np.sin(V[:,1]*40+V[:,0]*25)),(trim,1,lambda V:0.9+0.1*np.sin(V[:,0]*60)*np.sin(V[:,2]*60)),(pom,2,lambda V:0.9+0.1*np.sin(V[:,1]*80))])
# ELF: tall, its tip curling back, a bell on the tip, a cuff of points
clear(); sp=[]; rr=[]
for t in np.linspace(0,1,34):
    ang=max(0,t-0.45)/0.55*2.4; x=-0.02*t-0.10*(1-math.cos(ang))*(t>0.45); y=0.36*min(t,0.6)/0.6+0.07*math.sin(ang)*(t>0.45)
    sp.append((x,y,0)); rr.append(0.122*(1-t)+0.010)
V,F=loft(sp,rr,22); bel=np.array(sp[-1])+np.array([0,-0.035,0])
body=smooth_obj(V,F,'b')
# the cuff: a band whose lower edge is cut into points (rings of a short loft, the bottom ring scalloped)
cs=[]; cv=[]; ns=48
for i,y in enumerate(np.linspace(-0.035,0.05,6)):
    for j in range(ns):
        th=2*math.pi*j/ns; r=0.132+0.006*math.sin(th*3); yy=y
        if i==0: yy=y+0.03*(0.5+0.5*math.cos(th*8))      # the points
        cs.append((r*math.cos(th),yy,r*math.sin(th)))
CF=[]
for i in range(5):
    for j in range(ns): a_=i*ns+j; b_=i*ns+(j+1)%ns; CF.append((a_,b_,b_+ns,a_+ns))
cuff=mesh_obj(cs,CF,'cuff'); m=cuff.modifiers.new('so','SOLIDIFY'); m.thickness=0.02; bpy.context.view_layer.objects.active=cuff; bpy.ops.object.modifier_apply(modifier='so')
bell=sphere(bel,0.04,'bell',seg=22)
pieces('elf',[(body,0,lambda V:0.9+0.1*np.sin(V[:,1]*30)),(cuff,lambda V:np.where(np.sin(np.arctan2(V[:,2],V[:,0])*8)>0,3,1),lambda V:np.ones(len(V))),(bell,2,lambda V:0.75+0.25*np.clip(V[:,1]-bel[1]+0.04,0,0.08)/0.08)])
# BEANIE: a knit dome in stripes, a ribbed cuff, a big pompom
clear(); sp=[]; rr=[]
for t in np.linspace(0,1,40):
    a=t*math.pi/2; sp.append((0,0.04+0.17*math.sin(a),0)); rr.append(max(0.010,0.15*math.cos(a)*1.02))
V,F=loft(sp,rr,40); pt=np.array([0,0.255,0])
dome=mesh_obj(V,F,'d'); cuffb=torus((0,0.035,0),0.152,0.042,'c'); pom=furry(sphere(pt,0.07,'p',seg=24),0.01,45)
pieces('beanie',[(dome,lambda V:np.where(np.floor((V[:,1]-0.07)/0.04)%2==1,4,0),lambda V:0.9+0.1*np.cos(np.arctan2(V[:,2],V[:,0])*40)),
  (cuffb,1,lambda V:0.86+0.14*np.cos(np.arctan2(V[:,2],V[:,0])*28)),(pom,2,lambda V:0.9+0.1*np.sin(V[:,0]*90))])
# ANTLERS on a headband
clear(); objs=[]; band=[]
for t in np.linspace(-1,1,25): a=t*1.25; band.append((0.0,0.07*math.cos(a)-0.07,0.16*math.sin(a)))
V,F=loft(band,[0.022]*len(band),14); objs.append(mesh_obj(V,F,'band'))
for sg in (-1,1):
    z0=0.16*math.sin(0.85)*sg; base=np.array([0.0,0.04,z0])
    main=[base+np.array([-0.02*t,0.30*t,0.07*sg*t+0.03*sg*t*t]) for t in np.linspace(0,1,14)]
    V,F=loft(main,[0.030*(1-0.55*t)+0.008 for t in np.linspace(0,1,14)],14); objs.append(mesh_obj(V,F,'a'))
    for (k,dx,dy,dz,L) in [(0.45,0.10,0.07,0.02,1.0),(0.72,0.07,0.06,0.01,0.8),(0.6,-0.07,0.05,0.03,0.6)]:
        p0=main[int(k*13)]; tine=[p0+np.array([dx,dy,dz*sg])*L*t for t in np.linspace(0,1,9)]
        V,F=loft(tine,[0.02*(1-0.5*t)+0.006 for t in np.linspace(0,1,9)],12); objs.append(mesh_obj(V,F,'t'))
o=fuse(objs,0.006,5,0.25,'antlers')
save('antlers',o,lambda V:(np.where((V[:,1]<0.03)&(np.abs(V[:,2])<0.2),3,0), 0.85+0.15*np.clip(V[:,1]/0.3,0,1)))
# BOW: a big gift bow with two loops, a knot and two tails
clear(); objs=[]
for sg in (-1,1):
    loop=[(0.0,0.07+0.15*math.sin(a)*0.75, sg*(0.025+0.19*(1-math.cos(a))*0.6)) for a in np.linspace(0,2*math.pi,30)]
    loop=[(0.03*math.sin(i/29*2*math.pi),y,z) for i,(x,y,z) in enumerate(loop)]
    V,F=loft(loop,[0.042]*30,12,squash=0.45); objs.append(mesh_obj(V,F,'l'))
    tail=[(0.01,0.06-0.09*t,sg*(0.04+0.12*t)) for t in np.linspace(0,1,10)]
    V,F=loft(tail,[0.028]*10,10,squash=0.4); objs.append(mesh_obj(V,F,'tl'))
o=fuse(objs,0.006,4,0.25,'bow'); k=sphere((0.02,0.07,0),0.055,'k',seg=22)
pieces('bow',[(o,0,lambda V:0.85+0.15*np.cos(V[:,2]*30)),(k,3,one)])
# the reindeer's red nose (rides the snout bone; only with the antlers, only on the porcupine)
clear(); o=sphere((0,0,0),0.045,'nose',seg=18); save('nose',o,lambda V:(np.full(len(V),2), 0.8+0.2*np.clip(V[:,1]/0.045,0,1)))
json.dump(OUT,open('/home/claude/hats/bd_hats.json','w'),separators=(',',':'))
print({k:v['n'] for k,v in OUT.items()})
