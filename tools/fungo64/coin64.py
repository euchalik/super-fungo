# The FUNGO letter coin for Fungo 64, built the way that console's artists had to: a 12-sided coin and a letter of ~20 outline points
# with one bevel, colored per corner, shine from a 32x32 picture looked up by the surface's angle (what its chip called texture generation).
import bpy,json,math,base64,numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
G=json.load(open('letters.json')); 
def area(p): return sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))/2
def simp(p,n):   # drop the point that changes the outline least (Visvalingam) until n are left
    p=[tuple(q) for q in p]; p=[q for i,q in enumerate(p) if math.dist(q,p[i-1])>1e-6]
    while len(p)>n:
        a=[abs(area([p[i-1],p[i],p[(i+1)%len(p)]])) for i in range(len(p))]; p.pop(int(np.argmin(a)))
    return p
def inset(p,d):
    n=len(p); o=[]
    for i in range(n):
        a,b,c=Vector(p[i-1]),Vector(p[i]),Vector(p[(i+1)%n]); e0=(b-a).normalized(); e1=(c-b).normalized(); n0=Vector((-e0.y,e0.x)); n1=Vector((-e1.y,e1.x)); m=(n0+n1); m=m.normalized() if m.length>.05 else n0; k=d/max(.45,m.dot(n0)); o.append(tuple(b+m*k))
    return o
glyphs=G if isinstance(G,list) else G['letters']
def build(gi):
    g=glyphs[gi]; subs=sorted(g['subs'],key=lambda s:-abs(area(s))); al=[q for s in subs for q in s]; x0,x1=min(q[0] for q in al),max(q[0] for q in al); y0,y1=min(q[1] for q in al),max(q[1] for q in al); s=1.12/max(x1-x0,y1-y0)
    f=lambda q:((q[0]-(x0+x1)/2)*s,-(q[1]-(y0+y1)/2)*s)
    V=[];F=[];K=[]   # verts, faces, face kind: 0 rim, 1 stone, 2 letter
    N=12; prof=[(.80,.10),(.86,.19),(.97,.13),(1.0,0)]; 
    for sd in (1,-1):
        rings=[]
        for r,z in prof: rings.append([len(V)+k for k in range(N)]); V.extend((math.cos(2*math.pi*k/N)*r,math.sin(2*math.pi*k/N)*r,z*sd) for k in range(N))
        c=len(V); V.append((0,0,.10*sd))
        for k in range(N):
            q=(k+1)%N; F.append([c,rings[0][k],rings[0][q]][::sd]); K.append(1)
            for a,b in zip(rings,rings[1:]): F.append([a[k],b[k],b[q],a[q]][::sd]); K.append(0)
        if1=[]
        outs=[simp([f(q) for q in s_],[24,19,17,23,24][gi] if n==0 else 7) for n,s_ in enumerate(subs) if abs(area(s_))*s*s>.004]
        if gi==4: outs=[simp([f(q) for q in s_],[20,13,8][min(n,2)]) for n,s_ in enumerate(subs) if abs(area(s_))*s*s>.004]
        big=[o for o in outs]; sg=1 if area(big[0])>0 else -1
        def inside(q,p):
            c=False
            for i in range(len(p)):
                a,b=p[i-1],p[i]
                if (a[1]>q[1])!=(b[1]>q[1]) and q[0]<(b[0]-a[0])*(q[1]-a[1])/(b[1]-a[1])+a[0]: c=not c
            return c
        isl=[]
        for o in big:
            par=[m for m in isl if inside(o[0],m[0])]
            if par: par[0].append(o)
            else: isl.append([o])
        for grp in isl:
            caps=[]
            for hi,o in enumerate(grp):
                if (area(o)>0)!=(hi==0): o=o[::-1]
                ins=inset(o,.052); lo=[len(V)+k for k in range(len(o))]; V.extend((q[0],q[1],.095*sd) for q in o); hiI=[len(V)+k for k in range(len(o))]; V.extend((q[0],q[1],.27*sd) for q in ins); caps.append((ins,hiI))
                n=len(o)
                for k in range(n): q=(k+1)%n; F.append([lo[k],lo[q],hiI[q],hiI[k]][::sd]); K.append(2)
            fl=[i for c_ in caps for i in c_[1]]; 
            for t in tessellate_polygon([[Vector((q[0],q[1],0)) for q in c_[0]] for c_ in caps]):
                t=[fl[i] for i in t]; a,b,c_=[Vector(V[i][:2]) for i in t]; cr=(b-a).cross(c_-a); t=t if (cr>0)==(sd>0) else t[::-1]; F.append(t); K.append(2)
    me=bpy.data.meshes.new('C%d'%gi); me.from_pydata(V,[],F); me.update(); me.validate(); o=bpy.data.objects.new('C%d'%gi,me); bpy.context.scene.collection.objects.link(o); o.location=(gi*2.3,0,0)
    for p in me.polygons: p.use_smooth=True
    half=len(V)//2; V=[v if i<half else (-v[0],v[1],v[2]) for i,v in enumerate(V)]; F=[f if max(f)<half else f[::-1] for f in F]   # the back is the front turned round, so its letter reads the right way
    # smooth inside each part only
    T=[];TK=[]
    for f_,k in zip(F,K):
        for j in range(1,len(f_)-1): T.append((f_[0],f_[j],f_[j+1])); TK.append(k)
    P=np.array(V); T=np.array(T); TK=np.array(TK); pos=[];nor=[];kind=[]
    fn=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]])
    acc=[np.zeros_like(P) for _ in range(3)]
    for t,k,n in zip(T,TK,fn): 
        for i in t: acc[k][i]+=n
    for t,k,n in zip(T,TK,fn):
        for i in t: m=acc[k][i]; m=m/(np.linalg.norm(m)+1e-9); pos.append(P[i]); nor.append(m); kind.append(k)
    print('FUNGO'[gi],'tris',len(T),'letter',int((TK==2).sum())); return np.array(pos),np.array(nor),np.array(kind)
bpy.ops.wm.read_factory_settings(use_empty=True)
b64=lambda a:base64.b64encode(a.tobytes()).decode(); out=[]
for i in range(5):
    p,n,k=build(i); out.append({'p':b64(np.round(p*100).astype(np.int8)),'n':b64(np.round(n*127).astype(np.int8)),'k':b64(k.astype(np.uint8))})
json.dump(out,open('n64/coin64.json','w'),separators=(',',':')); bpy.ops.wm.save_as_mainfile(filepath='/home/claude/work/coin64.blend')
# a look at the shapes
s=bpy.context.scene; s.render.engine='BLENDER_WORKBENCH'; s.display.shading.light='STUDIO'; s.display.shading.show_cavity=True; s.render.resolution_x=1200; s.render.resolution_y=300
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=11.6; co=bpy.data.objects.new('c',cam); co.location=(4.6,0,8); s.collection.objects.link(co); s.camera=co; s.render.filepath='/home/claude/work/coin64_bl.png'
try: bpy.ops.render.render(write_still=True)
except Exception as e: print('render',e)
