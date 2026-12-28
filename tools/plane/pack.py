# parts -> models/pl_set.json : thinned meshes, light back-row versions of the seats, the loose things split out so they can slide
exec(open('/home/claude/super-fungo/tools/plane/plib.py').read()); sys.path.insert(0,'/home/claude/super-fungo/tools/oak'); import glwq,cv2,base64,gzip
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
fresh(); A=list(np.load(W+'parts_cabin.npy',allow_pickle=True))+list(np.load(W+'parts_wing.npy',allow_pickle=True))
def thin(p,r,name=None):
    q=p['pos']; o=mesh('m',np.c_[q[:,0],-q[:,2],q[:,1]],p['idx'].tolist()); assert len(o.data.vertices)==len(q)
    a=o.data.color_attributes.new('c','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.asarray(p['col'],np.float32).ravel())
    if r<1: mod(o,'DECIMATE',ratio=r)
    smooth(o); m=o.data; N=len(m.vertices); P=np.zeros(N*3); m.vertices.foreach_get('co',P); P=P.reshape(-1,3); Q=np.zeros(N*3); m.vertices.foreach_get('normal',Q); Q=Q.reshape(-1,3); C=np.zeros(N*4,np.float32); m.color_attributes['c'].data.foreach_get('color',C)
    m.calc_loop_triangles(); T=np.zeros(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get('vertices',T); f=lambda Z:np.c_[Z[:,0],Z[:,2],-Z[:,1]]; bpy.data.objects.remove(o); n=name or p['name']
    return dict(name=n,mat=n,pos=f(P),nrm=f(Q),col=C.reshape(-1,4),idx=T.reshape(-1,3),uv=None,double=False)
def sub(p,vm,name):      # the piece of a part whose corners are in vm
    t=vm[p['idx']].all(1); I=p['idx'][t]; u,inv=np.unique(I,return_inverse=True); return dict(p,name=name,mat=name,pos=p['pos'][u],nrm=p['nrm'][u],col=p['col'][u],idx=inv.reshape(-1,3))
A=[p for p in A if not p['name'].startswith(('cab-belt','shoe','stuff','seat','arm'))]      # (v1243) those are textured models now: pl_seat, pl_stuff; s0=S.SEATS; LOOSE=dict(duffel=(s0[0]+2,s0[0]+14,12,18),bottle=(s0[2]+2,s0[2]+13.5,11.9,15),pillow=(s0[4]+2,s0[4]+13.5,11.9,16),books=(s0[5]+2,s0[5]+13.5,11.95,15.2),laptop=(s0[6]+2,s0[6]+13.6,11.95,14),pack=(s0[8]+2,s0[8]+13.5,11.9,17),fpack=(s0[3]+1.6,s0[3]+13,-.1,5),fbottle=(s0[7]+2,s0[7]+13,-.1,4),cups=(S.CART[0],S.CART[1],S.CART[2]-.1,40),case=(S.CASE[0]-1,S.CASE[1]+1,-.2,26))
RT={'cab-cab_p':.30,'cab-cab_k':.30,'cab-cab_e':.6,'seat-seat_l':.42,'seat-seat_p':.55,'seat-seat_c':.4,'arm-arm_p':.6,'wing-wing_s':.42,'wing-wing_p':.55,'shoe-shoe_c':1}
out=[]; piv={}
A=[p for p in A if p['name']!='cab-cab_e']      # the little reading lamps hung in the air
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
for p in A:      # (v1238) the seat backs a little wider above the dividers: they nearly touch, so nobody walks on air between them; the bag bar less glaring
    if p['name'].startswith('seat-'):
        q=p['pos'].copy(); q[:,0]*=1+.118*ss(15.2,17.2,q[:,1]); p['pos']=q; c=np.array(p['col'],float).copy(); c[:,:3]*=(1-.34*(1-ss(1.6,3.0,q[:,1])))[:,None]; p['col']=c
for p in A:      # the blinds' edges sat in their slots and baked black: out they go
    if p['name']=='cab-cab_p':
        n=len(p['pos']); I=p['idx']; k,lab=connected_components(coo_matrix((np.ones(len(I)*2),(np.r_[I[:,0],I[:,1]],np.r_[I[:,1],I[:,2]])),(n,n)),False); lo=np.full((k,3),1e9); hi=np.full((k,3),-1e9); np.minimum.at(lo,lab,p['pos']); np.maximum.at(hi,lab,p['pos'])
        bad=(np.abs(lo[:,1]-30.15)<.12)&(np.abs(hi[:,1]-31.15)<.12)&(hi[:,0]-lo[:,0]<.5); vent=(np.abs((lo[:,1]+hi[:,1])/2-40.3)<.35)&(hi[:,0]-lo[:,0]<1.8)&(hi[:,1]-lo[:,1]<.6)&(hi[:,2]-lo[:,2]<1.8); print('vents out',vent.sum()); bad|=vent      # (v1238, Eric: "The top of the plane has some stupid floating objects")
        print('blinds out',bad.sum()); p.update(sub(p,~bad[lab],p['name']))
for p in A:
    if p['name'].startswith('stuff'):
        n=len(p['pos']); I=p['idx']; g=coo_matrix((np.ones(len(I)*2),(np.r_[I[:,0],I[:,1]],np.r_[I[:,1],I[:,2]])),(n,n)); k,lab=connected_components(g,False); lo=np.full((k,3),1e9); hi=np.full((k,3),-1e9); np.minimum.at(lo,lab,p['pos']); np.maximum.at(hi,lab,p['pos']); owner=np.full(k,'',object)
        for nm,(xa,xb,za,zb) in LOOSE.items(): owner[(lo[:,0]>=xa)&(hi[:,0]<=xb)&(lo[:,1]>=za)&(hi[:,1]<=zb)]=nm
        own=owner[lab]; ty=p['name'][-1]
        for nm in ['']+list(LOOSE):
            vm=(own==nm)
            if not vm.any(): continue
            q=sub(p,vm,(nm or 'stuff')+'-'+ty)
            if nm=='laptop': c=np.array(q['col'],float); c[:,:3]*=.74; q['col']=c; w=q['pos'].copy(); w[:,1]=12+(w[:,1]-12)*1.0/.67; q['pos']=w      # as tall as it is solid
            q=thin(q,(.92 if not nm else .9) if len(q['pos'])>1500 else 1)
            if nm: xa,xb,za,zb=LOOSE[nm]; c=np.array([(xa+xb)/2,max(0,round(za)),0]); q['pos']=q['pos']-c; piv[nm]=[float(c[0]),float(c[1])]
            out.append(q)
        continue
    out.append(thin(p,RT.get(p['name'],1)))
    if p['name'].startswith(('seat-','arm-')): out.append(thin(p,.10 if 'seat_l' in p['name'] else .16,p['name']+'2'))
for p in out: print(p['name'],len(p['pos']),len(p['idx']))
np.save(W+'packed.npy',np.array(out,dtype=object),allow_pickle=True)
C=cv2.imread(W+'clouds.png',cv2.IMREAD_UNCHANGED); h,w=C.shape[:2]; C[:86,w//2:,3]=0; C[86:106,w//2:,3]=(C[86:106,w//2:,3]*np.linspace(0,1,20)[:,None]).astype(np.uint8)
r=cv2.resize(C,(1024,596),interpolation=cv2.INTER_AREA); cv2.imwrite(W+'clouds.webp',r,[cv2.IMWRITE_WEBP_QUALITY,84])
J=json.load(open(W+'goff.json')); f=MOD+'pl_set.json'; glwq.write(f,out); j=json.load(open(f)); j['extras']=dict(place=J['place'],piv={n:[v[0],v[2]] for n,v in J['goff'].items() if n not in ('seat','arm')},clouds='data:image/webp;base64,'+base64.b64encode(open(W+'clouds.webp','rb').read()).decode()); json.dump(j,open(f,'w'),separators=(',',':')); d=open(f,'rb').read(); print('KB',len(d)//1024,'gz',len(gzip.compress(d,9))//1024)
