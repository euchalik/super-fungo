exec(open('/home/claude/super-fungo/tools/bath2/lib.py').read()); sys.path.insert(0,'/home/claude/super-fungo/tools/oak'); import glwq,cv2,base64; os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
fresh(); A=list(np.load(W+'parts.npy',allow_pickle=True)); RT=dict(b2_leaf=.42,b2_leafu=.16,b2_rib=.36,b2_bark=.45,b2_tub=.55,b2_floor=.25,b2_soil=.6,b2_chips=.8,b2_teak=.12,b2_bristle=.3,b2_ssponge=.35,b2_terry=.42,b2_pot=.5,b2_ceramicG=.3,b2_wood=.6,b2_twine=.3,b2_sheath=.6)
# (v1226) where the front face meets the rim its corners sit inside the other skin and baked dark: take the light from just beside them
from scipy.spatial import cKDTree
_t={p['name']:p for p in A}; _o,_u=_t['b2_out'],_t['b2_tub']; _d=cKDTree(_u['pos']).query(_o['pos'])[0]; _bad=_d<.42; _k=cKDTree(_o['pos'][~_bad]); _q,_i=_k.query(_o['pos'][_bad],8); _w=1/(_q+.05)**2; _c=_o['col'].copy(); _c[_bad]=(_o['col'][~_bad][_i]*_w[...,None]).sum(1)/_w.sum(1)[:,None]; _o['col']=_c; print('rim light mended',_bad.sum(),'of',len(_bad))
tot=0
for p in A:
    r=RT.get(p['name'],1)
    if r<1:
        q=p['pos']; o=mesh('m',np.c_[q[:,0],-q[:,2],q[:,1]],p['idx'].tolist(),p['uv']); n0=len(o.data.vertices); a=o.data.color_attributes.new('c','FLOAT_COLOR','POINT'); assert n0==len(p['col']),(p['name'],n0,len(p['col'])); a.data.foreach_set('color',np.asarray(p['col'],np.float32).ravel()); mod(o,'DECIMATE',ratio=r); smooth(o); m=o.data; N=len(m.vertices); P=np.zeros(N*3); m.vertices.foreach_get('co',P); P=P.reshape(-1,3); Q=np.zeros(N*3); m.vertices.foreach_get('normal',Q); Q=Q.reshape(-1,3); C=np.zeros(N*4,np.float32); m.color_attributes['c'].data.foreach_get('color',C); m.calc_loop_triangles(); T=np.zeros(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get('vertices',T); f=lambda A:np.c_[A[:,0],A[:,2],-A[:,1]]
        if p['uv'] is not None: li=np.zeros(len(m.loops),int); m.loops.foreach_get('vertex_index',li); u=np.zeros(len(li)*2); m.uv_layers[0].data.foreach_get('uv',u); uv=np.zeros((N,2)); uv[li]=u.reshape(-1,2); p['uv']=uv
        p.update(pos=f(P),nrm=f(Q),col=C.reshape(-1,4),idx=T.reshape(-1,3)); bpy.data.objects.remove(o)
    tot+=len(p['idx'])
B=list(np.load(W+'toys.npy',allow_pickle=True)); print('set tris',tot,'toy tris',sum(len(p['idx']) for p in B),'verts',sum(len(p['pos']) for p in A+B))
uri=lambda f:'data:image/jpeg;base64,'+base64.b64encode(open(f,'rb').read()).decode()
E=cv2.imread(W+'env.exr',cv2.IMREAD_UNCHANGED) if os.environ.get('x') else None
im=bpy.data.images.load(W+'env.exr'); w,h=im.size; E=np.array(im.pixels[:],np.float32).reshape(h,w,4)[::-1,:,:3]*1.18; E=np.minimum(E,9); st=[]
for k,s in enumerate((0,9,34)):
    q=cv2.resize(E,(512,256),interpolation=cv2.INTER_AREA)
    if s: q=np.concatenate([q[:,-160:],q,q[:,:160]],1); q=cv2.GaussianBlur(q,(0,0),s,borderType=cv2.BORDER_REPLICATE)[:,160:-160]
    D=np.where(q<1,tm(q),1+.6*(1-np.exp(-(q-1)/1.5))); st.append(np.clip(D/1.6,0,1)**(1/2.2)*255)
cv2.imwrite(W+'env.jpg',np.vstack(st)[:,:,::-1].astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,88]); cv2.imwrite(W+'wall_lm.jpg',cv2.fastNlMeansDenoisingColored(cv2.imread(W+'wall_lm.png'),None,7,7,5,15),[cv2.IMWRITE_JPEG_QUALITY,90])
f=MOD+'bth2_set.json'; print('raw',glwq.write(f,A+B)); j=json.load(open(f)); j['extras']={'tex':{k:uri(W+v) for k,v in dict(tile='t_tile.jpg',leaf='t_leaf.jpg',sponge='t_sponge.jpg',terry='t_terry.jpg',foam='t_foam.jpg',bark='t_bark.jpg',env='env.jpg',lm='wall_lm.jpg',slate='slate.jpg').items()}}; json.dump(j,open(f,'w'),separators=(',',':')); import gzip; d=open(f,'rb').read(); print('file KB',len(d)//1024,'gz KB',len(gzip.compress(d,9))//1024)
