# cloth3.py : (v1245) the plain fabric as a picture and its light per corner, taken on the finished cuffs of legs3.py (light, folds and seams all belong to the shape he sees)
import sys; _a=sys.argv; sys.argv=['legs.py']; __name__='x'
exec(open('/home/claude/super-fungo/tools/plane/legs.py').read())
D={q['name']:q for q in np.load(WL_+'feet2.npy',allow_pickle=True)}; JO=json.load(open(WL_+'joints.json')); B3=lambda Z:np.c_[Z[:,0],-Z[:,2],Z[:,1]]
for k in ('boot','chukka','canvas','combat','oxford'):
    K=KIND[k]; q=D[k+'-cloth']; kz=JO[k]['k'][1]-JO[k]['hem']; top=7.0; v=(np.arange(TH_)+.5)/TH_; rz=np.where(v<.92,v/.92*kz,kz+(v-.92)/.08*top); r=np.array(q['pos']); circ={'boot':11.6,'chukka':10.2,'canvas':9.2,'combat':10.0,'oxford':10.8}[k]
    C=fabric(K['cloth'],circ,rz,kz); T=np.clip(tm(np.clip(C*1.0,0,None)),0,1); cv2.imwrite(WL_+f'c_{k}.png',(T[::-1,:,::-1]*255).astype(np.uint8))
    sc=fresh(); light(sc); sc.render.engine='CYCLES'; sc.cycles.samples=160; sc.cycles.use_denoising=False; sc.render.bake.use_pass_direct=True; sc.render.bake.use_pass_indirect=True
    P=np.array(q['pos'],float); U,w=np.unique(P.round(4),axis=0,return_inverse=True); w=w.ravel(); I=w[np.array(q['idx'])]; ok=(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2]); o=mesh('tr',B3(U).tolist(),I[ok].tolist()); smooth(o); sm(o,'c',(170,170,170),.9); s_=D[k+'-shoe']; z=mesh('sh',B3(np.array(s_['pos'])).tolist(),np.array(s_['idx']).tolist()); sm(z,'s',(90,70,60),.8)
    L_=bakevert(o,3); a=L_.mean(1); a=a/np.percentile(a,80); hue=L_/np.maximum(L_.mean(1,keepdims=True),1e-4); C=np.clip(a[:,None]**.62*(.5+.5*hue)*1.02,.16,1.25); q['col']=np.c_[C[w],np.ones(len(P))].astype(np.float32); print(k,'light',C.mean(0).round(2),C.min().round(2),flush=True)
np.save(WL_+'feet2.npy',np.array(list(D.values()),object),allow_pickle=True)
