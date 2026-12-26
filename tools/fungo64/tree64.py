# Fungo 64's giant tree at an N64 triangle count. Bark and leaves: Blender's decimate, part by part. Platforms: ten-sided boards.
# Rope posts: three-sided. Ropes: one flat strip each.
import bpy,json,base64,math,numpy as np
J=json.load(open('n64/tree.json')); D=lambda s,t:np.frombuffer(base64.b64decode(s),t); b64=lambda a:base64.b64encode(a.tobytes()).decode()
bpy.ops.wm.read_factory_settings(use_empty=True); C=bpy.context
def load(k):
    P=J[k]; return D(P['p'],np.int16).reshape(-1,3)/100, D(P['u'],np.int16).reshape(-1,2)/500, D(P['c'],np.uint8).reshape(-1,3)/255, D(P['i'],np.uint16).reshape(-1,3).astype(int)
def islands(p,f):
    u,inv=np.unique(np.round(p,2),axis=0,return_inverse=True); inv=inv.ravel(); g=inv[f]; par=list(range(len(u)))
    def fd(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for a,b,c in g: par[fd(a)]=fd(b); par[fd(b)]=fd(c)
    r=np.array([fd(a) for a in g[:,0]]); return [f[r==q] for q in np.unique(r)]
def pack(k,Vp,Vu,Vc,I):
    Vp,Vu,Vc,I=map(np.asarray,(Vp,Vu,Vc,I)); key=np.c_[np.round(Vp*100),np.round(Vu*500),np.round(Vc*255)]; u,inv=np.unique(key,axis=0,return_inverse=True); I=inv.ravel()[I]; assert len(u)<65536
    J[k]={'p':b64(u[:,:3].astype(np.int16)),'u':b64(np.clip(u[:,3:5],-32000,32000).astype(np.int16)),'c':b64(np.clip(u[:,5:],0,255).astype(np.uint8)),'i':b64(I.astype(np.uint16))}; print(k,'verts',len(u),'tris',len(I))
for k,rat in (('bark',lambda n:(620/n if n>1000 else 90/n if n==224 else 36/n)),('leaf',lambda n:44/n)):
    p,u,c,f=load(k); OP,OU,OC,OI=[],[],[],[]
    for isl in islands(p,f):
        vi,inv=np.unique(isl,return_inverse=True); fc=inv.reshape(-1,3); q=np.round(p[vi],2); w,wi=np.unique(q,axis=0,return_inverse=True); wi=wi.ravel(); fw=wi[fc]; ok=(fw[:,0]!=fw[:,1])&(fw[:,1]!=fw[:,2])&(fw[:,0]!=fw[:,2]); fw,fo=fw[ok],isl[ok]
        me=bpy.data.meshes.new('m'); me.from_pydata(w.tolist(),[],fw.tolist()); 
        uv=me.uv_layers.new(name='uv'); ca=me.color_attributes.new('c','FLOAT_COLOR','CORNER')
        for a,poly in enumerate(me.polygons):
            for b,li in enumerate(poly.loop_indices): s=fo[a][b]; uv.data[li].uv=u[s]; ca.data[li].color=(*c[s],1)
        o=bpy.data.objects.new('m',me); C.scene.collection.objects.link(o); C.view_layer.objects.active=o; m=o.modifiers.new('d','DECIMATE'); m.ratio=min(1,rat(len(isl))); m.use_collapse_triangulate=True
        o.select_set(True); bpy.ops.object.modifier_apply(modifier='d'); o.select_set(False); me=o.data; uv=me.uv_layers[0]; ca=me.color_attributes[0]
        for poly in me.polygons:
            L=list(poly.loop_indices); us=np.array([uv.data[l].uv[:] for l in L])
            for t in range(1,len(L)-1):
                OI.append([len(OP),len(OP)+1,len(OP)+2])
                for h in (0,t,t+1): OP.append(me.vertices[me.loops[L[h]].vertex_index].co[:]); OU.append(us[h]); OC.append(ca.data[L[h]].color[:3])
    pack(k,OP,OU,OC,OI)
p,u,c,f=load('plank'); OP,OU,OC,OI=[],[],[],[]
def tri(ps,us,cs):
    OI.append([len(OP),len(OP)+1,len(OP)+2]); OP.extend(ps); OU.extend(us); OC.extend(cs)
def quad(ps,us,cs): tri([ps[0],ps[1],ps[2]],[us[0],us[1],us[2]],[cs[0],cs[1],cs[2]]); tri([ps[0],ps[2],ps[3]],[us[0],us[2],us[3]],[cs[0],cs[2],cs[3]])
from collections import Counter; cnt=Counter()
MAIN=(OP,OU,OC,OI); RAIL=([],[],[],[])
for isl in islands(p,f):
    vi=np.unique(isl); q=p[vi]; n=len(isl); lo,hi=q.min(0),q.max(0); post=n==8 and hi[1]-lo[1]>2.5*max(hi[0]-lo[0],hi[2]-lo[2]); OP,OU,OC,OI=RAIL if n in (18,36) or post else MAIN; lo,hi=q.min(0),q.max(0); col=c[vi].mean(0); uu=u[vi]; cnt[n]+=1
    if n in (18,36):   # a rope: one flat upright strip along its length
        ctr=q.mean(0); e=q-ctr; ax=np.linalg.svd(e,full_matrices=False)[2][0]; t=e@ax; a,b=ctr+ax*t.min(),ctr+ax*t.max(); h=np.array([0,.055,0]); quad([a-h,b-h,b+h,a+h],[uu[0]]*4,[col*1.25,col*1.25,col*1.7,col*1.7])
    elif post:         # a post: three sides
        ctr=(lo+hi)/2; r=max(hi[0]-lo[0],hi[2]-lo[2])*.62; pts=[(ctr[0]+math.cos(2.094*i+.5)*r,ctr[2]+math.sin(2.094*i+.5)*r) for i in range(3)]
        for i in range(3): a,b=pts[i],pts[(i+1)%3]; s=(.7,1.05,.88)[i]; quad([(a[0],lo[1],a[1]),(b[0],lo[1],b[1]),(b[0],hi[1],b[1]),(a[0],hi[1],a[1])],[(0,0),(.2,0),(.2,.8),(0,.8)],[col*s]*4)
    elif n==80:        # a platform: ten sides, the boards' picture laid flat over its top
        ctr=(lo+hi)/2; r=max(hi[0]-lo[0],hi[2]-lo[2])/2; top=[v for v in vi if p[v][1]>hi[1]-.02]; A=np.c_[p[top][:,[0,2]],np.ones(len(top))]; W=np.linalg.lstsq(A,u[top],rcond=None)[0]; ct=c[top].mean(0); N=10
        ring=[(ctr[0]+math.cos(2*math.pi*i/N)*r,ctr[2]+math.sin(2*math.pi*i/N)*r) for i in range(N)]; UV=lambda x,z:np.array([x,z,1])@W
        for i in range(N):
            a,b=ring[i],ring[(i+1)%N]; tri([(ctr[0],hi[1],ctr[2]),(b[0],hi[1],b[1]),(a[0],hi[1],a[1])],[UV(ctr[0],ctr[2]),UV(*b),UV(*a)],[ct]*3)
            s=.5+.25*max(0,math.cos(2*math.pi*(i+.5)/N-2.4)); quad([(a[0],lo[1],a[1]),(b[0],lo[1],b[1]),(b[0],hi[1],b[1]),(a[0],hi[1],a[1])],[(i*.7,0),(i*.7+.7,0),(i*.7+.7,.25),(i*.7,.25)],[ct*s]*4)
            tri([(ctr[0],lo[1],ctr[2]),(a[0],lo[1],a[1]),(b[0],lo[1],b[1])],[UV(ctr[0],ctr[2]),UV(*a),UV(*b)],[ct*.4]*3)
    else:
        for t in isl: tri(p[t],u[t],c[t])
print(cnt); pack('plank',*MAIN); J['rail']=None; pack('rail',*RAIL); json.dump(J,open('n64/tree_lo.json','w'),separators=(',',':'))
import os; print(os.path.getsize('n64/tree.json')//1024,'KB ->',os.path.getsize('n64/tree_lo.json')//1024)
